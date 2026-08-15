"""
Chatbot Service - Simplified version for testing
"""

import logging

logger = logging.getLogger(__name__)


class ChatbotService:
    """
    Main service for the AI School Assistant
    """
    
    def __init__(self, user, conversation_id=None):
        self.user = user
        self.conversation_id = conversation_id
        self.conversation = None
        self._initialize_conversation()
        from .query_processor import QueryProcessor
        self.query_processor = QueryProcessor(user, self.conversation)
    
    def _initialize_conversation(self):
        """Initialize conversation"""
        try:
            from ..models import Conversation
            if self.conversation_id:
                try:
                    self.conversation = Conversation.objects.get(
                        id=self.conversation_id, 
                        user=self.user
                    )
                    return
                except Conversation.DoesNotExist:
                    pass
            
            # Create new conversation
            self.conversation = Conversation.objects.create(
                user=self.user,
                title="New Conversation"
            )
            self.conversation_id = self.conversation.id
        except Exception:
            # If models don't exist, use a fake conversation
            class FakeConversation:
                def __init__(self):
                    self.id = 1
                    self.title = "New Conversation"
                    self.messages = []
                
                def add_message(self, role, content, metadata=None):
                    self.messages.append({
                        'role': role,
                        'content': content,
                        'metadata': metadata or {}
                    })
            
            self.conversation = FakeConversation()
    
    def process_message(self, message: str) -> dict:
        """Process a user message"""
        try:
            # Save user message
            self.conversation.add_message('user', message)
            
            # Process query
            query_result = self.query_processor.process_query(message)
            
            # Save assistant message
            self.conversation.add_message('assistant', query_result['response'])
            
            # Update title if first message
            if len(self.conversation.messages) <= 2:
                words = message.split()[:4]
                title = ' '.join(words)
                if len(title) > 50:
                    title = title[:47] + '...'
                self.conversation.title = title
                try:
                    self.conversation.save()
                except:
                    pass
            
            return {
                'success': True,
                'response': query_result['response'],
                'data': query_result.get('data'),
                'conversation_id': self.conversation.id,
                'metadata': {
                    'query_type': query_result.get('type', 'general')
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'response': "I'm having trouble processing your request. Please try again."
            }
    
    def get_conversation_history(self):
        """Get conversation history"""
        try:
            if hasattr(self.conversation, 'get_messages'):
                messages = self.conversation.get_messages()
                return [
                    {
                        'id': msg.id,
                        'role': msg.role,
                        'content': msg.content,
                        'timestamp': msg.created_at.isoformat(),
                        'metadata': msg.metadata
                    }
                    for msg in messages
                ]
            else:
                return self.conversation.messages
        except:
            return []
    
    def clear_conversation(self):
        """Clear conversation"""
        try:
            if hasattr(self.conversation, 'messages'):
                self.conversation.messages.all().delete()
            else:
                self.conversation.messages = []
            return True
        except:
            return False
    
    def provide_feedback(self, message_id, rating, comment=''):
        """Provide feedback"""
        return True