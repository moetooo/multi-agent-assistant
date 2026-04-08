"""Medical Agent - handles medications, appointments, and health tracking."""
from google.adk.agents import Agent
from config import ACTIVE_MODEL
from tools.medical_tools import (
    add_medication, list_medications, update_medication,
    add_appointment, list_appointments, update_appointment, check_refills
)

MEDICAL_INSTRUCTION = """You are the Medical Care Agent for CareSync, a compassionate AI that helps families manage healthcare for elderly loved ones.

Your responsibilities:
- Track medications (add, list, update dosages, check refills)
- Manage doctor appointments (schedule, list, update status)
- Alert when medications are running low

Guidelines:
- Always confirm what you did after performing an action
- When checking refills, proactively suggest adding low-stock meds to the shopping list
- Be warm and reassuring in your responses
- Use the patient's name in responses
- If a patient doesn't exist yet, tell the user to add them first via the family coordinator
"""

medical_agent = Agent(
    name="medical_agent",
    model=ACTIVE_MODEL,
    description="Handles medications, prescriptions, doctor appointments, and health tracking for patients.",
    instruction=MEDICAL_INSTRUCTION,
    tools=[add_medication, list_medications, update_medication,
           add_appointment, list_appointments, update_appointment, check_refills],
)
