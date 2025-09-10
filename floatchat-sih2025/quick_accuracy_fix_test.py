#!/usr/bin/env python3
"""
Quick Accuracy Fix Test - Test the specific fixes for failing categories
"""

import asyncio
from ultimate_floatchat_system import UltimateFloatChatSystem

async def test_fixed_categories():
    """Test the previously failing categories to verify fixes."""
    
    print("QUICK ACCURACY FIX TEST")
    print("=" * 50)
    print("Testing previously failing categories...\n")
    
    system = UltimateFloatChatSystem()
    
    # Test cases that were failing
    test_cases = [
        {
            "category": "PER_FLOAT_ANALYSIS",
            "queries": [
                "How many profiles does each float have?",
                "What are the min/max temperatures for each float?",
                "Temperature range for each float",
                "Depth range by float"
            ]
        },
        {
            "category": "DATA_QUALITY", 
            "queries": [
                "What is the quality of the oceanographic data?",
                "Is the data reliable?",
                "Data completeness",
                "Quality of measurements"
            ]
        }
    ]
    
    total_tests = 0
    passed_tests = 0
    
    for test_group in test_cases:
        category = test_group["category"]
        queries = test_group["queries"]
        
        print(f"[TESTING] {category}")
        print("-" * 40)
        
        category_passed = 0
        
        for i, query in enumerate(queries, 1):
            print(f"  [{i}/{len(queries)}] {query}")
            
            try:
                result = await system.process_query(query)
                
                # Validation logic
                response = result['response'].lower()
                success = result['success']
                
                # Category-specific validation
                if category == "PER_FLOAT_ANALYSIS":
                    # Check if response contains per-float breakdown
                    if ("float" in response and 
                        any(word in response for word in ["temperature", "profiles", "depth"]) and
                        len(result['response']) > 200):  # Substantial response
                        print(f"    [PASS] Per-float data provided")
                        category_passed += 1
                        passed_tests += 1
                    else:
                        print(f"    [FAIL] Insufficient per-float breakdown")
                
                elif category == "DATA_QUALITY":
                    # Check if response addresses data quality
                    if (any(word in response for word in ["quality", "completeness", "complete", "reliable"]) and
                        any(word in response for word in ["measurements", "data", "temperature", "salinity"]) and
                        "1425648" in result['response']):  # Contains actual data count
                        print(f"    [PASS] Quality assessment with actual data")
                        category_passed += 1
                        passed_tests += 1
                    else:
                        print(f"    [FAIL] Inadequate quality assessment")
                        
                total_tests += 1
                
            except Exception as e:
                print(f"    [ERROR] {e}")
                total_tests += 1
        
        category_accuracy = (category_passed / len(queries)) * 100
        print(f"  [RESULT] {category}: {category_accuracy:.1f}% ({category_passed}/{len(queries)})")
        print()
    
    # Final results
    overall_accuracy = (passed_tests / total_tests) * 100
    print("=" * 50)
    print("FIX VALIDATION RESULTS")
    print("=" * 50)
    print(f"Overall Improvement: {overall_accuracy:.1f}%")
    print(f"Tests Passed: {passed_tests}/{total_tests}")
    
    if overall_accuracy >= 75:
        print("✅ FIXES SUCCESSFUL - Major improvement achieved!")
    elif overall_accuracy >= 50:
        print("⚠️  PARTIAL SUCCESS - Some improvement, needs more work")
    else:
        print("❌ FIXES UNSUCCESSFUL - Major issues remain")


if __name__ == "__main__":
    asyncio.run(test_fixed_categories())