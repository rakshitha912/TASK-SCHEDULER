import mysql.connector
import pandas as pd
import yagmail
from datetime import datetime
import schedule
import time
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Rakshitha@03",
        database="dms_publish_status"
    )
def fetch_pending_records():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT docid, filename, publish_message, created_at
        FROM dms_publish_status
        WHERE publish_status = '0'
        AND TIMESTAMPDIFF(DAY, created_at, NOW()) <= 1;
    """
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    return pd.DataFrame(rows)
def generate_excel(df):
    filename = f"publish_status_report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    df.to_excel(filename, index=False)
    return filename

def send_email(attachment):
    receiver = "rakshithaaiml2025@gmail.com"
    sender = "srakshitha381@gmail.com"
    app_password = "cbih zqtj mqgu ktsx"   

    yag = yagmail.SMTP(sender, app_password)
    subject = "DMS Publish Monitoring Report"
    body = "Hi Team,\n\nPlease find the attached report for documents pending publish activity within 1 day.\n\nRegards,\nDMS Monitoring Bot"

    yag.send(
        to=receiver,
        subject=subject,
        contents=body,
        attachments=attachment
    )
    print("Email Sent Successfully!")
    run_count = 0
    max_runs = 5
def job():
    global run_count
    df = fetch_pending_records()
    if not df.empty:
        file = generate_excel(df)
        send_email(file)
    else:
        print(f"No pending records found at {datetime.now()}")
schedule.every(1).minutes.do(job)
print("DMS Monitoring started...")
while True:
    schedule.run_pending()
    time.sleep(1)
