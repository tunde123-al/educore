from django.apps import AppConfig


class ChatbotConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.chatbot'
    verbose_name = 'AI School Assistant'

    def ready(self):
        """Initialize chatbot on app ready"""
        pass