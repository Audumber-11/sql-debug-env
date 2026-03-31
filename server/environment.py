"""
SQL Debug Environment - Main Environment Class
"""
import uuid
import re
from typing import Dict, Any, Optional
import sqlite3

from server.models import (
    SQLDebugAction, SQLDebugObservation, SQLDebugState, SQLDebugConfig,
    TaskDifficulty, ErrorType
)
from server import tasks


class SQLDebugEnvironment:
    """Main environment for SQL debugging tasks."""
    
    def __init__(self):
        self._env_state: Optional[SQLDebugState] = None
        self.config: Optional[SQLDebugConfig] = None
        self.current_task: Optional[Dict[str, Any]] = None
        self.db_conn: Optional[sqlite3.Connection] = None
    
    def reset(self, difficulty: TaskDifficulty = TaskDifficulty.EASY) -> SQLDebugObservation:
        """Reset the environment for a new episode."""
        # Generate episode ID
        episode_id = str(uuid.uuid4())
        
        # Get tasks for difficulty
        task_list = tasks.get_tasks_for_difficulty(difficulty)
        
        # Create state
        self._env_state = SQLDebugState(
            episode_id=episode_id,
            step_count=0,
            task_difficulty=difficulty,
            current_query_index=0,
            total_queries=len(task_list),
            current_score=0.0,
            actions_history=[]
        )
        
        # Set config
        task_defs = {TaskDifficulty.EASY: (10, 0.85), TaskDifficulty.MEDIUM: (15, 0.75), TaskDifficulty.HARD: (20, 0.65)}
        max_steps, target = task_defs.get(difficulty, (10, 0.85))
        self.config = SQLDebugConfig(
            max_steps=max_steps,
            num_queries=len(task_list),
            target_score=target
        )
        
        # Get first task
        self.current_task = task_list[0]
        
        # Build schema
        schema = tasks.get_schema_for_difficulty(difficulty)
        
        # Initialize observation
        observation = SQLDebugObservation(
            broken_query=self.current_task["broken_query"],
            schema=schema,
            error_message=self.current_task.get("error_message"),
            task_id=self.current_task["task_id"],
            hint=self.current_task.get("hint"),
            success=True,
            reward=0.0,
            done=False,
            feedback="Start fixing the SQL query!"
        )
        
        return observation
    
    def step(self, action: SQLDebugAction) -> SQLDebugObservation:
        """Execute an action in the environment."""
        if not self._env_state or not self.current_task:
            raise ValueError("Environment not reset. Call reset() first.")
        
        # Calculate reward
        reward, feedback = self._calculate_reward(action)
        
        # Update score
        self._env_state.current_score = reward
        self._env_state.step_count += 1
        
        # Record action
        self._env_state.actions_history.append({
            "step": self._env_state.step_count,
            "fixed_query": action.fixed_query,
            "explanation": action.explanation,
            "error_type": action.error_type.value,
            "reward": reward
        })
        
        # Check if done
        done = (self._env_state.step_count >= self.config.max_steps or 
                self._env_state.current_query_index >= self._env_state.total_queries - 1)
        
        # Move to next task
        if not done and reward > 0.5:
            self._env_state.current_query_index += 1
            if self._env_state.current_query_index < self._env_state.total_queries:
                task_list = tasks.get_tasks_for_difficulty(self._env_state.task_difficulty)
                self.current_task = task_list[self._env_state.current_query_index]
        
        # Build observation
        if done:
            observation = SQLDebugObservation(
                broken_query="",
                schema="",
                task_id="",
                success=True,
                reward=reward,
                done=True,
                feedback=f"Episode complete! Final score: {self._env_state.current_score}"
            )
        else:
            schema = tasks.get_schema_for_difficulty(self._env_state.task_difficulty)
            observation = SQLDebugObservation(
                broken_query=self.current_task["broken_query"],
                schema=schema,
                error_message=self.current_task.get("error_message"),
                task_id=self.current_task["task_id"],
                hint=self.current_task.get("hint"),
                success=True,
                reward=reward,
                done=False,
                feedback=feedback
            )
        
        return observation
    
    def _calculate_reward(self, action: SQLDebugAction) -> tuple:
        """Calculate reward based on action correctness."""
        expected = self.current_task.get("expected_query", "")
        actual = action.fixed_query
        
        # Check if query matches expected
        if self._normalize_sql(expected) == self._normalize_sql(actual):
            # Check explanation
            if action.explanation and len(action.explanation) > 10:
                return 1.0, "Perfect! Correct fix with explanation."
            return 0.7, "Correct fix!"
        
        # Check partial correctness
        if self._check_partial_match(expected, actual):
            if action.explanation and len(action.explanation) > 10:
                return 0.5, "Partial fix with explanation."
            return 0.4, "Partially correct fix."
        
        # Check error type classification
        correct_error_type = self.current_task.get("error_type", "syntax")
        if action.error_type.value.lower() == correct_error_type.lower():
            return 0.2, f"Correctly identified error type as {correct_error_type}."
        
        return 0.0, "No useful output. Try again."
    
    def _normalize_sql(self, sql: str) -> str:
        """Normalize SQL for comparison."""
        sql = sql.upper()
        sql = re.sub(r'\s+', ' ', sql)
        sql = sql.strip()
        return sql
    
    def _check_partial_match(self, expected: str, actual: str) -> bool:
        """Check for partial match between queries."""
        # Check key components
        expected_keywords = set(re.findall(r'\b\w+\b', expected.upper()))
        actual_keywords = set(re.findall(r'\b\w+\b', actual.upper()))
        
        common = expected_keywords & actual_keywords
        if len(common) >= len(expected_keywords) * 0.7:
            return True
        return False
    
    def state(self) -> SQLDebugState:
        """Get current environment state."""
        if not self._env_state:
            raise ValueError("Environment not reset. Call reset() first.")
        return self._env_state
    
    def _calculate_score(self) -> float:
        """Calculate final score (for grader)."""
        if not self._env_state:
            return 0.0
        return self._env_state.current_score
