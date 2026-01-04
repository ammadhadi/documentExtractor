"""
CSV validation utilities.
"""
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
import logging
from io import BytesIO
from models import ValidationError

logger = logging.getLogger(__name__)


class CSVValidator:
    """CSV file validator."""
    
    @staticmethod
    def validate_csv(file_content: bytes, required_columns: Optional[List[str]] = None) -> Tuple[pd.DataFrame, List[ValidationError]]:
        """
        Validate CSV file content.
        
        Args:
            file_content: CSV file content as bytes
            required_columns: Optional list of required column names
            
        Returns:
            Tuple of (DataFrame, List of ValidationErrors)
        """
        errors: List[ValidationError] = []
        
        try:
            # Read CSV into DataFrame
            df = pd.read_csv(BytesIO(file_content))
            
            # Check if file is empty
            if df.empty:
                errors.append(ValidationError(
                    row_number=0,
                    error_type="EMPTY_FILE",
                    message="The CSV file is empty"
                ))
                return df, errors
            
            # Validate required columns
            if required_columns:
                missing_columns = set(required_columns) - set(df.columns)
                if missing_columns:
                    errors.append(ValidationError(
                        row_number=0,
                        error_type="MISSING_COLUMNS",
                        message=f"Missing required columns: {', '.join(missing_columns)}"
                    ))
            
            # Validate each row
            for idx, row in df.iterrows():
                row_num = idx + 2  # +2 because CSV has header and 0-indexed
                
                # Check for empty values
                for col in df.columns:
                    value = row[col]
                    if pd.isna(value) or (isinstance(value, str) and value.strip() == ""):
                        errors.append(ValidationError(
                            row_number=row_num,
                            field=col,
                            error_type="EMPTY_VALUE",
                            message=f"Empty value in column '{col}'"
                        ))
                
                # Check for duplicate rows
                if df.duplicated().iloc[idx]:
                    errors.append(ValidationError(
                        row_number=row_num,
                        error_type="DUPLICATE_ROW",
                        message="Duplicate row detected"
                    ))
            
            # Type validation (basic checks)
            for col in df.columns:
                # Try to infer numeric columns
                if df[col].dtype == 'object':
                    # Check if numeric values are stored as strings
                    numeric_values = pd.to_numeric(df[col], errors='coerce')
                    if numeric_values.notna().sum() > 0 and numeric_values.isna().sum() > 0:
                        invalid_rows = df[numeric_values.isna()].index + 2
                        for row_idx in invalid_rows:
                            if row_idx <= len(df) + 1:  # Valid row number
                                errors.append(ValidationError(
                                    row_number=row_idx,
                                    field=col,
                                    error_type="INVALID_TYPE",
                                    message=f"Invalid numeric value in column '{col}'"
                                ))
            
            logger.info(f"CSV validation completed: {len(errors)} errors found in {len(df)} rows")
            return df, errors
            
        except pd.errors.EmptyDataError:
            errors.append(ValidationError(
                row_number=0,
                error_type="EMPTY_FILE",
                message="The CSV file is empty"
            ))
            return pd.DataFrame(), errors
        except pd.errors.ParserError as e:
            errors.append(ValidationError(
                row_number=0,
                error_type="PARSE_ERROR",
                message=f"Failed to parse CSV file: {str(e)}"
            ))
            return pd.DataFrame(), errors
        except Exception as e:
            logger.error(f"CSV validation error: {str(e)}")
            errors.append(ValidationError(
                row_number=0,
                error_type="VALIDATION_ERROR",
                message=f"Unexpected error during validation: {str(e)}"
            ))
            return pd.DataFrame(), errors

