import os
import time
import json
import logging
import asyncio
import boto3
from dotenv import load_dotenv
from browser import BrowserAutomation
from database import Database

# Load environment variables
import os
from pathlib import Path
# Find .env in parent directory (project root)
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# AWS Configuration
SQS_QUEUE_URL = os.getenv('SQS_QUEUE_URL')
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
SQS_ENDPOINT_URL = os.getenv('SQS_ENDPOINT_URL')

async def process_message(message_body):
    """
    Process a single message from SQS.
    Expected format: {"phoneNumber": "...", "targetUrl": "..."}
    """
    db = Database()
    browser = None
    attempt_id = None
    
    try:
        data = json.loads(message_body)
        phone_number = data.get('phoneNumber')
        target_url = data.get('targetUrl')

        if not phone_number or not target_url:
            logger.error("Invalid message format: missing phoneNumber or targetUrl")
            return

        logger.info(f"Processing registration for {phone_number} at {target_url}")

        # Connect to DB
        await db.prisma.connect()
        
        # Create initial record
        attempt_id = await db.create_attempt(phone_number, target_url)

        # Initialize Browser
        browser = BrowserAutomation()
        
        try:
            # Execute automation (Synchronous blocking call - acceptable for worker)
            # In a more advanced setup, run this in a thread executor
            logger.info(f"Starting browser session for {phone_number}...")
            browser.start_session()
            logger.info("Browser session started, beginning registration...")
            success = browser.perform_registration(target_url, phone_number)
            logger.info(f"Registration completed. Success: {success}")
            
            # Save evidence
            logger.info("Uploading evidence to S3...")
            gif_url = browser.upload_evidence_to_s3(attempt_id)
            logger.info(f"Evidence uploaded. GIF URL: {gif_url}")
            
            # Update database
            status = "SUCCESS" if success else "FAILURE"
            logger.info(f"Updating database with status: {status}")
            await db.update_attempt(attempt_id, status, gif_url=gif_url)
            logger.info("Database updated successfully")
            
        except Exception as e:
            logger.error(f"Automation failed with exception: {type(e).__name__}: {str(e)}")
            logger.exception("Full traceback:")
            if attempt_id:
                # Try to save GIF even on failure
                try:
                    gif_url = browser.upload_evidence_to_s3(attempt_id) if browser else None
                    await db.update_attempt(attempt_id, "FAILURE", error_reason=f"{type(e).__name__}: {str(e)}", gif_url=gif_url)
                except Exception as inner_e:
                    logger.error(f"Failed to update database after error: {inner_e}")
                    await db.update_attempt(attempt_id, "FAILURE", error_reason=f"{type(e).__name__}: {str(e)}")
        finally:
            if browser:
                logger.info("Closing browser...")
                browser.close()
            
    except json.JSONDecodeError:
        logger.error("Failed to decode message body")
    except Exception as e:
        logger.error(f"Unexpected error processing message: {e}")
    finally:
        if db.prisma.is_connected():
            await db.prisma.disconnect()

async def main():
    """
    Main loop to poll SQS.
    """
    if not SQS_QUEUE_URL:
        logger.error("SQS_QUEUE_URL not set. Exiting.")
        return

    # Initialize Boto3 client (Synchronous)
    sqs = boto3.client('sqs', region_name=AWS_REGION, endpoint_url=SQS_ENDPOINT_URL)
    logger.info(f"Starting worker, polling {SQS_QUEUE_URL}...")

    while True:
        try:
            # Run blocking SQS call in a thread to avoid blocking the event loop entirely
            # (Though currently we process one by one, so blocking is fine, but good practice)
            loop = asyncio.get_running_loop()
            response = await loop.run_in_executor(
                None, 
                lambda: sqs.receive_message(
                    QueueUrl=SQS_QUEUE_URL,
                    MaxNumberOfMessages=1,
                    WaitTimeSeconds=20
                )
            )

            if 'Messages' in response:
                for message in response['Messages']:
                    await process_message(message['Body'])
                    
                    # Delete message
                    await loop.run_in_executor(
                        None,
                        lambda: sqs.delete_message(
                            QueueUrl=SQS_QUEUE_URL,
                            ReceiptHandle=message['ReceiptHandle']
                        )
                    )
            else:
                logger.debug("No messages received.")

        except Exception as e:
            logger.error(f"Error polling SQS: {e}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(main())
