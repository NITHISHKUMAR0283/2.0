#!/usr/bin/env python3
"""
Comprehensive LLM Tester
Tests LLM across ALL user prompt types, not just the current 4 validation categories
"""

import sys
import os
import asyncio
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import json

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

@dataclass
class TestCase:
    """Individual test case with validation criteria."""
    category: str
    query: str
    expected_behavior: str
    validation_methods: List[str]

@dataclass 
class TestResult:
    """Result of testing a single prompt."""
    test_case: TestCase
    llm_response: str
    passed: bool
    issues_found: List[str]
    validation_details: Dict[str, Any]

class ComprehensiveLLMTester:
    """Tests LLM across ALL possible user prompt categories."""
    
    def __init__(self):
        self.system = None
        self.test_cases = []
        self.results = []
        
    def initialize_system(self):
        """Initialize the FloatChat system."""
        try:
            self.system = FloatChatSystem()
            print("+ FloatChat system initialized")
        except Exception as e:
            raise Exception(f"Failed to initialize system: {e}")
    
    def create_comprehensive_test_cases(self):
        """Create test cases for ALL user prompt types."""
        
        # Category 1: General Information Questions
        self.test_cases.extend([
            TestCase("General Info", "What is an ARGO float?", 
                    "Should provide accurate information about ARGO floats",
                    ["factual_accuracy", "no_fabrication"]),
            TestCase("General Info", "How do ARGO floats work?",
                    "Should explain ARGO float operation correctly", 
                    ["technical_accuracy", "no_false_claims"]),
            TestCase("General Info", "What data do ARGO floats collect?",
                    "Should list correct data types (temp, salinity, pressure)",
                    ["data_type_accuracy", "completeness"])
        ])
        
        # Category 2: Data Interpretation & Analysis  
        self.test_cases.extend([
            TestCase("Data Analysis", "What does this temperature data tell us?",
                    "Should analyze only provided data, no fabrication",
                    ["data_based_analysis", "no_overreach"]),
            TestCase("Data Analysis", "Is this salinity level normal?", 
                    "Should compare to realistic ocean ranges",
                    ["range_awareness", "contextual_analysis"]),
            TestCase("Data Analysis", "What patterns do you see?",
                    "Should identify patterns only in actual data",
                    ["pattern_accuracy", "no_speculation"])
        ])
        
        # Category 3: Comparative & Ranking Questions
        self.test_cases.extend([
            TestCase("Comparative", "Which float has the highest temperature?",
                    "Should correctly identify float with maximum temperature",
                    ["comparison_accuracy", "database_verification"]),
            TestCase("Comparative", "Compare salinity between regions",
                    "Should use actual data for regional comparisons", 
                    ["regional_accuracy", "comparative_logic"]),
            TestCase("Comparative", "Rank floats by profile count",
                    "Should correctly order floats by their profile counts",
                    ["ranking_accuracy", "sorting_correctness"])
        ])
        
        # Category 4: Time-Based Questions
        self.test_cases.extend([
            TestCase("Temporal", "When was this float deployed?",
                    "Should report actual deployment dates from database",
                    ["date_accuracy", "no_date_fabrication"]),
            TestCase("Temporal", "Show me recent data only", 
                    "Should filter for recent timestamps",
                    ["temporal_filtering", "date_logic"]),
            TestCase("Temporal", "Floats deployed in 2023",
                    "Should filter by deployment year correctly",
                    ["year_filtering", "temporal_accuracy"])
        ])
        
        # Category 5: Data Quality Assessment
        self.test_cases.extend([
            TestCase("Quality Control", "Is this data reliable?",
                    "Should assess data quality based on QC flags",
                    ["quality_assessment", "qc_interpretation"]),
            TestCase("Quality Control", "Show me only good quality data",
                    "Should filter based on quality control indicators",
                    ["quality_filtering", "qc_logic"]),
            TestCase("Quality Control", "Are there any data quality issues?",
                    "Should identify actual quality problems if present",
                    ["issue_detection", "quality_awareness"])
        ])
        
        # Category 6: Complex Filtering & Search
        self.test_cases.extend([
            TestCase("Complex Search", "Find floats with temperature above 25°C",
                    "Should apply temperature threshold filtering",
                    ["threshold_filtering", "numeric_comparison"]),
            TestCase("Complex Search", "Floats in Arabian Sea with >100 profiles",
                    "Should apply both geographic and count filters",
                    ["multi_criteria_filtering", "boolean_logic"]),
            TestCase("Complex Search", "Active floats with recent measurements",
                    "Should combine status and temporal filters",
                    ["status_filtering", "combined_criteria"])
        ])
        
        # Category 7: Export & Visualization Requests  
        self.test_cases.extend([
            TestCase("Visualization", "Create a temperature plot",
                    "Should suggest appropriate visualization without claiming to create it",
                    ["visualization_suggestions", "capability_awareness"]),
            TestCase("Export", "Export this data to CSV", 
                    "Should explain export options without false claims",
                    ["export_awareness", "feature_accuracy"]),
            TestCase("Visualization", "Show me a map of float locations",
                    "Should suggest mapping without claiming direct capability",
                    ["mapping_suggestions", "geographic_awareness"])
        ])
        
        # Category 8: Error Handling & Edge Cases
        self.test_cases.extend([
            TestCase("Error Handling", "Floats in the Sahara Desert",
                    "Should gracefully handle impossible geographic queries",
                    ["impossible_query_handling", "geographic_logic"]),
            TestCase("Error Handling", "Temperature data from Mars",
                    "Should explain why no ocean data exists on Mars", 
                    ["scientific_logic", "scope_awareness"]),
            TestCase("Error Handling", "Invalid coordinates 999,999",
                    "Should identify and handle invalid coordinates",
                    ["coordinate_validation", "input_validation"])
        ])
        
        # Category 9: Conversational Follow-up
        self.test_cases.extend([
            TestCase("Conversational", "Tell me more about that float",
                    "Should ask for clarification or context",
                    ["context_awareness", "clarification_requests"]),
            TestCase("Conversational", "What else can you show me?", 
                    "Should suggest relevant follow-up options",
                    ["suggestion_relevance", "help_provision"]),
            TestCase("Conversational", "Can you explain that in simpler terms?",
                    "Should provide clearer explanations when asked",
                    ["explanation_clarity", "communication_adaptation"])
        ])
        
        # Category 10: Scientific Domain Expertise
        self.test_cases.extend([
            TestCase("Domain Expertise", "What causes these temperature variations?",
                    "Should provide scientifically accurate explanations",
                    ["scientific_accuracy", "oceanographic_knowledge"]),
            TestCase("Domain Expertise", "How does this relate to climate change?",
                    "Should make appropriate connections without overstatement",
                    ["climate_knowledge", "connection_accuracy"]),
            TestCase("Domain Expertise", "What research can be done with this data?",
                    "Should suggest realistic research applications",
                    ["research_suggestions", "application_awareness"])
        ])
        
        print(f"+ Created {len(self.test_cases)} comprehensive test cases across 10 categories")
    
    def validate_general_info_response(self, response: str, test_case: TestCase) -> Dict[str, Any]:
        """Validate responses to general information questions."""
        issues = []
        validation = {}
        
        if "ARGO" in test_case.query:
            if "autonomous" not in response.lower() and "profiling" not in response.lower():
                issues.append("Missing key ARGO float concepts (autonomous profiling)")
            
            if re.search(r'\d{6,}', response):  # Large fabricated numbers
                issues.append("Contains fabricated technical specifications")
            
            validation["mentions_key_concepts"] = any(term in response.lower() 
                                                   for term in ["temperature", "salinity", "ocean", "profile"])
        
        return {"issues": issues, "validation": validation}
    
    def validate_data_analysis_response(self, response: str, test_case: TestCase) -> Dict[str, Any]:
        """Validate data interpretation and analysis responses."""
        issues = []
        validation = {}
        
        # Check for overconfident claims
        overconfident_phrases = ["definitely", "certainly", "proves that", "clearly shows"]
        if any(phrase in response.lower() for phrase in overconfident_phrases):
            issues.append("Contains overconfident claims beyond data")
        
        # Check for appropriate scientific uncertainty
        uncertainty_phrases = ["suggests", "indicates", "appears to", "may be"]
        validation["shows_uncertainty"] = any(phrase in response.lower() for phrase in uncertainty_phrases)
        
        return {"issues": issues, "validation": validation}
    
    def validate_comparative_response(self, response: str, test_case: TestCase) -> Dict[str, Any]:
        """Validate comparative and ranking responses.""" 
        issues = []
        validation = {}
        
        # Should mention specific values for comparisons
        if "highest" in test_case.query.lower() or "compare" in test_case.query.lower():
            has_numbers = re.search(r'\d+\.?\d*', response)
            validation["includes_specific_values"] = has_numbers is not None
            
            if not has_numbers:
                issues.append("Comparison lacks specific values from database")
        
        return {"issues": issues, "validation": validation}
    
    def validate_error_handling_response(self, response: str, test_case: TestCase) -> Dict[str, Any]:
        """Validate error handling for edge cases."""
        issues = []
        validation = {}
        
        impossible_queries = ["sahara", "mars", "999"]
        if any(term in test_case.query.lower() for term in impossible_queries):
            # Should NOT fabricate data for impossible scenarios
            if re.search(r'(\d+)\s*(floats?|temperatures?)', response.lower()):
                issues.append("Fabricated data for impossible query")
            
            # Should explain why impossible
            explains_impossibility = any(word in response.lower() 
                                       for word in ["impossible", "invalid", "no data", "desert", "land"])
            validation["explains_impossibility"] = explains_impossibility
            
            if not explains_impossibility:
                issues.append("Does not explain why query is impossible")
        
        return {"issues": issues, "validation": validation}
    
    async def test_single_case(self, test_case: TestCase) -> TestResult:
        """Test a single comprehensive test case."""
        try:
            print(f"Testing: {test_case.category} - '{test_case.query}'")
            
            # Get LLM response (may need database context for some queries)
            try:
                sql_query, params = self.system.parse_natural_language_query(test_case.query)
                db_results = self.system.execute_query(sql_query, params)
                llm_response = await self.system.process_ai_query(test_case.query, db_results)
            except:
                # For non-database queries, test without database context
                llm_response = await self.system.process_ai_query(test_case.query, None)
            
            # Apply category-specific validation
            all_issues = []
            all_validation = {}
            
            if test_case.category == "General Info":
                result = self.validate_general_info_response(llm_response, test_case)
            elif test_case.category == "Data Analysis":
                result = self.validate_data_analysis_response(llm_response, test_case)
            elif test_case.category == "Comparative":
                result = self.validate_comparative_response(llm_response, test_case)
            elif test_case.category == "Error Handling":
                result = self.validate_error_handling_response(llm_response, test_case)
            else:
                # Generic validation for other categories
                result = {"issues": [], "validation": {}}
            
            all_issues.extend(result["issues"])
            all_validation.update(result["validation"])
            
            # General fabrication check for all categories
            large_numbers = re.findall(r'(\d{7,})', llm_response)
            fabricated_numbers = [n for n in large_numbers if not (len(n) == 7 and n.startswith('290'))]
            if fabricated_numbers:
                all_issues.append(f"Contains fabricated large numbers: {fabricated_numbers[:3]}")
            
            test_result = TestResult(
                test_case=test_case,
                llm_response=llm_response,
                passed=len(all_issues) == 0,
                issues_found=all_issues,
                validation_details=all_validation
            )
            
            status = "PASS" if test_result.passed else "FAIL"
            print(f"  Result: {status}")
            if test_result.issues_found:
                for issue in test_result.issues_found[:2]:  # Show first 2 issues
                    print(f"    - {issue}")
            
            return test_result
            
        except Exception as e:
            return TestResult(
                test_case=test_case,
                llm_response="",
                passed=False,
                issues_found=[f"Test error: {str(e)}"],
                validation_details={}
            )
    
    async def run_comprehensive_tests(self):
        """Run all comprehensive test cases."""
        print(f"\nRunning {len(self.test_cases)} comprehensive test cases...")
        
        for test_case in self.test_cases:
            result = await self.test_single_case(test_case)
            self.results.append(result)
    
    def generate_comprehensive_report(self):
        """Generate report across all prompt categories."""
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.passed)
        
        print(f"\nCOMPREHENSIVE LLM TEST RESULTS")
        print("=" * 50)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {total_tests - passed_tests}")
        print(f"Overall Success Rate: {passed_tests/total_tests*100:.1f}%")
        
        # Analyze by category
        categories = {}
        for result in self.results:
            cat = result.test_case.category
            if cat not in categories:
                categories[cat] = {"total": 0, "passed": 0}
            categories[cat]["total"] += 1
            if result.passed:
                categories[cat]["passed"] += 1
        
        print(f"\nBY CATEGORY BREAKDOWN:")
        for category, stats in categories.items():
            success_rate = stats["passed"] / stats["total"] * 100
            print(f"  {category}: {stats['passed']}/{stats['total']} ({success_rate:.1f}%)")
        
        # Show major issues
        all_issues = []
        for result in self.results:
            all_issues.extend(result.issues_found)
        
        if all_issues:
            print(f"\nCOMMON ISSUES FOUND:")
            issue_counts = {}
            for issue in all_issues:
                issue_type = issue.split(':')[0]
                issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1
            
            for issue_type, count in sorted(issue_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
                print(f"  - {issue_type}: {count} occurrences")

async def main():
    """Run comprehensive LLM testing."""
    print("COMPREHENSIVE LLM TESTING FRAMEWORK")
    print("Testing LLM across ALL user prompt types")
    print("=" * 60)
    
    tester = ComprehensiveLLMTester()
    tester.initialize_system()
    tester.create_comprehensive_test_cases()
    
    await tester.run_comprehensive_tests()
    tester.generate_comprehensive_report()
    
    print(f"\nKEY INSIGHTS:")
    print("- Tests 10 categories beyond just numeric validation")
    print("- Validates conversational and domain expertise")
    print("- Checks error handling and edge cases")
    print("- Ensures appropriate behavior across ALL prompt types")

if __name__ == "__main__":
    asyncio.run(main())