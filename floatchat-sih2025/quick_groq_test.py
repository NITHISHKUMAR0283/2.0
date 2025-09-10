#!/usr/bin/env python3
"""
Quick test of Groq API key and basic functionality.
"""

import os
import asyncio

async def test_basic_groq():
    """Test basic Groq API functionality."""
    try:
        from openai import AsyncOpenAI
        
        # Set your Groq API key here
        api_key = os.getenv('GROQ_API_KEY', 'your_groq_api_key_here')
        
        if api_key == 'your_groq_api_key_here':
            print("Please set GROQ_API_KEY environment variable or update the api_key in this file")
            return False
        
        client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1"
        )
        
        print("Testing Groq API connection...")
        
        response = await client.chat.completions.create(
            model="llama-3.1-8b-instant",  # Free Groq model
            messages=[
                {"role": "system", "content": "You are a helpful oceanographic assistant."},
                {"role": "user", "content": "What is temperature in oceanography? Keep it brief."}
            ],
            max_tokens=100,
            temperature=0.3
        )
        
        print("SUCCESS: Groq API working!")
        print(f"Model: {response.model}")
        print(f"Response: {response.choices[0].message.content}")
        print(f"Tokens used: {response.usage.total_tokens}")
        
        await client.close()
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_basic_groq())
    if success:
        print("\nGroq integration ready!")
    else:
        print("\nPlease check your Groq API key")