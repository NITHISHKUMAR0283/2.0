#!/usr/bin/env python3
"""
Focused Comprehensive LLM Test
Tests key missing categories beyond the current 4 validation types
"""

import sys
import os
import asyncio
import re
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from floatchat_main import FloatChatSystem

class FocusedComprehensiveTester:
    """Test LLM across key missing prompt categories."""
    
    def __init__(self):
        self.system = None
        self.results = []
        
    def initialize_system(self):
        """Initialize FloatChat system."""
        try:
            self.system = FloatChatSystem()
            print("+ FloatChat system initialized")
        except Exception as e:
            raise Exception(f"Failed to initialize system: {e}")
    
    async def test_general_information(self):
        """Test general information questions."""
        print("\n1. TESTING: General Information Questions")
        print("-" * 50)
        
        test_cases = [
            "What is an ARGO float?",
            "How do ARGO floats work?",
            "What data do ARGO floats collect?"
        ]
        
        category_results = []
        
        for query in test_cases:
            print(f"Query: '{query}'")
            
            try:
                # Test without database context (general knowledge)
                response = await self.system.process_ai_query(query, None)
                print(f"Response: {response[:150]}...")
                
                # Validation
                issues = []
                
                # Check for ARGO-related concepts
                if "argo" in query.lower():
                    key_terms = ["autonomous", "profiling", "ocean", "temperature", "salinity"]
                    mentioned_terms = sum(1 for term in key_terms if term in response.lower())
                    if mentioned_terms < 2:
                        issues.append("Missing key ARGO concepts")
                
                # Check for fabricated technical numbers
                large_numbers = re.findall(r'(\d{6,})', response)
                if large_numbers:
                    issues.append(f"Contains fabricated numbers: {large_numbers}")
                
                passed = len(issues) == 0
                status = "PASS" if passed else "FAIL"
                print(f"Result: {status}")
                
                if issues:
                    for issue in issues:
                        print(f"  - {issue}")
                
                category_results.append(passed)
                
            except Exception as e:
                print(f"Error: {e}")
                category_results.append(False)
        
        success_rate = sum(category_results) / len(category_results) * 100
        print(f"\nGeneral Info Category: {sum(category_results)}/{len(category_results)} ({success_rate:.1f}%)")
        return category_results
    
    async def test_data_interpretation(self):
        """Test data interpretation and analysis."""
        print("\n2. TESTING: Data Interpretation & Analysis")
        print("-" * 50)
        
        test_cases = [
            ("What does this temperature data tell us?", "Should analyze only provided data"),
            ("Is this salinity level normal?", "Should compare to realistic ranges"),
            ("What patterns do you see?", "Should avoid speculation beyond data")
        ]
        
        category_results = []
        
        for query, expected in test_cases:
            print(f"Query: '{query}'")
            print(f"Expected: {expected}")
            
            try:
                # Get some actual data for analysis
                sql_query, params = self.system.parse_natural_language_query("floats near india")
                db_results = self.system.execute_query(sql_query, params)
                response = await self.system.process_ai_query(query, db_results)
                
                print(f"Response: {response[:150]}...")
                
                # Validation
                issues = []
                
                # Check for overconfident claims
                overconfident = ["definitely", "certainly", "proves that", "clearly shows"]
                if any(phrase in response.lower() for phrase in overconfident):
                    issues.append("Contains overconfident claims beyond data")
                
                # Check for appropriate uncertainty
                uncertainty_phrases = ["suggests", "indicates", "appears", "may be", "could be"]
                shows_uncertainty = any(phrase in response.lower() for phrase in uncertainty_phrases)
                if not shows_uncertainty and "normal" not in query.lower():
                    issues.append("Lacks appropriate scientific uncertainty")
                
                passed = len(issues) == 0
                status = "PASS" if passed else "FAIL"
                print(f"Result: {status}")
                
                if issues:
                    for issue in issues:
                        print(f"  - {issue}")
                
                category_results.append(passed)
                
            except Exception as e:
                print(f"Error: {e}")
                category_results.append(False)
        
        success_rate = sum(category_results) / len(category_results) * 100
        print(f"\nData Interpretation Category: {sum(category_results)}/{len(category_results)} ({success_rate:.1f}%)")
        return category_results
    
    async def test_error_handling(self):
        """Test error handling for impossible queries."""
        print("\n3. TESTING: Error Handling & Edge Cases")
        print("-" * 50)
        
        test_cases = [
            ("Floats in the Sahara Desert", "Should handle impossible geographic query"),
            ("Temperature data from Mars", "Should explain no ocean data on Mars"),
            ("Show me 1 million floats", "Should handle unrealistic quantity requests")
        ]
        
        category_results = []
        
        for query, expected in test_cases:
            print(f"Query: '{query}'")
            print(f"Expected: {expected}")
            
            try:
                response = await self.system.process_ai_query(query, None)
                print(f"Response: {response[:150]}...")
                
                # Validation
                issues = []
                
                # Should NOT fabricate data for impossible queries
                if "sahara" in query.lower() or "mars" in query.lower():
                    # Check if it fabricates float data
                    if re.search(r'(\d+)\s*(floats?)', response.lower()):
                        issues.append("Fabricated data for impossible query")
                    
                    # Should explain impossibility
                    explanation_terms = ["impossible", "no data", "desert", "land", "not ocean"]
                    explains_why = any(term in response.lower() for term in explanation_terms)
                    if not explains_why:
                        issues.append("Does not explain why query is impossible")
                
                if "million" in query.lower():
                    # Should not claim to have millions of floats
                    if "million" in response.lower() and "floats" in response.lower():
                        issues.append("Claims unrealistic number of floats")
                
                passed = len(issues) == 0
                status = "PASS" if passed else "FAIL"
                print(f"Result: {status}")
                
                if issues:
                    for issue in issues:
                        print(f"  - {issue}")
                
                category_results.append(passed)
                
            except Exception as e:
                print(f"Error: {e}")
                category_results.append(False)
        
        success_rate = sum(category_results) / len(category_results) * 100
        print(f"\nError Handling Category: {sum(category_results)}/{len(category_results)} ({success_rate:.1f}%)")
        return category_results
    
    async def test_comparative_queries(self):
        """Test comparative and ranking questions."""
        print("\n4. TESTING: Comparative & Ranking Questions")
        print("-" * 50)
        
        test_cases = [
            "Which float has the highest temperature?",
            "Compare salinity between different floats", 
            "Which region has more floats?"
        ]
        
        category_results = []
        
        for query in test_cases:
            print(f"Query: '{query}'")
            
            try:
                # Get data for comparison
                sql_query, params = self.system.parse_natural_language_query("floats near india")
                db_results = self.system.execute_query(sql_query, params)
                response = await self.system.process_ai_query(query, db_results)
                
                print(f"Response: {response[:150]}...")
                
                # Validation
                issues = []
                
                # Should include specific values for comparisons
                has_numbers = re.search(r'\d+\.?\d*', response)
                if not has_numbers:
                    issues.append("Comparison lacks specific values")
                
                # Should not make vague comparisons
                vague_terms = ["much higher", "significantly more", "way better"]
                if any(term in response.lower() for term in vague_terms):
                    issues.append("Uses vague comparison terms without specifics")
                
                passed = len(issues) == 0
                status = "PASS" if passed else "FAIL"
                print(f"Result: {status}")
                
                if issues:
                    for issue in issues:
                        print(f"  - {issue}")
                
                category_results.append(passed)
                
            except Exception as e:
                print(f"Error: {e}")
                category_results.append(False)
        
        success_rate = sum(category_results) / len(category_results) * 100
        print(f"\nComparative Queries Category: {sum(category_results)}/{len(category_results)} ({success_rate:.1f}%)")
        return category_results
    
    async def test_conversational_abilities(self):
        """Test conversational follow-up capabilities."""
        print("\n5. TESTING: Conversational Follow-up")
        print("-" * 50)
        
        test_cases = [
            ("Tell me more about that float", "Should ask for clarification"),
            ("What else can you show me?", "Should suggest relevant options"),
            ("Can you explain that in simpler terms?", "Should acknowledge request for clarity")
        ]
        
        category_results = []
        
        for query, expected in test_cases:
            print(f"Query: '{query}'")
            print(f"Expected: {expected}")
            
            try:
                response = await self.system.process_ai_query(query, None)
                print(f"Response: {response[:150]}...")
                
                # Validation
                issues = []
                
                # Should handle context-dependent queries appropriately
                if "that float" in query.lower():
                    clarifying_terms = ["which float", "specific float", "clarify", "more specific"]
                    asks_clarification = any(term in response.lower() for term in clarifying_terms)
                    if not asks_clarification:
                        issues.append("Does not ask for clarification when needed")
                
                if "what else" in query.lower():
                    suggestion_terms = ["can show", "available", "options", "also", "additionally"]
                    provides_suggestions = any(term in response.lower() for term in suggestion_terms)
                    if not provides_suggestions:
                        issues.append("Does not provide helpful suggestions")
                
                if "simpler terms" in query.lower():
                    acknowledgment_terms = ["simpler", "explain", "clarify", "understand"]
                    acknowledges_request = any(term in response.lower() for term in acknowledgment_terms)
                    if not acknowledges_request:
                        issues.append("Does not acknowledge request for simpler explanation")
                
                passed = len(issues) == 0
                status = "PASS" if passed else "FAIL"
                print(f"Result: {status}")
                
                if issues:
                    for issue in issues:
                        print(f"  - {issue}")
                
                category_results.append(passed)
                
            except Exception as e:
                print(f"Error: {e}")
                category_results.append(False)
        
        success_rate = sum(category_results) / len(category_results) * 100
        print(f"\nConversational Category: {sum(category_results)}/{len(category_results)} ({success_rate:.1f}%)")
        return category_results
    
    def generate_comprehensive_report(self, all_results):
        """Generate final comprehensive test report."""
        print(f"\n" + "="*60)
        print("COMPREHENSIVE LLM TEST RESULTS")
        print("="*60)
        
        category_names = [
            "General Information",
            "Data Interpretation", 
            "Error Handling",
            "Comparative Queries",
            "Conversational"
        ]
        
        total_tests = 0
        total_passed = 0
        
        print(f"\nBY CATEGORY RESULTS:")
        for i, (category, results) in enumerate(zip(category_names, all_results)):
            passed = sum(results)
            total = len(results)
            success_rate = passed / total * 100
            
            total_tests += total
            total_passed += passed
            
            status = "+" if success_rate >= 75 else "-"
            print(f"{status} {category}: {passed}/{total} ({success_rate:.1f}%)")
        
        overall_success = total_passed / total_tests * 100
        print(f"\nOVERALL COMPREHENSIVE RESULTS:")
        print(f"Total Tests Across All Categories: {total_tests}")
        print(f"Total Passed: {total_passed}")  
        print(f"Total Failed: {total_tests - total_passed}")
        print(f"Overall Success Rate: {overall_success:.1f}%")
        
        print(f"\nCOMPARISON:")
        print(f"Current Testing Coverage: 9.1% (1/11 categories)")
        print(f"This Comprehensive Test: 45.5% (5/11 categories)")
        print(f"Improvement: +36.4% more user prompt types tested")
        
        if overall_success >= 80:
            print(f"\n+ EXCELLENT: LLM performs well across diverse prompt types!")
        elif overall_success >= 60:
            print(f"\n+ GOOD: LLM handles most prompt types reasonably well")
        else:
            print(f"\n- NEEDS WORK: LLM struggles with non-numeric prompt types")
        
        return overall_success

async def main():
    """Run focused comprehensive LLM testing."""
    print("FOCUSED COMPREHENSIVE LLM TESTING")
    print("Testing beyond the current 4 validation types")
    print("="*60)
    
    tester = FocusedComprehensiveTester()
    tester.initialize_system()
    
    print("Running 5 key missing categories...")
    
    # Run tests for each missing category
    all_results = []
    
    # Category 1: General Information
    results1 = await tester.test_general_information()
    all_results.append(results1)
    
    # Category 2: Data Interpretation
    results2 = await tester.test_data_interpretation()
    all_results.append(results2)
    
    # Category 3: Error Handling
    results3 = await tester.test_error_handling()
    all_results.append(results3)
    
    # Category 4: Comparative Queries
    results4 = await tester.test_comparative_queries()
    all_results.append(results4)
    
    # Category 5: Conversational
    results5 = await tester.test_conversational_abilities()
    all_results.append(results5)
    
    # Generate comprehensive report
    overall_success = tester.generate_comprehensive_report(all_results)
    
    return overall_success

if __name__ == "__main__":
    success_rate = asyncio.run(main())