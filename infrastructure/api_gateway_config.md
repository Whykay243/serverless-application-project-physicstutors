# 🌐 API Gateway Integration

This project uses **Amazon API Gateway (HTTP API)** to expose public endpoints that interact with backend Lambda functions.

The API serves as the main interface for students to:
- Request secure upload URLs
- Submit homework metadata
- Provide feedback
- Sign up for tutoring services

---

## 📌 API Routes Summary

| Method | Path                         | Lambda Function             | Purpose                                      |
|--------|------------------------------|-----------------------------|----------------------------------------------|
| `GET`  | `/getPresignedUrl`           | `generate_presigned_url.py` | Returns pre-signed S3 upload URL             |
| `POST` | `/signup`                    | `log_upload_notify.py`      | Logs new user signup and sends SNS alert     |
| `POST` | `/feedback`                  | `log_upload_notify.py`      | Stores user feedback and sends SNS alert     |
| `POST` | `/homeworkhelpsubmission`    | `log_upload_notify.py`      | Logs homework metadata and triggers SNS      |
| `POST` | `/LogDocument-dynamodb-sns`  | `log_upload_notify.py`      | General catch-all route (for flexibility)    |

---

## 🛠️ API Setup Details

### ✅ Recommended API Type
- **HTTP API** (lighter, faster, and cheaper than REST API)

### 🔗 Integration Type
- **Lambda Proxy Integration**

---

## 🔐 Security and Access Control

- CORS:  
  - `Access-Control-Allow-Origin`: `*`  
  - `Access-Control-Allow-Methods`: `GET, POST, OPTIONS`

- Authentication (Optional):  
  - Can be secured using **IAM roles**, **JWT authorizers**, or **API keys** depending on sensitivity.

---

## 🔄 Presigned URL Endpoint Details

### 📥 Endpoint
```http
POST /getPresignedUrl
