import json
import boto3
import os

s3_client = boto3.client('s3')
BUCKET = os.environ['BUCKET_NAME']

def lambda_handler(event, context):
    try:
        filename = None

        # 1. Check query parameters (for GET requests)
        if event.get('queryStringParameters'):
            filename = event['queryStringParameters'].get('filename')

        # 2. If not found and POST request, check JSON body
        if not filename and event.get('body'):
            body = json.loads(event['body'])
            filename = body.get('filename')

        # 3. If filename still not found, return error
        if not filename:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Missing filename parameter'})
            }

        # 4. Generate presigned URL
        presigned_post = s3_client.generate_presigned_post(
            Bucket=BUCKET,
            Key=f"uploads/{filename}",
            Fields={"acl": "private"},
            Conditions=[
                {"acl": "private"},
                ["content-length-range", 0, 10485760]
            ],
            ExpiresIn=3600
        )

        # 5. Return the presigned URL to caller
        return {
            'statusCode': 200,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps(presigned_post)
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
