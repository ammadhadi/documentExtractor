"""
AI service for document analysis using OpenAI or AWS Textract.
"""
import logging
from typing import Dict, Any, Optional
import base64
from io import BytesIO
from PIL import Image
import json

logger = logging.getLogger(__name__)


class AIService:
    """AI service for document analysis."""
    
    def __init__(self):
        self.openai_client = None
        self._init_openai()
    
    def _init_openai(self):
        """Initialize OpenAI client if API key is available."""
        try:
            from config import settings
            if settings.openai_api_key and settings.openai_api_key != "your-openai-api-key-here":
                try:
                    from openai import OpenAI
                    self.openai_client = OpenAI(api_key=settings.openai_api_key)
                    logger.info("OpenAI client initialized")
                except ImportError:
                    logger.warning("OpenAI library not installed. Install with: pip install openai")
            else:
                logger.info("OpenAI API key not configured. Document analysis will use basic keyword matching.")
        except Exception as e:
            logger.warning(f"OpenAI initialization failed: {str(e)}")
    
    def _encode_image(self, image_bytes: bytes) -> str:
        """Encode image to base64 for OpenAI vision API."""
        return base64.b64encode(image_bytes).decode('utf-8')
    
    def _extract_text_from_pdf(self, pdf_bytes: bytes) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            from PyPDF2 import PdfReader
            pdf_reader = PdfReader(BytesIO(pdf_bytes))
            logger.info(f"PDF has {len(pdf_reader.pages)} pages")
            
            for i, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                        logger.debug(f"Extracted {len(page_text)} characters from page {i+1}")
                except Exception as page_error:
                    logger.warning(f"Failed to extract text from page {i+1}: {str(page_error)}")
                    continue
            
            if not text.strip():
                # Try alternative extraction method
                logger.info("Trying alternative PDF extraction method...")
                try:
                    import pdfplumber
                    with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
                        for page in pdf.pages:
                            page_text = page.extract_text()
                            if page_text:
                                text += page_text + "\n"
                except ImportError:
                    logger.warning("pdfplumber not installed. Install with: pip install pdfplumber")
                except Exception as e:
                    logger.warning(f"Alternative PDF extraction also failed: {str(e)}")
            
            if text.strip():
                logger.info(f"Successfully extracted {len(text)} characters from PDF")
            else:
                logger.warning("No text could be extracted from PDF. File might be image-based or encrypted.")
            
            return text.strip()
            
        except ImportError:
            logger.error("PyPDF2 not installed. Install with: pip install PyPDF2")
            return ""
        except Exception as e:
            logger.error(f"PDF extraction failed: {str(e)}", exc_info=True)
            return ""
    
    def analyze_document(self, file_content: bytes, filename: str, file_type: str) -> Dict[str, Any]:
        """
        Analyze document and extract information.
        
        Args:
            file_content: Document file content as bytes
            filename: Original filename
            file_type: File type (pdf, jpg, png)
            
        Returns:
            Dictionary with classification and extracted data
        """
        try:
            if not self.openai_client:
                # Fallback to basic analysis without AI
                return self._basic_analysis(file_content, filename, file_type)
            
            # Extract text from document
            if file_type.lower() == 'pdf':
                text = self._extract_text_from_pdf(file_content)
            elif file_type.lower() in ['jpg', 'jpeg', 'png']:
                # Use OpenAI Vision API for images
                base64_image = self._encode_image(file_content)
                text = self._extract_text_from_image(base64_image)
            else:
                return self._basic_analysis(file_content, filename, file_type)
            
            if not text.strip():
                return self._basic_analysis(file_content, filename, file_type)
            
            # Classify document
            classification = self._classify_document(text)
            
            # Extract data based on classification
            if classification['type'] == 'Invoice':
                extracted_data = self._extract_invoice_data(text)
            else:
                extracted_data = self._extract_information_data(text)
            
            return {
                'classification': classification,
                'extracted_data': extracted_data,
                'raw_text': text[:1000]  # Store first 1000 chars
            }
            
        except Exception as e:
            logger.error(f"Document analysis failed: {str(e)}")
            return self._basic_analysis(file_content, filename, file_type)
    
    def _extract_text_from_image(self, base64_image: str) -> str:
        """Extract text from image using OpenAI Vision API."""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Extract all text from this image. Return only the extracted text, no additional commentary."
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1000
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Image text extraction failed: {str(e)}")
            return ""
    
    def _classify_document(self, text: str) -> Dict[str, Any]:
        """Classify document as Invoice or Information."""
        try:
            prompt = f"""Analyze the following document text and classify it as either "Invoice" or "Information".

Document text:
{text[:2000]}

Respond with JSON only in this format:
{{
    "type": "Invoice" or "Information",
    "confidence": 0.0-1.0,
    "reason": "brief explanation"
}}"""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a document classification expert. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=200
            )
            
            result_text = response.choices[0].message.content.strip()
            # Remove markdown code blocks if present
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            classification = json.loads(result_text.strip())
            return classification
            
        except Exception as e:
            logger.error(f"Document classification failed: {str(e)}")
            # Fallback classification
            text_lower = text.lower()
            invoice_keywords = ['invoice', 'bill', 'total', 'amount', 'payment', 'due date', 'customer', 'provider']
            is_invoice = any(keyword in text_lower for keyword in invoice_keywords)
            return {
                'type': 'Invoice' if is_invoice else 'Information',
                'confidence': 0.7 if is_invoice else 0.6,
                'reason': 'Keyword-based classification'
            }
    
    def _extract_invoice_data(self, text: str) -> Dict[str, Any]:
        """Extract invoice data from text."""
        try:
            prompt = f"""Extract invoice data from the following text. Return JSON only.

Text:
{text[:3000]}

Extract and return JSON with this structure:
{{
    "customer": {{
        "name": "customer name or null",
        "address": "customer address or null"
    }},
    "provider": {{
        "name": "provider name or null",
        "address": "provider address or null"
    }},
    "invoice_number": "invoice number or null",
    "invoice_date": "date or null",
    "products": [
        {{
            "name": "product name",
            "quantity": "quantity",
            "unit_price": "unit price",
            "total": "total price"
        }}
    ],
    "total": "total amount or null"
}}"""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an invoice data extraction expert. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=1000
            )
            
            result_text = response.choices[0].message.content.strip()
            # Remove markdown code blocks if present
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            invoice_data = json.loads(result_text.strip())
            return invoice_data
            
        except Exception as e:
            logger.error(f"Invoice data extraction failed: {str(e)}")
            return {
                "customer": {"name": None, "address": None},
                "provider": {"name": None, "address": None},
                "invoice_number": None,
                "invoice_date": None,
                "products": [],
                "total": None
            }
    
    def _extract_information_data(self, text: str) -> Dict[str, Any]:
        """Extract information document data."""
        try:
            prompt = f"""Analyze the following document text and extract:
1. Description
2. Summary (2-3 sentences)
3. Sentiment (positive, negative, or neutral)

Text:
{text[:3000]}

Return JSON only:
{{
    "description": "main description",
    "summary": "2-3 sentence summary",
    "sentiment": "positive/negative/neutral"
}}"""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a document analysis expert. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content.strip()
            # Remove markdown code blocks if present
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]
            
            info_data = json.loads(result_text.strip())
            return info_data
            
        except Exception as e:
            logger.error(f"Information data extraction failed: {str(e)}")
            return {
                "description": text[:200] if text else "No description available",
                "summary": text[:500] if text else "No summary available",
                "sentiment": "neutral"
            }
    
    def _basic_analysis(self, file_content: bytes, filename: str, file_type: str) -> Dict[str, Any]:
        """Basic analysis without AI (fallback)."""
        text = ""
        if file_type.lower() == 'pdf':
            text = self._extract_text_from_pdf(file_content)
        
        return self._basic_analysis_with_text(text, filename, file_type)
    
    def _basic_analysis_with_text(self, text: str, filename: str, file_type: str) -> Dict[str, Any]:
        """Basic analysis with extracted text."""
        filename_lower = filename.lower()
        
        # Check filename first (strong indicator)
        filename_invoice_keywords = ['invoice', 'bill', 'receipt', 'statement']
        is_invoice_from_filename = any(keyword in filename_lower for keyword in filename_invoice_keywords)
        
        # Check text content
        text_lower = text.lower() if text else ""
        invoice_keywords = ['invoice', 'bill', 'total', 'amount', 'payment', 'due date', 'customer', 'provider', 'invoice number', 'invoice date', 'subtotal', 'tax', 'balance due']
        is_invoice_from_text = any(keyword in text_lower for keyword in invoice_keywords) if text else False
        
        # Combine both checks
        is_invoice = is_invoice_from_filename or is_invoice_from_text
        
        # Set confidence based on available information
        if is_invoice_from_filename and text and len(text) > 50:
            confidence = 0.8  # High confidence: filename + text both indicate invoice
        elif is_invoice_from_filename:
            confidence = 0.7  # Good confidence: filename indicates invoice
        elif is_invoice_from_text and len(text) > 50:
            confidence = 0.7  # Good confidence: text indicates invoice
        elif text and len(text) > 50:
            confidence = 0.6  # Medium confidence: have text but unclear
        else:
            confidence = 0.5  # Low confidence: minimal information
        
        extracted_data = {}
        if is_invoice and text:
            # Try to extract basic invoice info using regex
            import re
            # Look for invoice number patterns
            invoice_num_match = re.search(r'invoice\s*(?:number|#|no\.?)?\s*:?\s*([A-Z0-9\-]+)', text, re.IGNORECASE)
            invoice_number = invoice_num_match.group(1) if invoice_num_match else None
            
            # Look for date patterns
            date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text)
            invoice_date = date_match.group(1) if date_match else None
            
            # Look for total amount
            total_match = re.search(r'total\s*:?\s*\$?([\d,]+\.?\d*)', text, re.IGNORECASE)
            total = total_match.group(1) if total_match else None
            
            extracted_data = {
                "customer": {"name": None, "address": None},
                "provider": {"name": None, "address": None},
                "invoice_number": invoice_number,
                "invoice_date": invoice_date,
                "products": [],
                "total": total,
                "raw_text": text[:500]
            }
        else:
            # Basic sentiment analysis
            positive_words = ['good', 'excellent', 'great', 'success', 'positive', 'approved']
            negative_words = ['bad', 'poor', 'failed', 'error', 'rejected', 'negative']
            
            text_lower = text.lower() if text else ""
            positive_count = sum(1 for word in positive_words if word in text_lower)
            negative_count = sum(1 for word in negative_words if word in text_lower)
            
            if positive_count > negative_count:
                sentiment = "positive"
            elif negative_count > positive_count:
                sentiment = "negative"
            else:
                sentiment = "neutral"
            
            extracted_data = {
                "description": text[:200] if text else "No description available",
                "summary": text[:500] if text else "No summary available",
                "sentiment": sentiment,
                "raw_text": text[:500] if text else "Unable to extract text"
            }
        
        return {
            'classification': {
                'type': 'Invoice' if is_invoice else 'Information',
                'confidence': confidence,
                'reason': 'Basic keyword analysis (AI not available)' if not text else 'Keyword-based classification with extracted text'
            },
            'extracted_data': extracted_data,
            'raw_text': text[:1000] if text else ""
        }


# Global AI service instance
ai_service = AIService()

