"""
Question Engine: Generates adaptive interview questions based on resume, JD,
and current interview state. Supports dynamic difficulty adjustment.
"""

import random
from typing import List, Dict, Tuple, Optional
from .models import (
    InterviewQuestion, QuestionType, DifficultyLevel,
    ResumeData, JobDescription
)


# ──────────────────────────────────────────────────────────────
# Pre-built question templates organized by skill → difficulty
# ──────────────────────────────────────────────────────────────

QUESTION_TEMPLATES: Dict[str, Dict[str, List[Dict]]] = {
    "python": {
        "easy": [
            {"text": "What are the key differences between a list and a tuple in Python?",
             "type": "technical", "keywords": ["mutable", "immutable", "list", "tuple", "performance"]},
            {"text": "Explain the difference between `==` and `is` in Python.",
             "type": "conceptual", "keywords": ["equality", "identity", "object", "reference", "value"]},
        ],
        "medium": [
            {"text": "Explain Python's GIL and how it affects multi-threaded programs.",
             "type": "technical", "keywords": ["GIL", "thread", "concurrency", "lock", "CPU-bound", "I/O-bound"]},
            {"text": "How do decorators work in Python? Give a practical example.",
             "type": "technical", "keywords": ["decorator", "wrapper", "function", "closure", "@"]},
        ],
        "hard": [
            {"text": "Design a custom metaclass that enforces all methods in a class to have type hints. Explain the implementation.",
             "type": "scenario", "keywords": ["metaclass", "__new__", "type hints", "annotations", "inspect"]},
            {"text": "Explain how Python's memory management works, including reference counting and garbage collection cycles.",
             "type": "technical", "keywords": ["reference counting", "garbage collection", "gc", "cycle", "memory", "weakref"]},
        ],
    },
    "java": {
        "easy": [
            {"text": "What is the difference between an abstract class and an interface in Java?",
             "type": "conceptual", "keywords": ["abstract", "interface", "inheritance", "implement", "extend"]},
            {"text": "Explain the concept of method overloading vs method overriding.",
             "type": "conceptual", "keywords": ["overloading", "overriding", "polymorphism", "compile-time", "runtime"]},
        ],
        "medium": [
            {"text": "Explain Java's garbage collection mechanisms and when you would tune GC parameters.",
             "type": "technical", "keywords": ["garbage collection", "heap", "GC roots", "G1", "CMS", "tuning"]},
            {"text": "How does the Java Memory Model handle visibility and ordering of shared variables?",
             "type": "technical", "keywords": ["volatile", "synchronized", "happens-before", "memory model", "visibility"]},
        ],
        "hard": [
            {"text": "Design a thread-safe singleton pattern that is lazy-loaded and handles serialization. Discuss trade-offs.",
             "type": "scenario", "keywords": ["singleton", "thread-safe", "double-checked locking", "enum", "serialization", "volatile"]},
            {"text": "Explain how the JVM class loading mechanism works and how you would implement a custom class loader.",
             "type": "technical", "keywords": ["classloader", "delegation", "bootstrap", "application", "custom", "bytecode"]},
        ],
    },
    "javascript": {
        "easy": [
            {"text": "What is the difference between `var`, `let`, and `const` in JavaScript?",
             "type": "technical", "keywords": ["var", "let", "const", "scope", "hoisting", "block"]},
            {"text": "Explain what closures are in JavaScript with an example.",
             "type": "conceptual", "keywords": ["closure", "scope", "function", "lexical", "variable"]},
        ],
        "medium": [
            {"text": "Explain the event loop in JavaScript and how it handles asynchronous operations.",
             "type": "technical", "keywords": ["event loop", "call stack", "callback queue", "microtask", "async", "promise"]},
            {"text": "What are Promises and how do async/await improve upon callback-based patterns?",
             "type": "technical", "keywords": ["promise", "async", "await", "callback", "then", "catch", "resolve"]},
        ],
        "hard": [
            {"text": "Implement a custom Promise.allSettled polyfill and explain the difference from Promise.all.",
             "type": "scenario", "keywords": ["allSettled", "promise", "polyfill", "fulfilled", "rejected", "status"]},
            {"text": "Explain the Proxy and Reflect APIs in JavaScript. Design a reactive data binding system using them.",
             "type": "scenario", "keywords": ["proxy", "reflect", "trap", "handler", "reactive", "binding", "observation"]},
        ],
    },
    "react": {
        "easy": [
            {"text": "What is the virtual DOM and how does React use it to update the UI efficiently?",
             "type": "conceptual", "keywords": ["virtual DOM", "reconciliation", "diff", "render", "performance"]},
            {"text": "Explain the difference between state and props in React.",
             "type": "conceptual", "keywords": ["state", "props", "component", "data flow", "unidirectional"]},
        ],
        "medium": [
            {"text": "What are React hooks? Explain useEffect, useMemo, and useCallback with practical use cases.",
             "type": "technical", "keywords": ["hooks", "useEffect", "useMemo", "useCallback", "dependency", "memoization"]},
            {"text": "How would you optimize a React application that is rendering slowly?",
             "type": "scenario", "keywords": ["memo", "useMemo", "useCallback", "virtualization", "lazy", "profiler", "code splitting"]},
        ],
        "hard": [
            {"text": "Design a state management solution for a complex React app without using Redux. Explain architecture decisions.",
             "type": "scenario", "keywords": ["context", "useReducer", "state machine", "zustand", "architecture", "scalability"]},
            {"text": "Explain React's fiber architecture and how concurrent mode changes rendering behavior.",
             "type": "technical", "keywords": ["fiber", "concurrent", "suspense", "priority", "time slicing", "interruptible"]},
        ],
    },
    "data structures": {
        "easy": [
            {"text": "Explain the difference between an array and a linked list. When would you use each?",
             "type": "conceptual", "keywords": ["array", "linked list", "access", "insertion", "memory", "contiguous"]},
            {"text": "What is a hash table and how does it handle collisions?",
             "type": "conceptual", "keywords": ["hash", "collision", "chaining", "probing", "bucket", "O(1)"]},
        ],
        "medium": [
            {"text": "Explain how a balanced BST (e.g., AVL or Red-Black tree) maintains balance. What are the time complexities?",
             "type": "technical", "keywords": ["BST", "balanced", "rotation", "AVL", "red-black", "O(log n)"]},
            {"text": "Describe a scenario where you would use a trie data structure. What are its advantages?",
             "type": "scenario", "keywords": ["trie", "prefix", "autocomplete", "search", "string", "space"]},
        ],
        "hard": [
            {"text": "Design a data structure that supports insert, delete, getRandom, and getMin all in O(1) time.",
             "type": "scenario", "keywords": ["hash map", "array", "stack", "O(1)", "min stack", "random"]},
            {"text": "Explain skip lists and compare them with balanced BSTs. When would you prefer one over the other?",
             "type": "technical", "keywords": ["skip list", "probabilistic", "level", "O(log n)", "concurrent", "BST"]},
        ],
    },
    "algorithms": {
        "easy": [
            {"text": "What is the difference between BFS and DFS? Give use cases for each.",
             "type": "conceptual", "keywords": ["BFS", "DFS", "queue", "stack", "traversal", "shortest path", "graph"]},
            {"text": "Explain Big O notation and what O(n log n) means in practice.",
             "type": "conceptual", "keywords": ["Big O", "time complexity", "n log n", "growth rate", "analysis"]},
        ],
        "medium": [
            {"text": "Explain dynamic programming. Walk through solving the 0/1 knapsack problem.",
             "type": "technical", "keywords": ["dynamic programming", "memoization", "tabulation", "knapsack", "subproblem", "optimal"]},
            {"text": "How does Dijkstra's algorithm work and what are its limitations?",
             "type": "technical", "keywords": ["Dijkstra", "shortest path", "greedy", "priority queue", "negative weights", "relaxation"]},
        ],
        "hard": [
            {"text": "Design an algorithm to find the longest palindromic substring. Analyze time and space complexity.",
             "type": "scenario", "keywords": ["palindrome", "Manacher", "expand around center", "dynamic programming", "O(n)", "substring"]},
            {"text": "Explain the A* search algorithm. How does the heuristic function affect correctness and performance?",
             "type": "technical", "keywords": ["A*", "heuristic", "admissible", "consistent", "f(n)", "g(n)", "h(n)", "optimal"]},
        ],
    },
    "system design": {
        "easy": [
            {"text": "What is the difference between horizontal and vertical scaling?",
             "type": "conceptual", "keywords": ["horizontal", "vertical", "scale out", "scale up", "load balancer", "sharding"]},
            {"text": "Explain what a REST API is and its key principles.",
             "type": "conceptual", "keywords": ["REST", "stateless", "HTTP", "resource", "endpoint", "CRUD"]},
        ],
        "medium": [
            {"text": "Design a URL shortener service. What are the key components and how do you handle collisions?",
             "type": "scenario", "keywords": ["URL shortener", "hash", "base62", "database", "redirect", "collision", "cache"]},
            {"text": "Explain caching strategies (write-through, write-behind, cache-aside) and when to use each.",
             "type": "technical", "keywords": ["cache", "write-through", "write-behind", "cache-aside", "TTL", "invalidation", "Redis"]},
        ],
        "hard": [
            {"text": "Design a real-time chat application that supports 10 million concurrent users. Discuss architecture decisions.",
             "type": "scenario", "keywords": ["WebSocket", "message queue", "sharding", "pub/sub", "horizontal scaling", "consistency", "partition"]},
            {"text": "How would you design a distributed rate limiter? Discuss trade-offs between accuracy and performance.",
             "type": "scenario", "keywords": ["rate limiter", "token bucket", "sliding window", "distributed", "Redis", "consistency", "race condition"]},
        ],
    },
    "sql": {
        "easy": [
            {"text": "What is the difference between INNER JOIN, LEFT JOIN, and RIGHT JOIN?",
             "type": "conceptual", "keywords": ["inner join", "left join", "right join", "outer", "null", "match"]},
        ],
        "medium": [
            {"text": "Explain database indexing. How do B-tree indexes work and when should you avoid them?",
             "type": "technical", "keywords": ["index", "B-tree", "query optimization", "write overhead", "cardinality", "scan"]},
        ],
        "hard": [
            {"text": "Design the schema for an e-commerce platform supporting products, orders, users, and reviews with optimized queries.",
             "type": "scenario", "keywords": ["normalization", "denormalization", "foreign key", "index", "partitioning", "query plan"]},
        ],
    },
    "docker": {
        "easy": [
            {"text": "What is Docker and how does it differ from virtual machines?",
             "type": "conceptual", "keywords": ["container", "image", "lightweight", "VM", "isolation", "kernel"]},
        ],
        "medium": [
            {"text": "Explain Docker Compose and multi-stage builds. When would you use each?",
             "type": "technical", "keywords": ["compose", "multi-stage", "layer", "optimization", "service", "network"]},
        ],
        "hard": [
            {"text": "Design a CI/CD pipeline using Docker containers that supports blue-green deployments.",
             "type": "scenario", "keywords": ["CI/CD", "blue-green", "rolling", "registry", "orchestration", "rollback"]},
        ],
    },
    "machine learning": {
        "easy": [
            {"text": "What is the difference between supervised and unsupervised learning? Give examples.",
             "type": "conceptual", "keywords": ["supervised", "unsupervised", "classification", "clustering", "label", "regression"]},
        ],
        "medium": [
            {"text": "Explain the bias-variance tradeoff and how regularization helps.",
             "type": "technical", "keywords": ["bias", "variance", "overfitting", "underfitting", "regularization", "L1", "L2"]},
        ],
        "hard": [
            {"text": "Design an ML pipeline for a fraud detection system handling 1M transactions/day with concept drift.",
             "type": "scenario", "keywords": ["pipeline", "feature engineering", "drift", "retraining", "imbalanced", "precision", "recall"]},
        ],
    },
    "behavioral": {
        "easy": [
            {"text": "Tell me about a time you had to learn a new technology quickly. How did you approach it?",
             "type": "behavioral", "keywords": ["learn", "approach", "challenge", "resource", "practice", "outcome"]},
        ],
        "medium": [
            {"text": "Describe a situation where you disagreed with a team member. How did you resolve it?",
             "type": "behavioral", "keywords": ["conflict", "communication", "compromise", "resolution", "team", "perspective"]},
        ],
        "hard": [
            {"text": "Tell me about a project that failed. What was your role and what did you learn from the failure?",
             "type": "behavioral", "keywords": ["failure", "lesson", "responsibility", "improvement", "reflection", "resilience"]},
        ],
    },
    "general": {
        "easy": [
            {"text": "What is version control and why is it important for software development?",
             "type": "conceptual", "keywords": ["git", "version control", "branch", "merge", "collaboration", "history"]},
        ],
        "medium": [
            {"text": "Explain the SOLID principles and give an example of one you've applied.",
             "type": "conceptual", "keywords": ["SOLID", "single responsibility", "open-closed", "liskov", "interface segregation", "dependency"]},
        ],
        "hard": [
            {"text": "How would you approach debugging a production issue that only appears under heavy load?",
             "type": "scenario", "keywords": ["debugging", "profiling", "logging", "monitoring", "load testing", "reproduce", "metrics"]},
        ],
    },
}


