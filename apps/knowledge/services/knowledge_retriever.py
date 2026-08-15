"""
Knowledge Retriever - Retrieve relevant information from knowledge base
"""

import logging
from typing import List, Dict, Any, Optional
from ai_services.llm import LLMService
from ai_services.vector_search import VectorSearchService
from ai_services.prompt_manager import PromptManager
from apps.knowledge.models import KnowledgeBase, KnowledgeDocument, KnowledgeQuery

logger = logging.getLogger(__name__)


class KnowledgeRetriever:
    """
    Retrieve and answer questions using the knowledge base
    """
    
    def __init__(self):
        self.vector_search = VectorSearchService()
        self.llm = LLMService()
        self.prompt_manager = PromptManager()
    
    def query(self, question: str, knowledge_base_id: Optional[int] = None, top_k: int = 5) -> Dict[str, Any]:
        """
        Query the knowledge base
        """
        try:
            # Filter by knowledge base if specified
            filter_metadata = {}
            if knowledge_base_id:
                filter_metadata['knowledge_base_id'] = knowledge_base_id
            
            # Search for relevant chunks
            results = self.vector_search.search(
                query=question,
                top_k=top_k,
                filter=filter_metadata if filter_metadata else None
            )
            
            if not results:
                return {
                    'answer': "I couldn't find any relevant information in the knowledge base.",
                    'context': [],
                    'confidence': 0,
                    'sources': []
                }
            
            # Extract context from results
            context = []
            sources = []
            for result in results:
                context.append(result.payload.get('text', ''))
                if result.payload.get('document_title'):
                    sources.append({
                        'document': result.payload.get('document_title'),
                        'knowledge_base': result.payload.get('knowledge_base_name'),
                        'score': result.score
                    })
            
            # Generate answer using AI
            answer = self._generate_answer(question, context)
            
            # Calculate confidence
            confidence = self._calculate_confidence(results)
            
            # Save query for analytics
            KnowledgeQuery.objects.create(
                question=question,
                answer=answer,
                context=context,
                confidence=confidence,
                knowledge_base_id=knowledge_base_id
            )
            
            return {
                'answer': answer,
                'context': context,
                'confidence': confidence,
                'sources': sources
            }
            
        except Exception as e:
            logger.error(f"Error querying knowledge base: {str(e)}")
            return {
                'answer': f"Error: {str(e)}",
                'context': [],
                'confidence': 0,
                'sources': []
            }
    
    def _generate_answer(self, question: str, context: List[str]) -> str:
        """
        Generate answer using LLM with context
        """
        try:
            # Build prompt with context
            context_text = "\n\n".join(context)
            
            prompt = f"""
            You are a helpful assistant for a school. Answer the following question using ONLY the provided context.
            
            CONTEXT:
            {context_text}
            
            QUESTION:
            {question}
            
            INSTRUCTIONS:
            1. Answer based ONLY on the provided context
            2. If the answer is not in the context, say "I don't have information about that in the knowledge base."
            3. Cite specific sources when possible
            4. Be clear and concise
            
            ANSWER:
            """
            
            response = self.llm.generate(
                prompt=prompt,
                temperature=0.3,  # Lower temperature for factual answers
                max_tokens=500
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            return "I'm having trouble generating an answer. Please try again."
    
    def _calculate_confidence(self, results: List) -> float:
        """
        Calculate confidence based on search results
        """
        if not results:
            return 0
        
        # Average score
        avg_score = sum(r.score for r in results) / len(results)
        
        # Normalize to 0-1 range (scores are typically 0-1)
        confidence = min(1.0, avg_score)
        
        # Boost confidence if we have multiple results
        if len(results) > 3:
            confidence = min(1.0, confidence * 1.1)
        
        return round(confidence, 2)
    
    def get_sources(self, question: str) -> List[Dict[str, Any]]:
        """
        Get sources for a question without generating an answer
        """
        try:
            results = self.vector_search.search(
                query=question,
                top_k=10
            )
            
            sources = []
            for result in results:
                sources.append({
                    'document': result.payload.get('document_title', 'Unknown'),
                    'knowledge_base': result.payload.get('knowledge_base_name', 'Unknown'),
                    'content': result.payload.get('text', '')[:200],
                    'score': result.score,
                    'metadata': result.payload
                })
            
            return sources
            
        except Exception as e:
            logger.error(f"Error getting sources: {str(e)}")
            return []
    
    def provide_feedback(self, query_id: int, helpful: bool) -> bool:
        """
        Provide feedback on a query
        """
        try:
            query = KnowledgeQuery.objects.get(id=query_id)
            query.was_helpful = helpful
            query.save()
            return True
        except KnowledgeQuery.DoesNotExist:
            return False