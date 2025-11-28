import os
import time
import json
import logging
import boto3
from dotenv import load_dotenv
from browser import BrowserAutomation
from database import Database

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# AWS Configuration
SQS_QUEUE_URL = os.getenv('SQS_QUEUE_URL')
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
SQS_ENDPOINT_URL = os.getenv('SQS_ENDPOINT_URL')

def process_message(message_body):
    """
    Process a single message from SQS.
    Expected format: {"phoneNumber": "...", "targetUrl": "..."}
    """
    try:
        data = json.loads(message_body)
        phone_number = data.get('phoneNumber')
        target_url = data.get('targetUrl')

        if not phone_number or not target_url:
            logger.error("Invalid message format: missing phoneNumber or targetUrl")
            return

        logger.info(f"Processing registration for {phone_number} at {target_url}")

        # Initialize Database
        db = Database()
        
        # Create initial record
        attempt_id = db.create_attempt(phone_number, target_url)

        # Initialize Browser
        browser = BrowserAutomation()
        
        try:
            # Execute automation
            browser.start_session()
            success = browser.perform_registration(target_url, phone_number)
            
            # Save evidence
            gif_url = browser.upload_evidence_to_s3(attempt_id)
            
            # Update database
            status = "SUCCESS" if success else "FAILURE"
            db.update_attempt(attempt_id, status, gif_url=gif_url)
            
        except Exception as e:
            logger.error(f"Automation failed: {e}")
            db.update_attempt(attempt_id, "FAILURE", error_reason=str(e))
        finally:
            browser.close()
            db.disconnect()

    except json.JSONDecodeError:
        logger.error("Failed to decode message body")
    except Exception as e:
        logger.error(f"Unexpected error processing message: {e}")

def main():
    """
    Main loop to poll SQS.
    """
    if not SQS_QUEUE_URL:
        logger.error("SQS_QUEUE_URL not set. Exiting.")
        return

    sqs = boto3.client('sqs', region_name=AWS_REGION, endpoint_url=SQS_ENDPOINT_URL)
    logger.info(f"Starting worker, polling {SQS_QUEUE_URL}...")

    while True:
        try:
            response = sqs.receive_message(
                QueueUrl=SQS_QUEUE_URL,
                MaxNumberOfMessages=1,
                WaitTimeSeconds=20
            )

            if 'Messages' in response:
                for message in response['Messages']:
                    process_message(message['Body'])
                    
                    # Delete message after processing
                    sqs.delete_message(
                        QueueUrl=SQS_QUEUE_URL,
                        ReceiptHandle=message['ReceiptHandle']
                    )
            else:
                logger.debug("No messages received.")

        except Exception as e:
            logger.error(f"Error polling SQS: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
