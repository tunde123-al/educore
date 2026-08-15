"""
Vector Search Service - Semantic search using vector embeddings

Supported backends:
- Pinecone
- Qdrant
- In-memory (development)
"""

import logging
import json
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from functools import lru_cache
from django.core.cache import cache
from decouple import config

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """Search result with metadata"""
    id: str
    score: float
    payload: Dict[str, Any]
    vector: Optional[List[float]] = None
    metadata: Optional[Dict[str, Any]] = None


class VectorSearchService:
    """
    Vector search service for semantic search
    
    Usage:
        search = VectorSearchService()
        
        # Index documents
        search.index_documents([
            {"id": "doc1", "text": "Content here", "metadata": {"type": "student"}}
        ])
        
        # Search
        results = search.search("query text", top_k=5)
    """
    
    def __init__(self):
        self.index_name = config('VECTOR_DB_INDEX_NAME', default='educore')
        self._initialize_backend()
    
    def _initialize_backend(self):
        """Initialize vector database backend"""
        backend = config('VECTOR_DB_BACKEND', default='memory')
        
        if backend == 'pinecone':
            self._init_pinecone()
        elif backend == 'qdrant':
            self._init_qdrant()
        else:
            self._init_memory()
    
    def _init_pinecone(self):
        """Initialize Pinecone vector database"""
        try:
            import pinecone
            api_key = config('VECTOR_DB_API_KEY')
            if not api_key:
                raise ValueError("VECTOR_DB_API_KEY not set")
            
            pinecone.init(
                api_key=api_key,
                environment=config('VECTOR_DB_ENVIRONMENT', default='us-west1-gcp')
            )
            
            # Check if index exists, create if not
            if self.index_name not in pinecone.list_indexes():
                dimension = config('VECTOR_DB_DIMENSION', default=1536)
                pinecone.create_index(
                    name=self.index_name,
                    dimension=int(dimension),
                    metric='cosine'
                )
            
            self.index = pinecone.Index(self.index_name)
            logger.info(f"Pinecone initialized with index: {self.index_name}")
        except ImportError:
            raise ImportError("Pinecone package not installed. Run: pip install pinecone-client")
        except Exception as e:
            logger.error(f"Pinecone initialization error: {e}")
            self._init_memory()
    
    def _init_qdrant(self):
        """Initialize Qdrant vector database"""
        try:
            from qdrant_client import QdrantClient
            from qdrant_client.http.models import VectorParams, Distance
            
            url = config('VECTOR_DB_URL', default='localhost')
            port = config('VECTOR_DB_PORT', default=6333)
            
            self.client = QdrantClient(host=url, port=int(port))
            
            # Check if collection exists
            collections = self.client.get_collections().collections
            collection_names = [c.name for c in collections]
            
            if self.index_name not in collection_names:
                dimension = config('VECTOR_DB_DIMENSION', default=1536)
                self.client.create_collection(
                    collection_name=self.index_name,
                    vectors_config=VectorParams(
                        size=int(dimension),
                        distance=Distance.COSINE
                    )
                )
            
            logger.info(f"Qdrant initialized with collection: {self.index_name}")
        except ImportError:
            raise ImportError("Qdrant package not installed. Run: pip install qdrant-client")
        except Exception as e:
            logger.error(f"Qdrant initialization error: {e}")
            self._init_memory()
    
    def _init_memory(self):
        """Initialize in-memory vector store (development)"""
        self._memory_store = []
        self._memory_vectors = []
        logger.info("Using in-memory vector store (development mode)")
    
    def index_documents(self, documents: List[Dict[str, Any]], vectors: Optional[List[List[float]]] = None):
        """
        Index documents in vector database
        
        Args:
            documents: List of document dicts with 'id' and 'text'
            vectors: Optional pre-computed vectors
        """
        if not documents:
            return
        
        backend = config('VECTOR_DB_BACKEND', default='memory')
        
        if backend == 'pinecone':
            self._index_pinecone(documents, vectors)
        elif backend == 'qdrant':
            self._index_qdrant(documents, vectors)
        else:
            self._index_memory(documents, vectors)
    
    def _index_pinecone(self, documents, vectors):
        """Index documents in Pinecone"""
        try:
            from ai_services import EmbeddingsService
            
            embeddings_service = EmbeddingsService()
            
            # Prepare vectors for upsert
            to_upsert = []
            for i, doc in enumerate(documents):
                vector = vectors[i] if vectors else embeddings_service.embed(doc['text'])
                to_upsert.append((
                    doc['id'],
                    vector,
                    {
                        'text': doc['text'],
                        'metadata': json.dumps(doc.get('metadata', {}))
                    }
                ))
            
            self.index.upsert(vectors=to_upsert)
            logger.info(f"Indexed {len(documents)} documents in Pinecone")
        except Exception as e:
            logger.error(f"Pinecone indexing error: {e}")
    
    def _index_qdrant(self, documents, vectors):
        """Index documents in Qdrant"""
        try:
            from ai_services import EmbeddingsService
            from qdrant_client.http.models import PointStruct
            
            embeddings_service = EmbeddingsService()
            
            points = []
            for i, doc in enumerate(documents):
                vector = vectors[i] if vectors else embeddings_service.embed(doc['text'])
                points.append(
                    PointStruct(
                        id=doc['id'],
                        vector=vector,
                        payload={
                            'text': doc['text'],
                            'metadata': doc.get('metadata', {})
                        }
                    )
                )
            
            self.client.upsert(
                collection_name=self.index_name,
                points=points
            )
            logger.info(f"Indexed {len(documents)} documents in Qdrant")
        except Exception as e:
            logger.error(f"Qdrant indexing error: {e}")
    
    def _index_memory(self, documents, vectors):
        """Index documents in memory (development)"""
        from ai_services import EmbeddingsService
        
        embeddings_service = EmbeddingsService()
        
        for i, doc in enumerate(documents):
            vector = vectors[i] if vectors else embeddings_service.embed(doc['text'])
            self._memory_store.append(doc)
            self._memory_vectors.append(vector)
        
        logger.info(f"Indexed {len(documents)} documents in memory")
    
    def search(self, query: str, top_k: int = 10, filter: Optional[Dict] = None) -> List[SearchResult]:
        """
        Search for similar documents
        
        Args:
            query: Search query
            top_k: Number of results
            filter: Optional metadata filter
        
        Returns:
            List of SearchResult objects
        """
        backend = config('VECTOR_DB_BACKEND', default='memory')
        
        if backend == 'pinecone':
            return self._search_pinecone(query, top_k, filter)
        elif backend == 'qdrant':
            return self._search_qdrant(query, top_k, filter)
        else:
            return self._search_memory(query, top_k, filter)
    
    def _search_pinecone(self, query, top_k, filter) -> List[SearchResult]:
        """Search in Pinecone"""
        try:
            from ai_services import EmbeddingsService
            
            embeddings_service = EmbeddingsService()
            query_vector = embeddings_service.embed(query)
            
            results = self.index.query(
                vector=query_vector,
                top_k=top_k,
                include_metadata=True,
                include_values=True
            )
            
            return [
                SearchResult(
                    id=match.id,
                    score=match.score,
                    payload=json.loads(match.metadata['metadata']) if 'metadata' in match.metadata else {},
                    vector=match.values,
                    metadata=match.metadata
                )
                for match in results.matches
            ]
        except Exception as e:
            logger.error(f"Pinecone search error: {e}")
            return []
    
    def _search_qdrant(self, query, top_k, filter) -> List[SearchResult]:
        """Search in Qdrant"""
        try:
            from ai_services import EmbeddingsService
            from qdrant_client.http.models import Filter, FieldCondition, MatchValue
            
            embeddings_service = EmbeddingsService()
            query_vector = embeddings_service.embed(query)
            
            # Build filter if provided
            qdrant_filter = None
            if filter:
                conditions = []
                for key, value in filter.items():
                    conditions.append(
                        FieldCondition(
                            key=key,
                            match=MatchValue(value=value)
                        )
                    )
                if conditions:
                    qdrant_filter = Filter(must=conditions)
            
            results = self.client.search(
                collection_name=self.index_name,
                query_vector=query_vector,
                limit=top_k,
                query_filter=qdrant_filter
            )
            
            return [
                SearchResult(
                    id=str(result.id),
                    score=result.score,
                    payload=result.payload,
                    vector=result.vector
                )
                for result in results
            ]
        except Exception as e:
            logger.error(f"Qdrant search error: {e}")
            return []
    
    def _search_memory(self, query, top_k, filter) -> List[SearchResult]:
        """Search in memory (development)"""
        try:
            from ai_services import EmbeddingsService
            import numpy as np
            
            embeddings_service = EmbeddingsService()
            query_vector = embeddings_service.embed(query)
            query_vector = np.array(query_vector)
            
            # Calculate similarity scores
            similarities = []
            for i, vector in enumerate(self._memory_vectors):
                vector = np.array(vector)
                similarity = np.dot(query_vector, vector) / (np.linalg.norm(query_vector) * np.linalg.norm(vector))
                similarities.append((i, similarity))
            
            # Sort by similarity
            similarities.sort(key=lambda x: x[1], reverse=True)
            
            # Apply filter if provided
            results = []
            for i, score in similarities[:top_k]:
                doc = self._memory_store[i]
                
                # Apply filter
                if filter:
                    match = True
                    for key, value in filter.items():
                        if doc.get('metadata', {}).get(key) != value:
                            match = False
                            break
                    if not match:
                        continue
                
                results.append(
                    SearchResult(
                        id=doc.get('id', f"doc_{i}"),
                        score=float(score),
                        payload=doc.get('metadata', {}),
                        vector=self._memory_vectors[i]
                    )
                )
            
            return results[:top_k]
        except Exception as e:
            logger.error(f"Memory search error: {e}")
            return []
    
    def delete_documents(self, ids: List[str]):
        """Delete documents by ID"""
        backend = config('VECTOR_DB_BACKEND', default='memory')
        
        if backend == 'pinecone':
            self.index.delete(ids=ids)
        elif backend == 'qdrant':
            from qdrant_client.http.models import PointIdsList
            self.client.delete(
                collection_name=self.index_name,
                points_selector=PointIdsList(points=ids)
            )
        else:
            # Memory deletion
            new_store = []
            new_vectors = []
            for i, doc in enumerate(self._memory_store):
                if doc.get('id') not in ids:
                    new_store.append(doc)
                    new_vectors.append(self._memory_vectors[i])
            self._memory_store = new_store
            self._memory_vectors = new_vectors
        
        logger.info(f"Deleted {len(ids)} documents")


@lru_cache(maxsize=1)
def get_vector_search_service() -> VectorSearchService:
    """Get singleton vector search service instance"""
    return VectorSearchService()