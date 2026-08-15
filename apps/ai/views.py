"""
AI Views - Main views module
"""

import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.core.cache import cache
from django.shortcuts import render

from ai_services import (
    LLMService,
    PromptManager,
    EmbeddingsService,
    VectorSearchService,
    DocumentLoader,
    get_llm_provider
)

logger = logging.getLogger(__name__)


# API Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_providers(request):
    """Get available AI providers"""
    from decouple import config
    
    providers = {
        'available': [],
        'configured': [],
        'default': get_llm_provider()
    }
    
    if config('OPENAI_API_KEY', default=None):
        providers['configured'].append('openai')
        providers['available'].append('openai')
    
    if config('ANTHROPIC_API_KEY', default=None):
        providers['configured'].append('anthropic')
        providers['available'].append('anthropic')
    
    if config('GOOGLE_API_KEY', default=None):
        providers['configured'].append('google')
        providers['available'].append('google')
    
    if config('DEEPSEEK_API_KEY', default=None):
        providers['configured'].append('deepseek')
        providers['available'].append('deepseek')
    
    if config('OLLAMA_URL', default=None):
        providers['available'].append('ollama')
        try:
            import ollama
            providers['configured'].append('ollama')
        except ImportError:
            pass
    
    return Response(providers)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_models(request):
    """Get available models for current provider"""
    from decouple import config
    
    provider = request.GET.get('provider', get_llm_provider())
    
    models = {
        'openai': [
            'gpt-4-turbo-preview',
            'gpt-4',
            'gpt-3.5-turbo',
            'gpt-3.5-turbo-16k',
        ],
        'anthropic': [
            'claude-3-opus-20240229',
            'claude-3-sonnet-20240229',
            'claude-3-haiku-20240307',
        ],
        'google': [
            'gemini-1.5-pro',
            'gemini-1.5-flash',
            'gemini-pro',
        ],
        'deepseek': [
            'deepseek-chat',
            'deepseek-coder',
        ],
        'ollama': [
            'llama2',
            'llama2-uncensored',
            'mistral',
            'mixtral',
            'nomic-embed-text',
        ]
    }
    
    return Response({
        'provider': provider,
        'models': models.get(provider, []),
        'default': config('DEFAULT_AI_MODEL', default='gpt-4-turbo-preview')
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_status(request):
    """Get AI service status"""
    status_data = {
        'status': 'healthy',
        'provider': get_llm_provider(),
        'cache_enabled': cache is not None,
        'features': {
            'llm': True,
            'embeddings': True,
            'vector_search': True,
            'document_loader': True,
        }
    }
    
    # Test LLM
    try:
        llm = LLMService()
        response = llm.generate("Hello, test connection", max_tokens=10)
        status_data['llm_status'] = 'connected' if response.text else 'error'
    except Exception as e:
        status_data['llm_status'] = f'error: {str(e)}'
    
    # Test embeddings
    try:
        embeddings = EmbeddingsService()
        test_vector = embeddings.embed("Test")
        if test_vector:
            status_data['embeddings_status'] = 'connected'
        else:
            status_data['embeddings_status'] = 'error'
    except Exception as e:
        status_data['embeddings_status'] = f'error: {str(e)}'
    
    return Response(status_data)


# Chat ViewSet
class ChatViewSet(viewsets.ViewSet):
    """Chat/Completion endpoints"""
    
    def create(self, request):
        """Generate a response from AI"""
        prompt = request.data.get('prompt')
        system_prompt = request.data.get('system_prompt')
        temperature = request.data.get('temperature', 0.7)
        max_tokens = request.data.get('max_tokens', 2000)
        provider = request.data.get('provider')
        stream = request.data.get('stream', False)
        
        if not prompt:
            return Response(
                {'error': 'Prompt is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            llm = LLMService(provider=provider)
            
            if stream:
                return self._stream_response(llm, prompt, system_prompt, temperature, max_tokens)
            
            response = llm.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return Response({
                'response': response.text,
                'model': response.model,
                'provider': response.provider,
                'tokens_used': response.tokens_used,
                'cost': response.cost,
                'error': response.error,
            })
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _stream_response(self, llm, prompt, system_prompt, temperature, max_tokens):
        """Handle streaming response"""
        from django.http import StreamingHttpResponse
        
        def generate():
            try:
                for chunk in llm.generate_stream(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    temperature=temperature,
                    max_tokens=max_tokens
                ):
                    yield f"data: {chunk}\n\n"
            except Exception as e:
                yield f"data: [ERROR] {str(e)}\n\n"
            finally:
                yield "data: [DONE]\n\n"
        
        return StreamingHttpResponse(generate(), content_type='text/event-stream')
    
    @action(detail=False, methods=['POST'])
    def template(self, request):
        """Generate a response using a prompt template"""
        template_name = request.data.get('template')
        variables = request.data.get('variables', {})
        
        if not template_name:
            return Response(
                {'error': 'Template name is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            prompt_manager = PromptManager()
            prompt_data = prompt_manager.create_prompt(template_name, **variables)
            
            llm = LLMService()
            response = llm.generate(
                prompt=prompt_data['user'],
                system_prompt=prompt_data['system'],
                **request.data.get('llm_params', {})
            )
            
            return Response({
                'response': response.text,
                'template': template_name,
                'variables': variables,
                'model': response.model,
                'provider': response.provider,
            })
        except Exception as e:
            logger.error(f"Template chat error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# Embeddings ViewSet
class EmbeddingsViewSet(viewsets.ViewSet):
    """Embeddings endpoints"""
    
    def create(self, request):
        """Generate embeddings for text"""
        texts = request.data.get('texts', [])
        if not texts:
            return Response(
                {'error': 'Texts are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if isinstance(texts, str):
            texts = [texts]
        
        try:
            embeddings = EmbeddingsService()
            
            if len(texts) == 1:
                vector = embeddings.embed(texts[0])
                return Response({
                    'embeddings': [vector],
                    'count': 1,
                    'dimension': len(vector)
                })
            else:
                vectors = embeddings.embed_many(texts)
                return Response({
                    'embeddings': vectors,
                    'count': len(vectors),
                    'dimension': len(vectors[0]) if vectors else 0
                })
        except Exception as e:
            logger.error(f"Embedding error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['GET'])
    def dimension(self, request):
        """Get embedding dimension"""
        try:
            embeddings = EmbeddingsService()
            dimension = embeddings.get_embedding_dimension()
            return Response({'dimension': dimension})
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Search ViewSet
class SearchViewSet(viewsets.ViewSet):
    """Vector search endpoints"""
    
    def create(self, request):
        """Search for similar documents"""
        query = request.data.get('query')
        top_k = request.data.get('top_k', 10)
        filters = request.data.get('filters', {})
        
        if not query:
            return Response(
                {'error': 'Query is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            search = VectorSearchService()
            results = search.search(query, top_k=top_k, filter=filters)
            
            return Response({
                'query': query,
                'results': [
                    {
                        'id': result.id,
                        'score': result.score,
                        'payload': result.payload,
                        'metadata': result.metadata,
                    }
                    for result in results
                ],
                'total': len(results)
            })
        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# Document ViewSet
class DocumentViewSet(viewsets.ViewSet):
    """Document management endpoints"""
    
    def create(self, request):
        """Load and index documents"""
        file_path = request.data.get('file_path')
        directory = request.data.get('directory')
        
        try:
            loader = DocumentLoader()
            
            if file_path:
                documents = loader.load_file(file_path)
            elif directory:
                documents = loader.load_directory(directory)
            else:
                return Response(
                    {'error': 'Either file_path or directory is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            search = VectorSearchService()
            doc_data = [
                {'id': doc.id, 'text': doc.text, 'metadata': doc.metadata}
                for doc in documents
            ]
            search.index_documents(doc_data)
            
            return Response({
                'documents_indexed': len(documents),
                'document_ids': [doc.id for doc in documents]
            })
        except Exception as e:
            logger.error(f"Document loading error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['DELETE'])
    def delete(self, request):
        """Delete documents by ID"""
        ids = request.data.get('ids', [])
        
        if not ids:
            return Response(
                {'error': 'Document IDs are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            search = VectorSearchService()
            search.delete_documents(ids)
            
            return Response({
                'deleted': len(ids),
                'ids': ids
            })
        except Exception as e:
            logger.error(f"Document deletion error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# Page views
def lesson_plan_page(request):
    """Lesson plan generator page"""
    return render(request, 'ai/lesson_plan_generator.html')


def exam_page(request):
    """Exam generator page"""
    return render(request, 'ai/exam_generator.html')