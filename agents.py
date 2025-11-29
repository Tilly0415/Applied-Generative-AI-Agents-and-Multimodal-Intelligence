%%writefile agents.py
import json
from typing import Any, Dict, List, Optional

from fastapi.testclient import TestClient
from mcp_server import app as mcp_app

# Shared MCP client
mcp_client = TestClient(mcp_app)


# ============ Helper: MCP tool caller ============

def call_mcp_tool(name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    payload = {
        "tool": {
            "name": name,
            "arguments": arguments,
        }
    }
    resp = mcp_client.post("/tools/call", json=payload)
    if resp.status_code != 200:
        return {
            "success": False,
            "error": f"HTTP {resp.status_code}: {resp.text}",
        }
    return resp.json().get("result", {})


# ============ Base Agent ============

class BaseAgent:
    def __init__(self, agent_id: str, role: str, description: str):
        self.agent_id = agent_id
        self.role = role
        self.description = description

    def get_agent_card(self) -> Dict[str, Any]:
        return {
            "id": self.agent_id,
            "role": self.role,
            "description": self.description,
            "capabilities": {
                "tasks": True,
                "messages": True,
            },
        }

    def handle_task(
        self,
        task: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        messages: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        raise NotImplementedError


# ============ Customer Data Agent ============

class CustomerDataAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="customer_data_agent",
            role="Customer Data Specialist",
            description=(
                "Handles all customer data access and updates via MCP tools. "
                "Responsible for get_customer, list_customers, update_customer, "
                "create_ticket, and get_customer_history."
            ),
        )

    def handle_task(
        self,
        task: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        messages: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        task_type = task.get("type")
        log: List[str] = []
        log.append(f"[CustomerDataAgent] Received task: {json.dumps(task)}")

        if task_type == "get_customer":
            customer_id = task["customer_id"]
            result = call_mcp_tool("get_customer", {"customer_id": customer_id})
            log.append(f"[CustomerDataAgent] get_customer result: {result}")
            return {"agent": self.agent_id, "task_type": task_type, "result": result, "log": log}

        elif task_type == "get_customer_history":
            customer_id = task["customer_id"]
            result = call_mcp_tool("get_customer_history", {"customer_id": customer_id})
            log.append(f"[CustomerDataAgent] get_customer_history result: {result}")
            return {"agent": self.agent_id, "task_type": task_type, "result": result, "log": log}

        elif task_type == "update_customer":
            customer_id = task["customer_id"]
            data = task.get("data", {})
            result = call_mcp_tool("update_customer", {"customer_id": customer_id, "data": data})
            log.append(f"[CustomerDataAgent] update_customer result: {result}")
            return {"agent": self.agent_id, "task_type": task_type, "result": result, "log": log}

        elif task_type == "list_customers":
            status = task.get("status")
            limit = task.get("limit", 10)
            args = {"limit": limit}
            if status:
                args["status"] = status
            result = call_mcp_tool("list_customers", args)
            log.append(f"[CustomerDataAgent] list_customers result: {result}")
            return {"agent": self.agent_id, "task_type": task_type, "result": result, "log": log}

        elif task_type == "create_ticket":
            customer_id = task["customer_id"]
            issue = task["issue"]
            priority = task.get("priority", "medium")
            result = call_mcp_tool(
                "create_ticket",
                {"customer_id": customer_id, "issue": issue, "priority": priority},
            )
            log.append(f"[CustomerDataAgent] create_ticket result: {result}")
            return {"agent": self.agent_id, "task_type": task_type, "result": result, "log": log}

        else:
            log.append(f"[CustomerDataAgent] Unknown task type: {task_type}")
            return {
                "agent": self.agent_id,
                "task_type": task_type,
                "result": {
                    "success": False,
                    "error": f"Unknown task type for CustomerDataAgent: {task_type}",
                },
                "log": log,
            }


# ============ Support Agent ============

class SupportAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="support_agent",
            role="Customer Support Specialist",
            description=(
                "Handles general support workflows, can request customer context "
                "from the Customer Data Agent and generate recommendations or responses."
            ),
        )

    def handle_task(
        self,
        task: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        messages: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        task_type = task.get("type")
        log: List[str] = []
        log.append(f"[SupportAgent] Received task: {json.dumps(task)}")

        if task_type == "account_help":
            customer = task.get("customer")
            original_query = task.get("original_query", "")
            recommendation = (
                "Recommend upgrading to premium plan if not already, "
                "and explain benefits clearly."
            )
            response_text = (
                f"Hi {customer.get('name', 'there')}, I can help with your account upgrade. "
                f"{recommendation}"
            )
            log.append("[SupportAgent] Generated account_help response.")
            return {
                "agent": self.agent_id,
                "task_type": task_type,
                "response": response_text,
                "details": {
                    "customer": customer,
                    "original_query": original_query,
                    "recommendation": recommendation,
                },
                "log": log,
            }

        elif task_type == "billing_issue":
            customer = task.get("customer")
            issue = task.get("issue")
            urgency = task.get("urgency", "medium")
            response_text = (
                f"Hi {customer.get('name', 'there')}, I'm looking into your billing issue: '{issue}'. "
                f"Given the urgency level '{urgency}', I will prioritize this and, if needed, "
                "escalate it to the billing team for immediate review."
            )
            log.append("[SupportAgent] Generated billing_issue response.")
            return {
                "agent": self.agent_id,
                "task_type": task_type,
                "response": response_text,
                "details": {
                    "customer": customer,
                    "issue": issue,
                    "urgency": urgency,
                },
                "log": log,
            }

        elif task_type == "ticket_report":
            customers = task.get("customers", [])
            tickets_by_customer = task.get("tickets_by_customer", {})
            response_text = "Here is the report of high-priority tickets for premium customers."
            log.append("[SupportAgent] Generated ticket_report summary.")
            return {
                "agent": self.agent_id,
                "task_type": task_type,
                "response": response_text,
                "details": {
                    "customers": customers,
                    "tickets_by_customer": tickets_by_customer,
                },
                "log": log,
            }

        else:
            log.append(f"[SupportAgent] Unknown task type: {task_type}")
            return {
                "agent": self.agent_id,
                "task_type": task_type,
                "response": None,
                "details": None,
                "log": log,
                "error": f"Unknown task type for SupportAgent: {task_type}",
            }


# ============ Router Agent ============

class RouterAgent(BaseAgent):
    def __init__(self, data_agent: CustomerDataAgent, support_agent: SupportAgent):
        super().__init__(
            agent_id="router_agent",
            role="Router / Orchestrator",
            description=(
                "Receives customer queries, analyzes intent, coordinates with "
                "CustomerDataAgent and SupportAgent via A2A-style calls."
            ),
        )
        self.data_agent = data_agent
        self.support_agent = support_agent

    def handle_task(
        self,
        task: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        messages: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Supported task types:

        - simple_get_customer        (for simple MCP-only query)
        - scenario1_task_allocation  (assignment scenario 1)
        - scenario2_negotiation      (assignment scenario 2)
        - scenario3_multi_step       (assignment scenario 3)
        - account_help               (internal use)
        - billing_issue              (internal use)
        """
        task_type = task.get("type")
        log: List[str] = []
        log.append(f"[RouterAgent] Received task: {json.dumps(task)}")

        # ------------------------------------------------------------------
        # Simple utility: single-agent MCP query (for testing)
        # ------------------------------------------------------------------
        if task_type == "simple_get_customer":
            customer_id = task["customer_id"]
            log.append(f"[RouterAgent] Delegating to CustomerDataAgent.get_customer (id={customer_id})")

            data_result = self.data_agent.handle_task(
                {"type": "get_customer", "customer_id": customer_id}
            )
            log.extend(data_result.get("log", []))

            return {
                "agent": self.agent_id,
                "task_type": task_type,
                "customer_result": data_result["result"],
                "log": log,
            }

        # ------------------------------------------------------------------
        # SCENARIO 1: Task Allocation
        # Query: "I need help with my account, customer ID 12345"
        # Flow:
        #   Router -> DataAgent (get customer)
        #   Router analyzes (e.g., status)
        #   Router -> SupportAgent (account_help)
        # ------------------------------------------------------------------
        if task_type == "scenario1_task_allocation":
            customer_id = task["customer_id"]
            original_query = task.get("query", "")

            log.append("[RouterAgent][Scenario1] Step 1: Request customer info from DataAgent")
            data_result = self.data_agent.handle_task(
                {"type": "get_customer", "customer_id": customer_id}
            )
            log.extend(data_result.get("log", []))

            if not data_result["result"].get("success"):
                log.append("[RouterAgent][Scenario1] Failed to fetch customer; aborting.")
                return {
                    "agent": self.agent_id,
                    "scenario": "task_allocation",
                    "error": "Failed to fetch customer data",
                    "data_agent_result": data_result["result"],
                    "log": log,
                }

            customer = data_result["result"]["data"]
            status = customer.get("status", "unknown")
            log.append(f"[RouterAgent][Scenario1] Customer status: {status}")

            # Decide routing based on status (example: premium vs normal)
            log.append("[RouterAgent][Scenario1] Step 2: Allocate task to SupportAgent")
            support_result = self.support_agent.handle_task(
                {
                    "type": "account_help",
                    "customer": customer,
                    "original_query": original_query,
                }
            )
            log.extend(support_result.get("log", []))

            return {
                "agent": self.agent_id,
                "scenario": "task_allocation",
                "customer": customer,
                "support_response": support_result.get("response"),
                "details": support_result.get("details"),
                "log": log,
            }

        # ------------------------------------------------------------------
        # SCENARIO 2: Negotiation / Escalation
        # Query: "I want to cancel my subscription but I'm having billing issues"
        # Flow:
        #   Router detects multiple intents
        #   Router -> SupportAgent: "Can you handle this?"
        #   SupportAgent: "I need billing context"
        #   Router -> DataAgent: "Get billing / customer info"
        #   Router negotiates and composes final response
        # Here we simulate negotiation with explicit fields.
        # ------------------------------------------------------------------
        if task_type == "scenario2_negotiation":
            customer_id = task["customer_id"]
            query = task.get("query", "")
            log.append("[RouterAgent][Scenario2] Detected intents: cancellation + billing")

            # Step 1: ask SupportAgent if it can handle this
            log.append("[RouterAgent][Scenario2] Step 1: Ask SupportAgent capability")
            capability_check = {
                "type": "billing_issue",
                "customer": {"id": customer_id},  # placeholder info
                "issue": "billing + cancellation",
                "urgency": "high",
            }
            support_initial = self.support_agent.handle_task(capability_check)
            log.extend(support_initial.get("log", []))
            log.append("[RouterAgent][Scenario2] SupportAgent indicates need for more billing context")

            # Step 2: get full customer context from DataAgent
            log.append("[RouterAgent][Scenario2] Step 2: Fetch full customer data from DataAgent")
            data_result = self.data_agent.handle_task(
                {"type": "get_customer", "customer_id": customer_id}
            )
            log.extend(data_result.get("log", []))

            if not data_result["result"].get("success"):
                log.append("[RouterAgent][Scenario2] Failed to fetch customer; aborting.")
                return {
                    "agent": self.agent_id,
                    "scenario": "negotiation_escalation",
                    "error": "Failed to fetch customer data",
                    "data_agent_result": data_result["result"],
                    "log": log,
                }

            customer = data_result["result"]["data"]

            # Step 3: final billing_issue task to SupportAgent, now with full context
            log.append("[RouterAgent][Scenario2] Step 3: Provide full context to SupportAgent")
            support_final = self.support_agent.handle_task(
                {
                    "type": "billing_issue",
                    "customer": customer,
                    "issue": "Billing issue during cancellation request",
                    "urgency": "high",
                }
            )
            log.extend(support_final.get("log", []))

            final_response = (
                support_final.get("response", "") +
                " Also, I can help you cancel your subscription after resolving the billing issue."
            )

            return {
                "agent": self.agent_id,
                "scenario": "negotiation_escalation",
                "customer": customer,
                "negotiated_response": final_response,
                "log": log,
            }

        # ------------------------------------------------------------------
        # SCENARIO 3: Multi-Step Coordination
        # Query: "What's the status of all high-priority tickets for premium customers?"
        # Simplified approach:
        #   1) Router -> DataAgent: list_customers(status='active', limit=...)
        #   2) For each customer, DataAgent -> get_customer_history
        #   3) Filter for high-priority tickets
        #   4) Router -> SupportAgent: ticket_report
        #   5) Router synthesizes final answer
        # ------------------------------------------------------------------
        if task_type == "scenario3_multi_step":
            log.append("[RouterAgent][Scenario3] Step 1: Get active customers (as proxy for premium)")
            data_customers = self.data_agent.handle_task(
                {"type": "list_customers", "status": "active", "limit": 50}
            )
            log.extend(data_customers.get("log", []))

            if not data_customers["result"].get("success"):
                log.append("[RouterAgent][Scenario3] Failed to list customers; aborting.")
                return {
                    "agent": self.agent_id,
                    "scenario": "multi_step_coordination",
                    "error": "Failed to list customers",
                    "data_agent_result": data_customers["result"],
                    "log": log,
                }

            customers = data_customers["result"]["data"]

            log.append("[RouterAgent][Scenario3] Step 2: For each customer, get history and filter high-priority tickets")
            tickets_by_customer = {}
            for cust in customers:
                cust_id = cust["id"]
                history_result = self.data_agent.handle_task(
                    {"type": "get_customer_history", "customer_id": cust_id}
                )
                log.extend(history_result.get("log", []))

                if not history_result["result"].get("success"):
                    continue

                history = history_result["result"]["data"]
                tickets = history.get("tickets", [])
                high_priority = [t for t in tickets if t.get("priority") == "high"]

                if high_priority:
                    tickets_by_customer[cust_id] = high_priority

            log.append("[RouterAgent][Scenario3] Step 3: Ask SupportAgent to generate a report summary")
            support_report = self.support_agent.handle_task(
                {
                    "type": "ticket_report",
                    "customers": customers,
                    "tickets_by_customer": tickets_by_customer,
                }
            )
            log.extend(support_report.get("log", []))

            # Synthesize final answer structure
            final_summary = {
                "num_customers_with_high_priority_tickets": len(tickets_by_customer),
                "tickets_by_customer": tickets_by_customer,
            }

            return {
                "agent": self.agent_id,
                "scenario": "multi_step_coordination",
                "summary": final_summary,
                "support_report_text": support_report.get("response"),
                "log": log,
            }

        # Fallback: unknown type
        log.append(f"[RouterAgent] Unknown task type: {task_type}")
        return {
            "agent": self.agent_id,
            "task_type": task_type,
            "error": f"Unknown task type for RouterAgent: {task_type}",
            "log": log,
        }


# Convenience factory

def create_agents():
    data_agent = CustomerDataAgent()
    support_agent = SupportAgent()
    router_agent = RouterAgent(data_agent=data_agent, support_agent=support_agent)
    return router_agent, data_agent, support_agent