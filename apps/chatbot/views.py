"""
Chatbot Views - API endpoints for the AI School Assistant
"""

import json
import logging
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib import messages

logger = logging.getLogger(__name__)


@login_required
def chatbot_page(request):
    """
    Main chatbot interface page
    """
    from .models import Conversation
    
    # Get user's conversations
    conversations = Conversation.objects.filter(user=request.user).order_by('-updated_at')
    
    context = {
        'conversations': conversations,
        'conversation_id': request.GET.get('conversation_id'),
    }
    
    return render(request, 'chatbot/index.html', context)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def send_message(request):
    """
    API endpoint to send a message to the chatbot
    """
    try:
        data = json.loads(request.body)
        message = data.get('message')
        conversation_id = data.get('conversation_id')
        
        if not message:
            return JsonResponse({'error': 'Message is required'}, status=400)
        
        # Import services here to avoid circular imports
        from .services.chatbot_service import ChatbotService
        
        # Process message
        service = ChatbotService(request.user, conversation_id)
        result = service.process_message(message)
        
        return JsonResponse(result)
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Error in send_message: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def get_conversation(request, conversation_id):
    """
    Get a specific conversation
    """
    from .models import Conversation
    
    try:
        conversation = Conversation.objects.get(id=conversation_id, user=request.user)
        from .services.chatbot_service import ChatbotService
        
        service = ChatbotService(request.user, conversation_id)
        messages = service.get_conversation_history()
        
        return JsonResponse({
            'success': True,
            'conversation': {
                'id': conversation.id,
                'title': conversation.title,
                'created_at': conversation.created_at.isoformat(),
                'updated_at': conversation.updated_at.isoformat(),
                'messages': messages
            }
        })
        
    except Conversation.DoesNotExist:
        return JsonResponse({'error': 'Conversation not found'}, status=404)


@csrf_exempt
@login_required
@require_http_methods(["DELETE"])
def delete_conversation(request, conversation_id):
    """
    Delete a conversation
    """
    from .models import Conversation
    
    try:
        conversation = Conversation.objects.get(id=conversation_id, user=request.user)
        conversation.delete()
        return JsonResponse({'success': True})
        
    except Conversation.DoesNotExist:
        return JsonResponse({'error': 'Conversation not found'}, status=404)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def clear_conversation(request, conversation_id):
    """
    Clear messages in a conversation
    """
    try:
        from .services.chatbot_service import ChatbotService
        service = ChatbotService(request.user, conversation_id)
        service.clear_conversation()
        return JsonResponse({'success': True})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def provide_feedback(request):
    """
    Provide feedback on a chatbot response
    """
    try:
        data = json.loads(request.body)
        message_id = data.get('message_id')
        rating = data.get('rating')
        comment = data.get('comment', '')
        
        if not message_id or not rating:
            return JsonResponse({'error': 'Message ID and rating are required'}, status=400)
        
        from .services.chatbot_service import ChatbotService
        service = ChatbotService(request.user)
        success = service.provide_feedback(message_id, rating, comment)
        
        return JsonResponse({'success': success})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def get_conversations(request):
    """
    Get list of user's conversations
    """
    from .models import Conversation
    
    conversations = Conversation.objects.filter(user=request.user).order_by('-updated_at')
    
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