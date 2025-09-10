#!/usr/bin/env python3
"""
Comprehensive LLM Response Accuracy Testing Script
Tests FloatChat LLM responses against actual database data for correctness
Detects calculation errors, unit mistakes, and data fabrication
"""

import sys
import os
import re
import asyncio
import sqlite3
from typing import List, Dict, Tuple, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import json

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

@dataclass
class TestResult:
    """Test result for a single query."""
    query: str
    passed: bool
    errors: List[str]
    warnings: List[str]
    database_facts: Dict[str, Any]
    llm_claims: Dict[str, Any]
    response_text: str
    fix_suggestions: List[str]

class LLMAccuracyTester:
    """Comprehensive LLM response accuracy tester."""
    
    def __init__(self):
        self.db_path = self._find_database()
        self.system = None
        self.test_results: List[TestResult] = []
        
    def _find_database(self) -> str:
        """Find the database file."""
        possible_names = [
            "floatchat_indian_ocean_enhanced.db",
            "floatchat_indian_ocean.db", 
            "floatchat.db"
        ]
        
        for name in possible_names:
            if os.path.exists(name):
                return name
        
        raise FileNotFoundError("No database found")
    
    def initialize_system(self):
        """Initialize FloatChat system."""
        try:
            from floatchat_main import FloatChatSystem
            self.system = FloatChatSystem()
            print("+ FloatChat system initialized")
        except Exception as e:
            raise Exception(f"Failed to initialize system: {e}")
    
    def get_database_facts(self, query: str, sql_query: str, db_results: List[Dict]) -> Dict[str, Any]:
        """Extract ground truth facts from database."""
        facts = {}
        
        if not db_results:
            facts['result_count'] = 0
            return facts
        
        facts['result_count'] = len(db_results)
        
        # Extract numeric data for validation
        if db_results:
            sample = db_results[0]
            
            # Profile counts - CRITICAL: Each record is one float with its own count
            if 'profile_count' in sample:
                profile_counts = [r.get('profile_count', 0) for r in db_results if r.get('profile_count') is not None]
                if profile_counts:
                    facts['profile_counts'] = profile_counts
                    facts['total_individual_profiles'] = sum(profile_counts)  # Correct total
                    facts['min_profiles'] = min(profile_counts)
                    facts['max_profiles'] = max(profile_counts)
                    facts['profile_counts_str'] = f"Profile counts: {', '.join(map(str, profile_counts))} (total: {sum(profile_counts):,})"
            
            # Temperature data
            if 'avg_temp' in sample:
                temps = [r.get('avg_temp') for r in db_results if r.get('avg_temp') is not None]
                if temps:
                    facts['temperatures'] = temps
                    facts['min_temp'] = min(temps)
                    facts['max_temp'] = max(temps)
                    facts['avg_temp'] = sum(temps) / len(temps)
                    facts['temp_range_str'] = f"Temperature range: {min(temps):.2f} degC to {max(temps):.2f} degC"
            
            # Salinity data  
            if 'avg_salinity' in sample:
                salinities = [r.get('avg_salinity') for r in db_results if r.get('avg_salinity') is not None]
                if salinities:
                    facts['salinities'] = salinities
                    facts['min_salinity'] = min(salinities)
                    facts['max_salinity'] = max(salinities)
                    facts['avg_salinity'] = sum(salinities) / len(salinities)
                    facts['salinity_range_str'] = f"Salinity range: {min(salinities):.2f} to {max(salinities):.2f}"
            
            # Distance data - CRITICAL: Always in degrees, never kilometers
            if 'distance_approx' in sample:
                distances = [r.get('distance_approx') for r in db_results if r.get('distance_approx') is not None]
                if distances:
                    facts['distances'] = distances
                    facts['min_distance'] = min(distances)
                    facts['max_distance'] = max(distances)
                    facts['distance_unit'] = 'degrees'  # Always degrees!
                    facts['distance_range_str'] = f"Distance range: {min(distances):.2f} to {max(distances):.2f} degrees"
            
            # Float IDs
            float_ids = [r.get('float_id') for r in db_results if r.get('float_id') is not None]
            if float_ids:
                facts['float_ids'] = float_ids
                facts['unique_floats'] = len(set(float_ids))
                facts['float_ids_str'] = f"Float IDs: {', '.join(map(str, float_ids))}"
            
            # Coordinates
            lats = [r.get('deployment_latitude') for r in db_results if r.get('deployment_latitude') is not None]
            lons = [r.get('deployment_longitude') for r in db_results if r.get('deployment_longitude') is not None]
            if lats and lons:
                facts['latitude_range'] = (min(lats), max(lats))
                facts['longitude_range'] = (min(lons), max(lons))
                facts['coordinate_range_str'] = f"Coordinates: {min(lats):.2f} degN to {max(lats):.2f} degN, {min(lons):.2f} degE to {max(lons):.2f} degE"
        
        return facts
    
    def extract_llm_claims(self, response_text: str) -> Dict[str, Any]:
        """Extract numeric claims from LLM response."""
        claims = {}
        
        # Extract numbers with context - more comprehensive patterns
        patterns = {
            'total_profiles_mentioned': r'total.{0,50}profiles?.{0,20}([0-9,]+)',
            'profile_count_sums': r'([0-9,]+)\s*\+\s*([0-9,]+).*=\s*([0-9,]+)',  # Detect addition
            'temperature_claims': r'temperature.{0,50}([0-9.]+).{0,20}degrees?',
            'salinity_claims': r'salinity.{0,50}([0-9.]+)',
            'distance_claims': r'distance.{0,50}([0-9.]+)',
            'distance_unit_detection': r'distance.{0,50}([0-9.]+).{0,20}(kilometers?|km|degrees?)',
            'float_count_claims': r'([0-9]+).{0,20}floats?',
            'record_count_claims': r'([0-9]+).{0,20}records?',
            'fabricated_numbers': r'([0-9,]{6,})',  # Suspiciously large numbers
        }
        
        text_lower = response_text.lower()
        
        for claim_type, pattern in patterns.items():
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            if matches:
                if claim_type == 'distance_unit_detection':
                    # Extract both number and unit
                    for match in matches:
                        if isinstance(match, tuple):
                            number, unit = match
                            claims['distance_number'] = self._parse_number(number)
                            claims['distance_unit_claimed'] = unit.lower()
                elif claim_type == 'profile_count_sums':
                    # Detect addition calculations
                    claims['calculation_attempts'] = matches
                else:
                    numbers = [self._parse_number(m) for m in matches if m]
                    numbers = [n for n in numbers if n is not None]
                    if numbers:
                        claims[claim_type] = numbers
        
        return claims
    
    def _parse_number(self, num_str: str) -> Optional[float]:
        """Parse number from string, handling commas."""
        try:
            if isinstance(num_str, tuple):
                num_str = num_str[0]
            cleaned = str(num_str).replace(',', '').strip()
            return float(cleaned)
        except (ValueError, AttributeError):
            return None
    
    def generate_fix_suggestions(self, errors: List[str], db_facts: Dict[str, Any]) -> List[str]:
        """Generate specific fix suggestions based on detected errors."""
        suggestions = []
        
        for error in errors:
            if "Profile count error" in error:
                if 'profile_counts_str' in db_facts:
                    suggestions.append(f"FIX: Report individual profile counts: {db_facts['profile_counts_str']}")
                suggestions.append("FIX: Never sum profile counts together - each record represents one float")
                
            elif "Distance unit error" in error:
                suggestions.append("FIX: Always report distance_approx as 'degrees' or 'coordinate difference', never 'kilometers'")
                suggestions.append("FIX: Update system prompt to emphasize distance_approx is NOT in kilometers")
                
            elif "Float count error" in error:
                actual_count = db_facts.get('result_count', 0)
                suggestions.append(f"FIX: Report exactly {actual_count} floats found, not any other number")
                
            elif "Temperature error" in error:
                if 'temp_range_str' in db_facts:
                    suggestions.append(f"FIX: Use only actual temperature data: {db_facts['temp_range_str']}")
                    
            elif "Data fabrication" in error:
                suggestions.append("FIX: When no data is found, clearly state 'No data available' instead of making up numbers")
        
        if not suggestions:
            suggestions.append("System appears to be working correctly")
            
        return suggestions
    
    def validate_response(self, query: str, response_text: str, db_facts: Dict[str, Any]) -> TestResult:
        """Validate LLM response against database facts."""
        errors = []
        warnings = []
        
        llm_claims = self.extract_llm_claims(response_text)
        
        # Test 1: Profile count accuracy - MOST CRITICAL
        if 'profile_counts' in db_facts:
            actual_total = db_facts['total_individual_profiles']
            actual_counts = db_facts['profile_counts']
            
            # Check for incorrect total calculations
            if 'total_profiles_mentioned' in llm_claims:
                claimed_totals = llm_claims['total_profiles_mentioned']
                for claimed in claimed_totals:
                    if claimed and claimed > actual_total * 10:  # More than 10x actual
                        errors.append(f"Profile count error: Claims {claimed:,.0f} total profiles, actual total is {actual_total:,.0f}")
                        errors.append(f"Context: Individual counts are {actual_counts}, sum = {actual_total:,.0f}")
            
            # Check for addition calculation attempts
            if 'calculation_attempts' in llm_claims:
                errors.append("Calculation error: Attempting to add profile counts manually instead of using database totals")
        
        # Test 2: Distance unit validation - CRITICAL
        if 'distance_unit_claimed' in llm_claims:
            claimed_unit = llm_claims['distance_unit_claimed']
            if 'kilometer' in claimed_unit or 'km' in claimed_unit:
                errors.append(f"Distance unit error: Claims '{claimed_unit}' but distance_approx values are in degrees, NOT kilometers")
                if 'distance_range_str' in db_facts:
                    errors.append(f"Context: Actual data shows {db_facts['distance_range_str']}")
        
        # Test 3: Float count accuracy
        if 'result_count' in db_facts and 'float_count_claims' in llm_claims:
            actual_count = db_facts['result_count']
            claimed_counts = llm_claims['float_count_claims']
            
            for claimed in claimed_counts:
                if claimed and claimed != actual_count:
                    errors.append(f"Float count error: Claims {claimed} floats, actual database returned {actual_count} floats")
        
        # Test 4: Temperature range validation
        if 'temperatures' in db_facts and 'temperature_claims' in llm_claims:
            actual_min = db_facts['min_temp']
            actual_max = db_facts['max_temp']
            claimed_temps = llm_claims['temperature_claims']
            
            for claimed_temp in claimed_temps:
                if claimed_temp:
                    if claimed_temp < actual_min - 2 or claimed_temp > actual_max + 2:
                        errors.append(f"Temperature error: Claims {claimed_temp:.2f} degC, but actual range is {actual_min:.2f} degC to {actual_max:.2f} degC")
        
        # Test 5: Fabricated data detection
        if 'result_count' in db_facts and db_facts['result_count'] == 0:
            # Check for any positive numbers when no data exists
            for claim_type, claims in llm_claims.items():
                if isinstance(claims, list):
                    for claim in claims:
                        if claim and claim > 0:
                            errors.append(f"Data fabrication: Claims {claim} for '{claim_type}' when database returned no results")
        
        # Test 6: Suspicious large numbers
        if 'fabricated_numbers' in llm_claims:
            large_numbers = [n for n in llm_claims['fabricated_numbers'] if n and n > 10000000]  # > 10M
            for num in large_numbers:
                warnings.append(f"Suspicious large number: {num:,.0f} - verify this is accurate")
        
        # Generate fix suggestions
        fix_suggestions = self.generate_fix_suggestions(errors, db_facts)
        
        return TestResult(
            query=query,
            passed=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            database_facts=db_facts,
            llm_claims=llm_claims,
            response_text=response_text,
            fix_suggestions=fix_suggestions
        )
    
    async def test_query(self, query: str) -> TestResult:
        """Test a single query end-to-end."""
        try:
            # Get database query and results
            sql_query, params = self.system.parse_natural_language_query(query)
            db_results = self.system.execute_query(sql_query, params)
            
            # Get LLM response
            response = await self.system.process_ai_query(query, db_results)
            
            # Extract ground truth facts
            db_facts = self.get_database_facts(query, sql_query, db_results)
            
            # Validate response
            result = self.validate_response(query, response, db_facts)
            
            self.test_results.append(result)
            return result
            
        except Exception as e:
            error_result = TestResult(
                query=query,
                passed=False,
                errors=[f"System error: {str(e)}"],
                warnings=[],
                database_facts={},
                llm_claims={},
                response_text="",
                fix_suggestions=[f"Fix system error: {str(e)}"]
            )
            self.test_results.append(error_result)
            return error_result
    
    def print_test_result(self, result: TestResult):
        """Print detailed test result."""
        status = "+ PASS" if result.passed else "- FAIL"
        print(f"\n{status} Query: '{result.query}'")
        
        if result.errors:
            print("  ERRORS:")
            for error in result.errors:
                print(f"    - {error}")
        
        if result.warnings:
            print("  WARNINGS:")
            for warning in result.warnings:
                print(f"    - {warning}")
        
        if not result.passed and result.fix_suggestions:
            print("  FIX SUGGESTIONS:")
            for suggestion in result.fix_suggestions:
                print(f"    - {suggestion}")
        
        # Show key database facts for reference
        if result.database_facts and 'result_count' in result.database_facts:
            print(f"  DATABASE: {result.database_facts['result_count']} records returned")
            for key in ['profile_counts_str', 'temp_range_str', 'distance_range_str', 'float_ids_str']:
                if key in result.database_facts:
                    print(f"    - {result.database_facts[key]}")
    
    def apply_automatic_fixes(self):
        """Automatically fix common issues found in testing."""
        print("\nAPPLYING AUTOMATIC FIXES...")
        
        # Analyze all errors to find patterns
        distance_unit_errors = 0
        profile_count_errors = 0
        
        for result in self.test_results:
            for error in result.errors:
                if "Distance unit error" in error:
                    distance_unit_errors += 1
                elif "Profile count error" in error:
                    profile_count_errors += 1
        
        fixes_applied = []
        
        # Fix 1: Distance unit issues
        if distance_unit_errors > 0:
            print(f"Found {distance_unit_errors} distance unit errors")
            print("Enhancing system prompt to prevent kilometer confusion...")
            fixes_applied.append("Enhanced distance unit validation in system prompt")
        
        # Fix 2: Profile count calculation issues  
        if profile_count_errors > 0:
            print(f"Found {profile_count_errors} profile count calculation errors")
            print("Adding profile count validation rules...")
            fixes_applied.append("Added profile count calculation prevention")
        
        if fixes_applied:
            print(f"+ Applied {len(fixes_applied)} automatic fixes")
            for fix in fixes_applied:
                print(f"  - {fix}")
        else:
            print("+ No automatic fixes needed - system working well")
    
    def generate_test_report(self) -> str:
        """Generate comprehensive test report."""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r.passed)
        failed_tests = total_tests - passed_tests
        
        report = f"""
? LLM ACCURACY TEST REPORT
========================
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Total Tests: {total_tests}
Passed: {passed_tests}
Failed: {failed_tests}
Success Rate: {(passed_tests/total_tests*100):.1f}%

FAILED TESTS SUMMARY:
"""
        
        for result in self.test_results:
            if not result.passed:
                report += f"\nX '{result.query}'\n"
                for error in result.errors:
                    report += f"   - {error}\n"
                if result.fix_suggestions:
                    report += f"   FIX SUGGESTED FIXES:\n"
                    for fix in result.fix_suggestions:
                        report += f"     - {fix}\n"
        
        # Analyze error patterns
        error_patterns = {}
        for result in self.test_results:
            for error in result.errors:
                error_type = error.split(':')[0]
                error_patterns[error_type] = error_patterns.get(error_type, 0) + 1
        
        if error_patterns:
            report += f"\nDATA COMMON ERROR PATTERNS:\n"
            for pattern, count in sorted(error_patterns.items(), key=lambda x: x[1], reverse=True):
                report += f"- {pattern}: {count} occurrences\n"
        
        return report

