"""
Parent AI Assistant Views
"""

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
import json
import logging

from apps.students.models import Student, Guardian
from apps.chatbot.models import ParentConversation, ParentMessage
from apps.chatbot.services.parent_assistant import ParentAssistant

logger = logging.getLogger(__name__)


@login_required
def parent_assistant(request):
    """
    Parent AI Assistant interface
    """
    # Get the parent/guardian
    # For simplicity, if user is staff, they can select any student
    if request.user.is_staff:
        guardian_id = request.GET.get('guardian_id')
        student_id = request.GET.get('student_id')
        
        if guardian_id and student_id:
            guardian = get_object_or_404(Guardian, id=guardian_id)
            student = get_object_or_404(Student, id=student_id)
        else:
            # Show selection page
            guardians = Guardian.objects.all()
            return render(request, 'parent/select_student.html', {
                'guardians': guardians,
                'is_staff': True
            })
    else:
        # For non-staff, find guardian linked to user
        # This is simplified - in production, you'd have proper user-guardian linking
        guardian = Guardian.objects.first()  # Demo: use first guardian
        student = Student.objects.filter(guardian=guardian).first()
        
        if not student:
            messages.warning(request, "No student found for this guardian.")
            return render(request, 'parent/assistant.html', {
                'error': 'No student found'
            })
    
    # Get conversation history
    conversations = ParentConversation.objects.filter(
        guardian=guardian,
        student=student
    ).order_by('-updated_at')
    
    # If no conversation exists, create one
    if not conversations.exists():
        conversation = ParentConversation.objects.create(
            guardian=guardian,
            student=student,
            title=f"Parent - {student.full_name()}"
        )
    else:
        conversation = conversations.first()
    
    context = {
        'guardian': guardian,
        'student': student,
        'conversation': conversation,
        'conversations': conversations,
        'is_staff': request.user.is_staff,
    }
    
    return render(request, 'parent/assistant.html', context)


@login_required
def parent_send_message(request):
    """
    API endpoint for parent to send a message
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        message = data.get('message')
        guardian_id = data.get('guardian_id')
        student_id = data.get('student_id')
        conversation_id = data.get('conversation_id')
        
        if not message:
            return JsonResponse({'error': 'Message is required'}, status=400)
        
        # Get guardian and student
        guardian = get_object_or_404(Guardian, id=guardian_id)
        student = get_object_or_404(Student, id=student_id)
        
        # Get or create conversation
        if conversation_id:
            conversation = get_object_or_404(ParentConversation, id=conversation_id)
        else:
            conversation = ParentConversation.objects.create(
                guardian=guardian,
                student=student,
                title=f"Parent - {student.full_name()}"
            )
        
        # Save parent message
        ParentMessage.objects.create(
            conversation=conversation,
            role='parent',
            content=message
        )
        
        # Process with AI
        assistant = ParentAssistant(guardian, student)
        result = assistant.process_query(message)
        
        # Save assistant response
        ParentMessage.objects.create(
            conversation=conversation,
            role='assistant',
            content=result['response'],
            metadata=result.get('data', {})
        )
        
        return JsonResponse({
            'success': True,
            'response': result['response'],
            'conversation_id': conversation.id,
            'query_type': result.get('query_type'),
            'data': result.get('data')
        })
        
    except Exception as e:
        logger.error(f"Error in parent_send_message: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def parent_conversations(request):
    """
    Get list of parent conversations
    """
    try:
        guardian_id = request.GET.get('guardian_id')
        student_id = request.GET.get('student_id')
        
        conversations = ParentConversation.objects.filter(
            guardian_id=guardian_id,
            student_id=student_id
        ).order_by('-updated_at')
        
        data = []
        for conv in conversations:
            messages = conv.messages.all()
            last_message = messages.last()
            
            data.append({
                'id': conv.id,
                'title': conv.title,
                'created_at': conv.created_at.isoformat(),
                'updated_at': conv.updated_at.isoformat(),
                'message_count': messages.count(),
                'last_message': last_message.content[:100] if last_message else None
            })
        
        return JsonResponse({
            'success': True,
            'conversations': data
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def parent_conversation_detail(request, conversation_id):
    """
    Get conversation detail
    """
    try:
        conversation = get_object_or_404(ParentConversation, id=conversation_id)
        messages = conversation.messages.all().order_by('created_at')
        
        data = []
        for msg in messages:
            data.append({
                'id': msg.id,
                'role': msg.role,
                'content': msg.content,
                'created_at': msg.created_at.isoformat(),
            })
        
        return JsonResponse({
            'success': True,
            'conversation': {
                'id': conversation.id,
                'title': conversation.title,
                'messages': data
            }
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def student_details(request):
    """
    Get student details for parent
    """
    try:
        student_id = request.GET.get('student_id')
        student = get_object_or_404(Student, id=student_id)
        
        return JsonResponse({
            'success': True,
            'student': {
                'id': student.id,
                'name': student.full_name(),
                'admission_number': student.admission_number,
                'class': str(student.current_class),
                'guardian': student.guardian.full_name() if student.guardian else None
            }
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)