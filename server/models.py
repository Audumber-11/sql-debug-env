from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum


class TaskDifficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class ErrorType(str, Enum):
    SYNTAX = "syntax"
    LOGIC = "logic"
    PERFORMANCE = "performance"
    SCHEMA = "schema"


class SQLDebugAction(BaseModel):
    fixed_query: str
    explanation: str
    error_type: ErrorType


class SQLDebugObservation(BaseModel):
    broken_query: str
    schema: str
    error_message: Optional[str] = None
    task_id: str
    hint: Optional[str] = None
    success: bool = True
    reward: float = 0.0
    done: bool = False
    feedback: str = ""


class SQLDebugState(BaseModel):
    episode_id: str
    step_count: int
    task_difficulty: TaskDifficulty
    current_query_index: int
    total_queries: int
    current_score: float
    actions_history: List[Dict[str, Any]] = []


class SQLDebugConfig(BaseModel):
    max_steps: int
    num_queries: int
    target_score: float


class TaskDefinition(BaseModel):
    name: str
    difficulty: TaskDifficulty
    description: str
    max_steps: int
    target_score: float
    num_queries: int
