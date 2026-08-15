"""
Knowledge Base Views
"""

import json
import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.utils import timezone
from .models import KnowledgeBase, KnowledgeDocument, KnowledgeQuery
from .services.document_processor import DocumentProcessor
from .services.vector_indexer import VectorIndexer
from .services.knowledge_retriever import KnowledgeRetriever
from apps.core.models import School

logger = logging.getLogger(__name__)


@login_required
def knowledge_dashboard(request):
    """
    Main knowledge base dashboard
    """
    school = School.objects.first()  # Get first school (simplified)
    
    knowledge_bases = KnowledgeBase.objects.filter(school=school, is_active=True)
    
    context = {
        'school': school,
        'knowledge_bases': knowledge_bases,
        'total_documents': KnowledgeDocument.objects.filter(knowledge_base__in=knowledge_bases).count(),
        'total_chunks': sum(kb.get_total_chunks() for kb in knowledge_bases),
        'total_queries': KnowledgeQuery.objects.filter(knowledge_base__in=knowledge_bases).count(),
    }
    
    return render(request, 'knowledge/dashboard.html', context)


@login_required
def knowledge_base_detail(request, kb_id):
    """
    Knowledge base detail view
    """
    kb = get_object_or_404(KnowledgeBase, id=kb_id)
    documents = kb.documents.all().order_by('-uploaded_at')
    
    context = {
        'knowledge_base': kb,
        'documents': documents,
    }
    
    return render(request, 'knowledge/detail.html', context)


@login_required
def upload_document(request, kb_id):
    """
    Upload document to knowledge base
    """
    kb = get_object_or_404(KnowledgeBase, id=kb_id)
    
    if request.method == 'POST':
        file = request.FILES.get('file')
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        
        if not file or not title:
            messages.error(request, 'File and title are required')
            return redirect('knowledge_base_detail', kb_id=kb.id)
        
        # Create document record
        doc = KnowledgeDocument.objects.create(
            knowledge_base=kb,
            title=title,
            file=file,
            file_size=file.size,
            file_type=file.name.split('.')[-1].lower(),
            status='PENDING',
            uploaded_by=request.user,
            metadata={'description': description}
        )
        
        messages.info(request, f'Document "{title}" uploaded successfully. Processing...')
        
        # Process document in background (for simplicity, process here)
        # In production, use Celery for async processing
        processor = DocumentProcessor(doc.id)
        success = processor.process()
        
        if success:
            # Index document chunks
            indexer = VectorIndexer()
            indexer.index_chunks(list(doc.chunks.values_list('id', flat=True)))
            messages.success(request, f'Document "{title}" processed and indexed successfully!')
        else:
            messages.warning(request, f'Document "{title}" uploaded but processing failed.')
        
        return redirect('knowledge_base_detail', kb_id=kb.id)
    
    return redirect('knowledge_base_detail', kb_id=kb.id)


@login_required
def delete_document(request, doc_id):
    """
    Delete a document
    """
    doc = get_object_or_404(KnowledgeDocument, id=doc_id)
    kb_id = doc.knowledge_base.id
    
    if request.method == 'POST':
        # Delete from vector database
        chunk_ids = list(doc.chunks.values_list('id', flat=True))
        if chunk_ids:
            indexer = VectorIndexer()
            indexer.delete_chunks(chunk_ids)
        
        # Delete file
        if doc.file:
            default_storage.delete(doc.file.path)
        
        doc.delete()
        messages.success(request, 'Document deleted successfully')
    
    return redirect('knowledge_base_detail', kb_id=kb_id)


@login_required
def ask_question(request):
    """
    Ask a question to the knowledge base
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        question = data.get('question')
        kb_id = data.get('knowledge_base_id')
        
        if not question:
            return JsonResponse({'error': 'Question is required'}, status=400)
        
        # Query knowledge base
        retriever = KnowledgeRetriever()
        result = retriever.query(question, kb_id)
        
        return JsonResponse({
            'success': True,
            'answer': result['answer'],
            'sources': result['sources'],
            'confidence': result['confidence'],
            'context': result['context'],
            'query_id': KnowledgeQuery.objects.latest('created_at').id
        })
        
    except Exception as e:
        logger.error(f"Error answering question: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def question_feedback(request):
    """
    Provide feedback on a question
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        query_id = data.get('query_id')
        helpful = data.get('helpful')
        
        if not query_id:
            return JsonResponse({'error': 'Query ID required'}, status=400)
        
        retriever = KnowledgeRetriever()
        success = retriever.provide_feedback(query_id, helpful)
        
        return JsonResponse({'success': success})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def search_knowledge(request):
    """
    Search the knowledge base
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        query = data.get('query')
        kb_id = data.get('knowledge_base_id')
        
        if not query:
            return JsonResponse({'error': 'Query is required'}, status=400)
        
        retriever = KnowledgeRetriever()
        sources = retriever.get_sources(query)
        
        # Filter by knowledge base if specified
        if kb_id:
            sources = [s for s in sources if s['knowledge_base_id'] == kb_id]
        
        return JsonResponse({
            'success': True,
            'sources': sources
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def reindex_all(request):
    """
    Reindex all documents in the knowledge base
    """
    if not request.user.is_staff:
        messages.error(request, 'Only staff can reindex documents')
        return redirect('knowledge_dashboard')
    
    try:
        indexer = VectorIndexer()
        success = indexer.reindex_all()
        
        if success:
            messages.success(request, 'All documents reindexed successfully!')
        else:
            messages.warning(request, 'No documents to reindex')
            
    except Exception as e:
        messages.error(request, f'Error reindexing: {str(e)}')
    
    return redirect('knowledge_dashboard')


@login_required
def get_knowledge_bases(request):
    """
    Get list of knowledge bases for selection
    """
    try:
        school = School.objects.first()
        knowledge_bases = KnowledgeBase.objects.filter(school=school, is_active=True)
        
        data = []
        for kb in knowledge_bases:
            data.append({
                'id': kb.id,
                'name': kb.name,
                'category': kb.get_category_display(),
                'document_count': kb.get_document_count()
            })
        
        return JsonResponse({
            'success': True,
            'knowledge_bases': data
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)