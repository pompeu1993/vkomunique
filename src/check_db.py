import asyncio
from dotenv import load_dotenv
from database import Database

load_dotenv()

async def check_records():
    db = Database()
    await db.prisma.connect()
    
    records = await db.prisma.registrationattempt.find_many(
        order={'createdAt': 'desc'},
        take=10
    )
    
    print(f"\n📊 Total de registros recentes: {len(records)}\n")
    
    for r in records:
        print(f"📱 {r.phoneNumber} | Status: {r.status} | URL: {r.targetUrl[:40]}...")
        if r.gifUrl:
            print(f"   📹 GIF: {r.gifUrl}")
        if r.errorReason:
            print(f"   ❌ Erro: {r.errorReason[:100]}")
        print()
    
    await db.prisma.disconnect()

if __name__ == "__main__":
    asyncio.run(check_records())
