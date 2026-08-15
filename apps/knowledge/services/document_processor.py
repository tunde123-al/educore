"""
Document Processor - Handle document uploads and chunking
"""

import os
import logging
from typing import List, Dict, Any
from django.core.files.uploadedfile import UploadedFile
from apps.knowledge.models import KnowledgeDocument, DocumentChunk
from ai_services.document_loader import DocumentLoader

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """
    Process uploaded documents for the knowledge base
    """
    
    def __init__(self, document_id: int):
        self.document = KnowledgeDocument.objects.get(id=document_id)
        self.loader = DocumentLoader(chunk_size=500, chunk_overlap=100)
    
    def process(self) -> bool:
        """
        Process the document - extract text and create chunks
        """
        try:
            self.document.status = 'PROCESSING'
            self.document.save()
            
            # Get file path
            file_path = self.document.file.path
            
            # Load document
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            # Extract text using DocumentLoader
            documents = self.loader.load_file(file_path)
            
            if not documents:
                raise ValueError("No text extracted from document")
            
            # Create chunks
            self._create_chunks(documents)
            
            # Update document status
            self.document.status = 'INDEXED'
            self.document.chunk_count = self.document.chunks.count()
            self.document.save()
            
            logger.info(f"Successfully processed document: {self.document.title}")
            return True
            
        except Exception as e:
            logger.error(f"Error processing document {self.document.id}: {str(e)}")
            self.document.status = 'FAILED'
            self.document.save()
            return False
    
    def _create_chunks(self, documents: List):
        """
        Create database chunks from loaded documents
        """
        chunk_index = 0
        
        for doc in documents:
            # Split text into chunks if needed
            chunks = self.loader._chunk_text(doc.text) if len(doc.text) > 500 else [doc.text]
            
            for chunk_text in chunks:
                if chunk_text.strip():
                    DocumentChunk.objects.create(
                        document=self.document,
                        content=chunk_text,
                        chunk_index=chunk_index,
                        metadata=doc.metadata
                    )
                    chunk_index += 1
        
        logger.info(f"Created {chunk_index} chunks for document {self.document.title}")