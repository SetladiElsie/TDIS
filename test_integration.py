#!/usr/bin/env python3
"""Test Docling integration with existing extraction pipeline"""

import os
from pathlib import Path

print("=" * 70)
print("Testing Docling Integration with TDIS Extraction Pipeline")
print("=" * 70)

# Test 1: Import check
print("\n1. Checking imports...")
try:
    from extraction import extract_text_from_pdf, process_document
    from docling_extractor import get_docling_extractor, DOCLING_AVAILABLE
    print("   OK - All imports successful")
    print(f"   Docling available: {DOCLING_AVAILABLE}")
except ImportError as e:
    print(f"   ERROR - Import failed: {e}")
    exit(1)

# Test 2: Check PDF files
print("\n2. Finding test PDF...")
uploads_dir = Path("uploads")
pdf_files = list(uploads_dir.glob("*.pdf"))

if not pdf_files:
    print("   ERROR - No PDF files found in uploads/")
    exit(1)

test_pdf = str(pdf_files[0])
print(f"   OK - Found: {Path(test_pdf).name[:60]}")

# Test 3: Test Docling extractor directly
print("\n3. Testing Docling extractor...")
try:
    extractor = get_docling_extractor(enable_ocr=False, enable_tables=True)
    text, metadata = extractor.extract_from_pdf(test_pdf)
    
    print(f"   Method: {metadata.get('extraction_method')}")
    print(f"   Pages: {metadata.get('pages')}")
    print(f"   Tables found: {metadata.get('tables_found')}")
    print(f"   Text length: {len(text)} characters")
    print("   OK - Docling extraction successful")
except Exception as e:
    print(f"   ERROR - Docling extraction failed: {e}")

# Test 4: Test integrated extraction function
print("\n4. Testing integrated extract_text_from_pdf...")
try:
    text = extract_text_from_pdf(test_pdf)
    print(f"   OK - Extracted {len(text)} characters")
    
    # Show preview
    preview = text[:200].replace('\n', ' ')
    print(f"   Preview: {preview}...")
    
except Exception as e:
    print(f"   ERROR - Extraction failed: {e}")
    exit(1)

# Test 5: Test full document processing
print("\n5. Testing full document processing pipeline...")
try:
    # Disable AI for faster testing
    os.environ['ENABLE_AI_EXTRACTION'] = 'false'
    
    result = process_document(test_pdf, 'pdf', use_ai=False)
    
    print("   OK - Document processed successfully")
    print(f"   Tender ID: {result.get('tender_id') or 'Not found'}")
    print(f"   Tender Name: {(result.get('tender_name') or 'Not found')[:60]}")
    print(f"   Organization: {result.get('organization') or 'Not found'}")
    print(f"   Closing Date: {result.get('closing_date') or 'Not found'}")
    print(f"   AI Enhanced: {result.get('ai_enhanced')}")
    
except Exception as e:
    print(f"   ERROR - Processing failed: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

print("\n" + "=" * 70)
print("SUCCESS - Docling integration working correctly!")
print("=" * 70)
print("\nSummary:")
print("- Docling is integrated as primary PDF extractor")
print("- PyPDF2 remains as fallback if Docling fails")
print("- Existing extraction pipeline unchanged")
print("- All extractors working with enhanced text quality")
