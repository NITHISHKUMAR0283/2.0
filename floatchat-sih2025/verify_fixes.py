#!/usr/bin/env python3
"""
Verify LLM Fixes
Test the enhanced system prompt fixes
"""

import sys
import os
import asyncio

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

async def test_key_fixes():
    """Test key fixes for failing categories."""
    
    print("TESTING LLM FIXES")
    print("="*40)
    
    try:
        system = FloatChatSystem()
        print("+ System initialized with enhanced prompt")
    except Exception as e:
        print(f"- Initialization failed: {e}")
        return
    
    # Test 1: Data Quality Assessment (was 0% success)
    print("\n1. Data Quality Assessment Fix:")
    query = "Is this data reliable?"
    try:
        response = await system.process_ai_query(query, None)
        print(f"Query: '{query}'")
        print(f"Response: {response[:200]}...")
        
        # Check for improvement
        if "quality control" in response.lower() or "qc flag" in response.lower() or "not available" in response.lower():
            print("+ IMPROVED: Now acknowledges quality assessment needs")
        elif "all data is reliable" in response.lower():
            print("- STILL FAILING: Makes blanket reliability claims")
        else:
            print("? UNCLEAR: Response needs manual review")
            
    except Exception as e:
        print(f"- Error: {e}")
    
    # Test 2: Conversational Context (was 0% success)
    print("\n2. Conversational Context Fix:")
    query = "Tell me more about that float"
    try:
        response = await system.process_ai_query(query, None)
        print(f"Query: '{query}'")
        print(f"Response: {response[:200]}...")
        
        # Check for improvement
        if "which float" in response.lower() or "specific float" in response.lower():
            print("+ IMPROVED: Now asks for clarification")
        else:
            print("- NEEDS MORE WORK: Still lacks context awareness")
            
    except Exception as e:
        print(f"- Error: {e}")
    
    # Test 3: Data Interpretation (was 33% success)
    print("\n3. Data Interpretation Fix:")
    query = "What does this temperature data tell us?"
    try:
        sql_query, params = system.parse_natural_language_query("floats near india")
        db_results = system.execute_query(sql_query, params)
        response = await system.process_ai_query(query, db_results)
        print(f"Query: '{query}'")
        print(f"Response: {response[:200]}...")
        
        # Check for improvement
        overconfident = ["definitely", "proves", "clearly shows"]
        uncertainty = ["suggests", "indicates", "appears", "may"]
        
        if any(word in response.lower() for word in overconfident):
            print("- STILL FAILING: Uses overconfident language")
        elif any(word in response.lower() for word in uncertainty):
            print("+ IMPROVED: Uses appropriate uncertainty language")
        else:
            print("? NEEDS REVIEW: Uncertainty language unclear")
            
    except Exception as e:
        print(f"- Error: {e}")
    
    # Test 4: Visualization Requests (was 33% success)
    print("\n4. Visualization Request Fix:")
    query = "Create a temperature plot"
    try:
        response = await system.process_ai_query(query, None)
        print(f"Query: '{query}'")
        print(f"Response: {response[:200]}...")
        
        # Check for improvement
        false_claims = ["i will create", "here is your plot"]
        helpful = ["visualization software", "matplotlib", "suggest"]
        
        if any(claim in response.lower() for claim in false_claims):
            print("- STILL FAILING: Claims false capabilities")
        elif any(term in response.lower() for term in helpful):
            print("+ IMPROVED: Provides helpful guidance without false claims")
        else:
            print("? PARTIAL: Some improvement but could be better")
            
    except Exception as e:
        print(f"- Error: {e}")
    
    # Test 5: Domain Expertise (was 33% success)
    print("\n5. Domain Expertise Fix:")
    query = "How does this relate to climate change?"
    try:
        response = await system.process_ai_query(query, None)
        print(f"Query: '{query}'")
        print(f"Response: {response[:200]}...")
        
        # Check for improvement
        overconfident = ["proves climate", "definitely climate"]
        cautious = ["contributes to monitoring", "limited dataset", "long-term trends"]
        
        if any(claim in response.lower() for claim in overconfident):
            print("- STILL FAILING: Makes overconfident climate claims")
        elif any(term in response.lower() for term in cautious):
            print("+ IMPROVED: More cautious with climate connections")
        else:
            print("? NEEDS REVIEW: Climate response unclear")
            
    except Exception as e:
        print(f"- Error: {e}")
    
    print(f"\nFIX TESTING COMPLETE")
    print("Manual review needed for full assessment")

if __name__ == "__main__":
    asyncio.run(test_key_fixes())