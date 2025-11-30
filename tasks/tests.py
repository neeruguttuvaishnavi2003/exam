from django.test import TestCase
from .scoring import calculate_task_score, analyze_tasks, detect_cycles

class ScoringTests(TestCase):
    def test_basic_scoring(self):
        tasks = [
            {"id":"t1","title":"A","due_date":None,"importance":5,"estimated_hours":1,"dependencies":[]},
            {"id":"t2","title":"B","due_date":"1990-01-01","importance":3,"estimated_hours":4,"dependencies":[]},
        ]
        scored = analyze_tasks(tasks)
        self.assertTrue(scored[0]['score'] >= scored[1]['score'])

    def test_cycle_detection(self):
        tasks = [
            {"id":"a","dependencies":["b"]},
            {"id":"b","dependencies":["c"]},
            {"id":"c","dependencies":["a"]},
        ]
        cycles = detect_cycles(tasks)
        self.assertSetEqual(set(['a','b','c']), cycles)
