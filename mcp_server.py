%%writefile mcp_server.py
import sqlite3
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DB_PATH = "support.db"

# ---------- MCP Models ----------

class ToolSchema(BaseModel):
    type: str = "object"
    properties: Dict[str, Any]
    required: List[str] = Field(default_factory=list)
    additionalProperties: bool = False

class ToolDescription(BaseModel):
    name: str
    description: str
    input_schema: ToolSchema

class ToolsListResponse(BaseModel):
    tools: List[ToolDescription]

class ToolCallParams(BaseModel):
    name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)

class ToolCallRequest(BaseModel):
    # MCP spec: normally has "tool": {name, arguments}, but we will treat it as simple wrapper.
    tool: ToolCallParams

class ToolResult(BaseModel):
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None

class ToolCallResponse(BaseModel):
    result: ToolResult

# ---------- Database Utilities ----------

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    return {k: row[k] for k in row.keys()}

# ---------- MCP Tool Implementations ----------

def tool_get_customer(customer_id: int) -> ToolResult:
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        row = cur.fetchone()
        conn.close()

        if not row:
            return ToolResult(success=False, error=f"Customer with id {customer_id} not found")
        return ToolResult(success=True, data=row_to_dict(row))
    except Exception as e:
        return ToolResult(success=False, error=str(e))


def tool_list_customers(status: Optional[str] = None, limit: int = 10) -> ToolResult:
    try:
        conn = get_connection()
        cur = conn.cursor()

        if status:
            cur.execute(
                "SELECT * FROM customers WHERE status = ? ORDER BY id LIMIT ?",
                (status, limit),
            )
        else:
            cur.execute("SELECT * FROM customers ORDER BY id LIMIT ?", (limit,))

        rows = cur.fetchall()
        conn.close()

        return ToolResult(success=True, data=[row_to_dict(r) for r in rows])
    except Exception as e:
        return ToolResult(success=False, error=str(e))


def tool_update_customer(customer_id: int, data: Dict[str, Any]) -> ToolResult:
    try:
        if not data:
            return ToolResult(success=False, error="No fields provided to update.")

        allowed_fields = {"name", "email", "phone", "status"}
        updates = []
        values: List[Any] = []

        for k, v in data.items():
            if k not in allowed_fields:
                return ToolResult(success=False, error=f"Invalid field for update: {k}")
            updates.append(f"{k} = ?")
            values.append(v)

        # Always update 'updated_at'
        updates.append("updated_at = CURRENT_TIMESTAMP")

        values.append(customer_id)
        sql = f"UPDATE customers SET {', '.join(updates)} WHERE id = ?"

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(sql, tuple(values))
        if cur.rowcount == 0:
            conn.close()
            return ToolResult(success=False, error=f"Customer with id {customer_id} not found")
        conn.commit()

        # Return the updated record
        cur.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        row = cur.fetchone()
        conn.close()
        return ToolResult(success=True, data=row_to_dict(row))
    except Exception as e:
        return ToolResult(success=False, error=str(e))


def tool_create_ticket(customer_id: int, issue: str, priority: str = "medium") -> ToolResult:
    try:
        if priority not in ("low", "medium", "high"):
            return ToolResult(success=False, error="priority must be one of: low, medium, high")

        conn = get_connection()
        cur = conn.cursor()

        # Ensure customer exists
        cur.execute("SELECT id FROM customers WHERE id = ?", (customer_id,))
        if cur.fetchone() is None:
            conn.close()
            return ToolResult(success=False, error=f"Customer with id {customer_id} does not exist")

        cur.execute(
            """
            INSERT INTO tickets (customer_id, issue, status, priority, created_at)
            VALUES (?, ?, 'open', ?, CURRENT_TIMESTAMP)
            """,
            (customer_id, issue, priority),
        )
        ticket_id = cur.lastrowid

        conn.commit()

        # Return the created ticket
        cur.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,))
        row = cur.fetchone()
        conn.close()

        return ToolResult(success=True, data=row_to_dict(row))
    except Exception as e:
        return ToolResult(success=False, error=str(e))


