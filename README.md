# Unified Context AI System

A comprehensive system for processing messages from multiple platforms (Email, WhatsApp, Instagram) through a pipeline of specialized AI agents with shared memory, image/video tagging, cognitive scoring, and adaptive improvement over time.

## System Architecture

The Unified Context AI System processes messages through a pipeline of eight specialized agents:

1. **Parth Ingestion Agent**: Normalizes messages from various platforms (Email, WhatsApp, Instagram) into a unified format for the Router
2. **Seeya Summarizer**: Generates concise summaries of messages and passes structured data to DB and InsightCore
3. **Shantanu Insight Core**: Classifies intent, manages memory references, and exposes /query_intent API for other agents
4. **Noopur Responder**: Generates context-aware responses by pulling past conversations from InsightCore
5. **Atharva Visual Memory**: Processes images and videos, generating semantic tags and enabling media recall via DB queries
6. **Sankalp Cognitive Agent**: Monitors system outputs for accuracy, response quality, and relevance, generating cognitive scores for other agents
7. **Yash Agent Synth**: Generates synthetic datasets for training other agents, adjusting realism based on cognitive metrics
8. **Nilesh RL Agent**: Uses DB state and synthetic data to make adaptive decisions through reinforcement learning

All agents communicate through a central message router and shared SQLite database.

### Cross-Agent Data Flow Example

A typical message flow (e.g., Instagram DM with image):

Parth → Router → Seeya (summary) → Shantanu (intent + memory) → DB → Noopur (response) → DB → Atharva (image tagging) → DB → Sankalp (cognitive metrics) → Yash (dataset update) → Nilesh (RL decision-making)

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

## Dashboards

The system provides two dashboard interfaces:

### Flask Dashboard

View the basic system dashboard with:

```bash
python dashboard.py
```

This will start a web server at http://127.0.0.1:5000/ (or as configured in your .env file).

### Streamlit Dashboards

#### 1. AgentSynth UI

For data generation, inspection, and feedback:

```bash
cd Unified-Context-AI-System\agents\sankalp_cognitiveagent
streamlit run streamlit_app.py
```

This will start a Streamlit app at http://localhost:8501/

#### 2. Unified Dashboard

For comprehensive system monitoring and visualization:

```bash
streamlit run streamlit_dashboard.py
```

This will start a Streamlit app at http://localhost:8502/

The Unified Dashboard includes:
- Message Table with filtering and search
- Visual Content display with tags
- Cognitive Metrics visualization
- Synthetic Data Inspector
- End-to-End Flow Simulation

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

## Project Structure

```
/core
  message_router.py   # Central message routing logic
  db_connector.py     # Database connection and operations
  config.py           # System configuration
/agents
  seeya_summarizer/   # Message summarization
  shantanu_insightcore/ # Intent classification and memory
  noopur_responder/   # Response generation
  atharva_visualmemory/ # Image/video processing
  yash_agentsynth/    # Synthetic data generation
  nilesh_rlagent/     # Reinforcement learning
  sankalp_cognitiveagent/ # Cognitive metrics
  parth_ingestionagent/ # Multi-platform ingestion
/tests
  test_end_to_end.py  # End-to-end system tests
  test_flow.py        # Message flow tests
/docs                 # Documentation
```

## Development Tips

1. **Modularity**: Each agent operates independently with clear input/output contracts
2. **DB-First Approach**: All inter-agent communication happens through the database
3. **Streamlit for Visualization**: Use Streamlit for dashboards and data inspection
4. **Unique Message IDs**: Every message has a unique ID that flows through the entire pipeline
5. **Router with Retry/Timeout**: The message router includes retry logic and timeouts
6. **Lightweight NLP**: Use small Hugging Face models for better performance
7. **Feedback Loops**: Implement feedback collection for continuous improvement
8. **Comprehensive Logging**: Log all operations for debugging and monitoring