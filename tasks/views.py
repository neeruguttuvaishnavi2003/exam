from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .scoring import analyze_tasks
from datetime import date

@api_view(['POST'])
def analyze(request):
    """
    POST /api/tasks/analyze/
    Body: JSON array of tasks
    Returns: tasks with 'score', 'explanation', 'in_cycle'
    """
    tasks = request.data
    if not isinstance(tasks, list):
        return Response({"error": "Expected a list of tasks"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        scored = analyze_tasks(tasks)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    return Response(scored)

@api_view(['GET'])
def suggest(request):
    """
    GET /api/tasks/suggest/
    Returns top 3 tasks for today with short text explanation
    """
    # For minimalism, accept optional ?tasks= JSON in body (in real app, would query DB)
    tasks = request.query_params.get('tasks')
    if tasks:
        # Not implementing parsing here; prefer POST analyze
        return Response({"error":"Use /analyze/ POST to send tasks for suggestion"}, status=status.HTTP_400_BAD_REQUEST)
    # If you have DB tasks you could fetch them here; for assignment we expect frontend to POST analyze and then use top 3.
    return Response({"message":"Call POST /api/tasks/analyze/ to get scored tasks and then pick top 3."})
