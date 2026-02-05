import asyncio
import json
import os
import boto3
from dotenv import load_dotenv
from main import process_message

# Load env vars
load_dotenv()

async def test_integration():
    """
    Tests the full flow by directly calling process_message with a sample payload.
    This avoids needing a running SQS for this specific test, but verifies
    the integration between process_message, Database, and Browser.
    """
    print("🚀 Starting Integration Test...")
    
    # Sample payload
    payload = {
        "phoneNumber": "48999999999",
        "targetUrl": "https://www.google.com" # Using Google for test reliability
    }
    message_body = json.dumps(payload)
    
    try:
        await process_message(message_body)
        print("✅ Integration Test Completed Successfully!")
        print("   - Check database for new record.")
        print("   - Check 'evidence_test_run.gif' (or S3) for evidence.")
        
    except Exception as e:
        print(f"❌ Integration Test Failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_integration())
