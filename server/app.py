"""
SQL Debug Environment - FastAPI Application
OpenEnv Hackathon Submission
"""
import os
import json
from typing import Dict, Any, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from server.models import (
    TaskDifficulty, SQLDebugAction, SQLDebugObservation, 
    SQLDebugState, TaskDefinition
)
from server.environment import SQLDebugEnvironment
from server import tasks


app = FastAPI(title="SQL Debug Environment")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active environments
environments: Dict[str, SQLDebugEnvironment] = {}


# Request/Response Models
class ResetRequest(BaseModel):
    task_difficulty: Optional[str] = "easy"


class StepRequest(BaseModel):
    session_id: str
    action: Dict[str, Any]


# Core OpenEnv Endpoints
@app.post("/reset")
async def reset(request: ResetRequest):
    """Reset environment for new episode."""
    difficulty_str = request.task_difficulty or "easy"
    try:
        difficulty = TaskDifficulty(difficulty_str.lower())
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid difficulty. Use: easy, medium, hard")

    # Create new environment
    env = SQLDebugEnvironment()
    observation = env.reset(difficulty)

    # Store environment
    environments[env._env_state.episode_id] = env

    return {
        "session_id": env._env_state.episode_id,
        "observation": observation.model_dump(),
        "state": env._env_state.model_dump()
    }


@app.post("/step")
async def step(request: StepRequest):
    """Take an action in the environment."""
    if request.session_id not in environments:
        raise HTTPException(status_code=404, detail="Session not found")

    env = environments[request.session_id]
    
    # Parse action
    action_data = request.action
    action = SQLDebugAction(
        fixed_query=action_data.get("fixed_query", ""),
        explanation=action_data.get("explanation", ""),
        error_type=action_data.get("error_type", "syntax")
    )

    observation = env.step(action)

    return {
        "session_id": request.session_id,
        "observation": observation.model_dump(),
        "state": env._env_state.model_dump()
    }


@app.get("/state/{session_id}")
async def get_state(session_id: str):
    """Get current environment state."""
    if session_id not in environments:
        raise HTTPException(status_code=404, detail="Session not found")

    env = environments[session_id]
    return {
        "session_id": session_id,
        "state": env._env_state.model_dump()
    }


@app.get("/tasks")
async def get_tasks():
    """Get all task definitions."""
    task_defs = tasks.get_task_definitions()
    return {
        "tasks": [t.model_dump() for t in task_defs],
        "action_schema": {
            "fixed_query": {"type": "string", "description": "The corrected SQL query"},
            "explanation": {"type": "string", "description": "Why the original was broken"},
            "error_type": {"type": "string", "enum": ["syntax", "logic", "performance", "schema"]}
        }
    }


@app.post("/grader")
async def grader(session_id: str):
    """Return grader score after episode completion."""
    if session_id not in environments:
        raise HTTPException(status_code=404, detail="Session not found")

    env = environments[session_id]
    score = env._calculate_score()

    return {
        "session_id": session_id,
        "score": round(score, 4),
        "difficulty": env._env_state.task_difficulty.value,
        "steps_taken": env._env_state.step_count,
        "max_steps": env.config.max_steps if env.config else 0,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.post("/baseline")
async def baseline():
    """Run baseline inference."""
    return {
        "status": "success",
        "scores": {"easy": 0.0, "medium": 0.0, "hard": 0.0},
        "average": 0.0,
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "ok",
        "environment": "sql-debug-env",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "SQL Debug Environment",
        "description": "OpenEnv environment for SQL query debugging",
        "endpoints": [
            "/reset",
            "/step", 
            "/state/{session_id}",
            "/tasks",
            "/grader",
            "/baseline",
            "/health"
        ],
        "version": "1.0.0"
    }
