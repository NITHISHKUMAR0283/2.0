#!/usr/bin/env python3
"""
Simple FloatChat Test Interface
Clean CLI for testing with your own prompts
"""

import asyncio
import os
import time
from enhanced_rag_faiss_system import EnhancedFloatChatRAG

async def test_query(query: str):
    """Test a single query."""
    print(f"\n🔍 Query: {query}")
    print("-" * 50)
    
    # Initialize system
    system = EnhancedFloatChatRAG()
    
    start_time = time.time()
    
    try:
        # Generate SQL
        sql, params = await system.parse_natural_language_query(query)
        print(f"🔧 SQL: {sql}")
        
        # Execute query
        db_results = system.execute_query(sql, params)
        print(f"📊 Found: {len(db_results)} records")
        
        # Get AI response
        response = await system.process_ai_query(query, db_results)
        print(f"\n🤖 Response:")
        print(response)
        
        # Show timing
        print(f"\n⏱️ Time: {time.time() - start_time:.2f}s")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    finally:
        await system.close()

async def interactive_test():
    """Interactive testing mode."""
    print("🌊 Simple FloatChat Test Interface")
    print("Enter your queries (type 'quit' to exit):")
    
    system = EnhancedFloatChatRAG()
    
    try:
        while True:
            query = input("\nFloatChat> ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                break
            
            if not query:
                continue
            
            start_time = time.time()
            
            try:
                # Process query
                sql, params = await system.parse_natural_language_query(query)
                db_results = system.execute_query(sql, params)
                response = await system.process_ai_query(query, db_results)
                
                print(f"\n🤖 {response}")
                print(f"⏱️ {time.time() - start_time:.2f}s | 📊 {len(db_results)} records")
                
            except Exception as e:
                print(f"❌ Error: {e}")
    
    finally:
        await system.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Single query mode
        query = " ".join(sys.argv[1:])
        asyncio.run(test_query(query))
    else:
        # Interactive mode
        asyncio.run(interactive_test())