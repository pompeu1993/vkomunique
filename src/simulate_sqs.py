import asyncio
import json
import random
from dotenv import load_dotenv
from main import process_message

# Load environment variables
load_dotenv()

# Target URL provided by user
TARGET_URL = "https://maxima.bet.br/"

# Generate 5 random Brazilian mobile numbers
# Format: 119XXXXXXXX (11 digits)
def generate_phone():
    ddd = random.randint(11, 99)
    part1 = random.randint(90000, 99999)
    part2 = random.randint(1000, 9999)
    return f"{ddd}{part1}{part2}"

# List of phone numbers to simulate
PHONE_NUMBERS = [generate_phone() for _ in range(5)]

async def simulate_sqs_batch():
    print(f"Starting Batch Simulation for {len(PHONE_NUMBERS)} numbers...")
    print(f"Target: {TARGET_URL}")
    
    for i, phone in enumerate(PHONE_NUMBERS):
        print(f"\n--- Processing {i+1}/{len(PHONE_NUMBERS)}: {phone} ---")
        
        # Create message payload simulating SQS body
        payload = {
            "phoneNumber": phone,
            "targetUrl": TARGET_URL
        }
        message_body = json.dumps(payload)
        
        try:
            # Call the processing function directly (simulating worker consuming message)
            await process_message(message_body)
            print(f"Finished processing {phone}")
        except Exception as e:
            print(f"Error processing {phone}: {e}")
            
        # Wait a bit between attempts to be safe/realistic
        await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(simulate_sqs_batch())
