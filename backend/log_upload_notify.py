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
    try:
        # Parse the incoming JSON body
        body = json.loads(event['body'])
        action = body.get('action')

        # Copy the request body to item and add common attributes
        item = body.copy()
        item['id'] = str(uuid.uuid4())           # Unique ID for each record
        item['SignupTime'] = str(int(time.time()))  # Convert timestamp to string

        if action == 'signup':
            # Rename 'email' key from client to 'Email' as required by DynamoDB primary key
            if 'email' in item:
                item['Email'] = item.pop('email')

            # Put item into Signups DynamoDB table
            table = dynamodb.Table(SIGNUP_TABLE)
            table.put_item(Item=item)

            # Notify via SNS of new signup
            sns.publish(TopicArn=SNS_TOPIC_ARN, Subject="New Signup", Message=json.dumps(item))

        elif action == 'feedback':
            # Rename 'email' to 'UserEmail' if DynamoDB key requires it
            if 'email' in item:
                item['Email'] = item.pop('email')

            # Put item into Feedback DynamoDB table
            table = dynamodb.Table(FEEDBACK_TABLE)
            table.put_item(Item=item)

            # Notify via SNS of new feedback
            sns.publish(TopicArn=SNS_TOPIC_ARN, Subject="New Feedback", Message=json.dumps(item))

        elif action == 'homeworkhelpsubmission':
            # For homeworkhelpsubmission, map 'email' or 'studentemail' to 'Email' for DynamoDB key
            if 'email' in item:
                item['Email'] = item.pop('email')
            elif 'studentemail' in item:
                item['Email'] = item.pop('studentemail')
            else:
                return {
                    "statusCode": 400,
                    "body": json.dumps({"error": "Missing email for homework upload."})
                }

            # Put item into HomeworkUploads DynamoDB table
            table = dynamodb.Table(HOMEWORK_TABLE)
            table.put_item(Item=item)

            # Notify via SNS of new homework upload
            sns.publish(TopicArn=SNS_TOPIC_ARN, Subject="New Homework Upload", Message=json.dumps(item))

        else:
            # Return error if action is invalid
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Invalid action."})
            }

        # Return success response
        return {
            "statusCode": 200,
            "body": json.dumps({"message": "Success"})
        }

    except Exception as e:
        # Log and return error details if exception occurs
        print(e)
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
