#!/usr/bin/env python3
"""
Test Fixed LLM Accuracy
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

class FixedLLMTester:
    """Test the fixed LLM accuracy."""
    
    def __init__(self):
        self.db_path = "floatchat_indian_ocean_enhanced.db"
        self.system = None
        
    def initialize_system(self):
        """Initialize FloatChat system."""
        try:
            self.system = FloatChatSystem()
            print("✅ FloatChat system initialized")
        except Exception as e:
            raise Exception(f"❌ Failed to initialize system: {e}")
    
    def get_database_ground_truth(self, query: str) -> Dict[str, Any]:
        """Get actual database results for comparison."""
        try:
            sql_query, params = self.system.parse_natural_language_query(query)
            db_results = self.system.execute_query(sql_query, params)
            
            if not db_results or isinstance(db_results, list) and len(db_results) > 0 and 'error' in str(db_results[0]):
                return {"count": 0, "data": [], "error": "No data found"}
            
            return {
                "count": len(db_results),
                "data": db_results,
                "float_ids": [r.get('float_id') for r in db_results if r.get('float_id')],
                "profile_counts": [r.get('profile_count') for r in db_results if r.get('profile_count') is not None]
            }
        except Exception as e:
            return {"count": 0, "data": [], "error": str(e)}
    
    async def test_single_query(self, query: str, expected_behavior: str) -> Dict[str, Any]:
        """Test a single query and validate the response."""
        print(f"\n🔍 Testing: {query}")
        print(f"Expected: {expected_behavior}")
        
        # Get ground truth from database
        ground_truth = self.get_database_ground_truth(query)
        expected_count = ground_truth["count"]
        
        print(f"📊 Database truth: {expected_count} floats found")
        
        # Get LLM response  
        try:
            sql_query, params = self.system.parse_natural_language_query(query)
            db_results = self.system.execute_query(sql_query, params)
            llm_response = await self.system.process_ai_query(query, db_results)
            
            print(f"🤖 LLM Response:")
            print(f"   {llm_response[:200]}...")
            
            # Validate response
            issues = []
            
            # Check 1: Does it start with correct count?
            if f"I found {expected_count} floats" not in llm_response:
                issues.append(f"❌ Missing correct start phrase 'I found {expected_count} floats'")
            else:
                print(f"✅ Correct float count reported: {expected_count}")
            
            # Check 2: Look for fabricated large numbers
            import re
            large_numbers = re.findall(r'(\d{7,})', llm_response)  # Numbers with 7+ digits
            if large_numbers:
                issues.append(f"❌ Fabricated large numbers detected: {large_numbers}")
            else:
                print("✅ No fabricated large numbers detected")
            
            # Check 3: Look for incorrect float counts
            float_count_mentions = re.findall(r'(\d+)\s+floats?', llm_response.lower())
            incorrect_counts = [count for count in float_count_mentions if int(count) != expected_count]
            if incorrect_counts:
                issues.append(f"❌ Incorrect float count mentions: {incorrect_counts} (should be {expected_count})")
            else:
                print("✅ All float count mentions are correct")
            
            # Check 4: Verify float IDs are real (if any mentioned)
            if ground_truth["float_ids"]:
                real_ids = set(str(fid) for fid in ground_truth["float_ids"])
                mentioned_ids = re.findall(r'2902\d{3}', llm_response)
                fake_ids = [fid for fid in mentioned_ids if fid not in real_ids]
                if fake_ids:
                    issues.append(f"❌ Fabricated float IDs detected: {fake_ids}")
                else:
                    print("✅ All mentioned float IDs are real")
            
            result = {
                "query": query,
                "expected_count": expected_count,
                "llm_response": llm_response,
                "issues": issues,
                "passed": len(issues) == 0,
                "ground_truth": ground_truth
            }
            
            if result["passed"]:
                print("🎉 TEST PASSED - LLM response is accurate!")
            else:
                print("❌ TEST FAILED - Issues detected:")
                for issue in issues:
                    print(f"   {issue}")
            
            return result
            
        except Exception as e:
            print(f"❌ Test error: {e}")
            return {
                "query": query,
                "expected_count": expected_count,
                "llm_response": "",
                "issues": [f"System error: {e}"],
                "passed": False,
                "ground_truth": ground_truth
            }

async def main():
    """Run focused accuracy tests."""
    print("FIXED LLM ACCURACY TEST")
    print("=" * 50)
    
    tester = FixedLLMTester()
    tester.initialize_system()
    
    # Key test cases that were failing before
    test_cases = [
        ("floats near india", "Should report exact count of floats found near India"),
        ("show floats within 50km", "Should report exact count without km conversion"),
        ("total profiles from all floats near india", "Should report individual profile counts, not sum"),
        ("how many floats are there", "Should report total float count accurately"),
        ("temperature and salinity near india", "Should use only real measurements")
    ]
    
    results = []
    passed = 0
    
    for query, expected in test_cases:
        result = await tester.test_single_query(query, expected)
        results.append(result)
        if result["passed"]:
            passed += 1
    
    # Summary
    total = len(test_cases)
    print(f"\n📊 TEST SUMMARY")
    print("=" * 30)
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success Rate: {passed/total*100:.1f}%")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! LLM accuracy fixes are working!")
    else:
        print(f"\n⚠️  {total-passed} tests still failing. More fixes needed.")
    
    # Save detailed results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f"fixed_llm_test_results_{timestamp}.json"
    
    with open(report_file, 'w') as f:
        json.dump({
            "timestamp": timestamp,
            "total_tests": total,
            "passed_tests": passed,
            "success_rate": passed/total*100,
            "results": results
        }, f, indent=2, default=str)
    
    print(f"\n📄 Detailed results saved to: {report_file}")
    
    return passed/total*100

if __name__ == "__main__":
    success_rate = asyncio.run(main())