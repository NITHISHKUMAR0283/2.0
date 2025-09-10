
import asyncio
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from floatchat.ai.rag.rag_pipeline import RAGPipeline

async def test_pipeline():
    prompts = [
        "What is the temperature in the Arabian Sea?",
        "Show me the salinity in the Bay of Bengal in the year 2023",
        "What is the average pressure deeper than 1000m?",
        "Compare temperature and salinity in the Indian Ocean in the last 6 months",
    ]

    print("Initializing RAG Pipeline...")
    pipeline = RAGPipeline()
    await pipeline.initialize()
    print("Pipeline Initialized.")

    for prompt in prompts:
        print(f"--- PROMPT: {prompt} ---")
        try:
            response = await pipeline.process_query(prompt)
            print(f"SQL Query: {response.context.sql_query}")
            print(f"Answer: {response.answer}")
        except Exception as e:
            print(f"An error occurred: {e}")
        print("\n")

    await pipeline.close()

if __name__ == "__main__":
    # Set the GROQ_API_KEY environment variable if it's not already set
    # In a real application, this would be handled by a .env file and loaded at startup
    if 'GROQ_API_KEY' not in os.environ:
        print("Error: GROQ_API_KEY environment variable not set.")
        # You would typically load this from a .env file, but for this script, we exit.
        # For the purpose of this demonstration, I will assume it is set in the environment.
        # In a real scenario, you would use: from dotenv import load_dotenv; load_dotenv()
        sys.exit(1)

    asyncio.run(test_pipeline())