def _map_question_type(type_str: str) -> QuestionType:
    """Map string question type to enum."""
    mapping = {
        "technical": QuestionType.TECHNICAL,
        "conceptual": QuestionType.CONCEPTUAL,
        "behavioral": QuestionType.BEHAVIORAL,
        "scenario": QuestionType.SCENARIO,
    }
    return mapping.get(type_str, QuestionType.TECHNICAL)


def get_matching_skills(resume: ResumeData, jd: JobDescription) -> List[str]:
    """Find skills that appear in both resume and JD, plus JD-only skills."""
    resume_skills = set(s.lower() for s in resume.skills)
    jd_skills = set(s.lower() for s in jd.required_skills)

    # Priority: skills in both, then JD-only, then resume-only
    matched = list(resume_skills & jd_skills)
    jd_only = list(jd_skills - resume_skills)
    resume_only = list(resume_skills - jd_skills)

    all_relevant = matched + jd_only + resume_only

    # Always include behavioral and general
    if "behavioral" not in all_relevant:
        all_relevant.append("behavioral")
    if "general" not in all_relevant:
        all_relevant.append("general")

    # Filter to skills we have questions for
    available = [s for s in all_relevant if s in QUESTION_TEMPLATES]
    if not available:
        available = ["general", "behavioral"]

    return available


