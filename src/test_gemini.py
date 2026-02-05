import asyncio
import sys
import logging
from dotenv import load_dotenv
import json
import os

# Must load env BEFORE importing modules that use it
load_dotenv()

# Now verify the key is loaded
api_key = os.getenv('GEMINI_API_KEY')
print(f"✓ GEMINI_API_KEY loaded: {api_key[:20]}... (length: {len(api_key) if api_key else 0})")

from main import process_message

# Configure simple logging to file only
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('gemini_test_run.log', mode='w')
    ]
)

async def test_simple():
    payload = {
        "phoneNumber": "48999010203",
        "targetUrl": "https://maxima.bet.br/pb/"
    }
    message_body = json.dumps(payload)
    
    print("=" * 80)
    print("STARTING GEMINI VISION TEST")
    print("Target: https://maxima.bet.br/pb/")
    print("=" * 80)
    print()
    
    try:
        await process_message(message_body)
        print("\n" + "=" * 80)
        print("TEST COMPLETED - Check gemini_test_run.log for details")
        print("=" * 80)
    except Exception as e:
        print(f"\nERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_simple())
