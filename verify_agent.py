import asyncio
from app.services import router

async def main():
    queries = [
        "What is 100 * 5?",
        "What time is it?",
        "Who is the author of 'Romeo and Juliet'?" 
    ]
    
    print("Agent Verification Protocol Initiated...")
    print("----------------------------------------")
    
    for q in queries:
        print(f"\nAsking: '{q}'")
        try:
            response = await router.route_and_execute(q)
            print(f"Answer: {response['answer']}")
            print(f"Source: {response['sources']}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
