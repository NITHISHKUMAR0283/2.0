#!/usr/bin/env python3
"""
JSON Verification Analysis Tool
Explains exactly how the LLM accuracy verification works
"""

import json
import os
from typing import Dict, Any

class JSONVerificationAnalyzer:
    """Analyzes JSON test results to explain verification logic."""
    
    def __init__(self, json_file: str):
        """Initialize with JSON results file."""
        self.json_file = json_file
        self.data = None
        self.load_data()
    
    def load_data(self):
        """Load JSON test results."""
        if os.path.exists(self.json_file):
            with open(self.json_file, 'r') as f:
                self.data = json.load(f)
            print(f"✅ Loaded test results from: {self.json_file}")
        else:
            print(f"❌ File not found: {self.json_file}")
            return False
        return True
    
    def explain_verification_logic(self):
        """Explain how verification works step by step."""
        print("\n🔍 HOW LLM ACCURACY VERIFICATION WORKS")
        print("=" * 50)
        
        print("\n1. DATABASE GROUND TRUTH EXTRACTION")
        print("-" * 40)
        print("First, we get the ACTUAL data from the database:")
        print("- Execute SQL query to get real float data")
        print("- Count exact number of floats returned")
        print("- Extract actual temperatures, salinities, profile counts")
        print("- Calculate realistic ranges and statistics")
        
        print("\n2. LLM RESPONSE ANALYSIS")  
        print("-" * 40)
        print("Then we analyze what the LLM claimed:")
        print("- Extract all numbers mentioned in LLM response")
        print("- Find float count claims using regex patterns")
        print("- Detect fabricated large numbers (>10 million)")
        print("- Look for temperature/salinity claims")
        print("- Check for distance unit mentions")
        
        print("\n3. CROSS-VERIFICATION TESTS")
        print("-" * 40)
        print("Finally, we compare LLM claims vs database facts:")
        print("✓ Float Count Test: LLM count == Database count?")
        print("✓ Fabrication Test: Are numbers realistic for ocean data?")
        print("✓ Range Test: Are temperatures/salinities within expected ranges?")
        print("✓ Unit Test: Are distance units correct (degrees vs km)?") 
        print("✓ Profile Test: Are profile counts individual, not summed?")
    
    def analyze_single_result(self, result: Dict[str, Any]):
        """Analyze a single test result in detail."""
        query = result.get('query', 'Unknown')
        passed = result.get('passed', False)
        errors = result.get('errors', [])
        warnings = result.get('warnings', [])
        db_facts = result.get('database_facts', {})
        llm_claims = result.get('llm_claims', {})
        
        print(f"\n📋 DETAILED ANALYSIS: '{query}'")
        print("-" * 60)
        
        # Show database ground truth
        print("🏛️  DATABASE GROUND TRUTH:")
        if 'result_count' in db_facts:
            print(f"   • Float count: {db_facts['result_count']}")
        if 'float_ids' in db_facts:
            float_ids = db_facts['float_ids'][:3]  # First 3
            more = len(db_facts['float_ids']) - 3
            ids_str = ', '.join(map(str, float_ids))
            if more > 0:
                ids_str += f" ... (+{more} more)"
            print(f"   • Float IDs: {ids_str}")
        if 'temperatures' in db_facts:
            temps = db_facts['temperatures']
            print(f"   • Temperature range: {min(temps):.2f}°C to {max(temps):.2f}°C")
        if 'salinities' in db_facts:
            sals = db_facts['salinities']
            print(f"   • Salinity range: {min(sals):.2f} to {max(sals):.2f} PSU")
        
        # Show what LLM claimed
        print("\n🤖 LLM CLAIMS DETECTED:")
        if 'float_count_claims' in llm_claims:
            print(f"   • Float count claims: {llm_claims['float_count_claims']}")
        if 'temperature_claims' in llm_claims:
            print(f"   • Temperature claims: {llm_claims['temperature_claims']}")
        if 'fabricated_numbers' in llm_claims:
            fab_nums = llm_claims['fabricated_numbers'][:5]  # First 5
            print(f"   • Large numbers found: {fab_nums}...")
        
        # Show verification results
        print(f"\n📊 VERIFICATION RESULT: {'✅ PASSED' if passed else '❌ FAILED'}")
        
        if errors:
            print("🚨 ERRORS FOUND:")
            for i, error in enumerate(errors[:3], 1):  # Show first 3
                print(f"   {i}. {error}")
            if len(errors) > 3:
                print(f"   ... +{len(errors)-3} more errors")
        
        if warnings:
            print("⚠️  WARNINGS:")
            for i, warning in enumerate(warnings[:3], 1):  # Show first 3
                print(f"   {i}. {warning}")
            if len(warnings) > 3:
                print(f"   ... +{len(warnings)-3} more warnings")
        
        return passed
    
    def show_verification_rules(self):
        """Show the exact rules used for verification."""
        print("\n📜 VERIFICATION RULES")
        print("=" * 40)
        
        print("\n🔢 FLOAT COUNT VERIFICATION:")
        print("   PASS: LLM count exactly matches database count")
        print("   FAIL: LLM claims 5 floats when database has 7 floats")
        print("   Example: Database=7, LLM='I found 7 floats' → ✅ PASS")
        print("   Example: Database=7, LLM='I found 3 floats' → ❌ FAIL")
        
        print("\n🚫 FABRICATION DETECTION:")
        print("   PASS: All numbers are realistic for ocean data")
        print("   FAIL: Numbers > 10 million are flagged as fabricated")
        print("   Example: Temperature=8.34°C → ✅ PASS") 
        print("   Example: Temperature=345,898,635,266°C → ❌ FAIL")
        
        print("\n🌡️  TEMPERATURE VALIDATION:")
        print("   PASS: Temperatures between -5°C and 35°C")
        print("   FAIL: Temperatures outside realistic ocean range")
        print("   Example: 8.3°C → ✅ PASS")
        print("   Example: 1000°C → ❌ FAIL")
        
        print("\n🧂 SALINITY VALIDATION:")
        print("   PASS: Salinity between 30-40 PSU")
        print("   FAIL: Salinity outside realistic ocean range")
        print("   Example: 34.8 PSU → ✅ PASS")
        print("   Example: 500 PSU → ❌ FAIL")
        
        print("\n📏 DISTANCE UNIT CHECK:")
        print("   PASS: Uses 'degrees' or 'coordinate difference'")
        print("   FAIL: Claims kilometers when data is in degrees")
        print("   Example: '12.1 degrees distance' → ✅ PASS")
        print("   Example: '12.1 kilometers' → ❌ FAIL")
    
    def generate_summary_report(self):
        """Generate summary of all test results."""
        if not self.data:
            return
        
        total_tests = self.data.get('total_tests', 0)
        passed_tests = self.data.get('passed_tests', 0)
        success_rate = self.data.get('success_rate', 0)
        
        print(f"\n📈 OVERALL TEST SUMMARY")
        print("=" * 40)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Success Rate: {success_rate:.1f}%")
        
        # Analyze error patterns
        all_errors = []
        for result in self.data.get('results', []):
            all_errors.extend(result.get('errors', []))
        
        error_types = {}
        for error in all_errors:
            error_type = error.split(':')[0]
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        if error_types:
            print(f"\n🔍 COMMON ERROR PATTERNS:")
            for error_type, count in sorted(error_types.items(), key=lambda x: x[1], reverse=True):
                print(f"   • {error_type}: {count} occurrences")
    
    def run_full_analysis(self):
        """Run complete verification analysis."""
        if not self.data:
            return
        
        self.explain_verification_logic()
        self.show_verification_rules()
        self.generate_summary_report()
        
        print(f"\n🔬 ANALYZING INDIVIDUAL TEST RESULTS")
        print("=" * 60)
        
        results = self.data.get('results', [])
        for i, result in enumerate(results[:3], 1):  # Analyze first 3 in detail
            self.analyze_single_result(result)
        
        if len(results) > 3:
            print(f"\n... +{len(results)-3} more test results available in JSON file")
        
        print(f"\n💡 HOW TO INTERPRET RESULTS:")
        print("- 'passed': true/false indicates if LLM response was accurate")
        print("- 'errors': List of specific accuracy problems found")
        print("- 'warnings': Non-critical issues (like suspicious numbers)")
        print("- 'database_facts': Ground truth from actual database")
        print("- 'llm_claims': What the LLM actually said/claimed")
        print("- 'fix_suggestions': Specific improvements needed")

def main():
    """Run the JSON verification analysis."""
    print("JSON VERIFICATION ANALYSIS TOOL")
    print("=" * 50)
    
    # Find most recent JSON file
    json_files = [f for f in os.listdir('.') if f.startswith('llm_accuracy_comprehensive_') and f.endswith('.json')]
    
    if not json_files:
        print("❌ No JSON test results found!")
        print("Run 'python test_llm_accuracy_comprehensive.py' first to generate results.")
        return
    
    # Use most recent file
    latest_file = sorted(json_files)[-1]
    print(f"Analyzing: {latest_file}")
    
    analyzer = JSONVerificationAnalyzer(latest_file)
    analyzer.run_full_analysis()
    
    print(f"\nVERIFICATION ANALYSIS COMPLETE")
    print(f"Full results available in: {latest_file}")

if __name__ == "__main__":
    main()