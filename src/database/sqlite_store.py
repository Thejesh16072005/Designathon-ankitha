import json
import sqlite3
from pathlib import Path
from threading import Lock

DB_PATH = Path(__file__).resolve().parents[2] / "disruption.db"
_lock = Lock()


def connect():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 10000")
    conn.execute("PRAGMA synchronous = NORMAL")
    return conn


def init_store():
    with _lock, connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS disruptions (
            id TEXT PRIMARY KEY, source TEXT, category TEXT, title TEXT, description TEXT,
            location TEXT, severity TEXT, status TEXT, detected_at TEXT, impact_json TEXT
        );
        CREATE TABLE IF NOT EXISTS recovery_plans (
            id TEXT PRIMARY KEY, disruption_id TEXT, name TEXT, description TEXT,
            estimated_cost REAL, operational_impact TEXT, passenger_impact TEXT,
            risk_level TEXT, confidence REAL, status TEXT, reasoning_json TEXT,
            FOREIGN KEY(disruption_id) REFERENCES disruptions(id)
        );
        CREATE TABLE IF NOT EXISTS work_orders (
            id TEXT PRIMARY KEY, disruption_id TEXT, asset_id TEXT, root_cause TEXT,
            diagnosis TEXT, technician_role TEXT, estimated_repair_minutes INTEGER,
            status TEXT, recommendation TEXT,
            FOREIGN KEY(disruption_id) REFERENCES disruptions(id)
        );
        CREATE TABLE IF NOT EXISTS notifications (
            id TEXT PRIMARY KEY, disruption_id TEXT, passenger_id TEXT, channel TEXT,
            language TEXT, message TEXT, status TEXT
        );
        CREATE TABLE IF NOT EXISTS approvals (
            id TEXT PRIMARY KEY, plan_id TEXT, requested_by TEXT, decision TEXT,
            reason TEXT, decided_by TEXT
        );
        CREATE TABLE IF NOT EXISTS audit_logs (
            id TEXT PRIMARY KEY, actor TEXT, action TEXT, entity_type TEXT,
            entity_id TEXT, details_json TEXT, created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS agent_logs (
            id TEXT PRIMARY KEY, disruption_id TEXT, agent_name TEXT, status TEXT, latency_ms INTEGER, payload_json TEXT, created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS idempotency_records (
            key TEXT PRIMARY KEY, operation TEXT, entity_id TEXT, response_json TEXT, created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS disruption_history (
            id TEXT PRIMARY KEY, disruption_id TEXT, condition TEXT, details_json TEXT,
            created_at TEXT
        );
        """)
        columns={row[1] for row in conn.execute("PRAGMA table_info(disruptions)")}
        if "impact_json" not in columns:
            conn.execute("ALTER TABLE disruptions ADD COLUMN impact_json TEXT")
        plan_columns={row[1] for row in conn.execute("PRAGMA table_info(recovery_plans)")}
        for name, declaration in (("operational_impact","TEXT"),("passenger_impact","TEXT"),("reasoning_json","TEXT")):
            if name not in plan_columns:
                conn.execute(f"ALTER TABLE recovery_plans ADD COLUMN {name} {declaration}")
        work_columns={row[1] for row in conn.execute("PRAGMA table_info(work_orders)")}
        if "recommendation" not in work_columns:
            conn.execute("ALTER TABLE work_orders ADD COLUMN recommendation TEXT")


def save_disruption(item):
    init_store()
    with _lock, connect() as conn:
        conn.execute("INSERT OR REPLACE INTO disruptions VALUES (?,?,?,?,?,?,?,?,?,?)",
                     (item["id"], item["source"], item["category"], item["title"], item["description"], item["location"], item["severity"], item["status"], item["detected_at"], json.dumps(item.get("impact"))))


def get_disruptions(active_only=False):
    init_store()
    with connect() as conn:
        sql = "SELECT * FROM disruptions"
        params = ()
        if active_only:
            sql += " WHERE status IN ('ACTIVE','MONITORING')"
        sql += " ORDER BY detected_at DESC"
        rows = conn.execute(sql, params).fetchall()
    return [{"id":r["id"], "source":r["source"], "category":r["category"], "title":r["title"], "description":r["description"], "location":r["location"], "severity":r["severity"], "status":r["status"], "detected_at":r["detected_at"], "impact":json.loads(r["impact_json"]) if r["impact_json"] else None} for r in rows]


def get_disruption(disruption_id):
    return next((item for item in get_disruptions() if item["id"] == disruption_id), None)


def update_disruption(disruption_id, status=None, title=None, impact=None):
    init_store()
    with _lock, connect() as conn:
        if status:
            conn.execute("UPDATE disruptions SET status=? WHERE id=?", (status, disruption_id))
        if title:
            conn.execute("UPDATE disruptions SET title=? WHERE id=?", (title, disruption_id))
        if impact is not None:
            conn.execute("UPDATE disruptions SET impact_json=? WHERE id=?", (json.dumps(impact), disruption_id))


def save_plans(plans):
    init_store()
    with _lock, connect() as conn:
        for p in plans:
            conn.execute("""INSERT OR REPLACE INTO recovery_plans
                (id,disruption_id,name,description,estimated_cost,operational_impact,passenger_impact,risk_level,confidence,status,reasoning,reasoning_json)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (p["id"],p["disruption_id"],p["name"],p["description"],p["estimated_cost"],p.get("operational_impact",""),p.get("passenger_impact",""),p["risk_level"],p["confidence"],p["status"],json.dumps(p["reasoning"]),json.dumps(p["reasoning"])))


def get_plans(disruption_id=None):
    init_store()
    with connect() as conn:
        if disruption_id:
            rows=conn.execute("SELECT * FROM recovery_plans WHERE disruption_id=?",(disruption_id,)).fetchall()
        else:
            rows=conn.execute("SELECT * FROM recovery_plans").fetchall()
    result=[]
    for r in rows:
        reasoning_text=r["reasoning_json"] if "reasoning_json" in r.keys() else None
        if not reasoning_text:
            reasoning_text=r["reasoning"] if "reasoning" in r.keys() else "{}"
        try:
            reasoning=json.loads(reasoning_text) if reasoning_text else {}
        except (json.JSONDecodeError,TypeError):
            reasoning={"human_explanation":"Live recovery recommendation","trade_offs":[]}
        result.append({"id":r["id"],"disruption_id":r["disruption_id"],"name":r["name"],"description":r["description"],"estimated_cost":r["estimated_cost"],"operational_impact":r["operational_impact"] if "operational_impact" in r.keys() and r["operational_impact"] else "","passenger_impact":r["passenger_impact"] if "passenger_impact" in r.keys() and r["passenger_impact"] else "","risk_level":r["risk_level"],"confidence":r["confidence"],"status":r["status"],"reasoning":reasoning})
    return result


def update_plan_status(plan_id,status):
    init_store()
    with _lock, connect() as conn:
        conn.execute("UPDATE recovery_plans SET status=? WHERE id=?",(status,plan_id))


def save_work_order(item):
    init_store()
    with _lock, connect() as conn:
        conn.execute("INSERT OR REPLACE INTO work_orders (id,disruption_id,asset_id,root_cause,diagnosis,technician_role,estimated_repair_minutes,status,recommendation) VALUES (?,?,?,?,?,?,?,?,?)",
                     (item["id"],item["disruption_id"],item["asset_id"],item["root_cause"],item["diagnosis"],item["technician_role"],item["estimated_repair_minutes"],item["status"],item.get("recommendation","")))


def get_work_orders(disruption_id=None):
    init_store()
    with connect() as conn:
        if disruption_id:
            rows=conn.execute("SELECT * FROM work_orders WHERE disruption_id=?",(disruption_id,)).fetchall()
        else:
            rows=conn.execute("SELECT * FROM work_orders").fetchall()
    return [{"id":r["id"],"disruption_id":r["disruption_id"],"asset_id":r["asset_id"],"root_cause":r["root_cause"],"diagnosis":r["diagnosis"],"technician_role":r["technician_role"],"estimated_repair_minutes":r["estimated_repair_minutes"],"status":r["status"],"recommendation":r["recommendation"] if "recommendation" in r.keys() else ""} for r in rows]


def save_notification(item):
    init_store()
    with _lock, connect() as conn:
        conn.execute("INSERT OR REPLACE INTO notifications (id,passenger_id,channel,language,message,status) VALUES (?,?,?,?,?,?)",(item["id"],item["passenger_id"],item["channel"],item["language"],item["message"],item["status"]))


def get_notifications(limit=250):
    init_store()
    with connect() as conn:
        rows=conn.execute("SELECT * FROM notifications ORDER BY rowid DESC LIMIT ?",(limit,)).fetchall()
    return [{"id":r["id"],"disruption_id":r["disruption_id"] if "disruption_id" in r.keys() else "","passenger_id":r["passenger_id"],"channel":r["channel"],"language":r["language"],"message":r["message"],"status":r["status"]} for r in rows]


def save_approval(item):
    init_store()
    with _lock, connect() as conn:
        conn.execute("INSERT OR REPLACE INTO approvals VALUES (?,?,?,?,?,?)",(item["id"],item["plan_id"],item["requested_by"],item.get("decision"),item.get("reason"),item.get("decided_by")))


def get_approvals():
    init_store()
    with connect() as conn:
        rows=conn.execute("SELECT * FROM approvals ORDER BY rowid DESC").fetchall()
    return [{"id":r["id"],"plan_id":r["plan_id"],"requested_by":r["requested_by"],"decision":r["decision"],"reason":r["reason"],"decided_by":r["decided_by"]} for r in rows]


def update_approval(plan_id,decision,reason,decided_by):
    init_store()
    with _lock, connect() as conn:
        conn.execute("UPDATE approvals SET decision=?,reason=?,decided_by=? WHERE plan_id=?",(decision.upper(),reason,decided_by,plan_id))


def save_audit(item):
    init_store()
    with _lock, connect() as conn:
        conn.execute("INSERT OR REPLACE INTO audit_logs (id,actor,action,entity_type,entity_id,details) VALUES (?,?,?,?,?,?)",(item["id"],item["actor"],item["action"],item["entity_type"],item["entity_id"],json.dumps(item["details"])))


def get_audit():
    init_store()
    with connect() as conn:
        rows=conn.execute("SELECT * FROM audit_logs ORDER BY rowid DESC").fetchall()
    return [{"id":r["id"],"actor":r["actor"],"action":r["action"],"entity_type":r["entity_type"],"entity_id":r["entity_id"],"details":json.loads(r["details"]),"created_at":""} for r in rows]


def save_history(disruption_id,condition,details):
    init_store()
    import uuid
    from datetime import datetime,timezone
    with _lock, connect() as conn:
        conn.execute("INSERT INTO disruption_history VALUES (?,?,?,?,?)",(str(uuid.uuid4()),disruption_id,condition,json.dumps(details),datetime.now(timezone.utc).isoformat()))


def get_history(disruption_id=None):
    init_store()
    with connect() as conn:
        if disruption_id:
            rows=conn.execute("SELECT * FROM disruption_history WHERE disruption_id=? ORDER BY rowid DESC",(disruption_id,)).fetchall()
        else:
            rows=conn.execute("SELECT * FROM disruption_history ORDER BY rowid DESC").fetchall()
    return [{"id":r["id"],"disruption_id":r["disruption_id"],"condition":r["condition"],"details":json.loads(r["details_json"]),"created_at":r["created_at"]} for r in rows]


def save_agent_log(item):
    init_store()
    from datetime import datetime,timezone
    with _lock, connect() as conn:
        conn.execute("INSERT OR REPLACE INTO agent_logs VALUES (?,?,?,?,?,?,?)",(item["id"],item["disruption_id"],item["agent_name"],item["status"],item["latency_ms"],json.dumps(item["payload"]),datetime.now(timezone.utc).isoformat()))


def get_agent_logs(limit=100):
    init_store()
    with connect() as conn:
        rows=conn.execute("SELECT * FROM agent_logs ORDER BY rowid DESC LIMIT ?",(limit,)).fetchall()
    return [{"id":r["id"],"disruption_id":r["disruption_id"],"agent_name":r["agent_name"],"status":r["status"],"latency_ms":r["latency_ms"],"payload":json.loads(r["payload_json"]),"created_at":r["created_at"]} for r in rows]


def get_idempotency(key):
    init_store()
    with connect() as conn:
        row=conn.execute("SELECT * FROM idempotency_records WHERE key=?",(key,)).fetchone()
    return json.loads(row["response_json"]) if row else None


def save_idempotency(key,operation,entity_id,response):
    init_store()
    from datetime import datetime,timezone
    with _lock, connect() as conn:
        conn.execute("INSERT OR REPLACE INTO idempotency_records VALUES (?,?,?,?,?)",(key,operation,entity_id,json.dumps(response),datetime.now(timezone.utc).isoformat()))
