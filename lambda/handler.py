import boto3, json, csv, io, os, pymysql
from datetime import datetime

s3      = boto3.client('s3')
sns     = boto3.client('sns')
secrets = boto3.client('secretsmanager')

SNS_ARN    = os.environ['SNS_TOPIC_ARN']
SECRET_ARN = os.environ['DB_SECRET_ARN']
DB_HOST    = os.environ['DB_HOST']
DB_NAME    = os.environ['DB_NAME']

def get_db_conn():
    secret = json.loads(
        secrets.get_secret_value(SecretId=SECRET_ARN)['SecretString']
    )
    return pymysql.connect(
        host=DB_HOST, user=secret['username'],
        password=secret['password'], database=DB_NAME,
        connect_timeout=10, cursorclass=pymysql.cursors.DictCursor
    )

def lambda_handler(event, context):
    rec      = event['Records'][0]
    bucket   = rec['s3']['bucket']['name']
    key      = rec['s3']['object']['key']
    filename = key.split('/')[-1]
    ts       = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    
    inserted = 0
    errors   = []
    new_key  = key.replace('uploads/', 'failed/')
    
    try:
        obj     = s3.get_object(Bucket=bucket, Key=key)
        content = obj['Body'].read().decode('utf-8')
        reader  = csv.DictReader(io.StringIO(content))
        
        conn   = get_db_conn()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO uploads (filename, status) VALUES (%s, %s)",
            (filename, 'PROCESSING')
        )
        upload_id = cursor.lastrowid
        conn.commit()
        
        for i, row in enumerate(reader):
            try:
                if not row.get('name') or not row.get('email'):
                    errors.append(f"Row {i+2}: missing name/email")
                    continue
                amount = float(row.get('amount') or 0)
                cursor.execute(
                    "INSERT INTO records (upload_id,name,email,amount)"
                    " VALUES (%s,%s,%s,%s)",
                    (upload_id, row['name'].strip(), 
                     row['email'].strip(), amount)
                )
                inserted += 1
            except Exception as e:
                errors.append(f"Row {i+2}: {e}")
                
        conn.commit()
        status = 'SUCCESS' if not errors else 'PARTIAL'
        cursor.execute(
            "UPDATE uploads SET status=%s, row_count=%s WHERE id=%s",
            (status, inserted, upload_id)
        )
        conn.commit()
        cursor.close(); conn.close()
        
        new_key = key.replace('uploads/', 'processed/')
        s3.copy_object(Bucket=bucket, 
                       CopySource={'Bucket': bucket, 'Key': key}, 
                       Key=new_key)
        s3.delete_object(Bucket=bucket, Key=key)
        
    except Exception as e:
        status = 'FAILED'
        errors.append(f"Fatal: {e}")
        try:
            s3.copy_object(Bucket=bucket, 
                           CopySource={'Bucket': bucket, 'Key': key}, 
                           Key=new_key)
            s3.delete_object(Bucket=bucket, Key=key)
        except: pass
        
    err_str = "\n".join(errors[:5]) if errors else "None"
    sns.publish(
        TopicArn=SNS_ARN,
        Subject=f"[{status}] File Processed: {filename}",
        Message=f"""File Processing Report
=======================
File:     {filename}
Status:   {status}
Time:     {ts} UTC
Inserted: {inserted} rows
Errors:   {len(errors)}

Details:
{err_str}

S3 path: s3://{bucket}/{new_key}"""
    )
    return {'statusCode': 200, 'inserted': inserted, 'status': status}