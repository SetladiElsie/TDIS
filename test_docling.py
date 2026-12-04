#!/usr/bin/env python3
"""
Test Docling independently before integrating into the application.
This script will test document parsing with Docling on a sample PDF.
"""

import sys
from pathlib import Path
from docling.document_converter import DocumentConverter

def test_docling_basic():
    """Test basic Docling functionality"""
    print("=" * 70)
    print("Testing Docling Installation")
    print("=" * 70)
    
    try:
        # Initialize converter
        print("\n1. Initializing Docling DocumentConverter...")
        converter = DocumentConverter()
        print("   ✅ DocumentConverter initialized successfully")
        
        # Find a test PDF
        uploads_dir = Path("uploads")
        pdf_files = list(uploads_dir.glob("*.pdf"))
        
        if not pdf_files:
            print("\n   ⚠️  No PDF files found in uploads/ directory")
            print("   📝 To test Docling, add a PDF file to the uploads/ folder")
            return
        
        # Use the first PDF found
        test_pdf = pdf_files[0]
        print(f"\n2. Testing with document: {test_pdf.name}")
        print(f"   File size: {test_pdf.stat().st_size / 1024:.2f} KB")
        
        # Convert document
        print("\n3. Converting document...")
        result = converter.convert(str(test_pdf))
        
        # Display results
        print("\n4. Conversion Results:")
        print(f"   ✅ Document converted successfully")
        print(f"   📄 Document title: {result.document.name or 'No title'}")
        
        # Get text content
        markdown_text = result.document.export_to_markdown()
        print(f"   📝 Extracted text length: {len(markdown_text)} characters")
        print(f"   📊 Number of pages: {len(result.document.pages)}")
        
        # Show preview of extracted text
        print("\n5. Text Preview (first 500 characters):")
        print("   " + "-" * 66)
        preview = markdown_text[:500].replace('\n', '\n   ')
        print(f"   {preview}")
        if len(markdown_text) > 500:
            print("   ...")
        print("   " + "-" * 66)
        
        # Show document structure
        print("\n6. Document Structure:")
        for i, page in enumerate(result.document.pages[:3]):  # Show first 3 pages
            print(f"   Page {i+1}:")
            print(f"     - Dimensions: {page.size.width:.1f} x {page.size.height:.1f}")
            print(f"     - Elements: {len(page.cells)} items")
        
        if len(result.document.pages) > 3:
            print(f"   ... and {len(result.document.pages) - 3} more pages")
        
        print("\n" + "=" * 70)
        print("✅ Docling is working correctly!")
        print("=" * 70)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error testing Docling: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_docling_advanced():
    """Test advanced Docling features"""
    print("\n" + "=" * 70)
    print("Testing Advanced Docling Features")
    print("=" * 70)
    
    try:
        from docling.datamodel.base_models import InputFormat
        from docling.document_converter import DocumentConverter, PdfFormatOption
        from docling.datamodel.pipeline_options import PdfPipelineOptions
        
        print("\n1. Testing with custom pipeline options...")
        
        # Configure pipeline options
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = True  # Enable OCR
        pipeline_options.do_table_structure = True  # Enable table detection
        
        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
            }
        )
        
        print("   ✅ Advanced converter initialized")
        print("   - OCR enabled: Yes")
        print("   - Table structure detection: Yes")
        
        # Find a test document
        uploads_dir = Path("uploads")
        pdf_files = list(uploads_dir.glob("*.pdf"))
        
        if not pdf_files:
            print("\n   ⚠️  No PDF files found for advanced testing")
            return
        
        test_pdf = pdf_files[0]
        print(f"\n2. Processing document: {test_pdf.name}")
        
        result = converter.convert(str(test_pdf))
        
        # Analyze tables
        tables_found = 0
        for page in result.document.pages:
            for cell in page.cells:
                if hasattr(cell, 'type') and 'table' in str(cell.type).lower():
                    tables_found += 1
        
        print(f"\n3. Advanced Analysis Results:")
        print(f"   📊 Tables detected: {tables_found}")
        print(f"   📄 Total pages analyzed: {len(result.document.pages)}")
        
        # Export to different formats
        print("\n4. Testing export formats:")
        
        # Markdown
        md_text = result.document.export_to_markdown()
        print(f"   ✅ Markdown export: {len(md_text)} characters")
        
        # JSON (via dict)
        doc_dict = result.document.export_to_dict()
        print(f"   ✅ JSON/Dict export: {len(str(doc_dict))} characters")
        
        print("\n" + "=" * 70)
        print("✅ Advanced features working correctly!")
        print("=" * 70)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error testing advanced features: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n>>> Starting Docling Independent Test\n")
    
    # Run basic test
    basic_success = test_docling_basic()
    
    if basic_success:
        # Run advanced test
        advanced_success = test_docling_advanced()
        
        if advanced_success:
            print("\n>>> All tests passed! Docling is ready for integration.")
            sys.exit(0)
        else:
            print("\n⚠️  Basic test passed, but advanced features need attention.")
            sys.exit(1)
    else:
        print("\n❌ Basic test failed. Please check the error messages above.")
        sys.exit(1)
