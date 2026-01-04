# AWS S3 Setup Guide

## Finding Your AWS Region

The AWS region is the geographic location where your S3 bucket is stored. Here are common regions:

### Common AWS Regions:
- **us-east-1** - US East (N. Virginia) - Default region
- **us-east-2** - US East (Ohio)
- **us-west-1** - US West (N. California)
- **us-west-2** - US West (Oregon)
- **eu-west-1** - Europe (Ireland)
- **eu-central-1** - Europe (Frankfurt)
- **ap-southeast-1** - Asia Pacific (Singapore)
- **ap-southeast-2** - Asia Pacific (Sydney)

### How to Find Your Bucket's Region:

1. **AWS Console Method:**
   - Log into AWS Console
   - Go to S3 service
   - Click on your bucket name
   - Look at the "Properties" tab
   - The region is shown under "Bucket location"

2. **Using the Test Script:**
   ```bash
   python test_aws_credentials.py
   ```
   The script will automatically detect your bucket's region if credentials are valid.

3. **AWS CLI Method (if installed):**
   ```bash
   aws s3api get-bucket-location --bucket your-bucket-name
   ```

## Common AWS Region Codes

| Region Name | Region Code |
|------------|-------------|
| US East (N. Virginia) | us-east-1 |
| US East (Ohio) | us-east-2 |
| US West (N. California) | us-west-1 |
| US West (Oregon) | us-west-2 |
| Europe (Ireland) | eu-west-1 |
| Europe (London) | eu-west-2 |
| Europe (Frankfurt) | eu-central-1 |
| Asia Pacific (Singapore) | ap-southeast-1 |
| Asia Pacific (Sydney) | ap-southeast-2 |
| Asia Pacific (Tokyo) | ap-northeast-1 |

## Testing Your AWS Configuration

Run the test script to verify everything is set up correctly:

```bash
python test_aws_credentials.py
```

This will:
- ✅ Verify your AWS Access Key ID is valid
- ✅ Verify your AWS Secret Access Key is correct
- ✅ Check if your S3 bucket exists
- ✅ Test write permissions
- ✅ Auto-detect your bucket's region

## API Health Check

You can also check AWS connectivity via the API:

```
GET http://localhost:8000/health/aws
```

## Troubleshooting

### "InvalidAccessKeyId" Error

This means your AWS Access Key ID doesn't exist or is incorrect.

**Solutions:**
1. Double-check `AWS_ACCESS_KEY_ID` in your `.env` file
2. Make sure there are no extra spaces or quotes
3. Verify the key is active in AWS IAM
4. Create a new access key if needed

### "SignatureDoesNotMatch" Error

This means your AWS Secret Access Key is incorrect.

**Solutions:**
1. Double-check `AWS_SECRET_ACCESS_KEY` in your `.env` file
2. Make sure there are no extra spaces or quotes
3. The secret key must match the access key ID

### "NoSuchBucket" Error

The bucket name doesn't exist.

**Solutions:**
1. Verify `S3_BUCKET_NAME` in your `.env` file
2. Check the bucket name in AWS Console
3. Make sure the bucket exists in the specified region

### Wrong Region

If you get region-related errors, the bucket might be in a different region.

**Solutions:**
1. Find your bucket's actual region (see methods above)
2. Update `AWS_REGION` in your `.env` file
3. Restart the FastAPI application

## Important Notes

- **Region matters!** Your bucket must be in the region you specify
- **Restart required:** After changing `.env`, restart your FastAPI app
- **Permissions:** Your AWS user/role needs S3 read/write permissions
- **Default region:** If unsure, try `us-east-1` first (most common)

