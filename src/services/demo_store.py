from copy import deepcopy
from datetime import datetime, timedelta, timezone
import random
import uuid


def uid(prefix="id"):
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


class DemoStore:
    def __init__(self):
        self.reset()

    def reset(self):
        now = datetime.now(timezone.utc)
        random.seed(42)
        self.flights = []
        for i in range(1, 101):
            origin = "MAA" if i <= 60 else ("DEL", "BOM", "BLR")[i % 3]
            destination = ("DEL", "BOM", "BLR", "SIN", "DXB")[i % 5]
            self.flights.append({
                "id": uid("FLT"), "flight_number": f"AI{100 + i}", "origin": origin,
                "destination": destination, "scheduled_departure": (now + timedelta(minutes=20*i)).isoformat(),
                "status": "DELAYED" if i in range(1, 18) else "ON_TIME"
            })
        self.passengers = []
        for i in range(5000):
            is_vip = i % 250 == 0
            language = ("en", "ta", "hi", "fr")[i % 4]
            self.passengers.append({
                "id": uid("PAX"), "name": f"Passenger {i+1}", "email": f"passenger{i+1}@example.com",
                "phone": f"+91{7000000000+i}", "preferred_language": language, "is_vip": is_vip
            })
        self.crew = [{"id": uid("CRW"), "name": f"Crew Member {i+1}", "role": ("Captain", "First Officer", "Cabin Crew", "Engineer")[i%4], "base": "MAA", "duty_minutes_used": 480+(i%180), "duty_limit_minutes": 720, "at_risk": i % 19 == 0} for i in range(500)]
        self.assets = [{"id": uid("AST"), "asset_code": f"R1-ASSET-{i+1:02d}", "type": ("Runway Lighting", "Engine", "Pushback Tractor", "Baggage Belt")[i%4], "location": "MAA", "health_score": 98-(i%12), "status": "DEGRADED" if i % 17 == 0 else "HEALTHY"} for i in range(50)]
        self.disruptions = []
        self.recovery_plans = []
        self.work_orders = []
        self.notifications = []
        self.approvals = []
        self.agent_logs = []
        self.audit_logs = []
        self.weather = [{"id": uid("WX"), "location": "Chennai Airport", "event_type": "SEVERE_THUNDERSTORM", "wind_speed_kph": 78, "visibility_km": 0.8, "precipitation_mm": 42, "severity": "CRITICAL"}]
        self.asset_health = [{"id": uid("AH"), "asset_id": self.assets[-1]["id"] if self.assets else None, "health_score": 61, "fault_code": "R1-LIGHTS-INTERMITTENT", "severity": "HIGH"}]
        self.trains = [{"id": uid("TRN"), "train_number": f"MRC{100+i}", "origin": "MAS", "destination": ("CBE","TPJ","SBC","HYB","COK")[i%5], "scheduled_departure": (now+timedelta(minutes=25*i)).isoformat(), "status": "DELAYED" if i in range(1,9) else "ON_TIME", "passengers": 180+(i%220), "signal_health": "DEGRADED" if i % 23 == 0 else "HEALTHY"} for i in range(1,51)]
        self.bookings = [{"id": uid("BKG"), "passenger_id": self.passengers[i]["id"], "flight_id": self.flights[i%100]["id"], "pnr": f"PNR{i+100000}", "priority": "VIP" if self.passengers[i]["is_vip"] else ("UNACCOMPANIED_MINOR" if i%117==0 else "STANDARD"), "missed_connection": i%61==0} for i in range(5000)]

    def add_disruption(self, payload):
        now = datetime.now(timezone.utc)
        duplicate = next((item for item in self.disruptions if item["status"] == "ACTIVE" and item["category"] == payload["category"] and item["location"] == payload["location"]), None)
        if duplicate:
            duplicate["description"] = payload["description"]
            duplicate["title"] = payload["title"]
            return deepcopy(duplicate)
        severity = payload.get("severity_hint") or ("CRITICAL" if payload.get("category") in ("WEATHER", "RUNWAY", "ENGINE") else "HIGH")
        item = {"id": uid("DSP"), "source": payload["source"], "category": payload["category"], "title": payload["title"], "description": payload["description"], "location": payload["location"], "severity": severity, "status": "ACTIVE", "detected_at": now.isoformat(), "impact": None}
        self.disruptions.insert(0, item)
        return deepcopy(item)

STORE = DemoStore()
