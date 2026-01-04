"""
Event logging service for tracking application events.
"""
import logging
from datetime import datetime
from typing import Optional, Dict, Any
import json
from database import db

logger = logging.getLogger(__name__)


class EventLogger:
    """Service for logging application events."""
    
    EVENT_TYPES = {
        'DOCUMENT_UPLOAD': 'Document Upload',
        'AI_ANALYSIS': 'AI',
        'USER_INTERACTION': 'User Interaction',
        'FILE_UPLOAD': 'File Upload',
        'LOGIN': 'User Interaction',
        'TOKEN_RENEWAL': 'User Interaction'
    }
    
    @staticmethod
    def log_event(
        event_type: str,
        description: str,
        user_id: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Log an event to the database.
        
        Args:
            event_type: Type of event (use EVENT_TYPES keys)
            description: Event description
            user_id: Optional user ID who triggered the event
            metadata: Optional metadata dictionary
            
        Returns:
            Event ID
        """
        try:
            # Get display name for event type
            event_type_display = EventLogger.EVENT_TYPES.get(event_type, event_type)
            
            # Convert metadata to JSON string
            metadata_json = json.dumps(metadata) if metadata else None
            
            # Insert event
            query = """
            INSERT INTO events (event_type, event_description, created_by, metadata)
            OUTPUT INSERTED.id
            VALUES (?, ?, ?, ?)
            """
            
            result = db.execute_query(query, (event_type_display, description, user_id, metadata_json))
            
            if result:
                event_id = result[0]['id']
                logger.info(f"Event logged: {event_type} - {description} (ID: {event_id})")
                return event_id
            else:
                logger.error("Failed to log event - no ID returned")
                return 0
                
        except Exception as e:
            logger.error(f"Failed to log event: {str(e)}")
            return 0
    
    @staticmethod
    def get_events(
        event_type: Optional[str] = None,
        description_filter: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100
    ) -> list:
        """
        Get events with optional filters.
        
        Args:
            event_type: Filter by event type
            description_filter: Filter by description (partial match)
            start_date: Filter events from this date
            end_date: Filter events until this date
            limit: Maximum number of events to return
            
        Returns:
            List of event dictionaries
        """
        try:
            query = "SELECT id, event_type, event_description, created_by, created_at, metadata FROM events WHERE 1=1"
            params = []
            
            if event_type:
                query += " AND event_type = ?"
                params.append(event_type)
            
            if description_filter:
                query += " AND event_description LIKE ?"
                params.append(f"%{description_filter}%")
            
            if start_date:
                query += " AND created_at >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND created_at <= ?"
                params.append(end_date)
            
            query += " ORDER BY created_at DESC"
            query += f" OFFSET 0 ROWS FETCH NEXT {limit} ROWS ONLY"
            
            events = db.execute_query(query, tuple(params) if params else None)
            
            # Parse metadata JSON
            for event in events:
                if event.get('metadata'):
                    try:
                        event['metadata'] = json.loads(event['metadata'])
                    except:
                        event['metadata'] = {}
                else:
                    event['metadata'] = {}
            
            return events
            
        except Exception as e:
            logger.error(f"Failed to get events: {str(e)}")
            return []


# Global event logger instance
event_logger = EventLogger()

