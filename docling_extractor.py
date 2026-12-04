"""
docling_extractor.py — Advanced PDF extraction using Docling AI models.

This module provides enhanced PDF text extraction using Docling's AI-powered
document understanding. Falls back to PyPDF2 if Docling is unavailable or fails.
"""

import os
from pathlib import Path
from typing import Dict, Optional, Tuple
from logger import get_logger

logger = get_logger(__name__)

# Check if Docling is available
try:
    from docling.document_converter import DocumentConverter
    from docling.datamodel.base_models import InputFormat
    from docling.document_converter import PdfFormatOption
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    DOCLING_AVAILABLE = True
    logger.info("Docling library available for advanced PDF extraction")
except ImportError:
    DOCLING_AVAILABLE = False
    logger.warning("Docling not available - will use PyPDF2 fallback")


class DoclingExtractor:
    """
    Enhanced PDF extractor using Docling AI models with PyPDF2 fallback.
    
    Features:
    - AI-powered layout analysis
    - Table structure preservation
    - Better handling of multi-column layouts
    - OCR support for scanned documents
    - Automatic fallback to PyPDF2 if Docling fails
    """
    
    def __init__(self, enable_ocr: bool = False, enable_tables: bool = True):
        """
        Initialize Docling extractor.
        
        Args:
            enable_ocr: Enable OCR for scanned documents (slower but more accurate)
            enable_tables: Enable table structure detection
        """
        self.enable_ocr = enable_ocr
        self.enable_tables = enable_tables
        self.converter = None
        
        if DOCLING_AVAILABLE:
            try:
                # Configure pipeline options
                pipeline_options = PdfPipelineOptions()
                pipeline_options.do_ocr = enable_ocr
                pipeline_options.do_table_structure = enable_tables
                
                # Initialize converter with options
                self.converter = DocumentConverter(
                    format_options={
                        InputFormat.PDF: PdfFormatOption(
                            pipeline_options=pipeline_options
                        )
                    }
                )
                logger.info(f"Docling converter initialized (OCR: {enable_ocr}, Tables: {enable_tables})")
            except Exception as e:
                logger.error(f"Failed to initialize Docling converter: {e}")
                self.converter = None
    
    def extract_from_pdf(self, filepath: str) -> Tuple[str, Dict]:
        """
        Extract text and metadata from PDF using Docling.
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, metadata_dict)
            
        The metadata dict contains:
        - pages: Number of pages processed
        - tables_found: Number of tables detected
        - extraction_method: 'docling' or 'pypdf2'
        - success: True if extraction succeeded
        """
        # Validate file exists
        if not os.path.exists(filepath):
            logger.error(f"File not found: {filepath}")
            return "", {"success": False, "error": "File not found"}
        
        # Try Docling extraction first
        if self.converter is not None:
            try:
                logger.info(f"Extracting PDF with Docling: {Path(filepath).name}")
                result = self.converter.convert(str(filepath))
                
                # Export to markdown (preserves structure better than plain text)
                markdown_text = result.document.export_to_markdown()
                
                # Count tables
                tables_found = 0
                for page in result.document.pages:
                    if hasattr(page, 'cells'):
                        for cell in page.cells:
                            if hasattr(cell, 'type') and 'table' in str(cell.type).lower():
                                tables_found += 1
                
                metadata = {
                    "extraction_method": "docling",
                    "pages": len(result.document.pages),
                    "tables_found": tables_found,
                    "text_length": len(markdown_text),
                    "success": True,
                }
                
                logger.info(f"Docling extraction successful: {len(result.document.pages)} pages, {len(markdown_text)} chars")
                return markdown_text, metadata
                
            except Exception as e:
                logger.warning(f"Docling extraction failed: {e}. Falling back to PyPDF2")
        
        # Fallback to PyPDF2
        return self._fallback_pypdf2(filepath)
    
    def _fallback_pypdf2(self, filepath: str) -> Tuple[str, Dict]:
        """
        Fallback extraction using PyPDF2.
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, metadata_dict)
        """
        try:
            from PyPDF2 import PdfReader
            
            logger.info(f"Using PyPDF2 fallback for: {Path(filepath).name}")
            
            pages = []
            with open(filepath, 'rb') as f:
                reader = PdfReader(f)
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        pages.append(text)
            
            extracted_text = '\n'.join(pages)
            
            metadata = {
                "extraction_method": "pypdf2",
                "pages": len(pages),
                "tables_found": 0,  # PyPDF2 doesn't detect tables
                "text_length": len(extracted_text),
                "success": True,
            }
            
            logger.info(f"PyPDF2 extraction successful: {len(pages)} pages, {len(extracted_text)} chars")
            return extracted_text, metadata
            
        except Exception as e:
            logger.error(f"PyPDF2 fallback also failed: {e}")
            return "", {
                "extraction_method": "failed",
                "success": False,
                "error": str(e)
            }
    
    def extract_with_structure(self, filepath: str) -> Dict:
        """
        Extract text with document structure information.
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            Dict with 'text', 'structure', and 'metadata'
        """
        text, metadata = self.extract_from_pdf(filepath)
        
        # Try to extract structure if using Docling
        structure = {}
        if metadata.get("extraction_method") == "docling" and self.converter is not None:
            try:
                result = self.converter.convert(str(filepath))
                
                # Extract page-by-page structure
                pages_info = []
                for i, page in enumerate(result.document.pages):
                    page_info = {
                        "page_number": i + 1,
                        "width": page.size.width if hasattr(page, 'size') else None,
                        "height": page.size.height if hasattr(page, 'size') else None,
                        "elements": len(page.cells) if hasattr(page, 'cells') else 0,
                    }
                    pages_info.append(page_info)
                
                structure = {
                    "pages": pages_info,
                    "total_pages": len(result.document.pages),
                    "document_title": result.document.name or "Unknown",
                }
                
            except Exception as e:
                logger.warning(f"Could not extract document structure: {e}")
        
        return {
            "text": text,
            "structure": structure,
            "metadata": metadata,
        }