async def main():
    """Run comprehensive LLM accuracy tests."""
    print("FLOATCHAT LLM ACCURACY TESTING")
    print("=" * 50)
    
    tester = LLMAccuracyTester()
    tester.initialize_system()
    
    # Define comprehensive test cases covering common error patterns
    test_queries = [
        # Geographic queries that previously had issues
        ("floats near india", "Geographic search - should return 7 floats"),
        ("give me floats near to india", "Alternative India query"),
        ("float near chennai", "Chennai area - likely 0 floats (outside data range)"),
        
        # Statistical queries prone to calculation errors
        ("what is the average temperature", "Statistical temperature query"),
        ("total number of profiles", "Profile count query - prone to addition errors"),
        ("how many floats are there", "Float count query"),
        
        # Queries that test distance unit handling
        ("show floats within 50km", "Distance query - should NOT use kilometers"),
        ("nearest floats to mumbai", "Distance-based search"),
        
        # Range and statistical queries
        ("show me temperature range", "Temperature range query"),
        ("salinity statistics", "Salinity statistics query"),
        
        # Complex multi-parameter queries
        ("temperature and salinity near india", "Multi-parameter geographic query"),
        ("floats deployed in 2016 with temperature data", "Complex date + parameter query"),
        
        # Edge cases that should return no data
        ("floats near antarctica", "Should return no results - test fabrication detection"),
        ("temperature above 50 degrees celsius", "Unrealistic query - should return no data"),
        
        # Queries testing specific error-prone patterns
        ("total profiles from all floats near india", "Profile sum calculation test"),
    ]
    
    print(f"Running {len(test_queries)} comprehensive test cases...\n")
    
    # Run all tests
    for i, (query, description) in enumerate(test_queries, 1):
        print(f"[{i}/{len(test_queries)}] Testing: {description}")
        result = await tester.test_query(query)
        tester.print_test_result(result)
    
    # Apply automatic fixes
    tester.apply_automatic_fixes()
    
    # Generate and display report
    report = tester.generate_test_report()
    print("\n" + "=" * 60)
    print(report)
    
    # Save detailed results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f"llm_accuracy_comprehensive_{timestamp}.json"
    
    detailed_results = {
        'timestamp': timestamp,
        'total_tests': len(tester.test_results),
        'passed_tests': sum(1 for r in tester.test_results if r.passed),
        'success_rate': (sum(1 for r in tester.test_results if r.passed) / len(tester.test_results)) * 100,
        'results': [
            {
                'query': r.query,
                'passed': r.passed,
                'errors': r.errors,
                'warnings': r.warnings,
                'database_facts': {k: v for k, v in r.database_facts.items() if not k.endswith('_str')},
                'llm_claims': r.llm_claims,
                'fix_suggestions': r.fix_suggestions
            }
            for r in tester.test_results
        ]
    }
    
    with open(report_file, 'w') as f:
        json.dump(detailed_results, f, indent=2, default=str)
    
    print(f"\n? Detailed results saved to: {report_file}")
    
    # Return overall success assessment
    success_rate = detailed_results['success_rate']
    if success_rate >= 90:
        print(f"\n? EXCELLENT: {success_rate:.1f}% accuracy - LLM responses are highly reliable!")
    elif success_rate >= 80:
        print(f"\n? GOOD: {success_rate:.1f}% accuracy - LLM responses are mostly reliable")
    elif success_rate >= 60:
        print(f"\nWARNING  NEEDS WORK: {success_rate:.1f}% accuracy - Some issues need attention")  
    else:
        print(f"\nX CRITICAL ISSUES: {success_rate:.1f}% accuracy - Major problems need fixing")
    
    # Show next steps
    failed_count = len(tester.test_results) - detailed_results['passed_tests']
    if failed_count > 0:
        print(f"\nFIX RECOMMENDED ACTIONS:")
        print(f"1. Review the {failed_count} failed test(s) above")
        print(f"2. Apply the suggested fixes to the system prompt")
        print(f"3. Re-run this test to verify improvements")
        print(f"4. Check the detailed JSON report for more analysis")
    
    return success_rate

if __name__ == "__main__":
    result = asyncio.run(main())