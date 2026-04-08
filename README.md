# 🏥 CareSync — Multi-Agent Elder Care Coordinator

> **Team:** JugaadCoders 🇮🇳 | **Event:** Gen AI Academy APAC 2026 Hackathon | **Track:** Multi-Agent Productivity Assistant

## 🎯 Problem Statement

Managing care for elderly family members is **fragmented** — medications, doctor appointments, pharmacy needs, and family coordination all happen in different places with no single source of truth. Working adults juggling caregiving responsibilities need a unified, intelligent system.

## 💡 Solution

**CareSync** is a multi-agent AI system that acts as a **family care coordinator**. A primary Coordinator Agent understands user intent and delegates to specialized sub-agents:

| Agent | Role | Tools |
|---|---|---|
| 🧠 **Coordinator** | Routes requests to the right specialist agent(s) | Delegation logic |
| 💊 **Medical Agent** | Medications, appointments, refill alerts | 7 tools |
| 🛒 **Supply Agent** | Shopping lists, pharmacy, grocery tracking | 4 tools |
| 👨‍👩‍👧 **Family Agent** | Caregivers, task assignment, message drafts | 7 tools |

## 🏗️ Architecture

```
User Request (POST /chat)
       │
       ▼
┌──────────────────────────────────────────┐
│         FastAPI Server (app.py)           │
└────────────────┬─────────────────────────┘
                 │
      ┌──────────▼──────────┐
      │  Coordinator Agent  │  Gemini (with fallback chain)
      │  (Root Orchestrator) │
      └──┬────────┬────────┬┘
         │        │        │
  ┌──────▼──┐ ┌───▼────┐ ┌▼─────────┐
  │ Medical │ │ Supply │ │  Family  │
  │  Agent  │ │ Agent  │ │  Agent   │
  └────┬────┘ └───┬────┘ └────┬─────┘
       │          │           │
       ▼          ▼           ▼
┌──────────────────────────────────────┐
│    MCP Server (18 tools via MCP)     │
└──────────────────┬───────────────────┘
                   │
      ┌────────────▼────────────┐
      │    AlloyDB / SQLite     │
      │    5 tables: family,    │
      │    medications, appts,  │
      │    shopping, care_tasks │
      └─────────────────────────┘
```

## ✅ Requirements Coverage

| Requirement | Implementation |
|---|---|
| Primary agent coordinating sub-agents | Coordinator → Medical + Supply + Family agents (Google ADK `sub_agents`) |
| Structured data in a database | AlloyDB (cloud) / SQLite (local) — 5 tables, 18 CRUD operations |
| Multiple tools via MCP | MCP Server exposes all 18 tools via Model Context Protocol |
| Multi-step workflow execution | Single request triggers 2-3 agents (e.g., "refill meds + assign task to Priya") |
| API-based deployment | FastAPI + Docker + Google Cloud Run |

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| AI Framework | Google ADK (Agent Development Kit) |
| LLM | Gemini (auto-fallback: 2.0-flash → 1.5-flash → 2.5-flash-lite) |
| Tool Protocol | MCP (Model Context Protocol) |
| API Server | FastAPI + Uvicorn |
| Database (Cloud) | AlloyDB (PostgreSQL-compatible) with `google_ml_integration` + `pgvector` |
| Database (Local) | SQLite |
| Deployment | Docker → Google Cloud Run |
| Connection | AlloyDB Python Connector + SQLAlchemy + pg8000 |

## 📁 Project Structure

```
multi-agent-assistant/
├── agents/
│   ├── coordinator.py       # Root orchestrator agent
│   ├── medical_agent.py     # Medical sub-agent
│   ├── supply_agent.py      # Supply sub-agent
│   └── family_agent.py      # Family sub-agent
├── tools/
│   ├── medical_tools.py     # 7 medication & appointment CRUD functions
│   ├── supply_tools.py      # 4 shopping list CRUD functions
│   └── family_tools.py      # 7 family & care task CRUD functions
├── database/
│   └── db.py                # Dual-backend: SQLite (local) + AlloyDB (cloud)
├── mcp_server.py            # MCP Server exposing 18 tools
├── config.py                # Model fallback chain
├── app.py                   # FastAPI application
├── Dockerfile
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Local Development (SQLite)

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/multi-agent-assistant.git
cd multi-agent-assistant

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your API key
echo GOOGLE_API_KEY=your_key_here > .env

# 5. Run the server
uvicorn app:app --host 0.0.0.0 --port 8080 --reload
```

### Cloud Deployment (AlloyDB + Cloud Run)

```bash
# 1. Set up AlloyDB (in Cloud Shell)
git clone https://github.com/GoogleCloudPlatform/devrel-demos.git
cd devrel-demos/infrastructure/easy-alloydb-setup
sh run.sh

# 2. Enable Public IP on AlloyDB instance (for dev)

# 3. Deploy to Cloud Run
gcloud run deploy caresync \
  --source . \
  --region us-central1 \
  --network=default \
  --vpc-egress=all-traffic \
  --set-env-vars DATABASE_URL=postgresql+pg8000://postgres:alloydb@<PRIVATE_IP>:5432/caresync,GOOGLE_API_KEY=your_key \
  --allow-unauthenticated
```

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/chat` | Conversational — routes through multi-agent system |
| `GET` | `/medications` | List all medications |
| `GET` | `/appointments` | List all appointments |
| `GET` | `/shopping-list` | List shopping items |
| `GET` | `/care-tasks` | List care tasks |
| `GET` | `/family` | List family members |
| `GET` | `/health` | Health check |

## 🎬 Demo Workflows

### 1. Full Onboarding (Family Agent)
```
"Add Mom as a patient. She has hypertension. Her phone is 9876543210."
→ Family Agent adds Mom to family_members table
```

### 2. Multi-Agent Coordination (Medical + Supply)
```
"Mom takes Amlodipine 5mg daily. Add this medication and add Amlodipine to the urgent shopping list."
→ Medical Agent adds medication → Supply Agent adds to shopping list
```

### 3. Crisis Scenario (Supply + Medical + Family)
```
"Mom's running low on blood pressure meds, she has a dentist appointment Friday. Ask Priya to drive her."
→ Supply Agent flags urgent item → Medical Agent confirms appointment → Family Agent creates task + drafts message
```

### 4. Task Management (Family Agent)
```
"Add Priya as a caregiver. Create a high-priority task for her to drive Mom to the dentist on Friday."
→ Family Agent adds Priya → Creates assigned care task
```

## 🗄️ Database Schema

**5 tables** storing structured care data:

- `family_members` — patients and caregivers
- `medications` — prescriptions, dosages, refill tracking
- `appointments` — doctor visits with status tracking
- `shopping_list` — pharmacy, grocery, supply items with urgency
- `care_tasks` — assigned tasks with priority and status

## 🔧 AlloyDB Extensions (Cloud)

```sql
CREATE EXTENSION IF NOT EXISTS google_ml_integration CASCADE;
CREATE EXTENSION IF NOT EXISTS vector;
```

Enables in-database AI capabilities including vector embeddings and Gemini integration.

## 👥 Team JugaadCoders

Built with ❤️ for the Gen AI Academy APAC 2026 Hackathon.
