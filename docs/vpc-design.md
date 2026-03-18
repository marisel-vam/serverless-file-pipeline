# VPC Network Architecture & CIDR Design

## Overview
The foundation of this Serverless ETL Pipeline is a highly secure, custom 3-tier Virtual Private Cloud (VPC) named `FileProcessingVPC`. 

To adhere to the principle of least privilege and strict data security, the network is divided into three distinct routing layers: Public, Private, and Isolated.

## CIDR Block Allocation

| Resource | Subnet Name | IPv4 CIDR Block | Availability Zone | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **VPC** | `FileProcessingVPC` | `10.0.0.0/16` | `us-east-1` | Main Network Boundary |
| **Public** | `subnet-public1-us-east-1a` | `10.0.1.0/24` | `us-east-1a` | NAT Gateway |
| **Public** | `subnet-public2-us-east-1b` | `10.0.2.0/24` | `us-east-1b` | NAT Gateway (HA) |
| **Private** | `subnet-private1-us-east-1a` | `10.0.11.0/24` | `us-east-1a` | Lambda Execution |
| **Private** | `subnet-private2-us-east-1b` | `10.0.12.0/24` | `us-east-1b` | Lambda Execution |
| **Isolated** | `subnet-isolated1-us-east-1a` | `10.0.21.0/24` | `us-east-1a` | RDS Database |
| **Isolated** | `subnet-isolated2-us-east-1b` | `10.0.22.0/24` | `us-east-1b` | RDS Database |

---

## Subnet Tier Explanations

### 1. The Public Subnets (The "Lobby")
* **Routing:** Has a direct route to the Internet Gateway (IGW).
* **Contents:** Contains the **NAT Gateway**. 
* **Why it exists:** We do not place any computing resources or data in the public subnets. Its sole purpose in this architecture is to hold the NAT Gateway, acting as a secure bridge for our private resources that need to temporarily reach out to the internet (or AWS APIs) without being exposed to inbound traffic.

### 2. The Private Subnets (The "Engine Room")
* **Routing:** Has a route to the NAT Gateway, but NO direct route to the IGW.
* **Contents:** Contains the **AWS Lambda Function** (`ProcessFiles`).
* **Why it exists:** When the Lambda function wakes up, it needs to reach out to AWS Secrets Manager (for the database password), S3 (to download the CSV), and SNS (to send the email). Because it lives in the Private subnet, it routes those outbound requests through the NAT Gateway, keeping the computing layer completely invisible and unreachable from the public internet.

### 3. The Isolated Subnets (The "Vault")
* **Routing:** Strictly local routing only. No route to the IGW, and no route to the NAT Gateway.
* **Contents:** Contains the **Amazon RDS MySQL Database**.
* **Why it exists:** Patient and financial data must be maximally secured. By placing the database in isolated subnets, it is physically impossible for the database to reach the internet, or for the internet to reach the database. The only entity that can communicate with the database is the Lambda function sitting in the Private Subnets above it, governed strictly by Security Group rules.