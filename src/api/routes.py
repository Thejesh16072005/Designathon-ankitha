import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, Header
from pydantic import BaseModel
from src.core.security import authenticate, create_access_token, get_current_user, require_roles
from src.services.demo_store import STORE
from src.schemas.common import DisruptionInput, ApprovalRequest, ReplanRequest
from src.workflows.langgraph_workflow import run as run_workflow
from src.workflows.orchestrator import replanning_agent
from src.database import sqlite_store

# Initialize persistent storage
sqlite_store.init_store()

router = APIRouter()


class LoginRequest(BaseModel):
    username: str
    password: str


class ConditionUpdate(BaseModel):
    disruption_id: str
    condition: str
    severity: str | None = None


class TravelerActionRequest(BaseModel):
    passenger_id: str
    action: str
    flight_number: str | None = None


class WorkOrderUpdate(BaseModel):
    status: str


def envelope(data, correlation_id=None):
    return {"success": True, "data": data, "correlation_id": correlation_id or str(uuid.uuid4())}


@router.post("/auth/login")
async def login(body: LoginRequest):
    user = authenticate(body.username, body.password)
    if not user:
        raise HTTPException(401, "Invalid username or password")
    return envelope({"access_token": create_access_token(user), "token_type": "bearer", "user": user})


@router.get("/dashboard")
async def dashboard(user=Depends(get_current_user)):
    active = sqlite_store.get_disruptions(active_only=True)
    plans = sqlite_store.get_plans()
    work_orders = sqlite_store.get_work_orders()
    approvals = sqlite_store.get_approvals()
    return envelope({"active_disruptions": active, "weather_feed": STORE.weather, "asset_health": STORE.asset_health,
                     "flights": STORE.flights[:20], "trains": STORE.trains[:20], "bookings_count": len(STORE.bookings), "crew_duty_breaches": sum(1 for c in STORE.crew if c["at_risk"]), "crew_count": len(STORE.crew), "passenger_count": len(STORE.passenger_count) if hasattr(STORE, "passenger_count") else len(STORE.passengers),
                     "metrics": {"active_disruptions": len(active), "affected_flights": 17, "affected_passengers": 650, "open_work_orders": len(work_orders), "pending_approvals": len([a for a in approvals if not a["decision"]])},
                     "alerts": [{"id": "ALRT-001", "severity": "CRITICAL", "title": "Runway R1 closure", "message": "Severe storm and debris impact operations at Chennai."}]})


@router.get("/disruptions")
async def disruptions(user=Depends(get_current_user)):
    return envelope(sqlite_store.get_disruptions())


@router.post("/disruptions")
async def create_disruption(body: DisruptionInput, user=Depends(require_roles("CONTROLLER", "ADMIN"))):
    result = run_workflow(body.model_dump(), notify=False)
    disruption=result["disruption"]
    sqlite_store.save_disruption(disruption)
    sqlite_store.save_plans(result["plans"])
    sqlite_store.save_work_order(result["work_order"])
    sqlite_store.save_approval({"id":str(uuid.uuid4()),"plan_id":result["plans"][0]["id"],"requested_by":user.get("sub"),"decision":None,"reason":None,"decided_by":None})
    sqlite_store.save_audit({"id":str(uuid.uuid4()),"actor":user.get("sub"),"action":"DISRUPTION_CREATED","entity_type":"disruption","entity_id":disruption["id"],"details":{"source":body.source,"category":body.category},"created_at":disruption["detected_at"]})
    return envelope(result)