def tool_get_customer_history(customer_id: int) -> ToolResult:
    try:
        conn = get_connection()
        cur = conn.cursor()

        # Fetch customer info
        cur.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        customer_row = cur.fetchone()
        if not customer_row:
            conn.close()
            return ToolResult(success=False, error=f"Customer with id {customer_id} not found")

        # Fetch tickets
        cur.execute(
            "SELECT * FROM tickets WHERE customer_id = ? ORDER BY created_at DESC",
            (customer_id,),
        )
        tickets_rows = cur.fetchall()
        conn.close()

        return ToolResult(
            success=True,
            data={
                "customer": row_to_dict(customer_row),
                "tickets": [row_to_dict(r) for r in tickets_rows],
            },
        )
    except Exception as e:
        return ToolResult(success=False, error=str(e))


# Mapping from tool name to implementation and schema
TOOLS: Dict[str, Dict[str, Any]] = {
    "get_customer": {
        "func": tool_get_customer,
        "description": "Get a single customer by ID (customers.id).",
        "schema": ToolSchema(
            properties={
                "customer_id": {"type": "integer", "description": "The customer ID."},
            },
            required=["customer_id"],
            additionalProperties=False,
        ),
    },
    "list_customers": {
        "func": tool_list_customers,
        "description": "List customers optionally filtered by status ('active' or 'disabled').",
        "schema": ToolSchema(
            properties={
                "status": {
                    "type": "string",
                    "enum": ["active", "disabled"],
                    "description": "Filter by customer status.",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of customers to return.",
                    "default": 10,
                },
            },
            required=[],
            additionalProperties=False,
        ),
    },
    "update_customer": {
        "func": tool_update_customer,
        "description": "Update a customer's fields (name, email, phone, status).",
        "schema": ToolSchema(
            properties={
                "customer_id": {"type": "integer", "description": "The customer ID."},
                "data": {
                    "type": "object",
                    "description": "Fields to update on the customer.",
                    "properties": {
                        "name": {"type": "string"},
                        "email": {"type": "string"},
                        "phone": {"type": "string"},
                        "status": {"type": "string", "enum": ["active", "disabled"]},
                    },
                    "additionalProperties": False,
                },
            },
            required=["customer_id", "data"],
            additionalProperties=False,
        ),
    },
    "create_ticket": {
        "func": tool_create_ticket,
        "description": "Create a support ticket for a customer.",
        "schema": ToolSchema(
            properties={
                "customer_id": {"type": "integer", "description": "The customer ID."},
                "issue": {"type": "string", "description": "Description of the issue."},
                "priority": {
                    "type": "string",
                    "description": "Ticket priority.",
                    "enum": ["low", "medium", "high"],
                    "default": "medium",
                },
            },
            required=["customer_id", "issue"],
            additionalProperties=False,
        ),
    },
    "get_customer_history": {
        "func": tool_get_customer_history,
        "description": "Get a customer and all their tickets.",
        "schema": ToolSchema(
            properties={
                "customer_id": {"type": "integer", "description": "The customer ID."},
            },
            required=["customer_id"],
            additionalProperties=False,
        ),
    },
}

# ---------- FastAPI App (MCP Server) ----------

app = FastAPI(title="MCP Customer Support Server", version="0.1.0")


@app.get("/tools/list", response_model=ToolsListResponse)
def tools_list():
    """MCP endpoint: list all available tools."""
    tools_desc: List[ToolDescription] = []
    for name, meta in TOOLS.items():
        tools_desc.append(
            ToolDescription(
                name=name,
                description=meta["description"],
                input_schema=meta["schema"],
            )
        )
    return ToolsListResponse(tools=tools_desc)


@app.post("/tools/call", response_model=ToolCallResponse)
def tools_call(req: ToolCallRequest):
    """MCP endpoint: call a specific tool by name."""
    tool_name = req.tool.name
    args = req.tool.arguments or {}

    if tool_name not in TOOLS:
        raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found")

    func = TOOLS[tool_name]["func"]

    try:
        result = func(**args)
        return ToolCallResponse(result=result)
    except TypeError as e:
        # Likely argument mismatch
        return ToolCallResponse(
            result=ToolResult(success=False, error=f"Argument error: {str(e)}")
        )
    except Exception as e:
        return ToolCallResponse(
            result=ToolResult(success=False, error=f"Unhandled error: {str(e)}")
        )