import asyncio
from database import Database

async def test_database():
    """Test database connection and basic operations."""
    db = Database()
    
    try:
        await db.prisma.connect()
        print("✅ Connected to database successfully!")
        
        # Test: Create a record
        attempt_id = await db.create_attempt(
            phone_number="48999999999",
            target_url="https://www.google.com"
        )
        print(f"✅ Created registration attempt: {attempt_id}")
        
        # Test: Update a record
        await db.update_attempt(
            attempt_id=attempt_id,
            status="SUCCESS",
            gif_url="https://s3.amazonaws.com/test.gif"
        )
        print(f"✅ Updated registration attempt: {attempt_id}")
        
        # Test: Fetch the record
        record = await db.prisma.registrationattempt.find_unique(
            where={'id': attempt_id}
        )
        print(f"✅ Retrieved record:")
        print(f"   Phone: {record.phoneNumber}")
        print(f"   URL: {record.targetUrl}")
        print(f"   Status: {record.status}")
        print(f"   GIF: {record.gifUrl}")
        
    finally:
        await db.prisma.disconnect()
        print("✅ Disconnected from database")

if __name__ == "__main__":
    asyncio.run(test_database())
