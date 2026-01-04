"""
Document analysis and historical module routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from typing import Optional, List
from datetime import datetime
import json
import logging
from io import BytesIO

from models import DocumentUploadResponse, EventResponse, EventFilterRequest
from dependencies import get_current_user
from s3_service import s3_service
from ai_service import ai_service
from event_logger import event_logger
from database import db

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/documents/upload", response_model=DocumentUploadResponse, tags=["Document Analysis"])
async def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Upload and analyze a document (PDF, JPG, or PNG).
    Automatically classifies and extracts data.
    """
    try:
        # Validate file type
        file_type = file.filename.split('.')[-1].lower() if '.' in file.filename else ''
        allowed_types = ['pdf', 'jpg', 'jpeg', 'png']
        
        if file_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed types: {', '.join(allowed_types)}"
            )
        
        # Read file content
        file_content = await file.read()
        
        if len(file_content) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File is empty"
            )
        
        # Analyze document with AI
        logger.info(f"Analyzing document: {file.filename}")
        analysis_result = ai_service.analyze_document(file_content, file.filename, file_type)
        
        classification = analysis_result.get('classification', {})
        document_type = classification.get('type', 'Information')
        confidence = classification.get('confidence', 0.0)
        
        # Upload to S3
        s3_key = s3_service.upload_file(file_content, file.filename, folder="documents")
        
        # Store document in database
        extracted_data_json = json.dumps(analysis_result.get('extracted_data', {}))
        
        insert_query = """
        INSERT INTO documents (filename, file_type, s3_key, document_type, uploaded_by, extracted_data, classification_confidence)
        OUTPUT INSERTED.id
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        result = db.execute_query(
            insert_query,
            (file.filename, file_type, s3_key, document_type, current_user["id_usuario"], extracted_data_json, confidence)
        )
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save document record"
            )
        
        document_id = result[0]['id']
        
        # Log event
        event_logger.log_event(
            event_type='DOCUMENT_UPLOAD',
            description=f"Document uploaded: {file.filename} (Type: {document_type})",
            user_id=current_user["id_usuario"],
            metadata={
                'document_id': document_id,
                'filename': file.filename,
                'document_type': document_type,
                'confidence': confidence
            }
        )
        
        # Log AI analysis event
        event_logger.log_event(
            event_type='AI_ANALYSIS',
            description=f"AI analysis completed for document: {file.filename}",
            user_id=current_user["id_usuario"],
            metadata={
                'document_id': document_id,
                'document_type': document_type,
                'confidence': confidence
            }
        )
        
        logger.info(f"Document uploaded and analyzed: {file.filename} (ID: {document_id})")
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            file_type=file_type,
            document_type=document_type,
            classification_confidence=confidence,
            extracted_data=analysis_result.get('extracted_data', {}),
            s3_key=s3_key,
            message=f"Document analyzed and classified as {document_type}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document upload error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}"
        )


@router.get("/documents", tags=["Document Analysis"])
async def get_documents(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    document_type: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """Get list of uploaded documents."""
    try:
        query = """
        SELECT id, filename, file_type, document_type, uploaded_at, classification_confidence
        FROM documents
        WHERE 1=1
        """
        params = []
        
        if document_type:
            query += " AND document_type = ?"
            params.append(document_type)
        
        query += " ORDER BY uploaded_at DESC"
        query += f" OFFSET {offset} ROWS FETCH NEXT {limit} ROWS ONLY"
        
        documents = db.execute_query(query, tuple(params) if params else None)
        
        return {
            "documents": documents,
            "total": len(documents),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        logger.error(f"Error getting documents: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving documents: {str(e)}"
        )


@router.get("/documents/{document_id}", tags=["Document Analysis"])
async def get_document_details(
    document_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Get detailed information about a specific document."""
    try:
        query = """
        SELECT id, filename, file_type, s3_key, document_type, uploaded_at, 
               extracted_data, classification_confidence
        FROM documents
        WHERE id = ?
        """
        
        documents = db.execute_query(query, (document_id,))
        
        if not documents:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        doc = documents[0]
        
        # Parse extracted data JSON
        if doc.get('extracted_data'):
            try:
                doc['extracted_data'] = json.loads(doc['extracted_data'])
            except:
                doc['extracted_data'] = {}
        
        return doc
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document details: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving document: {str(e)}"
        )


@router.get("/events", response_model=List[EventResponse], tags=["Historical Module"])
async def get_events(
    event_type: Optional[str] = Query(None),
    description_filter: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    current_user: dict = Depends(get_current_user)
):
    """
    Get events log with optional filters.
    Filters: event_type, description, date range.
    """
    try:
        events = event_logger.get_events(
            event_type=event_type,
            description_filter=description_filter,
            start_date=start_date,
            end_date=end_date,
            limit=limit
        )
        
        return events
        
    except Exception as e:
        logger.error(f"Error getting events: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving events: {str(e)}"
        )


@router.get("/events/export", tags=["Historical Module"])
async def export_events_to_excel(
    event_type: Optional[str] = Query(None),
    description_filter: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Export events to Excel file.
    """
    try:
        from fastapi.responses import StreamingResponse
        from openpyxl import Workbook
        from io import BytesIO
        
        # Get events
        events = event_logger.get_events(
            event_type=event_type,
            description_filter=description_filter,
            start_date=start_date,
            end_date=end_date,
            limit=10000  # Large limit for export
        )
        
        # Create Excel workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Events"
        
        # Headers
        headers = ["Event ID", "Type", "Description", "User ID", "Date/Time", "Metadata"]
        ws.append(headers)
        
        # Style headers
        from openpyxl.styles import Font, PatternFill
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
        
        # Add data
        for event in events:
            metadata_str = json.dumps(event.get('metadata', {})) if event.get('metadata') else ""
            ws.append([
                event.get('id'),
                event.get('event_type'),
                event.get('event_description'),
                event.get('created_by'),
                event.get('created_at').strftime("%Y-%m-%d %H:%M:%S") if event.get('created_at') else "",
                metadata_str
            ])
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Save to BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        # Generate filename
        filename = f"events_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        # Log export event
        event_logger.log_event(
            event_type='USER_INTERACTION',
            description=f"Events exported to Excel",
            user_id=current_user["id_usuario"],
            metadata={
                'export_type': 'events',
                'filters': {
                    'event_type': event_type,
                    'description_filter': description_filter,
                    'start_date': start_date.isoformat() if start_date else None,
                    'end_date': end_date.isoformat() if end_date else None
                }
            }
        )
        
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        logger.error(f"Error exporting events: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error exporting events: {str(e)}"
        )

