from django.apps import AppConfig
from django.db import connection
from django.db.models import Q


class AiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ai'
    verbose_name = 'AI School Assistant'

    def ready(self):
        """Initialize AI app on app ready"""
        # Only run if we're not in migration mode
        import sys
        if 'makemigrations' in sys.argv or 'migrate' in sys.argv:
            return
        
        try:
            from django.contrib.auth.models import User
            from .models import AIConfig
            
            # Initialize default AI configurations if needed
            AIConfig.objects.get_or_create(
                name='default',
                defaults={
                    'provider': 'openai',
                    'model': 'gpt-4',
                    'temperature': 0.7,
                    'max_tokens': 2000,
                    'is_active': True,
                }
            )
        except Exception as e:
            # Silently fail during migrations
            pass