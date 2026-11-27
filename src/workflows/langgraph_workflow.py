"""LangGraph orchestration with deterministic fallback-safe node execution."""
from typing import TypedDict, Literal
from src.workflows.orchestrator import run_orchestrator


class WorkflowState(TypedDict, total=False):
    payload: dict
    disruption: dict
    impact: dict
    plans: list
    work_order: dict
    notifications: list
    notify: bool
    status: Literal["created", "analyzed", "planned", "approved_pending", "failed"]
    error: str


def run(payload: dict, notify: bool = False):
    try:
        from langgraph.graph import StateGraph, END
        graph = StateGraph(WorkflowState)

        def detect(state: WorkflowState):
            from src.workflows.orchestrator import disruption_detection
            disruption=disruption_detection(state["payload"])
            return {**state,"disruption":disruption,"status":"created"}

        def impact(state: WorkflowState):
            from src.workflows.orchestrator import AgentState, impact_analysis
            obj=AgentState(state["disruption"])
            impact_analysis(obj)
            return {**state,"impact":obj.impact,"status":"analyzed"}

        def plan(state: WorkflowState):
            from src.workflows.orchestrator import AgentState, recovery_planning
            obj=AgentState(state["disruption"]); obj.impact=state["impact"]
            recovery_planning(obj)
            return {**state,"plans":obj.plans,"status":"planned"}

        def maintain(state: WorkflowState):
            from src.workflows.orchestrator import AgentState, maintenance_agent
            obj=AgentState(state["disruption"]); obj.impact=state["impact"]
            maintenance_agent(obj)
            return {**state,"work_order":obj.work_order}

        def notify(state: WorkflowState):
            if not state.get("notify",False):
                return {**state,"notifications":[]}
            from src.workflows.orchestrator import AgentState, notification_agent
            obj=AgentState(state["disruption"])
            notification_agent(obj)
            return {**state,"notifications":obj.notifications,"status":"approved_pending"}

        graph.add_node("detect",detect)
        graph.add_node("impact",impact)
        graph.add_node("plan",plan)
        graph.add_node("maintain",maintain)
        graph.add_node("notify",notify)
        graph.set_entry_point("detect")
        graph.add_edge("detect","impact")
        graph.add_edge("impact","plan")
        graph.add_edge("plan","maintain")
        graph.add_edge("maintain","notify")
        graph.add_edge("notify",END)
        app = graph.compile()
        return app.invoke({"payload": payload, "notify": notify})
    except ImportError:
        state = run_orchestrator(payload, notify=notify)
        return {"payload": payload, "disruption": state.disruption, "impact": state.impact, "plans": state.plans, "work_order": state.work_order, "notifications": state.notifications, "status": "approved_pending"}
