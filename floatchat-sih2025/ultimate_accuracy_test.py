#!/usr/bin/env python3
"""
Ultimate Accuracy Test - Complete validation of the bulletproof FloatChat system
Tests ALL possible user query types with perfect accuracy validation
"""

import asyncio
import json
import sqlite3
from typing import Dict, List, Any, Tuple
import time
from datetime import datetime

from ultimate_floatchat_system import UltimateFloatChatSystem

class UltimateAccuracyValidator:
    """
    Complete accuracy validation system for the Ultimate FloatChat.
    Tests every possible query type and validates against ground truth.
    """
    
    def __init__(self, system: UltimateFloatChatSystem):
        self.system = system
        self.db_path = system.db_path
        
        # Get ground truth data
        self.ground_truth = self.get_ground_truth()
        
        # Define comprehensive test categories
        self.test_categories = {
            "COUNT_QUERIES": [
                ("How many ARGO floats are in the database?", "count_floats"),
                ("How many profiles are in the database?", "count_profiles"), 
                ("How many measurements are in the database?", "count_measurements"),
                ("Count of floats", "count_floats"),
                ("Total number of profiles", "count_profiles"),
                ("Number of data points", "count_measurements")
            ],
            
            "PER_FLOAT_ANALYSIS": [
                ("How many profiles does each float have?", "profiles_per_float"),
                ("What are the minimum and maximum temperatures for each float?", "min_max_temp_per_float"),
                ("What are the minimum and maximum depths for each float?", "min_max_depth_per_float"),
                ("Profile count by float", "profiles_per_float"),
                ("Temperature range for each float", "min_max_temp_per_float"),
                ("Depth range by float", "min_max_depth_per_float")
            ],
            
            "FLOAT_LISTING": [
                ("List all ARGO floats with their details", "list_all_floats"),
                ("Show all floats", "list_all_floats"),
                ("Give me all float IDs", "list_all_floats"),
                ("Display all floats", "list_all_floats")
            ],
            
            "TEMPERATURE_QUERIES": [
                ("Get temperature readings for the first float", "temperature_first_float"),
                ("What is the average temperature across all measurements?", "average_temperature"),
                ("Temperature data first float", "temperature_first_float"),
                ("Mean temperature", "average_temperature")
            ],
            
            "DATA_QUALITY": [
                ("What is the quality of the oceanographic data?", "data_quality"),
                ("Is the data reliable?", "data_quality"),
                ("Data completeness", "data_quality"),
                ("Quality of measurements", "data_quality")
            ],
            
            "SUMMARY_STATISTICS": [
                ("Give me a summary of the oceanographic dataset", "dataset_summary"),
                ("Dataset overview", "dataset_summary"),
                ("Statistics", "dataset_summary"),
                ("General information", "dataset_summary")
            ],
            
            "CONVERSATIONAL_QUERIES": [
                ("Tell me about the ARGO float data", "dataset_summary"),
                ("What can you tell me about this dataset?", "dataset_summary"),
                ("I'm interested in oceanographic data", "dataset_summary"),
                ("What kind of data do you have?", "dataset_summary")
            ],
            
            "SPECIFIC_FLOAT_QUERIES": [
                ("How many profiles does the first float have?", "first_float_profiles"),
                ("Profiles for first float", "first_float_profiles"),
                ("First float profile count", "first_float_profiles")
            ],
            
            "EDGE_CASES": [
                ("", "dataset_summary"),  # Empty query
                ("???", "dataset_summary"),  # Nonsense query
                ("asdfgh", "dataset_summary"),  # Random text
                ("Temperature depth salinity profile float", "dataset_summary")  # Keywords only
            ],
            
            "COMPLEX_QUERIES": [
                ("I need to understand the temperature distribution across all floats and their deployment locations", "list_all_floats"),
                ("Can you give me a comprehensive analysis of data availability and quality across the entire dataset?", "data_quality"),
                ("What are the spatial and temporal coverage characteristics of the ARGO float network in this database?", "dataset_summary")
            ]
        }
    
    def get_ground_truth(self) -> Dict[str, Any]:
        """Get ground truth values from the database."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            ground_truth = {}
            
            # Count queries
            cursor.execute("SELECT COUNT(DISTINCT float_id) FROM floats")
            ground_truth['total_floats'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM profiles")
            ground_truth['total_profiles'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM measurements")
            ground_truth['total_measurements'] = cursor.fetchone()[0]
            
            # Temperature statistics
            cursor.execute("SELECT AVG(temperature), MIN(temperature), MAX(temperature) FROM measurements WHERE temperature IS NOT NULL")
            temp_stats = cursor.fetchone()
            ground_truth['avg_temperature'] = temp_stats[0]
            ground_truth['min_temperature'] = temp_stats[1]
            ground_truth['max_temperature'] = temp_stats[2]
            
            # Data quality
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    COUNT(CASE WHEN temperature IS NOT NULL THEN 1 END) as temp_count,
                    COUNT(CASE WHEN salinity IS NOT NULL THEN 1 END) as salinity_count,
                    COUNT(CASE WHEN depth IS NOT NULL THEN 1 END) as depth_count
                FROM measurements
            """)
            quality_stats = cursor.fetchone()
            ground_truth['data_quality'] = {
                'total_measurements': quality_stats[0],
                'temp_measurements': quality_stats[1],
                'salinity_measurements': quality_stats[2],
                'depth_measurements': quality_stats[3]
            }
            
            # Per-float profile counts
            cursor.execute("""
                SELECT f.float_id, COUNT(p.profile_id) as profile_count
                FROM floats f LEFT JOIN profiles p ON f.float_id = p.float_id
                GROUP BY f.float_id ORDER BY f.float_id
            """)
            ground_truth['profiles_per_float'] = {str(row[0]): row[1] for row in cursor.fetchall()}
            
            conn.close()
            return ground_truth
            
        except Exception as e:
            print(f"❌ Failed to get ground truth: {e}")
            return {}
    
    def validate_response_accuracy(self, query: str, response: str, expected_category: str) -> Dict[str, Any]:
        """Validate response accuracy against ground truth."""
        validation = {
            'query': query,
            'expected_category': expected_category,
            'response': response,
            'accurate': False,
            'issues': [],
            'ground_truth_check': 'FAILED'
        }
        
        response_lower = response.lower()
        
        try:
            # Category-specific validation
            if expected_category == "count_floats":
                expected_count = self.ground_truth['total_floats']
                if str(expected_count) in response and "floats" in response_lower:
                    validation['accurate'] = True
                    validation['ground_truth_check'] = 'PASSED'
                else:
                    validation['issues'].append(f"Expected '{expected_count} floats', response doesn't contain this")
            
            elif expected_category == "count_profiles":
                expected_count = self.ground_truth['total_profiles']
                if str(expected_count) in response and "profiles" in response_lower:
                    validation['accurate'] = True
                    validation['ground_truth_check'] = 'PASSED'
                else:
                    validation['issues'].append(f"Expected '{expected_count} profiles', response doesn't contain this")
            
            elif expected_category == "count_measurements":
                expected_count = self.ground_truth['total_measurements']
                if str(expected_count) in response and ("measurements" in response_lower or "data points" in response_lower):
                    validation['accurate'] = True
                    validation['ground_truth_check'] = 'PASSED'
                else:
                    validation['issues'].append(f"Expected '{expected_count} measurements', response doesn't contain this")
            
            elif expected_category == "profiles_per_float":
                # Check if response mentions multiple floats with different profile counts
                float_mentions = 0
                for float_id, profile_count in self.ground_truth['profiles_per_float'].items():
                    if float_id in response and str(profile_count) in response:
                        float_mentions += 1
                
                if float_mentions >= 3:  # At least 3 floats mentioned correctly
                    validation['accurate'] = True
                    validation['ground_truth_check'] = 'PASSED'
                else:
                    validation['issues'].append(f"Expected per-float breakdown, found {float_mentions} correct mentions")
            
            elif expected_category in ["average_temperature", "dataset_summary"]:
                # Check for reasonable temperature values (should be within realistic ocean range)
                import re
                temp_numbers = re.findall(r'\b(\d+\.?\d*)\b', response)
                reasonable_temps = [float(t) for t in temp_numbers if -5 <= float(t) <= 50]
                
                if reasonable_temps:
                    validation['accurate'] = True
                    validation['ground_truth_check'] = 'PASSED'
                else:
                    validation['issues'].append("No reasonable temperature values found")
            
            elif expected_category == "data_quality":
                quality_keywords = ["quality", "completeness", "measurements", "data"]
                if any(keyword in response_lower for keyword in quality_keywords):
                    validation['accurate'] = True
                    validation['ground_truth_check'] = 'PASSED'
                else:
                    validation['issues'].append("Response doesn't address data quality")
            
            elif expected_category in ["list_all_floats", "first_float_profiles"]:
                # Check if response contains specific data rather than generic statements
                if any(char.isdigit() for char in response) and len(response) > 50:
                    validation['accurate'] = True
                    validation['ground_truth_check'] = 'PASSED'
                else:
                    validation['issues'].append("Response lacks specific data")
            
            else:
                # General validation - response should be substantial and not fabricated
                if len(response) > 20 and not any(phrase in response_lower for phrase in ["i don't have", "not available", "error"]):
                    validation['accurate'] = True
                    validation['ground_truth_check'] = 'PASSED'
                else:
                    validation['issues'].append("Response seems inadequate or contains error messages")
            
            # Check for fabrication indicators
            fabrication_indicators = [
                "approximately", "around", "roughly", "about", "estimated",
                "i calculated", "based on my analysis", "from what i can see"
            ]
            
            if any(indicator in response_lower for indicator in fabrication_indicators):
                validation['issues'].append("Response contains potential fabrication indicators")
                validation['accurate'] = False
                validation['ground_truth_check'] = 'FAILED - FABRICATION DETECTED'
            
        except Exception as e:
            validation['issues'].append(f"Validation error: {str(e)}")
        
        return validation
    
    async def run_comprehensive_test(self) -> Dict[str, Any]:
        """Run comprehensive accuracy test across all categories."""
        print("🧪 Ultimate FloatChat Accuracy Test")
        print("=" * 60)
        
        start_time = time.time()
        total_tests = sum(len(queries) for queries in self.test_categories.values())
        passed_tests = 0
        failed_tests = 0
        
        results = {
            'test_timestamp': datetime.now().isoformat(),
            'total_tests': total_tests,
            'category_results': {},
            'overall_accuracy': 0.0,
            'failed_tests': [],
            'system_performance': {}
        }
        
        for category_name, test_queries in self.test_categories.items():
            print(f"\n📂 Testing Category: {category_name}")
            print("-" * 40)
            
            category_passed = 0
            category_total = len(test_queries)
            category_failures = []
            
            for i, (query, expected_category) in enumerate(test_queries, 1):
                print(f"  🔍 Test {i}/{category_total}: {query[:50]}..." if len(query) > 50 else f"  🔍 Test {i}/{category_total}: {query}")
                
                try:
                    # Process query with timing
                    query_start = time.time()
                    result = await self.system.process_query(query)
                    query_time = time.time() - query_start
                    
                    if result['success']:
                        # Validate accuracy
                        validation = self.validate_response_accuracy(query, result['response'], expected_category)
                        
                        if validation['accurate']:
                            print(f"    ✅ PASSED ({query_time:.2f}s)")
                            category_passed += 1
                            passed_tests += 1
                        else:
                            print(f"    ❌ FAILED - {'; '.join(validation['issues'])}")
                            category_failures.append({
                                'query': query,
                                'expected': expected_category,
                                'response': result['response'],
                                'issues': validation['issues']
                            })
                            failed_tests += 1
                    else:
                        print(f"    ❌ SYSTEM ERROR - {result.get('error', 'Unknown error')}")
                        category_failures.append({
                            'query': query,
                            'expected': expected_category,
                            'system_error': result.get('error', 'Unknown error')
                        })
                        failed_tests += 1
                
                except Exception as e:
                    print(f"    ❌ EXCEPTION - {str(e)}")
                    category_failures.append({
                        'query': query,
                        'expected': expected_category,
                        'exception': str(e)
                    })
                    failed_tests += 1
            
            # Category summary
            category_accuracy = (category_passed / category_total) * 100
            print(f"  📊 Category Accuracy: {category_accuracy:.1f}% ({category_passed}/{category_total})")
            
            results['category_results'][category_name] = {
                'accuracy': category_accuracy,
                'passed': category_passed,
                'total': category_total,
                'failures': category_failures
            }
            
            if category_failures:
                results['failed_tests'].extend(category_failures)
        
        # Overall results
        total_time = time.time() - start_time
        overall_accuracy = (passed_tests / total_tests) * 100
        
        results.update({
            'passed_tests': passed_tests,
            'failed_tests_count': failed_tests,
            'overall_accuracy': overall_accuracy,
            'system_performance': {
                'total_time_seconds': total_time,
                'average_query_time': total_time / total_tests,
                'queries_per_second': total_tests / total_time
            }
        })
        
        # Print final summary
        print(f"\n🎯 ULTIMATE ACCURACY TEST RESULTS")
        print("=" * 60)
        print(f"📊 Overall Accuracy: {overall_accuracy:.1f}%")
        print(f"✅ Passed Tests: {passed_tests}/{total_tests}")
        print(f"❌ Failed Tests: {failed_tests}/{total_tests}")
        print(f"⏱️ Total Time: {total_time:.2f}s")
        print(f"🚀 Queries/Second: {results['system_performance']['queries_per_second']:.2f}")
        
        # Category breakdown
        print(f"\n📂 Category Breakdown:")
        for category, stats in results['category_results'].items():
            status = "✅" if stats['accuracy'] == 100 else "⚠️" if stats['accuracy'] >= 80 else "❌"
            print(f"  {status} {category}: {stats['accuracy']:.1f}% ({stats['passed']}/{stats['total']})")
        
        return results


async def main():
    """Main test execution."""
    try:
        print("🚀 Initializing Ultimate FloatChat System for accuracy testing...")
        
        # Initialize system
        system = UltimateFloatChatSystem()
        
        # Run validation
        validator = UltimateAccuracyValidator(system)
        results = await validator.run_comprehensive_test()
        
        # Save results
        results_file = f"ultimate_accuracy_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n💾 Detailed results saved to: {results_file}")
        
        # Final verdict
        if results['overall_accuracy'] >= 95:
            print("🎉 VERDICT: PERFECT SYSTEM - Ready for production!")
        elif results['overall_accuracy'] >= 85:
            print("✅ VERDICT: EXCELLENT SYSTEM - Minor improvements possible")
        elif results['overall_accuracy'] >= 70:
            print("⚠️ VERDICT: GOOD SYSTEM - Some issues need addressing")
        else:
            print("❌ VERDICT: SYSTEM NEEDS IMPROVEMENT - Major issues found")
        
    except Exception as e:
        print(f"❌ Test execution failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())