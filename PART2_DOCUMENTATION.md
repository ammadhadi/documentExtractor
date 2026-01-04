# Part 2: Document Analysis & Historical Module

## Overview

This module adds document analysis capabilities and event logging to the application.

## Features

### 1. Document Analysis Module

#### Upload and Analyze Documents
- **Endpoint**: `POST /api/v1/documents/upload`
- **Supported Formats**: PDF, JPG, JPEG, PNG
- **Authentication**: Required (JWT token)

#### Automatic Classification
Documents are automatically classified as:
- **Invoice**: Contains economic/financial data
- **Information**: General text documents

#### Data Extraction

**For Invoices:**
- Customer (name and address)
- Provider (name and address)
- Invoice number
- Invoice date
- Products (quantity, name, unit price, total)
- Total amount

**For Information Documents:**
- Description
- Summary (2-3 sentences)
- Sentiment analysis (positive, negative, or neutral)

#### Additional Endpoints

- `GET /api/v1/documents` - List all documents (with pagination and filters)
- `GET /api/v1/documents/{document_id}` - Get detailed document information

### 2. Historical Module

#### Event Logging
All application events are automatically logged:
- Document Uploads
- AI Analysis
- User Interactions (login, token renewal, etc.)
- File Uploads

#### Event Information
Each event includes:
- Event ID
- Type (Document Upload, AI, User Interaction)
- Description
- Date and Time
- User ID (if applicable)
- Metadata (JSON)

#### Endpoints

- `GET /api/v1/events` - Get events with filters
  - Filter by type
  - Filter by description (partial match)
  - Filter by date range
  - Limit results

- `GET /api/v1/events/export` - Export events to Excel
  - Same filters as GET endpoint
  - Downloads Excel file with all event data

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

New dependencies added:
- `openai` - For AI document analysis
- `openpyxl` - For Excel export
- `Pillow` - For image processing
- `PyPDF2` - For PDF text extraction

### 2. Configure OpenAI (Optional but Recommended)

Add to your `.env` file:

```env
OPENAI_API_KEY=your-openai-api-key-here
```

**Note**: If OpenAI API key is not configured, the system will use basic keyword-based classification. For best results, configure OpenAI.

### 3. Initialize Database Tables

The new tables (`documents` and `events`) are automatically created when the application starts. You can also manually initialize:

```python
from database import init_database
init_database()
```

## API Usage Examples

### Upload and Analyze Document

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@invoice.pdf"
```

**Response:**
```json
{
  "document_id": 1,
  "filename": "invoice.pdf",
  "file_type": "pdf",
  "document_type": "Invoice",
  "classification_confidence": 0.95,
  "extracted_data": {
    "customer": {
      "name": "John Doe",
      "address": "123 Main St"
    },
    "provider": {
      "name": "ABC Company",
      "address": "456 Business Ave"
    },
    "invoice_number": "INV-2024-001",
    "invoice_date": "2024-01-15",
    "products": [
      {
        "name": "Product A",
        "quantity": "2",
        "unit_price": "50.00",
        "total": "100.00"
      }
    ],
    "total": "100.00"
  },
  "s3_key": "documents/20240115_143022_invoice.pdf",
  "message": "Document analyzed and classified as Invoice"
}
```

### Get Events with Filters

```bash
curl -X GET "http://localhost:8000/api/v1/events?event_type=Document%20Upload&limit=50" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Export Events to Excel

```bash
curl -X GET "http://localhost:8000/api/v1/events/export?start_date=2024-01-01T00:00:00" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -o events_export.xlsx
```

## AI Service Configuration

### OpenAI Integration

The system uses OpenAI GPT models for:
- Document classification
- Text extraction from images (Vision API)
- Invoice data extraction
- Information document summarization and sentiment analysis

**Models Used:**
- `gpt-3.5-turbo` - For classification and text extraction
- `gpt-4-vision-preview` - For image text extraction (if available)

### Fallback Mode

If OpenAI is not configured:
- Uses basic keyword matching for classification
- Extracts text from PDFs using PyPDF2
- Provides basic document information

## Database Schema

### Documents Table
- `id` - Primary key
- `filename` - Original filename
- `file_type` - File extension (pdf, jpg, png)
- `s3_key` - S3 storage key
- `document_type` - Classification (Invoice/Information)
- `uploaded_by` - User ID
- `uploaded_at` - Timestamp
- `extracted_data` - JSON with extracted data
- `classification_confidence` - Confidence score (0-1)

### Events Table
- `id` - Primary key (Event ID)
- `event_type` - Type of event
- `event_description` - Event description
- `created_by` - User ID (nullable)
- `created_at` - Timestamp
- `metadata` - JSON metadata

## Event Types

- **Document Upload** - When a document is uploaded
- **AI** - When AI analysis is performed
- **User Interaction** - Login, token renewal, etc.
- **File Upload** - CSV file uploads

## Security

- All endpoints require JWT authentication
- Documents are stored securely in S3
- Event logs include user information for audit trails

## Performance Notes

- Document analysis may take 5-30 seconds depending on document size and AI service
- Large documents are processed asynchronously
- Excel exports are limited to 10,000 events for performance

## Troubleshooting

### OpenAI API Errors
- Verify API key is correct in `.env`
- Check API quota/billing
- Ensure OpenAI library is installed: `pip install openai`

### Document Analysis Fails
- Check file format is supported (PDF, JPG, PNG)
- Verify file is not corrupted
- Check logs for specific error messages

### Excel Export Issues
- Ensure `openpyxl` is installed: `pip install openpyxl`
- Check file permissions for download

