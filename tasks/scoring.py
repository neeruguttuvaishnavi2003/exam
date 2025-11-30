from datetime import date, datetime
from collections import defaultdict, deque

# Configurable weights (tune these in README)
WEIGHTS = {
    'urgency_overdue': 120,
    'urgency_soon': 60,   # <= 3 days
    'urgency_normal': 0,
    'importance': 6,      # multiply importance (1-10) * importance weight
    'quick_win': 12,      # estimated_hours < 2
    'effort_penalty_per_hour': 1.5,  # subtract per hour for heavy tasks
    'dependency_boost': 8, # for tasks that block others
}

def parse_date(d):
    if d is None:
        return None
    if isinstance(d, str):
        return datetime.strptime(d, "%Y-%m-%d").date()
    if isinstance(d, date):
        return d
    return None

def detect_cycles(tasks):
    """
    tasks: list of dicts with 'id' and 'dependencies'
    Returns set of task ids that are in cycles
    """
    adj = defaultdict(list)
    ids = set()
    for t in tasks:
        tid = t.get("id")
        ids.add(tid)
        for d in t.get("dependencies", []):
            adj[tid].append(d)

    visited = {}
    in_cycle = set()

    def dfs(u, stack):
        if u in visited:
            return visited[u]
        visited[u] = False
        stack.add(u)
        for v in adj.get(u, []):
            if v not in ids:
                continue
            if v not in visited:
                if dfs(v, stack):
                    in_cycle.add(u)
            elif v in stack:
                # found cycle
                in_cycle.add(u)
                in_cycle.add(v)
        stack.remove(u)
        visited[u] = True
        return visited[u]

    for node in ids:
        if node not in visited:
            dfs(node, set())
    return in_cycle

def calculate_task_score(task, tasks_by_id=None, cycle_ids=None):
    """
    task: dict with fields: id, title, due_date (YYYY-MM-DD), importance, estimated_hours, dependencies
    tasks_by_id: optional dict of all tasks by id to compute dependency influence
    cycle_ids: set of ids in cycles (so we can mark them)
    returns: dict containing original task fields + 'score' and 'explanation'
    """
    score = 0
    explanation = []

    today = date.today()
    due_date = parse_date(task.get('due_date'))
    importance = int(task.get('importance') or 5)
    estimated_hours = int(task.get('estimated_hours') or 1)
    deps = task.get('dependencies') or []

    # Urgency
    if due_date:
        days_until_due = (due_date - today).days
        if days_until_due < 0:
            score += WEIGHTS['urgency_overdue']
            explanation.append(f"Overdue by {-days_until_due} days (+{WEIGHTS['urgency_overdue']})")
        elif days_until_due <= 3:
            score += WEIGHTS['urgency_soon']
            explanation.append(f"Due in {days_until_due} days (+{WEIGHTS['urgency_soon']})")
        else:
            explanation.append(f"Due in {days_until_due} days (+0)")
    else:
        # No due date => neutral
        explanation.append("No due date (+0)")

    # Importance
    imp_points = importance * WEIGHTS['importance']
    score += imp_points
    explanation.append(f"Importance {importance} (+{imp_points})")

    # Effort / Quick wins
    if estimated_hours < 2:
        score += WEIGHTS['quick_win']
        explanation.append(f"Quick win: {estimated_hours}h (+{WEIGHTS['quick_win']})")
    else:
        penalty = estimated_hours * WEIGHTS['effort_penalty_per_hour']
        score -= penalty
        explanation.append(f"High effort: {estimated_hours}h (−{penalty})")

    # Dependencies: count how many tasks depend on this one (blocking others)
    if tasks_by_id is not None:
        dependents = sum(1 for t in tasks_by_id.values() if task.get('id') in (t.get('dependencies') or []))
        if dependents > 0:
            boost = dependents * WEIGHTS['dependency_boost']
            score += boost
            explanation.append(f"Blocks {dependents} task(s) (+{boost})")
    else:
        if deps:
            explanation.append(f"Has {len(deps)} dependencies (info)")

    # Cycle penalty / flag
    cycled = False
    if cycle_ids and task.get('id') in cycle_ids:
        cycled = True
        explanation.append("In circular dependency (flagged)")

    # Make score numeric and round for readability
    score = round(float(score), 2)
    return {
        **task,
        "score": score,
        "explanation": "; ".join(explanation),
        "in_cycle": cycled
    }

def analyze_tasks(tasks_list):
    """
    Input: list of task dicts
    Returns: list of scored tasks sorted by score desc
    """
    # Normalize IDs (ensure each has id)
    tasks = []
    for idx, t in enumerate(tasks_list):
        tcopy = dict(t)
        if 'id' not in tcopy:
            tcopy['id'] = tcopy.get('title', f"task_{idx}") + f"_{idx}"
        tasks.append(tcopy)

    tasks_by_id = {t['id']: t for t in tasks}
    cycle_ids = detect_cycles(tasks)

    scored = [calculate_task_score(t, tasks_by_id=tasks_by_id, cycle_ids=cycle_ids) for t in tasks]
    scored_sorted = sorted(scored, key=lambda x: x['score'], reverse=True)
    return scored_sorted
