"""
Exam Generation Views
"""

import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from apps.ai.services.exam_service import ExamService


@login_required
def generate_exam_ajax(request):
    """AJAX endpoint to generate exam"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        
        required_fields = ['subject', 'class_name', 'term', 'duration', 'total_marks']
        for field in required_fields:
            if not data.get(field):
                return JsonResponse({'error': f'{field} is required'}, status=400)
        
        service = ExamService()
        result = service.generate_exam(
            subject=data['subject'],
            class_name=data['class_name'],
            term=int(data['term']),
            academic_year=data.get('academic_year', '2024/2025'),
            duration=int(data['duration']),
            total_marks=int(data['total_marks']),
            topics=data.get('topics', []),
            mcq_count=int(data.get('mcq_count', 20)),
            theory_count=int(data.get('theory_count', 5)),
            custom_instructions=data.get('custom_instructions')
        )
        
        if result.get('error'):
            return JsonResponse({'error': result['error']}, status=500)
        
        return JsonResponse({
            'success': True,
            'exam': result['exam'],
            'raw_text': result['raw_text'],
            'metadata': {
                'tokens_used': result.get('tokens_used'),
                'model': result.get('model'),
                'provider': result.get('provider')
            }
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def generate_mcq_ajax(request):
    """AJAX endpoint to generate MCQ questions"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        
        if not all([data.get('subject'), data.get('class_name'), data.get('count')]):
            return JsonResponse({'error': 'Missing required fields'}, status=400)
        
        service = ExamService()
        result = service.generate_mcq_only(
            subject=data['subject'],
            class_name=data['class_name'],
            count=int(data['count']),
            topics=data.get('topics', [])
        )
        
        if result.get('error'):
            return JsonResponse({'error': result['error']}, status=500)
        
        return JsonResponse({
            'success': True,
            'questions': result['questions'],
            'metadata': {
                'tokens_used': result.get('tokens_used'),
                'model': result.get('model'),
                'provider': result.get('provider')
            }
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def generate_theory_ajax(request):
    """AJAX endpoint to generate theory questions"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        
        if not all([data.get('subject'), data.get('class_name'), data.get('count')]):
            return JsonResponse({'error': 'Missing required fields'}, status=400)
        
        service = ExamService()
        result = service.generate_theory_only(
            subject=data['subject'],
            class_name=data['class_name'],
            count=int(data['count']),
            topics=data.get('topics', []),
            total_marks=int(data.get('total_marks', 50))
        )
        
        if result.get('error'):
            return JsonResponse({'error': result['error']}, status=500)
        
        return JsonResponse({
            'success': True,
            'questions': result['questions'],
            'metadata': {
                'tokens_used': result.get('tokens_used'),
                'model': result.get('model'),
                'provider': result.get('provider')
            }
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)