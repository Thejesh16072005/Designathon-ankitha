from datetime import datetime, timezone
import time
from src.services.demo_store import STORE, uid
from src.database import sqlite_store


class AgentState:
    def __init__(self, disruption):
        self.disruption = disruption
        self.impact = None
        self.plans = []
        self.work_order = None
        self.notifications = []
        self.errors = []


def log_agent(disruption_id, agent, status, payload, started):
    item={"id": uid("LOG"), "disruption_id": disruption_id, "agent_name": agent, "status": status, "latency_ms": int((time.time()-started)*1000), "payload": payload}
    STORE.agent_logs.insert(0,item)
    sqlite_store.save_agent_log(item)


def disruption_detection(payload):
    disruption = STORE.add_disruption(payload)
    started = time.time()
    severity_rules = {"WEATHER": 95, "RUNWAY": 90, "ENGINE": 85, "ASSET": 75, "RAIL_SIGNAL": 80}
    evidence = {"classification_score": severity_rules.get(payload["category"].upper(), 65), "rule_version": "demo-v1", "reason": "Rule-based severity classification; LLM mode can enrich evidence."}
    log_agent(disruption["id"], "DisruptionDetectionAgent", "SUCCESS", evidence, started)
    return disruption


def impact_analysis(state):
    started = time.time()
    disruption = state.disruption
    affected_flights = [f for f in STORE.flights if f["origin"] == "MAA"][:17]
    passenger_ids = [p["id"] for p in STORE.passengers[:650]]
    vip_count = sum(1 for p in STORE.passengers[:650] if p["is_vip"])
    crew_ids = [c["id"] for c in STORE.crew[:46]]
    affected_trains = [t for t in STORE.trains if t["status"] == "DELAYED"]
    at_risk_crew = [c for c in STORE.crew if c["at_risk"]][:12]
    priority_bookings = [b for b in STORE.bookings if b["priority"] != "STANDARD"][:83]
    missed_connections = [b for b in STORE.bookings if b["missed_connection"]][:83]
    impact = {"affected_flights": len(affected_flights), "flight_ids": [f["id"] for f in affected_flights], "affected_trains": len(affected_trains), "train_ids": [t["id"] for t in affected_trains], "affected_passengers": len(passenger_ids), "passenger_ids": passenger_ids, "affected_crew": len(crew_ids), "crew_ids": crew_ids, "crew_duty_limit_breaches": len(at_risk_crew), "crew_at_risk_ids": [c["id"] for c in at_risk_crew], "missed_connections": len(missed_connections), "priority_bookings": len(priority_bookings), "vip_passengers": vip_count, "impact_score": 92 if disruption["severity"] == "CRITICAL" else 78, "cascading_risk": "HIGH", "reasoning": "Runway closure at MAA removes departure capacity, disrupts crew duty rotations, affects connection banks, and makes rail transfer capacity an alternate recovery constraint."}
    disruption["impact"] = impact
    state.impact = impact
    log_agent(disruption["id"], "ImpactAnalysisAgent", "SUCCESS", impact, started)
    return state


def recovery_planning(state):
    started = time.time()
    disruption = state.disruption
    base = state.impact or {}
    plans = [
        {"id": uid("PLAN"), "disruption_id": disruption["id"], "name": "Recovery Option A - Divert and Reaccommodate", "description": "Divert selected arrivals, bus vulnerable connections, and rebook premium passengers first.", "estimated_cost": 128000, "operational_impact": "Highest schedule stability; 14 gates reallocated", "passenger_impact": "42% of affected passengers rebooked within 2 hours", "risk_level": "MEDIUM", "confidence": 0.91, "status": "PENDING", "reasoning": {"why": "Protects safety and preserves the highest-priority connections.", "trade_offs": ["Higher transport cost", "Longer turnaround for diverted arrivals"], "human_explanation": "Best balance of passenger recovery and operational control."}},
        {"id": uid("PLAN"), "disruption_id": disruption["id"], "name": "Recovery Option B - Hold and Use Alternate Runway", "description": "Hold departures and ramp up operations on R2 when capacity permits.", "estimated_cost": 76000, "operational_impact": "Restores 60% capacity; 8-hour knock-on risk", "passenger_impact": "Moderate delays; fewer rebooking transactions", "risk_level": "MEDIUM_HIGH", "confidence": 0.82, "status": "PENDING", "reasoning": {"why": "Lower cost and preserves aircraft network position.", "trade_offs": ["Weather-dependent", "Potential crew-duty expiry"], "human_explanation": "Suitable if R2 can safely absorb the demand surge."}},
        {"id": uid("PLAN"), "disruption_id": disruption["id"], "name": "Recovery Option C - Cancel and Proactively Rebook", "description": "Cancel low-load evening departures and automatically rebook travelers on the next two rotations.", "estimated_cost": 52000, "operational_impact": "Lowest network complexity; 22 aircraft released", "passenger_impact": "Longest individual inconvenience for 650 travelers", "risk_level": "LOW", "confidence": 0.74, "status": "PENDING", "reasoning": {"why": "Reduces cascading fatigue and asset exposure.", "trade_offs": ["Revenue and passenger goodwill risk", "Possible capacity shortage tomorrow"], "human_explanation": "Safest when storm duration exceeds operational limits."}},
        {"id": uid("PLAN"), "disruption_id": disruption["id"], "name": "Recovery Option D - Rail and Road Alternate Mode", "description": "Transfer vulnerable short-haul and connection-sensitive travelers through rail and coach corridors.", "estimated_cost": 64000, "operational_impact": "Adds 240 rail seats and 40 coach seats; relieves airport crowd density", "passenger_impact": "Preserves priority connections while reducing airport queue pressure", "risk_level": "MEDIUM", "confidence": 0.79, "status": "PENDING", "reasoning": {"why": "Uses resilient alternate modes instead of concentrating every traveler in the airport.", "trade_offs": ["Surface journey time", "Baggage and accessibility coordination"], "human_explanation": "Strong contingency for short-haul, regional, and missed-connection travelers."}}
    ]
    STORE.recovery_plans = plans + [p for p in STORE.recovery_plans if p["disruption_id"] != disruption["id"]]
    state.plans = plans
    log_agent(disruption["id"], "RecoveryPlanningAgent", "SUCCESS", {"plan_count": 4, "confidence": [p["confidence"] for p in plans]}, started)
    return state


