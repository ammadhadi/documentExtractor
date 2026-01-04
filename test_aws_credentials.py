"""
Script to test AWS S3 credentials and configuration.
"""
import sys
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from config import settings

def test_aws_credentials():
    """Test AWS credentials and S3 access."""
    print("="*70)
    print("AWS S3 Credentials Test")
    print("="*70)
    
    print(f"\nConfiguration:")
    print(f"  AWS Access Key ID: {settings.aws_access_key_id[:10]}..." if len(settings.aws_access_key_id) > 10 else f"  AWS Access Key ID: {settings.aws_access_key_id}")
    print(f"  AWS Secret Key: {'*' * min(len(settings.aws_secret_access_key), 20)}...")
    print(f"  AWS Region: {settings.aws_region}")
    print(f"  S3 Bucket: {settings.s3_bucket_name}")
    
    print(f"\nTesting AWS credentials...")
    
    try:
        # Test 1: Create S3 client
        print("\n1. Creating S3 client...")
        s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region
        )
        print("   ✓ S3 client created")
        
        # Test 2: List buckets (tests credentials)
        print("\n2. Testing credentials by listing buckets...")
        try:
            response = s3_client.list_buckets()
            buckets = [bucket['Name'] for bucket in response.get('Buckets', [])]
            print(f"   ✓ Credentials are valid!")
            print(f"   Found {len(buckets)} bucket(s)")
            if buckets:
                print(f"   Buckets: {', '.join(buckets[:5])}{'...' if len(buckets) > 5 else ''}")
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            if error_code == 'InvalidAccessKeyId':
                print(f"   ❌ Invalid Access Key ID")
                print(f"      The AWS Access Key ID you provided does not exist.")
                print(f"      Please check your AWS_ACCESS_KEY_ID in .env file.")
                return False
            elif error_code == 'SignatureDoesNotMatch':
                print(f"   ❌ Invalid Secret Access Key")
                print(f"      The AWS Secret Access Key is incorrect.")
                print(f"      Please check your AWS_SECRET_ACCESS_KEY in .env file.")
                return False
            else:
                print(f"   ❌ Error: {error_code}")
                print(f"      {e.response.get('Error', {}).get('Message', str(e))}")
                return False
        
        # Test 3: Check if bucket exists
        print(f"\n3. Checking if bucket '{settings.s3_bucket_name}' exists...")
        try:
            s3_client.head_bucket(Bucket=settings.s3_bucket_name)
            print(f"   ✓ Bucket exists and is accessible")
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            if error_code == '404':
                print(f"   ❌ Bucket '{settings.s3_bucket_name}' does not exist")
                print(f"      Please create the bucket in AWS S3 or check S3_BUCKET_NAME in .env")
            elif error_code == '403':
                print(f"   ❌ Access denied to bucket '{settings.s3_bucket_name}'")
                print(f"      Your credentials don't have permission to access this bucket")
            else:
                print(f"   ❌ Error checking bucket: {error_code}")
                print(f"      {e.response.get('Error', {}).get('Message', str(e))}")
            return False
        
        # Test 4: Test write permission
        print(f"\n4. Testing write permission...")
        try:
            test_key = "test_write_permission.txt"
            s3_client.put_object(
                Bucket=settings.s3_bucket_name,
                Key=test_key,
                Body=b"test",
                ContentType='text/plain'
            )
            print(f"   ✓ Write permission confirmed")
            
            # Clean up test file
            s3_client.delete_object(Bucket=settings.s3_bucket_name, Key=test_key)
            print(f"   ✓ Test file cleaned up")
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            print(f"   ❌ Write permission denied: {error_code}")
            print(f"      {e.response.get('Error', {}).get('Message', str(e))}")
            return False
        
        print("\n" + "="*70)
        print("✅ All AWS S3 tests passed!")
        print("="*70)
        return True
        
    except NoCredentialsError:
        print("\n❌ No AWS credentials found!")
        print("   Please set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in .env file")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        return False

def find_aws_region():
    """Try to find the AWS region from the bucket location."""
    print("\n" + "="*70)
    print("Finding AWS Region")
    print("="*70)
    
    try:
        s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key
        )
        
        # Get bucket location
        try:
            response = s3_client.get_bucket_location(Bucket=settings.s3_bucket_name)
            region = response.get('LocationConstraint')
            if not region:  # us-east-1 returns None
                region = 'us-east-1'
            print(f"\n✓ Bucket '{settings.s3_bucket_name}' is in region: {region}")
            print(f"\nUpdate your .env file:")
            print(f"  AWS_REGION={region}")
            return region
        except ClientError as e:
            print(f"\n❌ Could not determine bucket region: {str(e)}")
            return None
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return None

if __name__ == "__main__":
    success = test_aws_credentials()
    if not success:
        print("\n" + "="*70)
        print("Troubleshooting Tips:")
        print("="*70)
        print("1. Verify your AWS Access Key ID and Secret Access Key are correct")
        print("2. Check that the keys are active in AWS IAM")
        print("3. Ensure the keys have S3 permissions")
        print("4. Verify the S3 bucket name is correct")
        print("5. Check the AWS region matches your bucket's region")
        print("\nTo find your bucket's region, the script will try to detect it...")
        find_aws_region()
    
    sys.exit(0 if success else 1)

