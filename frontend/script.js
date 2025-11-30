async function analyzeTasks() {
  const input = document.getElementById('taskInput').value;
  let tasks;
  try {
    tasks = JSON.parse(input);
    if (!Array.isArray(tasks)) throw "Input must be a JSON array";
  } catch (e) {
    alert("Invalid JSON input: " + e);
    return;
  }

  document.getElementById('results').innerText = "Analyzing...";

  try {
    const resp = await fetch('/api/tasks/analyze/', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify(tasks)
    });
    if (!resp.ok) throw await resp.json();
    const sorted = await resp.json();
    displayResults(sorted);
  } catch (err) {
    console.error(err);
    document.getElementById('results').innerText = 'Error analyzing tasks. Check console.';
  }
}

function displayResults(tasks) {
  const root = document.getElementById('results');
  root.innerHTML = '';
  if (!tasks || tasks.length === 0) { root.innerText = 'No tasks returned'; return; }

  tasks.forEach(t => {
    const card = document.createElement('div');
    card.className = 'task-card';
    let cls = 'low';
    if (t.score >= 120) cls = 'high';
    else if (t.score >= 60) cls = 'medium';
    card.classList.add(cls);

    card.innerHTML = `<strong>${t.title}</strong> <span class="small">score: ${t.score}</span>
      <div class="small">${t.explanation || ''}</div>
      <div class="small">Due: ${t.due_date || '—'} | Effort: ${t.estimated_hours || '—'}h | Importance: ${t.importance || '—'}</div>
      ${t.in_cycle ? '<div class="small" style="color:#c0392b">⚠ Circular dependency detected</div>' : ''}
    `;
    root.appendChild(card);
  });
}

document.getElementById('analyzeBtn').addEventListener('click', analyzeTasks);
