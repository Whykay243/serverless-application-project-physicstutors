# Lambda Functions for Document Upload Processing

This folder contains two Lambda functions for handling secure document uploads, metadata logging, and notifications as part of the Physics Tutors Homework Help pipeline.

---

## 📁 Lambda Function 1: `GeneratePresignedURL`

### Purpose:
Generates a pre-signed S3 upload URL for students to securely upload homework documents from the frontend without requiring direct AWS credentials.

### Trigger:
- API Gateway (HTTP request with query string `?filename=`)

### Environment Variable:
- `BUCKET_NAME`: Name of the S3 bucket (e.g., `physicstutors-document-upload-pipeline`)

### Key Features:
- Accepts `filename` as a query parameter
- Returns a presigned POST policy that allows uploading securely
- CORS-enabled response (`Access-Control-Allow-Origin: *`)
- Limits file size to 10MB
- Sets uploaded file ACL to private

---

## 📁 Lambda Function 2: `LogUploadAndNotify`

### Purpose:
Triggered when a file is uploaded to S3. It logs metadata to DynamoDB and sends an SNS notification.

### Trigger:
- S3 `PUT` event (typically for objects with prefix `uploads/`)

### Environment Variables:
- `TABLE_NAME`: Name of the DynamoDB table (e.g., `DocumentMetadata`)
- `SNS_TOPIC_ARN`: ARN of the SNS topic to publish upload notifications

### Actions Performed:
1. Extracts:
   - Bucket name
   - Key (file path)
   - Upload time
   - File size
   - File type
2. Stores metadata in DynamoDB:
   - `DocumentID` (filename)
   - `Uploader` (currently static, placeholder)
   - `UploadedAt`, `S3ObjectKey`, `FileType`, `ProcessingStatus`, `SNSStatus`
3. Sends an SNS notification that a document was uploaded

---

## 🗂️ Folder Structure

```plaintext
lambda/
├── generate_presigned_url.py      # Lambda for generating upload URL
├── log_upload_and_notify.py       # Lambda for logging metadata and notifying
├── requirements.txt               # Optional: Dependencies if packaging manually
└── README.md                      # You are here
