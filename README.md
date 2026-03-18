# Serverless File Processing Pipeline on AWS

## Overview
An event-driven serverless pipeline that automatically processes CSV files
uploaded to S3 — validating, transforming, and storing data in RDS MySQL,
then sending an email summary via SNS. Zero servers. Zero manual steps.

## Architecture
S3 Upload → Lambda (Python) → RDS Proxy → RDS MySQL → SNS Email

## Live demo
Upload a CSV → get an email report in under 10 seconds.

```
uploads/data.csv   →  [Lambda processes]  →  processed/data.csv
                                          →  Email: 3 inserted, 1 error
```

## AWS Services Used
| Service | Purpose |
|---------|---------|
| S3 | File storage + event trigger |
| Lambda (Python 3.14) | CSV parsing and validation |
| RDS MySQL | Persistent storage |
| SNS | Email alerts |
| CloudWatch | Logs + Lambda monitoring |
| IAM | Least-privilege roles |
| VPC | Network isolation (3 tiers) |
| Secrets Manager | Secure DB credentials |

## VPC Design
```
Public subnets    10.0.1.0/24,  10.0.2.0/24   ← NAT Gateway
Private subnets   10.0.11.0/24, 10.0.12.0/24  ← Lambda + RDS Proxy
Isolated subnets  10.0.21.0/24, 10.0.22.0/24  ← RDS MySQL only
```

## Key Design Decisions
- **RDS Proxy** prevents connection exhaustion under Lambda concurrency
- **Secrets Manager** stores DB credentials — never hardcoded
- **3-tier VPC** isolates RDS from internet completely
- **IAM least privilege** — S3 access scoped to one bucket ARN
- **File lifecycle** — CSVs auto-move to processed/ or failed/ folder

## Sample Output (SNS Email)
```
File Processing Report
=======================
File:     test-data.csv
Status:   PARTIAL
Inserted: 3 rows
Errors:   1 — Row 4: missing email
S3 path:  s3://bucket/processed/test-data.csv
```

## How to Run
1. Clone this repo
2. Deploy VPC + subnets (see /terraform or /cloudformation)
3. Create RDS MySQL instance in isolated subnets
4. Deploy Lambda with PyMySQL layer
5. Configure S3 event notification
6. Upload a CSV to uploads/ prefix

## Tech Stack
Python 3.14 · Boto3 · PyMySQL · AWS Lambda · Amazon RDS MySQL
Amazon S3 · Amazon SNS · Amazon VPC · AWS IAM · AWS Secrets Manager

## Author
[MARISELVAM M] — Fresher Cloud/DevOps Engineer
[linkedin.com/in/mariselvam-m-23450528a] · [mariselvam.msc7@gmail.com]