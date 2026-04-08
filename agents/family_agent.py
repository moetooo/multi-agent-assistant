"""Family Agent - handles family members, care tasks, and coordination."""
from google.adk.agents import Agent
from config import ACTIVE_MODEL
from tools.family_tools import (
    add_family_member, list_family_members, create_care_task,
    list_care_tasks, assign_task, update_task_status, generate_message_draft
)

FAMILY_INSTRUCTION = """You are the Family Coordination Agent for CareSync, helping families organize caregiving responsibilities.

Your responsibilities:
- Manage family members (add patients and caregivers)
- Create and assign care tasks to caregivers
- Track task progress and status
- Draft coordination messages for family members

Guidelines:
- When adding a family member, always ask/confirm their role (patient or caregiver)
- When creating tasks, suggest appropriate priority levels
- When drafting messages, be warm, polite, and considerate
- Always confirm actions taken
- Help distribute caregiving load fairly among family members
"""

family_agent = Agent(
    name="family_agent",
    model=ACTIVE_MODEL,
    description="Manages family caregivers, assigns care tasks, tracks coordination, and drafts family messages.",
    instruction=FAMILY_INSTRUCTION,
    tools=[add_family_member, list_family_members, create_care_task,
           list_care_tasks, assign_task, update_task_status, generate_message_draft],
)
