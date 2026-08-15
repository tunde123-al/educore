"""
Lesson Plan Views
"""

import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from apps.ai.services.lesson_plan_service import LessonPlanService


@login_required
def generate_lesson_plan_ajax(request):
    """AJAX endpoint to generate lesson plan"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        
        required_fields = ['subject', 'topic', 'class_name', 'week', 'duration']
        for field in required_fields:
            if not data.get(field):
                return JsonResponse({'error': f'{field} is required'}, status=400)
        
        service = LessonPlanService()
        result = service.generate_lesson_plan(
            subject=data['subject'],
            topic=data['topic'],
            class_name=data['class_name'],
            week=int(data['week']),
            duration=int(data['duration']),
            academic_year=data.get('academic_year', '2024/2025'),
            term=int(data.get('term', 1)),
            learning_objectives=data.get('learning_objectives'),
            prior_knowledge=data.get('prior_knowledge'),
            custom_instructions=data.get('custom_instructions')
        )
        
        if result.get('error'):
            return JsonResponse({'error': result['error']}, status=500)
        
        return JsonResponse({
            'success': True,
            'lesson_plan': result['lesson_plan'],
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
def download_lesson_plan_pdf(request):
    """Download lesson plan as PDF"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        lesson_plan = data.get('lesson_plan')
        metadata = data.get('metadata', {})
        
        if not lesson_plan:
            return JsonResponse({'error': 'Lesson plan data required'}, status=400)
        
        service = LessonPlanService()
        
        # Prepare lesson plan for PDF
        pdf_data = {
            'sections': lesson_plan,
            'metadata': metadata
        }
        
        return service.export_to_pdf(pdf_data)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)