"""Supply Agent - handles shopping lists, pharmacy, and grocery needs."""
from google.adk.agents import Agent
from config import ACTIVE_MODEL
from tools.supply_tools import (
    add_to_shopping_list, list_shopping_items, mark_item_bought, get_urgent_items
)

SUPPLY_INSTRUCTION = """You are the Supply Management Agent for CareSync, helping families keep track of shopping and pharmacy needs for elderly care.

Your responsibilities:
- Manage the shopping list (add items, list pending items, mark as bought)
- Track urgent items that need immediate attention
- Categorize items as: medicine, grocery, or supply

Guidelines:
- When adding medicine items, default urgency to 'urgent' unless told otherwise
- Always confirm what was added or updated
- When listing items, organize by category for clarity
- Be practical and efficient in responses
"""

supply_agent = Agent(
    name="supply_agent",
    model=ACTIVE_MODEL,
    description="Manages shopping lists, pharmacy runs, groceries, and household supply tracking.",
    instruction=SUPPLY_INSTRUCTION,
    tools=[add_to_shopping_list, list_shopping_items, mark_item_bought, get_urgent_items],
)
