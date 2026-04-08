"""MCP Server exposing all 18 CareSync tools via Model Context Protocol."""
import asyncio
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Ensure DB is initialized
from database.db import init_db
init_db()

from tools.medical_tools import (
    add_medication, list_medications, update_medication,
    add_appointment, list_appointments, update_appointment, check_refills
)
from tools.supply_tools import (
    add_to_shopping_list, list_shopping_items, mark_item_bought, get_urgent_items
)
from tools.family_tools import (
    add_family_member, list_family_members, create_care_task,
    list_care_tasks, assign_task, update_task_status, generate_message_draft
)

server = Server("caresync-tools")


TOOLS_REGISTRY = {
    # Medical tools
    "add_medication": {
        "description": "Add a medication for a patient. Patient must exist in family_members.",
        "params": {"patient_name": "str", "med_name": "str", "dosage": "str", "frequency": "str", "refill_date": "str", "quantity": "int"},
        "func": lambda args: add_medication(args["patient_name"], args["med_name"], args["dosage"], args["frequency"], args.get("refill_date", ""), int(args.get("quantity", 30)))
    },
    "list_medications": {
        "description": "List all medications, optionally filtered by patient name.",
        "params": {"patient_name": "str (optional)"},
        "func": lambda args: list_medications(args.get("patient_name", ""))
    },
    "update_medication": {
        "description": "Update a specific field of a medication record.",
        "params": {"med_id": "int", "field": "str", "value": "str"},
        "func": lambda args: update_medication(int(args["med_id"]), args["field"], args["value"])
    },
    "add_appointment": {
        "description": "Schedule a doctor appointment for a patient.",
        "params": {"patient_name": "str", "doctor_name": "str", "specialty": "str", "date_time": "str", "location": "str", "notes": "str"},
        "func": lambda args: add_appointment(args["patient_name"], args["doctor_name"], args["specialty"], args["date_time"], args.get("location", ""), args.get("notes", ""))
    },
    "list_appointments": {
        "description": "List appointments, optionally filtered by patient and/or status.",
        "params": {"patient_name": "str (optional)", "status": "str (optional)"},
        "func": lambda args: list_appointments(args.get("patient_name", ""), args.get("status", ""))
    },
    "update_appointment": {
        "description": "Update appointment status (upcoming/completed/cancelled).",
        "params": {"appointment_id": "int", "status": "str"},
        "func": lambda args: update_appointment(int(args["appointment_id"]), args["status"])
    },
    "check_refills": {
        "description": "Check medications that need refilling (quantity < 5).",
        "params": {},
        "func": lambda args: check_refills()
    },
    # Supply tools
    "add_to_shopping_list": {
        "description": "Add an item to the shopping list. Category: medicine, grocery, supply.",
        "params": {"item": "str", "category": "str", "urgency": "str", "added_by": "str"},
        "func": lambda args: add_to_shopping_list(args["item"], args["category"], args.get("urgency", "normal"), args.get("added_by", ""))
    },
    "list_shopping_items": {
        "description": "List shopping items, optionally filtered by category and status.",
        "params": {"category": "str (optional)", "status": "str (optional)"},
        "func": lambda args: list_shopping_items(args.get("category", ""), args.get("status", "pending"))
    },
    "mark_item_bought": {
        "description": "Mark a shopping list item as bought.",
        "params": {"item_id": "int"},
        "func": lambda args: mark_item_bought(int(args["item_id"]))
    },
    "get_urgent_items": {
        "description": "Get all urgent pending items from the shopping list.",
        "params": {},
        "func": lambda args: get_urgent_items()
    },
    # Family tools
    "add_family_member": {
        "description": "Add a family member. Role: patient or caregiver.",
        "params": {"name": "str", "role": "str", "relationship": "str", "phone": "str", "notes": "str"},
        "func": lambda args: add_family_member(args["name"], args["role"], args.get("relationship", ""), args.get("phone", ""), args.get("notes", ""))
    },
    "list_family_members": {
        "description": "List all family members, optionally filtered by role.",
        "params": {"role": "str (optional)"},
        "func": lambda args: list_family_members(args.get("role", ""))
    },
    "create_care_task": {
        "description": "Create a care task. Priority: low, medium, high, urgent.",
        "params": {"title": "str", "description": "str", "assigned_to": "str", "due_date": "str", "priority": "str"},
        "func": lambda args: create_care_task(args["title"], args.get("description", ""), args.get("assigned_to", ""), args.get("due_date", ""), args.get("priority", "medium"))
    },
    "list_care_tasks": {
        "description": "List care tasks, optionally filtered by assignee and/or status.",
        "params": {"assigned_to": "str (optional)", "status": "str (optional)"},
        "func": lambda args: list_care_tasks(args.get("assigned_to", ""), args.get("status", ""))
    },
    "assign_task": {
        "description": "Assign a care task to a caregiver.",
        "params": {"task_id": "int", "assigned_to": "str"},
        "func": lambda args: assign_task(int(args["task_id"]), args["assigned_to"])
    },
    "update_task_status": {
        "description": "Update care task status (pending/in_progress/done).",
        "params": {"task_id": "int", "status": "str"},
        "func": lambda args: update_task_status(int(args["task_id"]), args["status"])
    },
    "generate_message_draft": {
        "description": "Generate a message draft for a family member about care coordination.",
        "params": {"recipient_name": "str", "message_context": "str"},
        "func": lambda args: generate_message_draft(args["recipient_name"], args["message_context"])
    },
}


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools."""
    tools = []
    for name, info in TOOLS_REGISTRY.items():
        properties = {}
        for param_name, param_type in info["params"].items():
            clean_name = param_name
            properties[clean_name] = {
                "type": "string",
                "description": f"{clean_name} ({param_type})"
            }
        tools.append(Tool(
            name=name,
            description=info["description"],
            inputSchema={
                "type": "object",
                "properties": properties
            }
        ))
    return tools


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    if name not in TOOLS_REGISTRY:
        return [TextContent(type="text", text=f"Error: Unknown tool '{name}'")]
    try:
        result = TOOLS_REGISTRY[name]["func"](arguments or {})
        return [TextContent(type="text", text=str(result))]
    except Exception as e:
        return [TextContent(type="text", text=f"Error executing {name}: {str(e)}")]


async def main():
    """Run the MCP server via stdio."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
