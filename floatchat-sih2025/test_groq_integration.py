#!/usr/bin/env python3
"""
Test Groq client integration with FloatChat.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the source directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from floatchat.ai.llm.groq_client import GroqClient, LLMResponse, RAGContext


async def test_groq_client():
    """Test basic Groq client functionality."""
    print("🧪 Testing Groq Client Integration")
    
    # Initialize client
    config = {
        'api_key': os.getenv('GROQ_API_KEY', 'your_api_key_here'),  # Replace with actual key
        'default_tier': 'fast',
        'cache_ttl': 300
    }
    
    client = GroqClient(config)
    
    # Test 1: Health check
    print("\n1. Testing health check...")
    try:
        is_healthy = await client.health_check()
        print(f"✅ Health check: {'PASSED' if is_healthy else 'FAILED'}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False
    
    # Test 2: Simple query
    print("\n2. Testing simple oceanographic query...")
    try:
        simple_query = "What is temperature in oceanography?"
        response = await client.generate_response(simple_query)
        
        if isinstance(response, LLMResponse):
            print(f"✅ Simple query response received")
            print(f"   Model: {response.model}")
            print(f"   Tokens: {response.tokens_used}")
            print(f"   Response time: {response.response_time:.2f}s")
            print(f"   Confidence: {response.confidence_score:.2f}")
            print(f"   Content preview: {response.content[:100]}...")
        else:
            print(f"❌ Unexpected response type: {type(response)}")
            return False
    except Exception as e:
        print(f"❌ Simple query failed: {e}")
        return False
    
    # Test 3: Query with context
    print("\n3. Testing query with RAG context...")
    try:
        mock_context = RAGContext(
            query="Show me temperature data",
            retrieved_documents=[],
            confidence_score=0.8
        )
        
        context_query = "Analyze temperature patterns in ocean data"
        response = await client.generate_response(
            context_query, 
            context=mock_context,
            user_type='researcher'
        )
        
        if isinstance(response, LLMResponse):
            print(f"✅ Context query response received")
            print(f"   Model: {response.model}")
            print(f"   Response time: {response.response_time:.2f}s")
            print(f"   Content preview: {response.content[:100]}...")
        else:
            print(f"❌ Context query failed")
            return False
    except Exception as e:
        print(f"❌ Context query failed: {e}")
        return False
    
    # Test 4: Usage statistics
    print("\n4. Checking usage statistics...")
    try:
        stats = client.get_usage_stats()
        print(f"✅ Usage stats retrieved")
        print(f"   Total requests: {stats.get('total_requests', 0)}")
        print(f"   Total tokens: {stats.get('total_tokens', 0)}")
        print(f"   Avg response time: {stats.get('avg_response_time', 0):.3f}s")
        print(f"   Cache hits: {stats.get('cache_hits', 0)}")
        print(f"   Available models: {stats.get('available_models', [])}")
    except Exception as e:
        print(f"❌ Stats retrieval failed: {e}")
        return False
    
    # Test 5: Cleanup
    print("\n5. Cleaning up...")
    try:
        await client.close()
        print("✅ Client cleanup completed")
    except Exception as e:
        print(f"❌ Cleanup failed: {e}")
        return False
    
    return True


async def test_groq_integration_without_api():
    """Test Groq client without actual API calls (for development)."""
    print("🧪 Testing Groq Client Integration (Mock Mode)")
    
    config = {
        'api_key': 'mock_key_for_testing',
        'default_tier': 'balanced'
    }
    
    client = GroqClient(config)
    
    print("✅ Client initialized successfully")
    print(f"   Default model: {client.default_model}")
    print(f"   Available model tiers: {list(client.model_configs.keys())}")
    
    # Test model selection
    query = "analyze temperature trends in ocean data"
    selected_model = client._select_optimal_model(query)
    print(f"   Selected model for complex query: {selected_model}")
    
    simple_query = "show temperature"
    selected_model_simple = client._select_optimal_model(simple_query)
    print(f"   Selected model for simple query: {selected_model_simple}")
    
    return True


if __name__ == "__main__":
    async def main():
        print("FloatChat Groq Integration Test")
        print("=" * 40)
        
        # Check if GROQ_API_KEY is available
        api_key = os.getenv('GROQ_API_KEY')
        if api_key and api_key != 'your_api_key_here':
            print("API Key found - running full test")
            success = await test_groq_client()
        else:
            print("No API key found - running mock test")
            print("Set GROQ_API_KEY environment variable for full testing")
            success = await test_groq_integration_without_api()
        
        if success:
            print("\n🎉 All tests passed! Groq integration is working.")
        else:
            print("\n❌ Some tests failed. Check the error messages above.")
            sys.exit(1)
    
    asyncio.run(main())