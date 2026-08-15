"""
Vector Indexer - Index document chunks for semantic search
"""

import logging
from typing import List, Dict, Any
from ai_services.embeddings import EmbeddingsService
from ai_services.vector_search import VectorSearchService
from apps.knowledge.models import DocumentChunk, KnowledgeBase

logger = logging.getLogger(__name__)


class VectorIndexer:
    """
    Index document chunks into vector database
    """
    
    def __init__(self):
        self.embeddings = EmbeddingsService()
        self.vector_search = VectorSearchService()
    
    def index_chunks(self, chunk_ids: List[int]) -> bool:
        """
        Index specific chunks by ID
        """
        try:
            chunks = DocumentChunk.objects.filter(id__in=chunk_ids)
            
            if not chunks.exists():
                return False
            
            # Prepare documents for indexing
            documents = []
            for chunk in chunks:
                documents.append({
                    'id': f"chunk_{chunk.id}",
                    'text': chunk.content,
                    'metadata': {
                        'document_id': chunk.document.id,
                        'document_title': chunk.document.title,
                        'knowledge_base_id': chunk.document.knowledge_base.id,
                        'knowledge_base_name': chunk.document.knowledge_base.name,
                        'chunk_index': chunk.chunk_index
                    }
                })
            
            # Generate embeddings and index
            vectors = self.embeddings.embed_many([doc['text'] for doc in documents])
            
            # Index in vector database
            self.vector_search.index_documents(documents, vectors)
            
            # Update chunk vectors (for cache)
            for chunk, vector in zip(chunks, vectors):
                chunk.vector = vector
                chunk.save()
            
            logger.info(f"Indexed {len(documents)} chunks")
            return True
            
        except Exception as e:
            logger.error(f"Error indexing chunks: {str(e)}")
            return False
    
    def index_knowledge_base(self, knowledge_base_id: int) -> bool:
        """
        Index all chunks in a knowledge base
        """
        try:
            chunks = DocumentChunk.objects.filter(
                document__knowledge_base_id=knowledge_base_id,
                document__status='INDEXED'
            )
            
            if not chunks.exists():
                logger.warning(f"No chunks found for knowledge base {knowledge_base_id}")
                return False
            
            return self.index_chunks(list(chunks.values_list('id', flat=True)))
            
        except Exception as e:
            logger.error(f"Error indexing knowledge base: {str(e)}")
            return False
    
    def reindex_all(self) -> bool:
        """
        Reindex all chunks in the system
        """
        try:
            chunks = DocumentChunk.objects.filter(document__status='INDEXED')
            
            if not chunks.exists():
                return False
            
            # Process in batches
            batch_size = 50
            chunk_ids = list(chunks.values_list('id', flat=True))
            
            for i in range(0, len(chunk_ids), batch_size):
                batch = chunk_ids[i:i+batch_size]
                self.index_chunks(batch)
            
            logger.info(f"Reindexed {len(chunk_ids)} chunks")
            return True
            
        except Exception as e:
            logger.error(f"Error reindexing all: {str(e)}")
            return False
    
    def delete_chunks(self, chunk_ids: List[int]) -> bool:
        """
        Delete chunks from vector database
        """
        try:
            vector_ids = [f"chunk_{id}" for id in chunk_ids]
            self.vector_search.delete_documents(vector_ids)
            return True
        except Exception as e:
            logger.error(f"Error deleting chunks: {str(e)}")
            return False