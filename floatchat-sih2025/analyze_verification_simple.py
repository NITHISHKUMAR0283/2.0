#!/usr/bin/env python3
"""
Simple JSON Verification Analysis
Shows how LLM accuracy verification works
"""

import json
import os

def analyze_json_results(json_file):
    """Analyze JSON test results and explain verification."""
    
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    print("HOW LLM ACCURACY VERIFICATION WORKS")
    print("=" * 50)
    
    print("\n1. DATABASE GROUND TRUTH:")
    print("   - Query database to get actual float data")
    print("   - Count exact number of floats returned")
    print("   - Extract real temperatures, salinities, etc.")
    
    print("\n2. LLM RESPONSE ANALYSIS:")
    print("   - Parse LLM response for numeric claims")
    print("   - Extract float counts, temperatures mentioned")
    print("   - Detect large fabricated numbers")
    
    print("\n3. VERIFICATION TESTS:")
    print("   - Float Count: LLM count == Database count?")
    print("   - Fabrication: Are numbers realistic?")
    print("   - Temperature: Within -5C to 35C range?")
    print("   - Salinity: Within 30-40 PSU range?")
    
    print(f"\nTEST RESULTS SUMMARY:")
    print(f"Total Tests: {data['total_tests']}")
    print(f"Passed: {data['passed_tests']}")
    print(f"Success Rate: {data['success_rate']:.1f}%")
    
    print(f"\nEXAMPLE VERIFICATION:")
    print("-" * 30)
    
    # Show first result as example
    if data['results']:
        result = data['results'][0]
        query = result['query']
        passed = result['passed']
        db_facts = result.get('database_facts', {})
        llm_claims = result.get('llm_claims', {})
        errors = result.get('errors', [])
        
        print(f"Query: '{query}'")
        print(f"Database returned: {db_facts.get('result_count', 'N/A')} floats")
        
        if 'float_count_claims' in llm_claims:
            claims = llm_claims['float_count_claims']
            print(f"LLM claimed: {claims} floats")
        
        if 'fabricated_numbers' in llm_claims:
            fab_nums = llm_claims['fabricated_numbers'][:3]  # First 3
            print(f"Fabricated numbers detected: {fab_nums}...")
        
        print(f"Result: {'PASSED' if passed else 'FAILED'}")
        
        if errors:
            print("Errors found:")
            for error in errors[:2]:  # First 2 errors
                print(f"  - {error}")
    
    print(f"\nVERIFICATION RULES:")
    print("+ PASS: LLM says '7 floats' when database has 7 floats")  
    print("- FAIL: LLM says '3 floats' when database has 7 floats")
    print("+ PASS: Temperature = 8.34 degrees C (realistic)")
    print("- FAIL: Temperature = 345,898,635,266 degrees C (fabricated)")
    
    return data

def main():
    """Run the analysis."""
    print("JSON VERIFICATION ANALYSIS")
    print("=" * 40)
    
    # Find JSON files
    json_files = [f for f in os.listdir('.') if f.startswith('llm_accuracy_comprehensive_') and f.endswith('.json')]
    
    if not json_files:
        print("No JSON test results found!")
        print("Run: python test_llm_accuracy_comprehensive.py")
        return
    
    latest_file = sorted(json_files)[-1]
    print(f"Analyzing: {latest_file}")
    
    data = analyze_json_results(latest_file)
    
    print(f"\nKEY INSIGHT:")
    print("The JSON stores both:")
    print("1. 'database_facts' - The ground truth from actual database")
    print("2. 'llm_claims' - What the LLM actually said")
    print("3. 'errors' - Where LLM claims don't match database facts")
    print("4. 'passed' - True if no errors found")

if __name__ == "__main__":
    main()