"""
Test script to diagnose PDF extraction issues.
"""
import sys
from io import BytesIO
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_pdf_extraction(pdf_path: str):
    """Test PDF text extraction with different methods."""
    print(f"Testing PDF extraction for: {pdf_path}")
    print("="*70)
    
    try:
        with open(pdf_path, 'rb') as f:
            pdf_bytes = f.read()
        
        print(f"File size: {len(pdf_bytes)} bytes")
        
        # Method 1: PyPDF2
        print("\n1. Testing PyPDF2...")
        try:
            from PyPDF2 import PdfReader
            pdf_reader = PdfReader(BytesIO(pdf_bytes))
            print(f"   Pages: {len(pdf_reader.pages)}")
            
            text_pypdf2 = ""
            for i, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text_pypdf2 += page_text + "\n"
                        print(f"   Page {i+1}: {len(page_text)} characters")
                except Exception as e:
                    print(f"   Page {i+1} error: {str(e)}")
            
            if text_pypdf2.strip():
                print(f"   ✓ Success! Extracted {len(text_pypdf2)} characters")
                print(f"   Preview: {text_pypdf2[:200]}...")
            else:
                print("   ✗ No text extracted")
        except ImportError:
            print("   ✗ PyPDF2 not installed")
        except Exception as e:
            print(f"   ✗ Error: {str(e)}")
        
        # Method 2: pdfplumber
        print("\n2. Testing pdfplumber...")
        try:
            import pdfplumber
            with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
                print(f"   Pages: {len(pdf.pages)}")
                
                text_plumber = ""
                for i, page in enumerate(pdf.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text_plumber += page_text + "\n"
                            print(f"   Page {i+1}: {len(page_text)} characters")
                    except Exception as e:
                        print(f"   Page {i+1} error: {str(e)}")
                
                if text_plumber.strip():
                    print(f"   ✓ Success! Extracted {len(text_plumber)} characters")
                    print(f"   Preview: {text_plumber[:200]}...")
                else:
                    print("   ✗ No text extracted")
        except ImportError:
            print("   ✗ pdfplumber not installed (pip install pdfplumber)")
        except Exception as e:
            print(f"   ✗ Error: {str(e)}")
        
        # Check if PDF is image-based
        print("\n3. Checking PDF properties...")
        try:
            from PyPDF2 import PdfReader
            pdf_reader = PdfReader(BytesIO(pdf_bytes))
            if pdf_reader.is_encrypted:
                print("   ⚠ PDF is encrypted/password protected")
            else:
                print("   ✓ PDF is not encrypted")
        except:
            pass
        
        print("\n" + "="*70)
        print("Recommendations:")
        print("- If no text extracted, PDF might be image-based (scanned document)")
        print("- For image-based PDFs, use OpenAI Vision API or OCR tools")
        print("- Install pdfplumber for better extraction: pip install pdfplumber")
        
    except FileNotFoundError:
        print(f"Error: File not found: {pdf_path}")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_pdf_extraction.py <path_to_pdf>")
        sys.exit(1)
    
    test_pdf_extraction(sys.argv[1])

