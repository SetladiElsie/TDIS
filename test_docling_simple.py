#!/usr/bin/env python3
"""Simple Docling test without Unicode characters"""

from pathlib import Path
from docling.document_converter import DocumentConverter

print("\n" + "=" * 70)
print("Testing Docling")
print("=" * 70)

# Initialize converter
print("\n1. Initializing DocumentConverter...")
converter = DocumentConverter()
print("   OK - DocumentConverter initialized")

# Find a test PDF
uploads_dir = Path("uploads")
pdf_files = list(uploads_dir.glob("*.pdf"))

if not pdf_files:
    print("\n   WARNING: No PDF files found in uploads/")
    exit(1)

test_pdf = pdf_files[0]
print(f"\n2. Testing with: {test_pdf.name[:50]}...")
print(f"   File size: {test_pdf.stat().st_size / 1024:.2f} KB")

# Convert document
print("\n3. Converting document (this may take a few minutes)...")
print("   Downloading AI models if needed...")

try:
    result = converter.convert(str(test_pdf))
    
    # Get results
    markdown_text = result.document.export_to_markdown()
    
    print("\n4. SUCCESS!")
    print(f"   - Pages processed: {len(result.document.pages)}")
    print(f"   - Text extracted: {len(markdown_text)} characters")
    
    # Show preview
    print("\n5. Text Preview (first 300 chars):")
    print("   " + "-" * 66)
    preview = markdown_text[:300].replace('\n', '\n   ')
    print(f"   {preview}...")
    print("   " + "-" * 66)
    
    print("\n" + "=" * 70)
    print("Docling is working correctly!")
    print("=" * 70)
    print("\nNext steps:")
    print("1. Docling can extract text, tables, and structure from PDFs")
    print("2. It uses AI models for better accuracy")
    print("3. Ready to integrate into your TDIS application")
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    exit(1)
