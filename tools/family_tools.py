"""Family tools - family members and care task CRUD operations."""
import json
from database.db import execute_query, execute_insert


def add_family_member(name: str, role: str, relationship: str = "", phone: str = "", notes: str = "") -> str:
    """Add a family member. Role: patient or caregiver."""
    execute_insert(
        "INSERT INTO family_members (name, role, relationship, phone, notes) VALUES (?, ?, ?, ?, ?)",
        (name, role, relationship, phone, notes)
    )
    return f"Family member '{name}' added as {role} ({relationship})."


def list_family_members(role: str = "") -> str:
    """List all family members, optionally filtered by role (patient/caregiver)."""
    if role:
        rows = execute_query("SELECT * FROM family_members WHERE role = ?", (role,), fetch=True)
    else:
        rows = execute_query("SELECT * FROM family_members", fetch=True)
    if not rows:
        return "No family members found."
    return json.dumps(rows, indent=2, default=str)


def create_care_task(title: str, description: str = "", assigned_to: str = "", due_date: str = "", priority: str = "medium") -> str:
    """Create a care task. Priority: low, medium, high, urgent."""
    execute_insert(
        "INSERT INTO care_tasks (title, description, assigned_to, due_date, priority) VALUES (?, ?, ?, ?, ?)",
        (title, description, assigned_to, due_date, priority)
    )
    return f"Care task '{title}' created. Assigned to: {assigned_to or 'unassigned'}. Priority: {priority}."


def list_care_tasks(assigned_to: str = "", status: str = "") -> str:
    """List care tasks, optionally filtered by assignee and/or status."""
    query = "SELECT * FROM care_tasks WHERE 1=1"
    params = []
    if assigned_to:
        query += " AND LOWER(assigned_to) = LOWER(?)"
        params.append(assigned_to)
    if status:
        query += " AND status = ?"
        params.append(status)
    rows = execute_query(query, tuple(params) if params else None, fetch=True)
    if not rows:
        return "No care tasks found."
    return json.dumps(rows, indent=2, default=str)


def assign_task(task_id: int, assigned_to: str) -> str:
    """Assign a care task to a caregiver."""
    execute_query("UPDATE care_tasks SET assigned_to = ? WHERE id = ?", (assigned_to, task_id))
    return f"Task #{task_id} assigned to {assigned_to}."


def update_task_status(task_id: int, status: str) -> str:
    """Update care task status (pending/in_progress/done)."""
    execute_query("UPDATE care_tasks SET status = ? WHERE id = ?", (status, task_id))
    return f"Task #{task_id} status updated to '{status}'."


def generate_message_draft(recipient_name: str, message_context: str) -> str:
    """Generate a message draft for a family member about care coordination."""
    return f"📱 Message draft for {recipient_name}:\n\nHi {recipient_name},\n\n{message_context}\n\nPlease let us know if this works for you.\n\n— CareSync Family Coordinator"
