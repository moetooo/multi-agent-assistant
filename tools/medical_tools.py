"""Medical tools - medication and appointment CRUD operations."""
import json
from database.db import execute_query, execute_insert


def add_medication(patient_name: str, med_name: str, dosage: str, frequency: str, refill_date: str = "", quantity: int = 30) -> str:
    """Add a medication for a patient. Patient must exist in family_members."""
    rows = execute_query("SELECT id FROM family_members WHERE LOWER(name) = LOWER(?)", (patient_name,), fetch=True)
    if not rows:
        return f"Error: Patient '{patient_name}' not found. Add them as a family member first."
    patient_id = rows[0]["id"]
    execute_insert(
        "INSERT INTO medications (patient_id, name, dosage, frequency, refill_date, quantity_remaining) VALUES (?, ?, ?, ?, ?, ?)",
        (patient_id, med_name, dosage, frequency, refill_date, quantity)
    )
    return f"Medication '{med_name}' ({dosage}, {frequency}) added for {patient_name}."


def list_medications(patient_name: str = "") -> str:
    """List all medications, optionally filtered by patient name."""
    if patient_name:
        rows = execute_query(
            "SELECT m.*, f.name as patient_name FROM medications m JOIN family_members f ON m.patient_id = f.id WHERE LOWER(f.name) = LOWER(?)",
            (patient_name,), fetch=True
        )
    else:
        rows = execute_query(
            "SELECT m.*, f.name as patient_name FROM medications m JOIN family_members f ON m.patient_id = f.id",
            fetch=True
        )
    if not rows:
        return "No medications found."
    return json.dumps(rows, indent=2, default=str)


def update_medication(med_id: int, field: str, value: str) -> str:
    """Update a specific field of a medication record."""
    allowed = ["name", "dosage", "frequency", "refill_date", "quantity_remaining", "notes"]
    if field not in allowed:
        return f"Error: Cannot update field '{field}'. Allowed: {allowed}"
    execute_query(f"UPDATE medications SET {field} = ? WHERE id = ?", (value, med_id))
    return f"Medication #{med_id} updated: {field} = {value}"


def add_appointment(patient_name: str, doctor_name: str, specialty: str, date_time: str, location: str = "", notes: str = "") -> str:
    """Schedule a doctor appointment for a patient."""
    rows = execute_query("SELECT id FROM family_members WHERE LOWER(name) = LOWER(?)", (patient_name,), fetch=True)
    if not rows:
        return f"Error: Patient '{patient_name}' not found. Add them as a family member first."
    patient_id = rows[0]["id"]
    execute_insert(
        "INSERT INTO appointments (patient_id, doctor_name, specialty, date_time, location, notes) VALUES (?, ?, ?, ?, ?, ?)",
        (patient_id, doctor_name, specialty, date_time, location, notes)
    )
    return f"Appointment with Dr. {doctor_name} ({specialty}) scheduled for {patient_name} on {date_time}."


def list_appointments(patient_name: str = "", status: str = "") -> str:
    """List appointments, optionally filtered by patient and/or status."""
    query = "SELECT a.*, f.name as patient_name FROM appointments a JOIN family_members f ON a.patient_id = f.id WHERE 1=1"
    params = []
    if patient_name:
        query += " AND LOWER(f.name) = LOWER(?)"
        params.append(patient_name)
    if status:
        query += " AND a.status = ?"
        params.append(status)
    rows = execute_query(query, tuple(params) if params else None, fetch=True)
    if not rows:
        return "No appointments found."
    return json.dumps(rows, indent=2, default=str)


def update_appointment(appointment_id: int, status: str) -> str:
    """Update appointment status (upcoming/completed/cancelled)."""
    execute_query("UPDATE appointments SET status = ? WHERE id = ?", (status, appointment_id))
    return f"Appointment #{appointment_id} marked as '{status}'."


def check_refills() -> str:
    """Check medications that need refilling (quantity < 5)."""
    rows = execute_query(
        "SELECT m.*, f.name as patient_name FROM medications m JOIN family_members f ON m.patient_id = f.id WHERE m.quantity_remaining IS NOT NULL AND m.quantity_remaining < 5",
        fetch=True
    )
    if not rows:
        return "All medications are well-stocked. No refills needed."
    return "⚠️ Medications needing refill:\n" + json.dumps(rows, indent=2, default=str)