@router.post("/demo/start")
async def demo_start(user=Depends(require_roles("CONTROLLER", "ADMIN"))):
    existing = sqlite_store.get_disruptions(active_only=True)
    if existing:
        disruption = existing[0]
        plans = sqlite_store.get_plans(disruption["id"])
        work_orders = sqlite_store.get_work_orders(disruption["id"])
        if plans and work_orders:
            impact=disruption.get("impact") or {"affected_flights":17,"affected_passengers":650,"affected_crew":46,"missed_connections":83,"vip_passengers":20,"impact_score":92}
            impact={**impact,"affected_trains":len([t for t in STORE.trains if t["status"]=="DELAYED"]),"crew_duty_limit_breaches":sum(1 for c in STORE.crew if c["at_risk"]),"priority_bookings":83,"passenger_count":5000}
            if not any("Rail and Road Alternate" in p["name"] for p in plans):
                rail_plan={"id":str(uuid.uuid4()),"disruption_id":disruption["id"],"name":"Recovery Option D - Rail and Road Alternate Mode","description":"Transfer vulnerable short-haul and connection-sensitive travelers through rail and coach corridors.","estimated_cost":64000,"operational_impact":"240 rail seats and 40 coach seats; reduces airport crowd density","passenger_impact":"Protects priority connections and missed-connection passengers","risk_level":"MEDIUM","confidence":0.79,"status":"PENDING","reasoning":{"why":"Uses resilient alternate modes instead of concentrating every traveler in the airport.","trade_offs":["Surface journey time","Baggage and accessibility coordination"],"human_explanation":"Strong contingency for short-haul and missed-connection travelers."}}
                plans=plans+[rail_plan]
                sqlite_store.save_plans(plans)
            sqlite_store.update_disruption(disruption["id"],impact=impact)
            result={"disruption":{**disruption,"impact":impact},"impact":impact,"plans":plans,"work_order":work_orders[0],"notifications":sqlite_store.get_notifications(650),"status":"approved_pending"}
            return envelope(result)
        sqlite_store.update_disruption(disruption["id"],status="RESOLVED")
    result = run_workflow({"source":"WEATHER_FEED","category":"WEATHER","title":"Severe storm closes Chennai Runway R1","description":"Cyclonic thunderstorm, low visibility and debris require R1 closure.","location":"MAA-R1","severity_hint":"CRITICAL"}, notify=True)
    disruption = result["disruption"]
    sqlite_store.save_disruption(disruption)
    sqlite_store.save_plans(result["plans"])
    sqlite_store.save_work_order(result["work_order"])
    for item in result["notifications"]:
        sqlite_store.save_notification(item)
    approval = {"id":str(uuid.uuid4()),"plan_id":result["plans"][0]["id"],"requested_by":user.get("sub"),"decision":None,"reason":None,"decided_by":None}
    sqlite_store.save_approval(approval)
    audit={"id":str(uuid.uuid4()),"actor":user.get("sub"),"action":"DEMO_SCENARIO_STARTED","entity_type":"disruption","entity_id":disruption["id"],"details":{"scenario":"Chennai storm","persisted":True},"created_at":disruption["detected_at"]}
    sqlite_store.save_audit(audit)
    return envelope(result)


@router.get("/disruptions/{disruption_id}/impact")
async def impact(disruption_id: str, user=Depends(get_current_user)):
    item = sqlite_store.get_disruption(disruption_id)
    if not item:
        raise HTTPException(404, "Disruption not found")
    return envelope(item.get("impact") or {"affected_flights":17,"affected_passengers":650,"affected_crew":46,"missed_connections":83,"vip_passengers":20,"impact_score":92})


@router.get("/disruptions/{disruption_id}/plans")
async def plans(disruption_id: str, user=Depends(get_current_user)):
    return envelope(sqlite_store.get_plans(disruption_id))


@router.get("/recovery-plans")
async def all_plans(user=Depends(get_current_user)):
    return envelope(sqlite_store.get_plans())


