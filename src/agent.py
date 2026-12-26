import os
from typing import Dict, Any
from src.guardrails import validate_input
from src.rag import PolicyRAG
from src.mcp_client import MCPServerClient

class HelpdeskAgent:
    def __init__(self):
        self.rag = PolicyRAG()
        self.mcp = MCPServerClient()

    def process_query(self, message: str, employee_id: str = "E102") -> Dict[str, Any]:
        # 1. Apply Guardrails
        is_safe, sanitized_msg, error_msg = validate_input(message)
        if not is_safe:
            return {
                "status": "blocked",
                "response": error_msg,
                "sources": []
            }

        msg_lower = sanitized_msg.lower()

        # 2. Handle Ticket Creation (Only on explicit request/incident report)
        if any(phrase in msg_lower for phrase in ["create a ticket", "submit a ticket", "open a ticket", "is broken", "needs repair", "please create a ticket"]):
            category = "IT Support" if any(x in msg_lower for x in ["laptop", "screen", "wifi", "password", "vpn"]) else "HR Support"
            ticket_res = self.mcp.create_ticket(employee_id, category, sanitized_msg)
            return {
                "status": "success",
                "response": f"Support Ticket Created! ID: #{ticket_res['ticket_id']} (Category: {category}). Our team will reach out within 24 hours.",
                "sources": ["Helpdesk Ticketing System"]
            }

        # 3. Handle Employee Data / Leave Balance (Only when asking personal/employee balance)
        if any(phrase in msg_lower for phrase in ["leave days does", "pto remaining for", "sick leave remaining for", "how many leave days do i have left"]):
            emp_info = self.mcp.get_employee_info(employee_id)
            if "error" in emp_info:
                return {
                    "status": "success",
                    "response": f"Could not retrieve records for employee {employee_id}.",
                    "sources": ["Postgres DB (via MCP)"]
                }
            resp = (
                f"Employee Record for {emp_info['name']} ({emp_info['employee_id']} - {emp_info['department']}):\n"
                f"- PTO Remaining: {emp_info['pto_remaining']} days\n"
                f"- Sick Leave Remaining: {emp_info['sick_leave_remaining']} days\n"
                f"- Assigned Equipment: {emp_info['equipment_assigned']}"
            )
            return {
                "status": "success",
                "response": resp,
                "sources": ["Postgres DB (via MCP)"]
            }

        # 4. Default to Policy RAG for informational & policy questions
        rag_context = self.rag.query_rag(sanitized_msg)
        sources = [d["source"] for d in self.rag.search(sanitized_msg)]
        
        response_text = (
            f"Based on company policies:\n\n{rag_context}\n\n"
            f"If you need further assistance, feel free to ask or request a helpdesk ticket."
        )

        return {
            "status": "success",
            "response": response_text,
            "sources": list(set(sources))
        }
