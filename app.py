"""CareSync - Multi-Agent Elder Care Coordinator API."""
import os
import uuid
from contextlib import asynccontextmanager
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from pydantic import BaseModel
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.coordinator import coordinator
from database.db import execute_query, init_db


# --- Lifespan (init DB after port is open) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


# --- App Setup ---
app = FastAPI(
    lifespan=lifespan,
    title="CareSync API",
    description="Multi-Agent AI system for elder & family care coordination",
    version="1.0.0"
)

session_service = InMemorySessionService()
APP_NAME = "caresync"


# --- Models ---
class ChatRequest(BaseModel):
    message: str
    user_id: str = "default_user"


class ChatResponse(BaseModel):
    response: str
    session_id: str


# --- Chat Endpoint ---
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main conversational endpoint - routes through the coordinator agent."""
    try:
        session_id = str(uuid.uuid4())

        session = await session_service.create_session(
            app_name=APP_NAME,
            user_id=request.user_id,
            session_id=session_id,
        )

        runner = Runner(
            agent=coordinator,
            app_name=APP_NAME,
            session_service=session_service,
        )

        user_message = types.Content(
            role="user",
            parts=[types.Part(text=request.message)]
        )

        final_response = ""
        async for event in runner.run_async(
            user_id=request.user_id,
            session_id=session_id,
            new_message=user_message,
        ):
            if event.is_final_response() and event.content and event.content.parts:
                final_response = event.content.parts[0].text

        return ChatResponse(response=final_response, session_id=session_id)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return ChatResponse(response=f"Error: {str(e)}", session_id="error")


# --- Direct DB Endpoints ---
@app.get("/medications")
async def get_medications():
    """List all medications."""
    rows = execute_query(
        "SELECT m.*, f.name as patient_name FROM medications m JOIN family_members f ON m.patient_id = f.id",
        fetch=True
    )
    return {"medications": rows}


@app.get("/appointments")
async def get_appointments():
    """List all appointments."""
    rows = execute_query(
        "SELECT a.*, f.name as patient_name FROM appointments a JOIN family_members f ON a.patient_id = f.id",
        fetch=True
    )
    return {"appointments": rows}


@app.get("/shopping-list")
async def get_shopping_list():
    """List all shopping items."""
    rows = execute_query("SELECT * FROM shopping_list", fetch=True)
    return {"shopping_list": rows}


@app.get("/care-tasks")
async def get_care_tasks():
    """List all care tasks."""
    rows = execute_query("SELECT * FROM care_tasks", fetch=True)
    return {"care_tasks": rows}


@app.get("/family")
async def get_family():
    """List all family members."""
    rows = execute_query("SELECT * FROM family_members", fetch=True)
    return {"family_members": rows}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "CareSync",
        "agents": ["coordinator", "medical_agent", "supply_agent", "family_agent"],
        "database": "alloydb" if os.environ.get("DATABASE_URL") else "sqlite",
        "api_key_set": bool(os.environ.get("GOOGLE_API_KEY"))
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
