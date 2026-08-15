"""
Document Loader - Load and process documents for AI

Supported formats:
- PDF
- Word (DOCX)
- Excel (XLSX)
- CSV
- HTML
- Text files
"""

import os
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class Document:
    """Represents a loaded document"""
    id: str
    text: str
    metadata: Dict[str, Any]
    file_path: Optional[str] = None


class DocumentLoader:
    """
    Load and process documents for AI consumption
    
    Usage:
        loader = DocumentLoader()
        docs = loader.load_file("document.pdf")
        docs = loader.load_directory("documents/")
    """
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def load_file(self, file_path: str) -> List[Document]:
        """
        Load a single file
        
        Args:
            file_path: Path to file
        
        Returns:
            List of Document objects
        """
        ext = Path(file_path).suffix.lower()
        
        if ext == '.pdf':
            return self._load_pdf(file_path)
        elif ext == '.docx':
            return self._load_docx(file_path)
        elif ext == '.xlsx':
            return self._load_xlsx(file_path)
        elif ext == '.csv':
            return self._load_csv(file_path)
        elif ext == '.html':
            return self._load_html(file_path)
        elif ext in ['.txt', '.md']:
            return self._load_text(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")
    
    def load_directory(self, directory: str) -> List[Document]:
        """
        Load all supported files from a directory
        
        Args:
            directory: Directory path
        
        Returns:
            List of Document objects
        """
        documents = []
        supported_extensions = ['.pdf', '.docx', '.xlsx', '.csv', '.html', '.txt', '.md']
        
        for file_path in Path(directory).rglob('*'):
            if file_path.suffix.lower() in supported_extensions:
                try:
                    docs = self.load_file(str(file_path))
                    documents.extend(docs)
                except Exception as e:
                    logger.error(f"Error loading {file_path}: {e}")
        
        return documents
    
    def _load_pdf(self, file_path: str) -> List[Document]:
        """Load PDF file"""
        try:
            import PyPDF2
            
            docs = []
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(reader.pages):
                    text = page.extract_text()
                    if text.strip():
                        chunks = self._chunk_text(text)
                        for i, chunk in enumerate(chunks):
                            doc = Document(
                                id=f"{Path(file_path).stem}_page{page_num+1}_chunk{i}",
                                text=chunk,
                                metadata={
                                    'source': file_path,
                                    'page': page_num + 1,
                                    'total_pages': len(reader.pages)
                                },
                                file_path=file_path
                            )
                            docs.append(doc)
            
            return docs
        except ImportError:
            raise ImportError("PyPDF2 not installed. Run: pip install PyPDF2")
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {e}")
            return []
    
    def _load_docx(self, file_path: str) -> List[Document]:
        """Load DOCX file"""
        try:
            import docx
            
            doc = docx.Document(file_path)
            text = '\n'.join([paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()])
            
            if text:
                chunks = self._chunk_text(text)
                docs = []
                for i, chunk in enumerate(chunks):
                    doc_obj = Document(
                        id=f"{Path(file_path).stem}_chunk{i}",
                        text=chunk,
                        metadata={
                            'source': file_path,
                        },
                        file_path=file_path
                    )
                    docs.append(doc_obj)
                return docs
            
            return []
        except ImportError:
            raise ImportError("python-docx not installed. Run: pip install python-docx")
        except Exception as e:
            logger.error(f"Error loading DOCX {file_path}: {e}")
            return []
    
    def _load_xlsx(self, file_path: str) -> List[Document]:
        """Load Excel file"""
        try:
            import pandas as pd
            
            docs = []
            excel_file = pd.ExcelFile(file_path)
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                # Convert DataFrame to text
                text = f"Sheet: {sheet_name}\n\n"
                text += df.to_string()
                
                chunks = self._chunk_text(text)
                for i, chunk in enumerate(chunks):
                    doc = Document(
                        id=f"{Path(file_path).stem}_{sheet_name}_chunk{i}",
                        text=chunk,
                        metadata={
                            'source': file_path,
                            'sheet': sheet_name,
                            'rows': len(df)
                        },
                        file_path=file_path
                    )
                    docs.append(doc)
            
            return docs
        except ImportError:
            raise ImportError("pandas not installed. Run: pip install pandas openpyxl")
        except Exception as e:
            logger.error(f"Error loading Excel {file_path}: {e}")
            return []
    
    def _load_csv(self, file_path: str) -> List[Document]:
        """Load CSV file"""
        try:
            import pandas as pd
            
            df = pd.read_csv(file_path)
            text = df.to_string()
            
            chunks = self._chunk_text(text)
            docs = []
            for i, chunk in enumerate(chunks):
                doc = Document(
                    id=f"{Path(file_path).stem}_chunk{i}",
                    text=chunk,
                    metadata={
                        'source': file_path,
                        'rows': len(df)
                    },
                    file_path=file_path
                )
                docs.append(doc)
            
            return docs
        except ImportError:
            raise ImportError("pandas not installed. Run: pip install pandas")
        except Exception as e:
            logger.error(f"Error loading CSV {file_path}: {e}")
            return []
    
    def _load_html(self, file_path: str) -> List[Document]:
        """Load HTML file"""
        try:
            from bs4 import BeautifulSoup
            
            with open(file_path, 'r', encoding='utf-8') as file:
                soup = BeautifulSoup(file.read(), 'html.parser')
                text = soup.get_text()
            
            chunks = self._chunk_text(text)
            docs = []
            for i, chunk in enumerate(chunks):
                doc = Document(
                    id=f"{Path(file_path).stem}_chunk{i}",
                    text=chunk,
                    metadata={
                        'source': file_path,
                    },
                    file_path=file_path
                )
                docs.append(doc)
            
            return docs
        except ImportError:
            raise ImportError("BeautifulSoup not installed. Run: pip install beautifulsoup4")
        except Exception as e:
            logger.error(f"Error loading HTML {file_path}: {e}")
            return []
    
    def _load_text(self, file_path: str) -> List[Document]:
        """Load text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
            
            chunks = self._chunk_text(text)
            docs = []
            for i, chunk in enumerate(chunks):
                doc = Document(
                    id=f"{Path(file_path).stem}_chunk{i}",
                    text=chunk,
                    metadata={
                        'source': file_path,
                    },
                    file_path=file_path
                )
                docs.append(doc)
            
            return docs
        except Exception as e:
            logger.error(f"Error loading text {file_path}: {e}")
            return []
    
    def _chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks with overlap
        
        Args:
            text: Input text
        
        Returns:
            List of text chunks
        """
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            
            # Try to find a good break point
            if end < len(text):
                # Look for period, newline, or space
                for separator in ['\n\n', '.\n', '.\n\n', '\n', ' ']:
                    pos = text.rfind(separator, start, end)
                    if pos > start + self.chunk_size // 2:
                        end = pos + len(separator)
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - self.chunk_overlap
        
        return chunks