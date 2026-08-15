from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from apps.students.models import Student, Guardian
from apps.core.models import AcademicYear, Term

User = get_user_model()


class Conversation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    title = models.CharField(max_length=200, default="New Conversation")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    context = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"
    
    def get_messages(self):
        return self.messages.all().order_by('created_at')
    
    def add_message(self, role, content, metadata=None):
        return Message.objects.create(
            conversation=self,
            role=role,
            content=content,
            metadata=metadata or {}
        )
    
    def get_context(self):
        if not self.context:
            self.context = {}
            self.save()
        return self.context


class Message(models.Model):
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]
    
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.role}: {self.content[:50]}..."


class ChatbotPermission(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='chatbot_permissions')
    can_access = models.BooleanField(default=True)
    can_view_financial = models.BooleanField(default=False)
    can_view_attendance = models.BooleanField(default=False)
    can_view_student_data = models.BooleanField(default=True)
    can_generate_reports = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username} - Chatbot Permissions"


class ChatbotSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chatbot_sessions')
    session_id = models.CharField(max_length=100, unique=True)
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='sessions')
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-last_activity']
    
    def __str__(self):
        return f"{self.user.username} - {self.session_id}"


class ChatbotFeedback(models.Model):
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='feedback')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chatbot_feedback')
    rating = models.IntegerField(validators=[MinValueValidator(1)])
    comment = models.TextField(blank=True)
    is_helpful = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - Rating: {self.rating}"


# Parent models
class ParentConversation(models.Model):
    guardian = models.ForeignKey(Guardian, on_delete=models.CASCADE, related_name='conversations')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='parent_conversations')
    title = models.CharField(max_length=200, default="Parent Inquiry")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.guardian.full_name()} - {self.student.full_name()}"


class ParentMessage(models.Model):
    ROLE_CHOICES = [
        ('parent', 'Parent'),
        ('assistant', 'Assistant'),
    ]
    
    conversation = models.ForeignKey(ParentConversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']


class ParentQueryHistory(models.Model):
    guardian = models.ForeignKey(Guardian, on_delete=models.CASCADE, related_name='queries')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='parent_queries')
    query_type = models.CharField(max_length=50)
    question = models.TextField()
    response = models.TextField()
    was_helpful = models.BooleanField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']


class ParentAccessToken(models.Model):
    guardian = models.ForeignKey(Guardian, on_delete=models.CASCADE, related_name='access_tokens')
    token = models.CharField(max_length=100, unique=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='access_tokens')
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.guardian.full_name()} - {self.student.full_name()}"