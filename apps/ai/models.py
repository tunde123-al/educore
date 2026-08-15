from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class AIConfig(models.Model):
    name = models.CharField(max_length=100, unique=True)
    provider = models.CharField(max_length=50)
    model = models.CharField(max_length=100)
    temperature = models.FloatField(default=0.7)
    max_tokens = models.IntegerField(default=2000)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "AI Configuration"
        verbose_name_plural = "AI Configurations"

    def __str__(self):
        return f"{self.name} ({self.provider})"


class AIConversation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_conversations')
    title = models.CharField(max_length=200)
    provider = models.CharField(max_length=50)
    model = models.CharField(max_length=100)
    messages = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.title} - {self.user.username}"


class AIDocument(models.Model):
    document_id = models.CharField(max_length=100, unique=True)
    title = models.CharField(max_length=200)
    content = models.TextField()
    metadata = models.JSONField(default=dict)
    vector = models.JSONField(null=True, blank=True)
    indexed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-indexed_at']

    def __str__(self):
        return self.title


class AIUsage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_usage')
    provider = models.CharField(max_length=50)
    model = models.CharField(max_length=100)
    request_type = models.CharField(max_length=50)
    input_tokens = models.IntegerField(default=0)
    output_tokens = models.IntegerField(default=0)
    cost = models.FloatField(default=0.0)
    duration_ms = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.provider} - {self.created_at}"