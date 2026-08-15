from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator
from apps.core.models import School, AcademicYear

User = get_user_model()


class KnowledgeBase(models.Model):
    CATEGORY_CHOICES = [
        ('SCHOOL_POLICY', 'School Policy'),
        ('CURRICULUM', 'Curriculum'),
        ('TEACHER_HANDBOOK', 'Teacher Handbook'),
        ('FEE_POLICY', 'Fee Policy'),
        ('ADMIN_GUIDE', 'Admin Guide'),
        ('OTHER', 'Other'),
    ]
    
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='knowledge_bases')
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='knowledge_bases')
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.get_category_display()}"
    
    def get_document_count(self):
        return self.documents.count()
    
    def get_total_chunks(self):
        return sum(doc.get_chunk_count() for doc in self.documents.all())


class KnowledgeDocument(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending Processing'),
        ('PROCESSING', 'Processing'),
        ('INDEXED', 'Indexed'),
        ('FAILED', 'Failed'),
    ]
    
    knowledge_base = models.ForeignKey(KnowledgeBase, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=200)
    file = models.FileField(
        upload_to='knowledge_documents/',
        validators=[FileExtensionValidator(['pdf', 'docx', 'txt', 'md', 'csv', 'xlsx'])]
    )
    file_size = models.BigIntegerField(default=0)
    file_type = models.CharField(max_length=20)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    chunk_count = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='uploaded_documents')
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return self.title
    
    def get_chunk_count(self):
        return self.chunks.count()


class DocumentChunk(models.Model):
    document = models.ForeignKey(KnowledgeDocument, on_delete=models.CASCADE, related_name='chunks')
    content = models.TextField()
    chunk_index = models.IntegerField()
    vector = models.JSONField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['chunk_index']
        unique_together = ['document', 'chunk_index']
    
    def __str__(self):
        return f"{self.document.title} - Chunk {self.chunk_index}"


class KnowledgeQuery(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='knowledge_queries')
    question = models.TextField()
    answer = models.TextField()
    context = models.JSONField(default=list)
    confidence = models.FloatField(default=0.0)
    knowledge_base = models.ForeignKey(KnowledgeBase, on_delete=models.SET_NULL, null=True, related_name='queries')
    created_at = models.DateTimeField(auto_now_add=True)
    was_helpful = models.BooleanField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.question[:50]}... - {self.created_at.strftime('%Y-%m-%d')}"