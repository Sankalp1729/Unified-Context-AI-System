# Unified Context AI System

A comprehensive system for processing messages from multiple platforms through a pipeline of specialized AI agents.

## System Architecture

The Unified Context AI System processes messages through a pipeline of eight specialized agents:

1. **Parth Ingestion Agent**: Normalizes messages from various platforms (Email, WhatsApp, Instagram)
2. **Seeya Summarizer**: Generates concise summaries of messages
3. **Shantanu Insight Core**: Classifies intent and manages memory references
4. **Noopur Responder**: Generates context-aware responses
5. **Atharva Visual Memory**: Processes images and videos, generating tags
6. **Sankalp Cognitive Agent**: Calculates cognitive metrics for system performance
7. **Yash Agent Synth**: Generates synthetic datasets for training
8. **Nilesh RL Agent**: Implements reinforcement learning for response optimization

All agents communicate through a central message router and shared SQLite database.

## Setup Instructions

### Step 1 – Python Environment & Dependencies

#### Windows (PowerShell)

```powershell
cd "path\to\Unified Context AI System"
python -m venv .venv
. .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
```

#### Mac/Linux

```bash
cd path/to/Unified Context AI System
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Make sure to edit the `.env` file with your API keys and configuration settings.

### Step 2 – Run a Demo Pipeline

Check that the system runs end-to-end with dummy data:

```bash
python scripts/run_demo.py
```

This should print JSON output showing the summary, intent, response, cognitive metrics, and RL actions.

## Database

The system uses SQLite (core/unified.db) with the following tables:

- messages
- summaries
- intents
- responses
- visual_tags
- cognitive_metrics
- rl_states
- feedback
- generated_datasets

You can check the record counts with:

```python
import sqlite3
c = sqlite3.connect("core/unified.db")
for t in ["messages","summaries","intents","responses","visual_tags","cognitive_metrics","rl_states","feedback"]:
    n = c.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
    print(t, n)
```

## Core Contracts

The following components have fixed interfaces that should not be changed:

- **Router**: `core/message_router.py` → `route_message(message_dict)`
- **DB Helpers**: `core/db_connector.py` → Use for all database read/write operations
- **Agent Adapters**: Each agent has a specific adapter file with defined function signatures

## Testing

Run the end-to-end tests with:

```bash
python -m unittest tests/test_end_to_end.py
```

The tests cover:
- Email text only
- WhatsApp image + caption
- Instagram video
- Malformed payload (graceful failure)

## Dashboard

View the system dashboard with:

```bash
python dashboard.py
```

This will start a web server at http://127.0.0.1:5000/ (or as configured in your .env file).

## Training the RL Agent

To train the reinforcement learning agent on historical data:

```bash
python scripts/train_rl.py
```

## API Contracts (Optional Microservices)

If implementing as microservices, keep these endpoints consistent:

- `POST /route` → `route_message(message_dict)`
- `GET /intent/{message_id}` → last intent

Payload format should be identical to the unified dict.