def maintenance_agent(state):
    started = time.time()
    disruption = state.disruption
    affected_asset = STORE.assets[0]
    work_order = {"id": uid("WO"), "disruption_id": disruption["id"], "asset_id": affected_asset["id"], "root_cause": "Storm debris and water ingress affecting runway lighting circuit", "diagnosis": "Inspect R1 edge lights, drainage channels, and electrical isolation components", "technician_role": "Airport Electrical Duty Team", "estimated_repair_minutes": 75, "status": "OPEN", "recommendation": "Dispatch 2 technicians and a safety vehicle; re-inspect runway before reopening."}
    STORE.work_orders.insert(0, work_order)
    state.work_order = work_order
    log_agent(disruption["id"], "MaintenanceAgent", "SUCCESS", work_order, started)
    return state


def notification_agent(state):
    started = time.time()
    disruption = state.disruption
    sent = []
    for passenger in STORE.passengers[:650]:
        language = passenger["preferred_language"]
        templates = {"en": "Your flight is delayed due to severe weather at MAA. Review rebooking options in the traveler portal.", "ta": "MAA விமான நிலையத்தில் கடுமையான வானிலை காரணமாக உங்கள் விமானம் தாமதமாகியுள்ளது. மாற்று முன்பதிவு விருப்பங்களைச் சரிபார்க்கவும்.", "hi": "MAA पर खराब मौसम के कारण आपकी उड़ान विलंबित है। यात्री पोर्टल में पुनर्बुकिंग विकल्प देखें।", "fr": "Votre vol est retardé en raison des fortes intempéries à MAA. Consultez les options de rebooking."}
        channels = ["EMAIL", "SMS"] + (["WHATSAPP"] if passenger["is_vip"] else [])
        for channel in channels:
            item = {"id": uid("NTF"), "disruption_id": disruption["id"], "passenger_id": passenger["id"], "channel": channel, "language": language, "message": templates[language], "status": "SENT"}
            STORE.notifications.insert(0, item)
            sent.append(item)
    state.notifications = sent
    log_agent(disruption["id"], "NotificationAgent", "SUCCESS", {"notification_count": len(sent)}, started)
    return state


def replanning_agent(state, condition="RUNWAY_R1_REOPENED"):
    started = time.time()
    disruption = state.disruption
    for plan in state.plans:
        plan["confidence"] = max(0.60, plan["confidence"] - (0.04 if "reopen" not in condition.lower() else 0.01))
        plan["reasoning"] = {**plan["reasoning"], "replan_condition": condition, "replanned_at": datetime.now(timezone.utc).isoformat()}
    log_agent(disruption["id"], "ReplanningAgent", "SUCCESS", {"condition": condition, "plans_regenerated": len(state.plans)}, started)
    return state


def run_orchestrator(payload, notify=False):
    disruption = disruption_detection(payload)
    state = AgentState(disruption)
    impact_analysis(state)
    recovery_planning(state)
    maintenance_agent(state)
    if notify:
        notification_agent(state)
    approval = {"id": uid("APR"), "plan_id": state.plans[0]["id"], "requested_by": "demo-controller", "decision": None, "reason": None, "decided_by": None}
    STORE.approvals.insert(0, approval)
    return state
