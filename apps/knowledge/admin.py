from django.contrib import admin
from .models import KnowledgeBase, KnowledgeDocument, DocumentChunk, KnowledgeQuery


@admin.register(KnowledgeBase)
class KnowledgeBaseAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'school', 'is_active', 'created_at']
    list_filter = ['category', 'is_active', 'school']
    search_fields = ['name', 'description']


@admin.register(KnowledgeDocument)
class KnowledgeDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'knowledge_base', 'status', 'file_type', 'uploaded_at']
    list_filter = ['status', 'file_type', 'knowledge_base']
    search_fields = ['title']


@admin.register(DocumentChunk)
class DocumentChunkAdmin(admin.ModelAdmin):
    list_display = ['document', 'chunk_index', 'created_at']
    search_fields = ['content']


@admin.register(KnowledgeQuery)
class KnowledgeQueryAdmin(admin.ModelAdmin):
    list_display = ['question_preview', 'confidence', 'created_at', 'was_helpful']
    list_filter = ['was_helpful', 'created_at']
    search_fields = ['question', 'answer']
    
    def question_preview(self, obj):
        return obj.question[:50] + '...' if len(obj.question) > 50 else obj.question
    question_preview.short_description = 'Question'