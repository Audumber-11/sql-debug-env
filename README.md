---
title: SQL Debug Environment
emoji: 🔍
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
---

# SQL Debug Environment

OpenEnv environment for training AI agents to identify, diagnose, and fix broken SQL queries.

---

## Quick Start

```python
from client.sql_debug_client import SQLDebugClient

client = SQLDebugClient(base_url="http://localhost:7860")
client.reset(difficulty="easy")
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root info |
| `/health` | GET | Health check |
| `/reset` | POST | Start new episode |
| `/step` | POST | Take action |
| `/state/{session_id}` | GET | Get state |
| `/tasks` | GET | Task definitions |
| `/grader` | POST | Get score |

## Task Difficulties

### Easy: Syntax Fixer
- Fix 5 SQL queries with clear syntax errors
- Target score: 0.85

### Medium: Logic Debugger
- Fix SQL with wrong JOIN conditions, aggregations
- Target score: 0.75

### Hard: Schema-Aware Optimizer
- Fix multi-table queries with schema violations
- Target score: 0.65

## Action Space

```json
{
  "fixed_query": "SELECT * FROM users WHERE id = 1",
  "explanation": "Fixed typo: WERE -> WHERE",
  "error_type": "syntax"
}
```

## Observation Space

```json
{
  "broken_query": "SELCT * FORM users WERE id = 1",
  "schema": "CREATE TABLE users...",
  "error_message": "Syntax error",
  "task_id": "easy_1",
  "hint": "Check for SQL keyword typos",
  "reward": 0.0,
  "done": false,
  "feedback": "Start fixing!"
}
```

## Setup

```bash
pip install -r requirements.txt
python -m uvicorn server.app:app --host 0.0.0.0 --port 7860
```

## Environment Variables

- `API_BASE_URL` - Environment URL
- `MODEL_NAME` - Model for inference (default: gpt-4o-mini)
- `OPENAI_API_KEY` - OpenAI API key