# Global extractor instance (lazy initialization)
_extractor_instance: Optional[DoclingExtractor] = None


def get_docling_extractor(enable_ocr: bool = False, enable_tables: bool = True) -> DoclingExtractor:
    """
    Get or create the global DoclingExtractor instance.
    
    Args:
        enable_ocr: Enable OCR (only used on first initialization)
        enable_tables: Enable table detection (only used on first initialization)
        
    Returns:
        DoclingExtractor instance
    """
    global _extractor_instance
    
    if _extractor_instance is None:
        # Read settings from environment
        env_ocr = os.getenv('DOCLING_ENABLE_OCR', 'false').lower() == 'true'
        env_tables = os.getenv('DOCLING_ENABLE_TABLES', 'true').lower() == 'true'
        
        # Use provided args or env vars
        final_ocr = enable_ocr or env_ocr
        final_tables = enable_tables and env_tables
        
        _extractor_instance = DoclingExtractor(
            enable_ocr=final_ocr,
            enable_tables=final_tables
        )
    
    return _extractor_instance


def extract_text_from_pdf_advanced(filepath: str) -> str:
    """
    Drop-in replacement for PyPDF2 extraction that uses Docling with PyPDF2 fallback.
    
    This function can directly replace `extract_text_from_pdf()` in extraction.py
    
    Args:
        filepath: Path to PDF file
        
    Returns:
        Extracted text as string
        
    Raises:
        Exception: If both Docling and PyPDF2 extraction fail
    """
    extractor = get_docling_extractor()
    text, metadata = extractor.extract_from_pdf(filepath)
    
    if not metadata.get("success", False):
        error_msg = metadata.get("error", "Unknown error")
        raise Exception(f"PDF extraction failed: {error_msg}")
    
    return text
