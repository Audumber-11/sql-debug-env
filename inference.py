"""
SQL Debug Environment - Inference Script
OpenEnv Hackathon Submission

This script runs the baseline agent against all task difficulties.
Required environment variables:
   - API_BASE_URL: Environment URL (default: http://localhost:7860)
   - MODEL_NAME: Model to use (default: gpt-4o-mini)
   - OPENAI_API_KEY: OpenAI API key for LLM calls
"""
import os
import sys
import json
import requests
from typing import Dict, Any, Optional
from openai import OpenAI

# Configuration from environment
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:7860")
MODEL_NAME = os.environ.get("MODEL_NAME", "gpt-4o-mini")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")

# Initialize OpenAI client if API key available
openai_client = None
if OPENAI_API_KEY:
    openai_client = OpenAI(api_key=OPENAI_API_KEY)


def check_health() -> bool:
    """Check if environment is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=10)
        return response.status_code == 200
    except:
        return False


def fix_sql_with_llm(broken_query: str, error_message: str, hint: str) -> Dict[str, str]:
    """Use LLM to fix a broken SQL query."""
    if not openai_client:
        return {
            "fixed_query": broken_query,
            "explanation": "No LLM available",
            "error_type": "syntax"
        }

    prompt = f"""You are a SQL expert. Fix this broken SQL query.

Broken Query: {broken_query}
Error Message: {error_message}
Hint: {hint}

Respond ONLY with valid JSON:
{{"fixed_query": "corrected SQL", "explanation": "brief explanation", "error_type": "syntax|logic|performance|schema"}}"""

    try:
        response = openai_client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=300,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        return result
    except Exception as e:
        print(f"LLM error: {e}", file=sys.stderr)
        return {
            "fixed_query": broken_query,
            "explanation": "LLM error",
            "error_type": "syntax"
        }


def run_episode(difficulty: str) -> float:
    """Run a single episode and return score."""
    # Reset
    response = requests.post(
        f"{API_BASE_URL}/reset",
        json={"task_difficulty": difficulty},
        timeout=30
    )
    if response.status_code != 200:
        return 0.0
    
    data = response.json()
    session_id = data["session_id"]
    observation = data.get("observation", {})
    
    # Process up to max_steps
    max_steps = 10 if difficulty == "easy" else (15 if difficulty == "medium" else 20)
    
    for step in range(max_steps):
        broken_query = observation.get("broken_query", "")
        if not broken_query or observation.get("done"):
            break
        
        error_message = observation.get("error_message", "Unknown error")
        hint = observation.get("hint", "")
        
        # Get fix from LLM
        action = fix_sql_with_llm(broken_query, error_message, hint)
        
        # Take step
        response = requests.post(
            f"{API_BASE_URL}/step",
            json={"session_id": session_id, "action": action},
            timeout=30
        )
        
        if response.status_code != 200:
            break
        
        data = response.json()
        observation = data.get("observation", {})
    
    # Get final score
    response = requests.post(
        f"{API_BASE_URL}/grader?session_id={session_id}",
        timeout=30
    )
    
    if response.status_code == 200:
        return response.json().get("score", 0.0)
    
    return 0.0


def main():
    """Run inference on all difficulties."""
    print("=" * 50)
    print("SQL Debug Environment - Inference")
    print("=" * 50)
    
    # Check health
    print("\n[1/4] Checking environment health...")
    if not check_health():
        print(f"ERROR: Cannot connect to {API_BASE_URL}")
        print("Make sure the environment is running.")
        sys.exit(1)
    print("OK - Environment is running")
    
    scores = {}
    
    # Run easy
    print("\n[2/4] Running easy task...")
    try:
        scores["easy"] = run_episode("easy")
        print(f"Easy score: {scores['easy']}")
    except Exception as e:
        print(f"Easy failed: {e}")
        scores["easy"] = 0.0
    
    # Run medium
    print("\n[3/4] Running medium task...")
    try:
        scores["medium"] = run_episode("medium")
        print(f"Medium score: {scores['medium']}")
    except Exception as e:
        print(f"Medium failed: {e}")
        scores["medium"] = 0.0
    
    # Run hard
    print("\n[4/4] Running hard task...")
    try:
        scores["hard"] = run_episode("hard")
        print(f"Hard score: {scores['hard']}")
    except Exception as e:
        print(f"Hard failed: {e}")
        scores["hard"] = 0.0
    
    # Output results
    print("\n" + "=" * 50)
    print("RESULTS:")
    print(json.dumps(scores, indent=2))
    print("=" * 50)


if __name__ == "__main__":
    main()
