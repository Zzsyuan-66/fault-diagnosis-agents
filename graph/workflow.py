"""Multi-agent fault diagnosis workflow."""

from typing import Dict, List, TypedDict
from langgraph.graph import StateGraph, END
from agents import MonitorAgent, DiagnoseAgent, PlannerAgent, ReportAgent
from utils.logger import logger


class WorkflowState(TypedDict):
    sensor_data_list: List[Dict]
    monitor_results: List[Dict]
    diagnosis_results: List[Dict]
    maintenance_plans: List[Dict]
    work_orders: List[Dict]
    reports: List[Dict]
    monitor_summary: Dict
    error: str


class DiagnosisWorkflow:

    def __init__(self):
        self.monitor_agent = MonitorAgent()
        self.diagnose_agent = DiagnoseAgent()
        self.planner_agent = PlannerAgent()
        self.report_agent = ReportAgent()

        self.workflow = self._build_workflow()
        logger.info("Diagnosis workflow initialized")

    def _build_workflow(self) -> StateGraph:

        workflow = StateGraph(WorkflowState)

        workflow.add_node("monitor", self._monitor_node)
        workflow.add_node("diagnose", self._diagnose_node)
        workflow.add_node("plan", self._plan_node)
        workflow.add_node("report", self._report_node)

        workflow.set_entry_point("monitor")
        workflow.add_conditional_edges(
            "monitor",
            self._should_diagnose,
            {"diagnose": "diagnose", "end": END}
        )
        workflow.add_edge("diagnose", "plan")
        workflow.add_edge("plan", "report")
        workflow.add_edge("report", END)

        return workflow.compile()

    def _monitor_node(self, state: WorkflowState) -> WorkflowState:
        if state.get("error"):
            return state
        try:
            sensor_data_list = state.get("sensor_data_list", [])

            logger.info(f"Monitor node processing {len(sensor_data_list)} devices")

            monitor_results = self.monitor_agent.batch_analyze(sensor_data_list)
            monitor_summary = self.monitor_agent.get_summary(monitor_results)

            state["monitor_results"] = monitor_results
            state["monitor_summary"] = monitor_summary

            logger.info(
                f"Monitor completed: {monitor_summary['total_devices']} devices, "
                f"{monitor_summary['critical_alerts']} critical, "
                f"{monitor_summary['warning_alerts']} warnings"
            )

        except Exception as e:
            logger.error(f"Error in monitor node: {str(e)}")
            state["error"] = f"Monitor error: {str(e)}"

        return state

    def _should_diagnose(self, state: WorkflowState) -> str:
        if state.get("error"):
            return "end"
        monitor_results = state.get("monitor_results", [])
        has_anomalies = any(r.get("requires_diagnosis") for r in monitor_results)
        if not has_anomalies:
            logger.info("No anomalies detected, skipping diagnosis pipeline")
            return "end"
        logger.info("Anomalies detected, proceeding to diagnosis")
        return "diagnose"

    def _diagnose_node(self, state: WorkflowState) -> WorkflowState:
        if state.get("error"):
            return state
        try:
            sensor_data_list = state.get("sensor_data_list", [])
            monitor_results = state.get("monitor_results", [])

            logger.info("Diagnose node starting fault analysis")

            diagnosis_results = self.diagnose_agent.batch_diagnose(
                sensor_data_list,
                monitor_results
            )

            state["diagnosis_results"] = diagnosis_results

            logger.info(f"Diagnosis completed: {len(diagnosis_results)} faults analyzed")

        except Exception as e:
            logger.error(f"Error in diagnose node: {str(e)}")
            state["error"] = f"Diagnose error: {str(e)}"

        return state

    def _plan_node(self, state: WorkflowState) -> WorkflowState:
        if state.get("error"):
            return state
        try:
            diagnosis_results = state.get("diagnosis_results", [])

            logger.info("Plan node creating maintenance strategies")

            maintenance_plans = self.planner_agent.batch_plan(diagnosis_results)

            state["maintenance_plans"] = maintenance_plans

            logger.info(f"Planning completed: {len(maintenance_plans)} plans created")

        except Exception as e:
            logger.error(f"Error in plan node: {str(e)}")
            state["error"] = f"Plan error: {str(e)}"

        return state

    def _report_node(self, state: WorkflowState) -> WorkflowState:
        if state.get("error"):
            return state
        try:
            maintenance_plans = state.get("maintenance_plans", [])
            diagnosis_results = state.get("diagnosis_results", [])
            monitor_summary = state.get("monitor_summary", {})

            logger.info("Report node generating work orders and reports")

            work_orders = self.report_agent.batch_generate_work_orders(maintenance_plans)

            reports = []

            if diagnosis_results:
                risk_report = self.report_agent.generate_risk_report(diagnosis_results)
                reports.append(risk_report)

            daily_report = self.report_agent.generate_daily_report(
                monitor_summary,
                len(diagnosis_results),
                len(work_orders)
            )
            reports.append(daily_report)

            state["work_orders"] = work_orders
            state["reports"] = reports

            logger.info(
                f"Reporting completed: {len(work_orders)} work orders, "
                f"{len(reports)} reports generated"
            )

        except Exception as e:
            logger.error(f"Error in report node: {str(e)}")
            state["error"] = f"Report error: {str(e)}"

        return state

    async def run(self, sensor_data_list: List[Dict]) -> Dict:
        """Run the complete diagnosis workflow."""
        logger.info("Starting diagnosis workflow")

        initial_state = {
            "sensor_data_list": sensor_data_list,
            "monitor_results": [],
            "diagnosis_results": [],
            "maintenance_plans": [],
            "work_orders": [],
            "reports": [],
            "monitor_summary": {},
            "error": "",
        }

        try:
            result = self.workflow.invoke(initial_state)
            if result.get("error"):
                logger.warning(f"Workflow completed with error: {result['error']}")
            else:
                logger.info("Diagnosis workflow completed successfully")
            return result
        except Exception as e:
            logger.error(f"Workflow execution error: {str(e)}")
            return {
                **initial_state,
                "error": f"Workflow error: {str(e)}"
            }

    def get_workflow_graph(self) -> str:
        try:
            return str(self.workflow.get_graph())
        except Exception as e:
            logger.error(f"Error getting workflow graph: {str(e)}")
            return "Workflow graph not available"
