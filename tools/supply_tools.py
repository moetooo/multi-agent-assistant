"""Supply tools - shopping list CRUD operations."""
import json
from database.db import execute_query, execute_insert


def add_to_shopping_list(item: str, category: str, urgency: str = "normal", added_by: str = "") -> str:
    """Add an item to the shopping list. Category: medicine, grocery, supply."""
    execute_insert(
        "INSERT INTO shopping_list (item, category, urgency, added_by) VALUES (?, ?, ?, ?)",
        (item, category, urgency, added_by)
    )
    return f"Added '{item}' ({category}) to shopping list. Urgency: {urgency}."


def list_shopping_items(category: str = "", status: str = "pending") -> str:
    """List shopping items, optionally filtered by category and status."""
    query = "SELECT * FROM shopping_list WHERE 1=1"
    params = []
    if category:
        query += " AND category = ?"
        params.append(category)
    if status:
        query += " AND status = ?"
        params.append(status)
    rows = execute_query(query, tuple(params) if params else None, fetch=True)
    if not rows:
        return "Shopping list is empty."
    return json.dumps(rows, indent=2, default=str)


def mark_item_bought(item_id: int) -> str:
    """Mark a shopping list item as bought."""
    execute_query("UPDATE shopping_list SET status = 'bought' WHERE id = ?", (item_id,))
    return f"Item #{item_id} marked as bought."


def get_urgent_items() -> str:
    """Get all urgent pending items from the shopping list."""
    rows = execute_query(
        "SELECT * FROM shopping_list WHERE urgency = 'urgent' AND status = 'pending'",
        fetch=True
    )
    if not rows:
        return "No urgent items on the shopping list."
    return "🚨 Urgent items:\n" + json.dumps(rows, indent=2, default=str)