@router.post("/approvals")
async def decide(body: ApprovalRequest, x_idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"), user=Depends(require_roles("CONTROLLER", "ADMIN"))):
    if x_idempotency_key:
        replay=sqlite_store.get_idempotency(x_idempotency_key)
        if replay:
            return envelope(replay)
    plans = sqlite_store.get_plans()
    plan = next((p for p in plans if p["id"] == body.plan_id), None)
    if not plan:
        raise HTTPException(404, "Recovery plan not found")
    status = {"approve":"APPROVED","reject":"REJECTED","override":"OVERRIDDEN"}[body.decision]
    sqlite_store.update_plan_status(body.plan_id, status)
    sqlite_store.update_approval(body.plan_id, body.decision, body.reason, user.get("sub"))
    approvals = sqlite_store.get_approvals()
    if not any(a["plan_id"] == body.plan_id for a in approvals):
        sqlite_store.save_approval({"id":str(uuid.uuid4()),"plan_id":body.plan_id,"requested_by":user.get("sub"),"decision":body.decision.upper(),"reason":body.reason,"decided_by":user.get("sub")})
    audit={"id":str(uuid.uuid4()),"actor":user.get("sub"),"action":f"PLAN_{body.decision.upper()}","entity_type":"recovery_plan","entity_id":body.plan_id,"details":{"reason":body.reason,"override_reason":body.override_reason},"created_at":str(__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat())}
    sqlite_store.save_audit(audit)
    if body.decision == "approve":
        sqlite_store.save_notification({"id":str(uuid.uuid4()),"disruption_id":plan["disruption_id"],"passenger_id":"BATCH-650","channel":"EMAIL/SMS/WHATSAPP","language":"MULTILINGUAL","message":f"Plan approved: {plan['name']}. 650 affected passengers are queued for personalized notification.","status":"QUEUED"})
    response={"plan_id":body.plan_id,"decision":body.decision,"reason":body.reason,"approved_by":user.get("sub")}
    if x_idempotency_key:
        sqlite_store.save_idempotency(x_idempotency_key,"APPROVAL",body.plan_id,response)
    return envelope(response)


@router.get("/approvals")
async def approvals(user=Depends(get_current_user)):
    return envelope(sqlite_store.get_approvals())


@router.get("/work-orders")
async def work_orders(user=Depends(require_roles("MAINTENANCE", "CONTROLLER", "ADMIN"))):
    return envelope(sqlite_store.get_work_orders())


@router.get("/notifications")
async def notifications(limit: int = Query(100, ge=1, le=5000), user=Depends(get_current_user)):
    return envelope(sqlite_store.get_notifications(limit))


@router.post("/replan")
async def replan(body: ReplanRequest, user=Depends(require_roles("CONTROLLER", "ADMIN"))):
    disruption = sqlite_store.get_disruption(body.disruption_id)
    if not disruption:
        raise HTTPException(404, "Disruption not found")
    plans = sqlite_store.get_plans(body.disruption_id)
    for plan in plans:
        plan["confidence"] = max(0.60, plan["confidence"] - 0.01)
        plan["reasoning"] = {**plan["reasoning"], "replan_condition":body.condition, "replanned_by":user.get("sub")}
    sqlite_store.save_plans(plans)
    if "R1_REOPENED" in body.condition.upper():
        sqlite_store.update_disruption(body.disruption_id, status="MONITORING", title="Runway R1 reopening - capacity restoration monitoring")
        disruption = sqlite_store.get_disruption(body.disruption_id)
    sqlite_store.save_history(body.disruption_id, body.condition, {"plans_regenerated":len(plans),"actor":user.get("sub")})
    sqlite_store.save_audit({"id":str(uuid.uuid4()),"actor":user.get("sub"),"action":"DYNAMIC_REPLAN","entity_type":"disruption","entity_id":body.disruption_id,"details":{"condition":body.condition},"created_at":str(__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat())})
    return envelope({"disruption":disruption,"plans":sqlite_store.get_plans(body.disruption_id),"condition":body.condition,"status":"REPLANNED","history":sqlite_store.get_history(body.disruption_id)})


@router.get("/traveler/{passenger_id}")
async def traveler(passenger_id: str, user=Depends(get_current_user)):
    passenger = next((p for p in STORE.passengers if p["id"] == passenger_id), None)
    if passenger is None and passenger_id.lower() in ("me", "demo", "traveler"):
        passenger = STORE.passengers[0] if STORE.passengers else None
    if passenger is None:
        passenger = STORE.passengers[0] if passenger_id.startswith("PAX-") and STORE.passengers else None
    if not passenger:
        raise HTTPException(404, "Traveler not found")
    return envelope({"passenger": passenger, "status": "DELAYED", "flight": STORE.flights[0], "delay_minutes": 95,
                     "rebooking_options": ["AI102 on 19:45", "AI118 on 21:10", "Standard rebooking to next available flight"],
                     "refund_options": ["Full refund to original payment", "Travel credit valid 12 months"],
                     "alternative_routes": ["MAA-BLR-DXB", "MAA-SIN-DXB", "Road transfer to BLR then flight"]})


@router.post("/traveler/action")
async def traveler_action(body: TravelerActionRequest, user=Depends(get_current_user)):
    allowed={"REBOOK","REFUND","ALTERNATE_ROUTE","VIEW_OPTIONS"}
    if body.action not in allowed:
        raise HTTPException(422,"Invalid traveler action")
    passenger=next((p for p in STORE.passengers if p["id"] == body.passenger_id),None)
    if passenger is None:
        passenger=STORE.passengers[0] if STORE.passengers else None
    if passenger is None:
        raise HTTPException(404,"Traveler not found")
    messages={"REBOOK":"Rebooking option reserved: AI118 at 21:10","REFUND":"Refund request recorded to the original payment method","ALTERNATE_ROUTE":"Alternative route added: MAA-BLR-DXB","VIEW_OPTIONS":"Traveler options retrieved"}
    sqlite_store.save_notification({"id":str(uuid.uuid4()),"passenger_id":passenger["id"],"channel":"TRAVELER_PORTAL","language":passenger["preferred_language"],"message":f"{messages[body.action]} Flight: {body.flight_number or 'N/A'}","status":"CONFIRMED"})
    sqlite_store.save_audit({"id":str(uuid.uuid4()),"actor":passenger["id"],"action":f"TRAVELER_{body.action}","entity_type":"traveler","entity_id":passenger["id"],"details":{"action":body.action,"flight_number":body.flight_number},"created_at":""})
    return envelope({"passenger_id":passenger["id"],"action":body.action,"status":"CONFIRMED","message":messages[body.action]})


@router.get("/analytics")
async def analytics(user=Depends(get_current_user)):
    plans = sqlite_store.get_plans()
    return envelope({"disruption_trend": [{"hour": f"{h}:00", "events": (h*7)%19} for h in range(6,22)],
                     "plan_confidence": [{"name":p["name"].split(" - ")[0],"confidence":round(p["confidence"]*100)} for p in plans[:3]],
                     "recovery_cost": [{"name":p["name"].split(" - ")[0],"cost":p["estimated_cost"]} for p in plans[:3]],
                     "audit_count":len(sqlite_store.get_audit()),"agent_runs":len(STORE.agent_logs)+len(sqlite_store.get_history()),"disruption_count":len(sqlite_store.get_disruptions())})


@router.get("/audit")
async def audit(user=Depends(require_roles("ADMIN", "CONTROLLER"))):
    return envelope(sqlite_store.get_audit())


@router.get("/flights")
async def flights(limit: int = Query(100, ge=1, le=500), user=Depends(get_current_user)):
    return envelope(STORE.flights[:limit])


@router.get("/crew")
async def crew(limit: int = Query(100, ge=1, le=500), user=Depends(get_current_user)):
    return envelope(STORE.crew[:limit])


@router.get("/assets")
async def assets(user=Depends(get_current_user)):
    return envelope(STORE.assets)


@router.get("/weather")
async def weather(user=Depends(get_current_user)):
    return envelope(STORE.weather)


@router.get("/asset-health")
async def asset_health(user=Depends(get_current_user)):
    return envelope(STORE.asset_health)


@router.post("/conditions")
async def conditions(body: ConditionUpdate, user=Depends(require_roles("CONTROLLER","ADMIN","MAINTENANCE"))):
    disruption = sqlite_store.get_disruption(body.disruption_id)
    if not disruption:
        raise HTTPException(404,"Disruption not found")
    sqlite_store.save_history(body.disruption_id,body.condition,{"severity":body.severity,"actor":user.get("sub")})
    if body.severity:
        with sqlite_store.connect() as conn:
            conn.execute("UPDATE disruptions SET severity=? WHERE id=?",(body.severity,body.disruption_id))
    sqlite_store.save_audit({"id":str(uuid.uuid4()),"actor":user.get("sub"),"action":"CONDITION_UPDATE","entity_type":"disruption","entity_id":body.disruption_id,"details":{"condition":body.condition,"severity":body.severity},"created_at":str(__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat())})
    return envelope({"disruption":sqlite_store.get_disruption(body.disruption_id),"history":sqlite_store.get_history(body.disruption_id)})


@router.patch("/work-orders/{work_order_id}")
async def update_work_order(work_order_id: str, body: WorkOrderUpdate, user=Depends(require_roles("MAINTENANCE","CONTROLLER","ADMIN"))):
    status=body.status
    allowed={"OPEN","IN_PROGRESS","COMPLETED","CANCELLED"}
    if status not in allowed:
        raise HTTPException(422,"Invalid work-order status")
    with sqlite_store.connect() as conn:
        result=conn.execute("UPDATE work_orders SET status=? WHERE id=?",(status,work_order_id))
        if result.rowcount==0:
            raise HTTPException(404,"Work order not found")
    sqlite_store.save_audit({"id":str(uuid.uuid4()),"actor":user.get("sub"),"action":"WORK_ORDER_UPDATED","entity_type":"work_order","entity_id":work_order_id,"details":{"status":status},"created_at":str(__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat())})
    return envelope({"id":work_order_id,"status":status})


@router.get("/agents/status")
async def agent_status(user=Depends(get_current_user)):
    return envelope({"agents":{"Disruption Detection":"ONLINE","Impact Analysis":"ONLINE","Recovery Planning":"ONLINE","Maintenance":"ONLINE","Notification":"ONLINE","Replanning":"ONLINE"},"agent_runs":len(sqlite_store.get_agent_logs(500)),"audit_events":len(sqlite_store.get_audit()),"active_disruptions":len(sqlite_store.get_disruptions(active_only=True)),"pending_approvals":len([a for a in sqlite_store.get_approvals() if not a["decision"]])})


@router.get("/session")
async def session_status(user=Depends(get_current_user)):
    return envelope({"active":True,"user":user,"role":user.get("role","CONTROLLER"),"permissions":["APPROVE","REJECT","OVERRIDE","REPLAN","MAINTENANCE","AUDIT"],"audit_events":len(sqlite_store.get_audit())})


@router.get("/trains")
async def trains(limit: int = Query(100, ge=1, le=500), user=Depends(get_current_user)):
    return envelope(STORE.trains[:limit])


@router.get("/bookings")
async def bookings(limit: int = Query(100, ge=1, le=5000), user=Depends(get_current_user)):
    enriched=[]
    passengers={p["id"]:p for p in STORE.passengers}
    flights={f["id"]:f for f in STORE.flights}
    for booking in STORE.bookings[:limit]:
        passenger=passengers.get(booking["passenger_id"])
        flight=flights.get(booking["flight_id"])
        enriched.append({**booking,"passenger_name":passenger["name"] if passenger else "Unknown","preferred_language":passenger["preferred_language"] if passenger else "en","flight_number":flight["flight_number"] if flight else "Unknown","route":f"{flight['origin']} → {flight['destination']}" if flight else "Unknown"})
    return envelope(enriched)


@router.get("/crew-duty")
async def crew_duty(limit: int = Query(100, ge=1, le=500), user=Depends(get_current_user)):
    crew=[{**c,"remaining_duty_minutes":max(0,c["duty_limit_minutes"]-c["duty_minutes_used"]),"duty_status":"AT_RISK" if c["at_risk"] else "WITHIN_LIMIT"} for c in STORE.crew[:limit]]
    return envelope(crew)


@router.post("/weather/refresh")
async def weather_refresh(user=Depends(require_roles("CONTROLLER","ADMIN","MAINTENANCE"))):
    import httpx
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response=await client.get("https://api.open-meteo.com/v1/forecast",params={"latitude":13.0827,"longitude":80.2707,"current":"temperature_2m,precipitation,wind_speed_10m,visibility"})
            response.raise_for_status()
            current=response.json().get("current",{})
            event={"id":str(uuid.uuid4()),"location":"Chennai Airport (Open-Meteo)","event_type":"WEATHER_REFRESH","wind_speed_kph":current.get("wind_speed_10m",78),"visibility_km":round((current.get("visibility",800)/1000),1) if current.get("visibility") else 0.8,"precipitation_mm":current.get("precipitation",42),"severity":"HIGH" if current.get("wind_speed_10m",0)>50 else "MEDIUM"}
            STORE.weather.insert(0,event)
            return envelope(event)
    except Exception:
        return envelope(STORE.weather[0])


@router.get("/agents/logs")
async def agent_logs(limit: int = Query(100, ge=1, le=500), user=Depends(get_current_user)):
    persisted=sqlite_store.get_agent_logs(limit)
    return envelope(persisted or STORE.agent_logs[:limit])
