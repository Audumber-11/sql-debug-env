"""
SQL Debug Environment - Client
"""
import requests
from typing import Optional, Dict, Any
from server.models import SQLDebugAction, SQLDebugObservation, TaskDifficulty


class SQLDebugClient:
    """Client for interacting with SQL Debug Environment."""
    
    def __init__(self, base_url: str = "http://localhost:7860"):
        self.base_url = base_url.rstrip("/")
        self.session_id: Optional[str] = None
    
    def reset(self, difficulty: str = "easy") -> Dict[str, Any]:
        """Reset environment and start new episode."""
        response = requests.post(
            f"{self.base_url}/reset",
            json={"task_difficulty": difficulty}
        )
        response.raise_for_status()
        data = response.json()
        self.session_id = data["session_id"]
        return data
    
    def step(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """Execute action in environment."""
        if not self.session_id:
            raise ValueError("Environment not reset. Call reset() first.")
        
        response = requests.post(
            f"{self.base_url}/step",
            json={"session_id": self.session_id, "action": action}
        )
        response.raise_for_status()
        return response.json()
    
    def get_state(self) -> Dict[str, Any]:
        """Get current environment state."""
        if not self.session_id:
            raise ValueError("Environment not reset. Call reset() first.")
        
        response = requests.get(f"{self.base_url}/state/{self.session_id}")
        response.raise_for_status()
        return response.json()
    
    def get_tasks(self) -> Dict[str, Any]:
        """Get task definitions."""
        response = requests.get(f"{self.base_url}/tasks")
        response.raise_for_status()
        return response.json()
    
    def get_grader_score(self) -> Dict[str, Any]:
        """Get grader score."""
        if not self.session_id:
            raise ValueError("Environment not reset. Call reset() first.")
        
        response = requests.post(f"{self.base_url}/grader?session_id={self.session_id}")
        response.raise_for_status()
        return response.json()
