import os
import json
import boto3
import uuid
import time

# Initialize AWS SDK clients for DynamoDB and SNS
dynamodb = boto3.resource('dynamodb')
sns = boto3.client('sns')

# Environment variables for table names and SNS topic ARN
SIGNUP_TABLE = os.environ['SIGNUP_TABLE']
FEEDBACK_TABLE = os.environ['FEEDBACK_TABLE']
HOMEWORK_TABLE = os.environ['HOMEWORK_TABLE']
SNS_TOPIC_ARN = os.environ['SNS_TOPIC_ARN']

def lambda_handler(event, context):
    print("EVENT RECEIVED:", json.dumps(event))  # Debug log entire event

    # Get HTTP method, support both possible event shapes
    method = event.get('httpMethod') or event.get('requestContext', {}).get('http', {}).get('method')

    # Handle OPTIONS (CORS preflight) immediately
    if method == 'OPTIONS':
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "https://physicstutors.org",
                "Access-Control-Allow-Methods": "GET,POST,PUT,OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type,Authorization,X-Amz-Date,X-Api-Key,X-Amz-Security-Token",
                "Access-Control-Max-Age": "3600"
            },
            "body": ""
        }

    # For other methods, proceed with normal handling
    try:
        if 'body' not in event or not event['body']:
            # Defensive check for missing body
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Missing request body."})
            }

        body = json.loads(event['body'])
        action = body.get('action')

        item = body.copy()
        item['id'] = str(uuid.uuid4())
        item['SignupTime'] = str(int(time.time()))

        if action == 'signup':
            if 'email' in item:
                item['Email'] = item.pop('email')

            table = dynamodb.Table(SIGNUP_TABLE)
            table.put_item(Item=item)

            sns.publish(TopicArn=SNS_TOPIC_ARN, Subject="New Signup", Message=json.dumps(item))

        elif action == 'feedback':
            if 'email' in item:
                item['Email'] = item.pop('email')

            table = dynamodb.Table(FEEDBACK_TABLE)
            table.put_item(Item=item)

            sns.publish(TopicArn=SNS_TOPIC_ARN, Subject="New Feedback", Message=json.dumps(item))

        elif action == 'homeworkhelpsubmission':
            if 'email' in item:
                item['Email'] = item.pop('email')
            elif 'studentemail' in item:
                item['Email'] = item.pop('studentemail')
            else:
                return {
                    "statusCode": 400,
                    "body": json.dumps({"error": "Missing email for homework upload."})
                }

            table = dynamodb.Table(HOMEWORK_TABLE)
            table.put_item(Item=item)

            sns.publish(TopicArn=SNS_TOPIC_ARN, Subject="New Homework Upload", Message=json.dumps(item))

        else:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Invalid action."})
            }

        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "https://physicstutors.org"
            },
            "body": json.dumps({"message": "Success"})
        }

    except Exception as e:
        print("ERROR:", str(e))
        return {
            "statusCode": 500,
            "headers": {
                "Access-Control-Allow-Origin": "https://physicstutors.org"
            },
            "body": json.dumps({"error": str(e)})
        }
