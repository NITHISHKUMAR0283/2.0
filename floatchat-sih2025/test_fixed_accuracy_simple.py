#!/usr/bin/env python3
"""
Test Fixed LLM Accuracy - Simple Version
Focused test to verify the LLM fixes are working correctly
"""

import sys
import os
import asyncio
import sqlite3
from typing import List, Dict, Any
import json
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from floatchat_main import FloatChatSystem

async def test_single_query(system: FloatChatSystem, query: str):
    """Test a single query and check for accuracy."""
    print(f"\nTesting: {query}")
    
    # Get database ground truth
    try:
        sql_query, params = system.parse_natural_language_query(query)
        db_results = system.execute_query(sql_query, params)
        expected_count = len(db_results) if db_results and not ('error' in str(db_results[0])) else 0
        
        print(f"Database truth: {expected_count} floats")
        
        # Get LLM response
        llm_response = await system.process_ai_query(query, db_results)
        print(f"LLM Response: {llm_response[:150]}...")
        
        # Check accuracy
        issues = []
        
        # Check if correct count is reported
        if f"I found {expected_count} floats" not in llm_response:
            issues.append(f"Missing 'I found {expected_count} floats' start")
        
        # Check for fabricated numbers (exclude legitimate ARGO float IDs)
        import re
        all_large_numbers = re.findall(r'(\d{7,})', llm_response)
        # Legitimate ARGO float IDs start with 290 and are 7 digits
        fabricated_numbers = [n for n in all_large_numbers if not (len(n) == 7 and n.startswith('290'))]
        if fabricated_numbers:
            issues.append(f"Fabricated large numbers: {fabricated_numbers}")
        
        if issues:
            print("- FAILED: Issues detected:")
            for issue in issues:
                print(f"  - {issue}")
            return False
        else:
            print("+ PASSED: Response is accurate")
            return True
            
    except Exception as e:
        print(f"- ERROR: {e}")
        return False

async def main():
    """Run the focused accuracy tests."""
    print("FIXED LLM ACCURACY TEST")
    print("=" * 40)
    
    # Initialize system
    try:
        system = FloatChatSystem()
        print("+ System initialized")
    except Exception as e:
        print(f"- Failed to initialize: {e}")
        return
    
    # Test cases
    test_cases = [
        "floats near india",
        "how many floats are there",
        "show floats within 50km",
        "temperature and salinity near india"
    ]
    
    passed = 0
    total = len(test_cases)
    
    for query in test_cases:
        if await test_single_query(system, query):
            passed += 1
    
    print(f"\nRESULTS:")
    print(f"Passed: {passed}/{total}")
    print(f"Success Rate: {passed/total*100:.1f}%")
    
    if passed == total:
        print("+ ALL TESTS PASSED! Fixes are working!")
    else:
        print(f"- {total-passed} tests still failing")

if __name__ == "__main__":
    asyncio.run(main())