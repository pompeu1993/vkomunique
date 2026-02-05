import asyncio
import sys
import logging
from dotenv import load_dotenv
from main import process_message
import json

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('detailed_test.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

load_dotenv()

async def test_single():
    payload = {
        "phoneNumber": "48999010203",
        "targetUrl": "https://maxima.bet.br/pb/"
    }
    message_body = json.dumps(payload)
    
    print("=" * 80)
    print("STARTING TEST")
    print("=" * 80)
    
    try:
        await process_message(message_body)
        print("\n" + "=" * 80)
        print("TEST COMPLETED")
        print("=" * 80)
    except Exception as e:
        print(f"\nERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_single())
