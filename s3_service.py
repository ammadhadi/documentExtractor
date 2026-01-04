"""
AWS S3 service for file uploads.
"""
import boto3
from botocore.exceptions import ClientError
from typing import Optional
import logging
from datetime import datetime
from config import settings

logger = logging.getLogger(__name__)


class S3Service:
    """AWS S3 service handler."""
    
    def __init__(self):
        self._s3_client = None
        self._bucket_name = None
    
    @property
    def s3_client(self):
        """Lazy-load S3 client to ensure fresh credentials."""
        if self._s3_client is None:
            self._s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
                region_name=settings.aws_region
            )
        return self._s3_client
    
    @property
    def bucket_name(self):
        """Get bucket name from settings."""
        if self._bucket_name is None:
            self._bucket_name = settings.s3_bucket_name
        return self._bucket_name
    
    def _refresh_client(self):
        """Refresh S3 client (useful if credentials change)."""
        self._s3_client = None
    
    def upload_file(self, file_content: bytes, filename: str, folder: Optional[str] = None) -> str:
        """
        Upload a file to S3.
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            folder: Optional folder path in S3
            
        Returns:
            S3 key (path) of the uploaded file
        """
        try:
            # Generate unique key with timestamp
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            if folder:
                s3_key = f"{folder}/{timestamp}_{filename}"
            else:
                s3_key = f"{timestamp}_{filename}"
            
            # Upload file
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=file_content,
                ContentType='text/csv'
            )
            
            logger.info(f"File uploaded to S3: {s3_key}")
            return s3_key
            
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_message = e.response.get('Error', {}).get('Message', str(e))
            logger.error(f"S3 upload failed: {error_code} - {error_message}")
            
            # Provide more helpful error messages
            if error_code == 'InvalidAccessKeyId':
                raise Exception(
                    f"AWS Access Key ID is invalid or does not exist. "
                    f"Please check your AWS_ACCESS_KEY_ID in .env file."
                )
            elif error_code == 'SignatureDoesNotMatch':
                raise Exception(
                    f"AWS Secret Access Key is incorrect. "
                    f"Please check your AWS_SECRET_ACCESS_KEY in .env file."
                )
            elif error_code == 'NoSuchBucket':
                raise Exception(
                    f"S3 bucket '{self.bucket_name}' does not exist. "
                    f"Please check your S3_BUCKET_NAME in .env file."
                )
            elif error_code == 'AccessDenied':
                raise Exception(
                    f"Access denied to S3 bucket '{self.bucket_name}'. "
                    f"Please check your AWS credentials have permission to write to this bucket."
                )
            else:
                raise Exception(f"Failed to upload file to S3: {error_code} - {error_message}")
    
    def get_file_url(self, s3_key: str, expiration: int = 3600) -> str:
        """
        Generate a presigned URL for file access.
        
        Args:
            s3_key: S3 key of the file
            expiration: URL expiration time in seconds (default 1 hour)
            
        Returns:
            Presigned URL
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': s3_key},
                ExpiresIn=expiration
            )
            return url
        except ClientError as e:
            logger.error(f"Failed to generate presigned URL: {str(e)}")
            raise Exception(f"Failed to generate file URL: {str(e)}")


# Global S3 service instance
s3_service = S3Service()

