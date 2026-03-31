"""
SQL Debug Environment - Task Definitions and SQL Fixtures
"""
from typing import List, Dict, Any
from server.models import TaskDifficulty, TaskDefinition


# Schema definitions for different difficulty levels
EASY_SCHEMA = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    total DECIMAL(10,2),
    status TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
"""

MEDIUM_SCHEMA = EASY_SCHEMA + """
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    price DECIMAL(10,2),
    category TEXT
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    price DECIMAL(10,2),
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);
"""

HARD_SCHEMA = MEDIUM_SCHEMA + """
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department_id INTEGER,
    manager_id INTEGER,
    salary DECIMAL(10,2)
);

CREATE TABLE departments (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    budget DECIMAL(15,2)
);

CREATE TABLE projects (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    department_id INTEGER,
    start_date DATE,
    end_date DATE,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);
"""

# Easy tasks - Syntax errors
EASY_TASKS = [
    {
        "task_id": "easy_1",
        "broken_query": "SELCT name, email FORM users WERE id = 1",
        "expected_query": "SELECT name, email FROM users WHERE id = 1",
        "error_message": "Syntax error: SELCT, FORM, WERE are invalid keywords",
        "error_type": "syntax",
        "explanation": "Fixed typos: SELCT->SELECT, FORM->FROM, WERE->WHERE",
        "hint": "Check for SQL keyword typos"
    },
    {
        "task_id": "easy_2",
        "broken_query": "SELECT name email FROM users",
        "expected_query": "SELECT name, email FROM users",
        "error_message": "Syntax error: missing comma between columns",
        "error_type": "syntax",
        "explanation": "Added comma between name and email",
        "hint": "Multiple columns need commas"
    },
    {
        "task_id": "easy_3",
        "broken_query": "SELECT * FORM users ODRER BY name",
        "expected_query": "SELECT * FROM users ORDER BY name",
        "error_message": "Syntax error: FORM, ODRER BY",
        "error_type": "syntax",
        "explanation": "Fixed: FORM->FROM, ODRER BY->ORDER BY",
        "hint": "Check ORDER BY syntax"
    },
    {
        "task_id": "easy_4",
        "broken_query": "INSERT INTO users (name email) VALUES ('John')",
        "expected_query": "INSERT INTO users (name, email) VALUES ('John', 'john@email.com')",
        "error_message": "Syntax error: missing comma, missing email value",
        "error_type": "syntax",
        "explanation": "Added comma between columns and email value",
        "hint": "INSERT syntax requires comma-separated columns"
    },
    {
        "task_id": "easy_5",
        "broken_query": "SELECT count name FORM users",
        "expected_query": "SELECT COUNT(name) FROM users",
        "error_message": "Syntax error: COUNT is a function",
        "error_type": "syntax",
        "explanation": "Added parentheses around name in COUNT function",
        "hint": "Aggregate functions need ()"
    }
]

# Medium tasks - Logic errors
MEDIUM_TASKS = [
    {
        "task_id": "medium_1",
        "broken_query": "SELECT u.name, COUNT(o.id) FROM users u JOIN orders o ON u.id = o.user_id WHERE o.total > 100 GROUP BY o.id",
        "expected_query": "SELECT u.name, COUNT(o.id) FROM users u JOIN orders o ON u.id = o.user_id WHERE o.total > 100 GROUP BY u.name",
        "error_message": "Logic error: GROUP BY should use u.name not o.id",
        "error_type": "logic",
        "explanation": "Fixed GROUP BY to use non-aggregated column u.name",
        "hint": "GROUP BY must include all non-aggregated columns"
    },
    {
        "task_id": "medium_2",
        "broken_query": "SELECT * FROM users u, orders o WHERE u.id = o.user_id AND o.status = 'pending'",
        "expected_query": "SELECT * FROM users u INNER JOIN orders o ON u.id = o.user_id WHERE o.status = 'pending'",
        "error_message": "Logic error: implicit comma join should be explicit INNER JOIN",
        "error_type": "logic",
        "explanation": "Changed comma join to explicit INNER JOIN with ON clause",
        "hint": "Use explicit JOIN syntax instead of comma-separated tables"
    },
    {
        "task_id": "medium_3",
        "broken_query": "SELECT name, MAX(salary) FROM employees",
        "expected_query": "SELECT name, MAX(salary) FROM employees GROUP BY name",
        "error_message": "Logic error: MAX requires GROUP BY when selecting non-aggregated column",
        "error_type": "logic",
        "explanation": "Added GROUP BY name to make query valid",
        "hint": "Non-aggregated columns need GROUP BY"
    },
    {
        "task_id": "medium_4",
        "broken_query": "SELECT COUNT(*) FROM orders WHERE id NOT IN (SELECT order_id FROM order_items)",
        "expected_query": "SELECT COUNT(*) FROM orders WHERE id NOT IN (SELECT DISTINCT order_id FROM order_items)",
        "error_message": "Logic error: subquery may have duplicates",
        "error_type": "logic",
        "explanation": "Added DISTINCT to subquery to handle potential duplicates",
        "hint": "Consider DISTINCT in subqueries with IN"
    },
    {
        "task_id": "medium_5",
        "broken_query": "SELECT name, price * 1.1 AS new_price FROM products WHERE category = 'Electronics' ORDER BY new_price",
        "expected_query": "SELECT name, price * 1.1 AS new_price FROM products WHERE category = 'Electronics' ORDER BY price * 1.1",
        "error_message": "Logic error: cannot ORDER BY alias in WHERE clause context",
        "error_type": "logic",
        "explanation": "Changed ORDER BY to use expression instead of alias",
        "hint": "ORDER BY cannot use column aliases defined in SELECT"
    }
]

# Hard tasks - Schema and optimization
HARD_TASKS = [
    {
        "task_id": "hard_1",
        "broken_query": "SELECT e.name, d.budget FROM employees e JOIN departments d ON e.department_id = d.id WHERE d.budget > 1000000",
        "expected_query": "SELECT e.name, d.budget FROM employees e INNER JOIN departments d ON e.department_id = d.id WHERE d.budget > 1000000",
        "error_message": "Schema/logic: missing explicit INNER JOIN keyword",
        "error_type": "schema",
        "explanation": "Added explicit INNER JOIN for clarity and potential optimization",
        "hint": "Use explicit JOIN for better query plan optimization"
    },
    {
        "task_id": "hard_2",
        "broken_query": "SELECT p.name, (SELECT COUNT(*) FROM order_items WHERE product_id = p.id) AS order_count FROM products p",
        "expected_query": "SELECT p.name, COUNT(oi.id) AS order_count FROM products p LEFT JOIN order_items oi ON p.id = oi.product_id GROUP BY p.id, p.name",
        "error_message": "Performance: correlated subquery is inefficient",
        "error_type": "performance",
        "explanation": "Replaced correlated subquery with LEFT JOIN and GROUP BY for better performance",
        "hint": "Replace correlated subqueries with JOINs for better performance"
    },
    {
        "task_id": "hard_3",
        "broken_query": "SELECT * FROM employees WHERE LOWER(name) = 'john'",
        "expected_query": "SELECT * FROM employees WHERE name = 'John' OR name = 'john'",
        "error_message": "Performance: using function on column prevents index use",
        "error_type": "performance",
        "explanation": "Removed LOWER() function, use case-insensitive comparison differently",
        "hint": "Functions on columns prevent index usage"
    },
    {
        "task_id": "hard_4",
        "broken_query": "SELECT name FROM departments WHERE id IN (SELECT department_id FROM employees GROUP BY department_id HAVING COUNT(*) > 5)",
        "expected_query": "SELECT d.name FROM departments d INNER JOIN (SELECT department_id FROM employees GROUP BY department_id HAVING COUNT(*) > 5) e ON d.id = e.department_id",
        "error_message": "Logic/Performance: IN subquery can be rewritten as JOIN",
        "error_type": "performance",
        "explanation": "Replaced IN subquery with INNER JOIN for better performance",
        "hint": "Consider JOIN instead of IN subquery"
    },
    {
        "task_id": "hard_5",
        "broken_query": "SELECT e.name, d.name FROM employees e CROSS JOIN departments d WHERE e.department_id = d.id",
        "expected_query": "SELECT e.name, d.name FROM employees e INNER JOIN departments d ON e.department_id = d.id",
        "error_message": "Logic: CROSS JOIN with WHERE is same as INNER JOIN",
        "error_type": "logic",
        "explanation": "Replaced CROSS JOIN with WHERE to explicit INNER JOIN with ON",
        "hint": "Use INNER JOIN ON instead of CROSS JOIN with WHERE"
    }
]


def get_tasks_for_difficulty(difficulty: TaskDifficulty) -> List[Dict[str, Any]]:
    """Get all tasks for a given difficulty level."""
    if difficulty == TaskDifficulty.EASY:
        return EASY_TASKS
    elif difficulty == TaskDifficulty.MEDIUM:
        return MEDIUM_TASKS
    elif difficulty == TaskDifficulty.HARD:
        return HARD_TASKS
    return []


def get_schema_for_difficulty(difficulty: TaskDifficulty) -> str:
    """Get schema for a given difficulty level."""
    if difficulty == TaskDifficulty.EASY:
        return EASY_SCHEMA
    elif difficulty == TaskDifficulty.MEDIUM:
        return MEDIUM_SCHEMA
    elif difficulty == TaskDifficulty.HARD:
        return HARD_SCHEMA
    return EASY_SCHEMA


def get_task_definitions() -> List[TaskDefinition]:
    """Get all task definitions."""
    return [
        TaskDefinition(
            name="Syntax Fixer",
            difficulty=TaskDifficulty.EASY,
            description="Fix SQL queries with clear syntax errors",
            max_steps=10,
            target_score=0.85,
            num_queries=5
        ),
        TaskDefinition(
            name="Logic Debugger",
            difficulty=TaskDifficulty.MEDIUM,
            description="Fix SQL with wrong JOIN conditions and aggregations",
            max_steps=15,
            target_score=0.75,
            num_queries=5
        ),
        TaskDefinition(
            name="Schema-Aware Optimizer",
            difficulty=TaskDifficulty.HARD,
            description="Fix multi-table queries with schema violations",
            max_steps=20,
            target_score=0.65,
            num_queries=5
        )
    ]
