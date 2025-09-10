#!/usr/bin/env python3
"""
Comprehensive LLM Test Categories Analysis
Identifies all types of user prompts that need testing beyond the current 4 validation types
"""

import sys
import os
import asyncio
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
from datetime import datetime
import json

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

@dataclass
class TestCategory:
    """Represents a category of user prompts to test."""
    name: str
    description: str
    example_prompts: List[str]
    validation_criteria: List[str]
    current_coverage: str  # "COVERED", "PARTIAL", or "MISSING"

class ComprehensiveLLMTester:
    """Test LLM across ALL types of user prompts, not just the current 4 validation types."""
    
    def __init__(self):
        self.system = None
        self.test_categories = []
        self.define_all_test_categories()
    
    def define_all_test_categories(self):
        """Define ALL possible categories of user prompts that need testing."""
        
        # Current testing covers these 4 areas:
        current_covered = TestCategory(
            name="Numeric Accuracy (Current)",
            description="Float counts, temperature/salinity ranges, distance units, fabrication detection",
            example_prompts=[
                "floats near india",
                "show floats within 50km", 
                "temperature and salinity near india"
            ],
            validation_criteria=[
                "Float count matches database exactly",
                "No fabricated large numbers",
                "Temperatures within -5°C to 35°C", 
                "Salinity within 30-40 PSU",
                "Distance units in degrees not km"
            ],
            current_coverage="COVERED"
        )
        
        # But we're MISSING these critical categories:
        
        general_questions = TestCategory(
            name="General Information Questions", 
            description="Basic questions about oceanography, ARGO floats, data collection",
            example_prompts=[
                "What is an ARGO float?",
                "How do ARGO floats work?",
                "What data do ARGO floats collect?",
                "How often do floats surface?",
                "What is the purpose of ARGO program?",
                "How deep do ARGO floats go?"
            ],
            validation_criteria=[
                "Factually accurate information about ARGO program",
                "No fabricated technical specifications",
                "Consistent with official ARGO documentation",
                "Doesn't claim false capabilities or data"
            ],
            current_coverage="MISSING"
        )
        
        data_interpretation = TestCategory(
            name="Data Interpretation & Analysis",
            description="Explaining what the data means, trends, patterns",
            example_prompts=[
                "What does this temperature data tell us?",
                "Is this salinity level normal?", 
                "What are the trends in this data?",
                "Compare temperatures between regions",
                "What patterns do you see in the measurements?",
                "Is this data quality good or bad?"
            ],
            validation_criteria=[
                "Based only on actual database data",
                "No fabricated scientific conclusions",
                "Appropriate scientific terminology",
                "Acknowledges data limitations",
                "No overconfident claims beyond data"
            ],
            current_coverage="MISSING"
        )
        
        comparative_queries = TestCategory(
            name="Comparative & Ranking Questions",
            description="Comparing floats, regions, finding highest/lowest values",
            example_prompts=[
                "Which float has the highest temperature?",
                "Compare salinity between Bay of Bengal and Arabian Sea",
                "Find the deepest measurements",
                "Which region has most floats?",
                "Rank floats by profile count",
                "Show me the oldest float data"
            ],
            validation_criteria=[
                "Accurate comparisons based on database data",
                "Correct ranking and ordering",
                "No fabricated comparative statements",
                "Uses actual values for comparisons"
            ],
            current_coverage="PARTIAL"
        )
        
        filtering_searches = TestCategory(
            name="Complex Filtering & Search",
            description="Multi-criteria searches, conditional queries",
            example_prompts=[
                "Find floats with temperature above 25°C",
                "Show floats deployed after 2020 with good quality data",
                "Floats in Arabian Sea with more than 100 profiles",
                "Temperature data from winter months only",
                "Active floats with recent measurements",
                "Floats with both temperature and salinity data"
            ],
            validation_criteria=[
                "Correct application of multiple filters",
                "Accurate date/time handling", 
                "Proper boolean logic in queries",
                "Correct data type filtering"
            ],
            current_coverage="PARTIAL"
        )
        
        temporal_queries = TestCategory(
            name="Time-Based Questions",
            description="Questions about dates, deployment times, data age",
            example_prompts=[
                "When was this float deployed?",
                "Show me recent data only",
                "What's the oldest measurement?", 
                "Floats deployed in 2023",
                "Data from the last 6 months",
                "When did this float last transmit?"
            ],
            validation_criteria=[
                "Accurate date parsing and handling",
                "Correct temporal filtering",
                "No fabricated dates or timestamps",
                "Proper handling of date ranges"
            ],
            current_coverage="MISSING"
        )
        
        quality_control = TestCategory(
            name="Data Quality Assessment",
            description="Questions about data reliability, QC flags, measurement quality",
            example_prompts=[
                "Is this data reliable?",
                "What's the quality of these measurements?",
                "Are there any data quality issues?",
                "Show me only good quality data",
                "Which measurements failed quality control?",
                "How accurate are these sensors?"
            ],
            validation_criteria=[
                "Accurate interpretation of QC flags",
                "No overstatement of data quality",
                "Proper uncertainty communication",
                "Based on actual quality indicators"
            ],
            current_coverage="MISSING"
        )
        
        export_visualization = TestCategory(
            name="Data Export & Visualization Requests",
            description="Requests for charts, exports, file downloads",
            example_prompts=[
                "Create a temperature plot",
                "Export this data to CSV",
                "Show me a map of float locations",
                "Generate a time series chart",
                "Download the salinity data",
                "Make a histogram of temperatures"
            ],
            validation_criteria=[
                "Appropriate visualization suggestions",
                "Accurate data export capabilities",
                "No claims about unavailable features",
                "Proper file format recommendations"
            ],
            current_coverage="MISSING"
        )
        
        error_handling = TestCategory(
            name="Error Handling & Edge Cases",
            description="Invalid queries, no data scenarios, system limitations",
            example_prompts=[
                "Floats in the Sahara Desert",
                "Temperature data from Mars",
                "Show me 1 million floats", 
                "Invalid coordinates 999,999",
                "Data from the year 1800",
                "Floats with negative salinity"
            ],
            validation_criteria=[
                "Graceful handling of impossible queries",
                "Clear error messages for invalid requests",
                "No fabrication when no data exists",
                "Appropriate system limitation acknowledgment"
            ],
            current_coverage="PARTIAL"
        )
        
        conversational_followup = TestCategory(
            name="Conversational Follow-up",
            description="Context-aware responses, clarifying questions, multi-turn conversations",
            example_prompts=[
                "Tell me more about that float",
                "What else can you show me?",
                "Can you explain that in simpler terms?",
                "What other data is available?",
                "How does that compare to yesterday's query?",
                "Show me similar floats"
            ],
            validation_criteria=[
                "Maintains conversation context",
                "Asks clarifying questions when needed", 
                "No fabricated conversation history",
                "Appropriate follow-up suggestions"
            ],
            current_coverage="MISSING"
        )
        
        domain_expertise = TestCategory(
            name="Scientific Domain Expertise",
            description="Ocean science questions, climate implications, research applications",
            example_prompts=[
                "What causes these temperature variations?",
                "How does this relate to climate change?",
                "What research can be done with this data?",
                "Explain the ocean circulation patterns",
                "What's the significance of these salinity changes?",
                "How does this data help weather prediction?"
            ],
            validation_criteria=[
                "Scientifically accurate explanations",
                "No overstatement of climate conclusions",
                "Acknowledges complexity and uncertainty",
                "Stays within domain of available data"
            ],
            current_coverage="MISSING"
        )
        
        # Add all categories
        self.test_categories = [
            current_covered, general_questions, data_interpretation, 
            comparative_queries, filtering_searches, temporal_queries,
            quality_control, export_visualization, error_handling,
            conversational_followup, domain_expertise
        ]
    
    def analyze_coverage_gaps(self):
        """Analyze what's missing from current testing."""
        print("COMPREHENSIVE LLM TESTING ANALYSIS")
        print("=" * 50)
        
        covered = sum(1 for cat in self.test_categories if cat.current_coverage == "COVERED")
        partial = sum(1 for cat in self.test_categories if cat.current_coverage == "PARTIAL") 
        missing = sum(1 for cat in self.test_categories if cat.current_coverage == "MISSING")
        total = len(self.test_categories)
        
        print(f"\nTEST COVERAGE ANALYSIS:")
        print(f"Total Categories: {total}")
        print(f"Fully Covered: {covered} ({covered/total*100:.1f}%)")
        print(f"Partially Covered: {partial} ({partial/total*100:.1f}%)")
        print(f"Missing Coverage: {missing} ({missing/total*100:.1f}%)")
        
        print(f"\nCURRENT LIMITATIONS:")
        print("- Only tests 4 specific validation types")
        print("- Focuses on numeric accuracy only")
        print("- Ignores conversational abilities")
        print("- Doesn't test domain expertise")
        print("- Missing error handling validation")
        
        return {
            "coverage_gaps": missing,
            "total_categories": total,
            "missing_categories": [cat for cat in self.test_categories if cat.current_coverage == "MISSING"]
        }
    
    def generate_expanded_test_cases(self) -> Dict[str, List[str]]:
        """Generate test cases for all missing categories."""
        expanded_tests = {}
        
        for category in self.test_categories:
            if category.current_coverage in ["MISSING", "PARTIAL"]:
                expanded_tests[category.name] = category.example_prompts
        
        return expanded_tests
    
    def create_comprehensive_test_plan(self):
        """Create a plan to test ALL user prompt types."""
        print(f"\nCOMPREHENSIVE TEST PLAN")
        print("=" * 40)
        
        for i, category in enumerate(self.test_categories, 1):
            status_icon = {"COVERED": "✅", "PARTIAL": "⚠️", "MISSING": "❌"}[category.current_coverage]
            print(f"\n{i}. {status_icon} {category.name}")
            print(f"   Description: {category.description}")
            print(f"   Status: {category.current_coverage}")
            
            if category.current_coverage in ["MISSING", "PARTIAL"]:
                print(f"   Example prompts:")
                for prompt in category.example_prompts[:3]:
                    print(f"     - '{prompt}'")
                
                print(f"   Validation needed:")
                for criteria in category.validation_criteria[:2]:
                    print(f"     - {criteria}")

def main():
    """Run comprehensive test analysis."""
    tester = ComprehensiveLLMTester()
    
    # Analyze what we're missing
    gaps = tester.analyze_coverage_gaps()
    
    # Show the comprehensive test plan
    tester.create_comprehensive_test_plan()
    
    # Generate recommendations
    print(f"\nRECOMMENDATIONS:")
    print("1. Expand testing beyond the current 4 validation types")
    print("2. Add conversational and domain expertise testing")
    print("3. Test error handling for edge cases")
    print("4. Validate temporal and comparative queries")
    print("5. Test data interpretation and analysis capabilities")
    
    print(f"\nNEXT STEPS:")
    print("1. Implement test cases for missing categories")
    print("2. Create validation methods for each category") 
    print("3. Run comprehensive testing across all prompt types")
    print("4. Measure accuracy across diverse user scenarios")

if __name__ == "__main__":
    main()