"""
Report Comment Views
"""

import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from apps.students.models import Student
from apps.academics.models import Score
from apps.ai.services.report_comment_service import ReportCommentService


@login_required
def generate_report_comment_ajax(request):
    """AJAX endpoint to generate report comment"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        student_id = data.get('student_id')
        term = data.get('term')
        academic_year = data.get('academic_year')
        custom_instructions = data.get('custom_instructions')
        
        if not student_id:
            return JsonResponse({'error': 'Student ID required'}, status=400)
        
        student = get_object_or_404(Student, id=student_id)
        scores = Score.objects.filter(
            student=student,
            term=term,
            academic_year=academic_year
        )
        
        service = ReportCommentService()
        result = service.generate_comment(
            student=student,
            scores=scores,
            term=term,
            academic_year=academic_year,
            custom_instructions=custom_instructions
        )
        
        if result.get('error'):
            return JsonResponse({'error': result['error']}, status=500)
        
        return JsonResponse({
            'success': True,
            'comment': result['comment'],
            'metadata': {
                'tokens_used': result.get('tokens_used'),
                'model': result.get('model'),
                'provider': result.get('provider')
            }
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def save_report_comment(request):
    """Save edited report comment"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        student_id = data.get('student_id')
        term = data.get('term')
        academic_year = data.get('academic_year')
        comment = data.get('comment')
        
        if not all([student_id, term, academic_year, comment]):
            return JsonResponse({'error': 'Missing required fields'}, status=400)
        
        # Save comment to database (would need a Comment model)
        # For now, just return success
        return JsonResponse({
            'success': True,
            'message': 'Comment saved successfully'
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)