def generate_questions(
    resume: ResumeData,
    jd: JobDescription,
    difficulty: DifficultyLevel,
    num_questions: int = 3,
    asked_ids: Optional[set] = None,
) -> List[InterviewQuestion]:
    """
    Generate interview questions based on resume, JD, and current difficulty.
    Ensures variety in question types and skill areas.
    """
    asked_ids = asked_ids or set()
    skills = get_matching_skills(resume, jd)
    questions = []
    question_id_counter = max(asked_ids, default=0) + 1 if asked_ids else 1

    # Time allocation based on difficulty
    time_map = {
        DifficultyLevel.EASY: 90,
        DifficultyLevel.MEDIUM: 120,
        DifficultyLevel.HARD: 150,
    }
    allocated_time = time_map[difficulty]

    # Collect candidate questions from all matching skills
    candidates = []
    for skill in skills:
        if skill not in QUESTION_TEMPLATES:
            continue
        templates = QUESTION_TEMPLATES[skill].get(difficulty.value, [])
        for tmpl in templates:
            candidates.append((skill, tmpl))

    # Shuffle for variety
    random.shuffle(candidates)

    # Select questions ensuring skill variety
    seen_skills = set()
    # First pass: one question per skill
    for skill, tmpl in candidates:
        if len(questions) >= num_questions:
            break
        if skill in seen_skills:
            continue
        q = InterviewQuestion(
            id=question_id_counter,
            text=tmpl["text"],
            question_type=_map_question_type(tmpl["type"]),
            difficulty=difficulty,
            skill_area=skill,
            allocated_seconds=allocated_time,
            expected_keywords=tmpl.get("keywords", []),
        )
        questions.append(q)
        seen_skills.add(skill)
        question_id_counter += 1

    # Second pass: fill remaining slots
    for skill, tmpl in candidates:
        if len(questions) >= num_questions:
            break
        # Avoid exact duplicates
        if any(q.text == tmpl["text"] for q in questions):
            continue
        q = InterviewQuestion(
            id=question_id_counter,
            text=tmpl["text"],
            question_type=_map_question_type(tmpl["type"]),
            difficulty=difficulty,
            skill_area=skill,
            allocated_seconds=allocated_time,
            expected_keywords=tmpl.get("keywords", []),
        )
        questions.append(q)
        question_id_counter += 1

    return questions


def adjust_difficulty(
    current: DifficultyLevel,
    consecutive_strong: int,
    consecutive_weak: int,
) -> DifficultyLevel:
    """
    Adjust interview difficulty based on consecutive performance.

    Rules:
    - 2+ consecutive strong scores (≥0.75) → increase difficulty
    - 2+ consecutive weak scores (<0.45) → decrease difficulty
    - Otherwise: maintain current difficulty
    """
    if consecutive_strong >= 2:
        if current == DifficultyLevel.EASY:
            return DifficultyLevel.MEDIUM
        elif current == DifficultyLevel.MEDIUM:
            return DifficultyLevel.HARD
    elif consecutive_weak >= 2:
        if current == DifficultyLevel.HARD:
            return DifficultyLevel.MEDIUM
        elif current == DifficultyLevel.MEDIUM:
            return DifficultyLevel.EASY
    return current
