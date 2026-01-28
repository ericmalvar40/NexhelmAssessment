"""
Document processing service.
Handles PDF text extraction, validation, and chunking.
"""

import fitz  # PyMuPDF
from dataclasses import dataclass
from typing import BinaryIO
import re

from app.config import get_settings


@dataclass
class ExtractionResult:
    """Result of document text extraction."""
    
    success: bool
    text: str
    page_count: int
    error_code: str | None = None
    error_message: str | None = None


@dataclass
class DocumentChunk:
    """A chunk of document text with metadata."""
    
    text: str
    page_start: int
    page_end: int
    chunk_index: int


class DocumentProcessor:
    """
    Service for processing PDF documents.
    Handles validation, text extraction, and chunking.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.max_chunk_tokens = 3500  # Leave room for prompt
        self.chunk_overlap = 200  # Token overlap between chunks
    
    def validate_file(self, filename: str, file_size: int) -> tuple[bool, str | None, str | None]:
        """
        Validate file before processing.
        
        Returns:
            Tuple of (is_valid, error_code, error_message)
        """
        # Check extension
        ext = filename.lower().split(".")[-1] if "." in filename else ""
        if ext not in self.settings.allowed_extensions:
            return False, "INVALID_FILE_TYPE", f"Only PDF files are supported. Got: .{ext}"
        
        # Check size
        if file_size > self.settings.max_file_size_bytes:
            return (
                False, 
                "FILE_TOO_LARGE", 
                f"File size exceeds {self.settings.max_file_size_mb}MB limit"
            )
        
        if file_size == 0:
            return False, "EMPTY_FILE", "The uploaded file is empty"
        
        return True, None, None
    
    def extract_text(self, file_content: bytes) -> ExtractionResult:
        """
        Extract text from PDF file content.
        
        Args:
            file_content: Raw bytes of the PDF file
            
        Returns:
            ExtractionResult with text or error information
        """
        try:
            # Open PDF from bytes
            doc = fitz.open(stream=file_content, filetype="pdf")
            
            # Check if encrypted/password protected
            if doc.is_encrypted:
                doc.close()
                return ExtractionResult(
                    success=False,
                    text="",
                    page_count=0,
                    error_code="PASSWORD_PROTECTED",
                    error_message="This PDF is password protected. Please remove the password and try again."
                )
            
            # Extract text from all pages
            text_parts = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text("text")
                if text.strip():
                    text_parts.append(f"[Page {page_num + 1}]\n{text}")
            
            doc_page_count = len(doc)
            doc.close()
            
            # Check if any text was extracted
            full_text = "\n\n".join(text_parts)
            
            if not full_text.strip():
                return ExtractionResult(
                    success=False,
                    text="",
                    page_count=doc_page_count,
                    error_code="EMPTY_FILE",
                    error_message="No text could be extracted. This may be a scanned/image-based PDF."
                )
            
            # Clean the text
            full_text = self._clean_text(full_text)
            
            return ExtractionResult(
                success=True,
                text=full_text,
                page_count=doc_page_count
            )
            
        except fitz.fitz.FileDataError:
            return ExtractionResult(
                success=False,
                text="",
                page_count=0,
                error_code="CORRUPT_FILE",
                error_message="The PDF file appears to be corrupted or invalid."
            )
        except Exception as e:
            return ExtractionResult(
                success=False,
                text="",
                page_count=0,
                error_code="EXTRACTION_FAILED",
                error_message=f"Failed to extract text: {str(e)}"
            )
    
    def _clean_text(self, text: str) -> str:
        """Clean extracted text by removing excessive whitespace and artifacts."""
        # Replace multiple newlines with double newline
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Replace multiple spaces with single space
        text = re.sub(r' {2,}', ' ', text)
        
        # Remove leading/trailing whitespace from lines
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        return text.strip()
    
    def chunk_text(self, text: str, max_tokens: int | None = None) -> list[DocumentChunk]:
        """
        Split document text into chunks suitable for LLM processing.
        
        Uses a simple character-based approximation (4 chars ≈ 1 token).
        Chunks at paragraph boundaries when possible.
        
        Args:
            text: Full document text
            max_tokens: Maximum tokens per chunk (default from settings)
            
        Returns:
            List of DocumentChunk objects
        """
        if max_tokens is None:
            max_tokens = self.max_chunk_tokens
        
        # Approximate chars per chunk (4 chars ≈ 1 token)
        max_chars = max_tokens * 4
        overlap_chars = self.chunk_overlap * 4
        
        # If text fits in one chunk, return as-is
        if len(text) <= max_chars:
            return [DocumentChunk(
                text=text,
                page_start=1,
                page_end=self._count_pages(text),
                chunk_index=0
            )]
        
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(text):
            # Calculate end position
            end = start + max_chars
            
            if end >= len(text):
                # Last chunk
                chunk_text = text[start:]
            else:
                # Find a good break point (paragraph or sentence)
                break_point = self._find_break_point(text, end, start)
                chunk_text = text[start:break_point]
                end = break_point
            
            # Extract page range from chunk
            page_start, page_end = self._extract_page_range(chunk_text)
            
            chunks.append(DocumentChunk(
                text=chunk_text.strip(),
                page_start=page_start,
                page_end=page_end,
                chunk_index=chunk_index
            ))
            
            # Move start with overlap
            start = end - overlap_chars if end < len(text) else len(text)
            chunk_index += 1
        
        return chunks
    
    def _find_break_point(self, text: str, target: int, min_pos: int) -> int:
        """Find a good break point near the target position."""
        # Look for paragraph break
        para_break = text.rfind('\n\n', min_pos, target)
        if para_break > min_pos + (target - min_pos) // 2:
            return para_break + 2
        
        # Look for sentence break
        for punct in ['. ', '! ', '? ']:
            sent_break = text.rfind(punct, min_pos, target)
            if sent_break > min_pos + (target - min_pos) // 2:
                return sent_break + 2
        
        # Fall back to target position
        return target
    
    def _count_pages(self, text: str) -> int:
        """Count page markers in text."""
        matches = re.findall(r'\[Page (\d+)\]', text)
        if matches:
            return max(int(m) for m in matches)
        return 1
    
    def _extract_page_range(self, chunk_text: str) -> tuple[int, int]:
        """Extract page range from chunk text."""
        matches = re.findall(r'\[Page (\d+)\]', chunk_text)
        if matches:
            pages = [int(m) for m in matches]
            return min(pages), max(pages)
        return 1, 1
    
    def get_preview(self, text: str, max_chars: int = 500) -> str:
        """Get a preview of the extracted text."""
        if len(text) <= max_chars:
            return text
        
        # Try to break at a sentence
        preview = text[:max_chars]
        last_period = preview.rfind('. ')
        if last_period > max_chars // 2:
            return preview[:last_period + 1]
        
        return preview + "..."

