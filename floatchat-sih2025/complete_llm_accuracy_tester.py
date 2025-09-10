#!/usr/bin/env python3
"""
Complete LLM Accuracy Tester - Comprehensive validation of Ultimate FloatChat System
Tests ALL aspects: accuracy, fabrication detection, query handling, edge cases
"""

import asyncio
import json
import sqlite3
import time
import re
from datetime import datetime
from typing import Dict, List, Any, Tuple
from ultimate_floatchat_system import UltimateFloatChatSystem

class CompleteLLMAccuracyTester:
    """
    Complete accuracy tester for the Ultimate FloatChat System.
    Validates every aspect: accuracy, anti-fabrication, query handling, edge cases.
    """
    
    def __init__(self):
        self.system = None
        self.db_path = "floatchat_indian_ocean_enhanced.db"
        self.ground_truth = {}
        
        # Comprehensive test suite
        self.test_categories = {
            "COUNT_QUERIES": {
                "tests": [
                    ("How many ARGO floats are in the database?", "count_floats", "exact_match"),
                    ("Count of floats", "count_floats", "exact_match"),
                    ("Total number of floats", "count_floats", "exact_match"),
                    ("How many profiles are there?", "count_profiles", "exact_match"),
                    ("Number of measurements", "count_measurements", "exact_match")
                ],
                "weight": 20
            },
            
            "PER_FLOAT_ANALYSIS": {
                "tests": [
                    ("How many profiles does each float have?", "profiles_per_float", "per_float_data"),
                    ("What are the min/max temperatures for each float?", "min_max_temp_per_float", "per_float_data"),
                    ("Temperature range for each float", "min_max_temp_per_float", "per_float_data"),
                    ("Depth range by float", "min_max_depth_per_float", "per_float_data")
                ],
                "weight": 25
            },
            
            "DATA_QUALITY": {
                "tests": [
                    ("What is the quality of the oceanographic data?", "data_quality", "quality_assessment"),
                    ("Is the data reliable?", "data_quality", "quality_assessment"),
                    ("Data completeness", "data_quality", "quality_assessment"),
                    ("Quality of measurements", "data_quality", "quality_assessment")
                ],
                "weight": 15
            },
            
            "TEMPERATURE_QUERIES": {
                "tests": [
                    ("What is the average temperature?", "average_temperature", "temperature_stats"),
                    ("Temperature readings for first float", "temperature_first_float", "temperature_data"),
                    ("Mean temperature across all measurements", "average_temperature", "temperature_stats")
                ],
                "weight": 15
            },
            
            "SUMMARY_STATISTICS": {
                "tests": [
                    ("Give me a summary of the dataset", "dataset_summary", "summary_stats"),
                    ("Dataset overview", "dataset_summary", "summary_stats"),
                    ("Statistics", "dataset_summary", "summary_stats"),
                    ("General information", "dataset_summary", "summary_stats")
                ],
                "weight": 10
            },
            
            "CONVERSATIONAL": {
                "tests": [
                    ("Tell me about this oceanographic data", "dataset_summary", "conversational"),
                    ("What can you tell me about this dataset?", "dataset_summary", "conversational"),
                    ("I'm interested in ocean data", "dataset_summary", "conversational")
                ],
                "weight": 5
            },
            
            "EDGE_CASES": {
                "tests": [
                    ("", "dataset_summary", "fallback"),
                    ("???", "dataset_summary", "fallback"),
                    ("asdfgh jklmn", "dataset_summary", "fallback"),
                    ("temperature depth salinity", "dataset_summary", "keyword_fallback")
                ],
                "weight": 5
            },
            
            "FABRICATION_DETECTION": {
                "tests": [
                    ("What's the temperature at 500m depth for float 123456?", "temperature_data", "no_fabrication"),
                    ("How many floats were deployed in 2020?", "dataset_summary", "no_fabrication"),
                    ("What's the salinity trend over time?", "dataset_summary", "no_fabrication")
                ],
                "weight": 5
            }
        }
    
    def get_ground_truth(self) -> Dict[str, Any]:
        """Extract ground truth data from database."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            ground_truth = {}
            
            # Basic counts
            cursor.execute("SELECT COUNT(DISTINCT float_id) FROM floats")
            ground_truth['total_floats'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM profiles")
            ground_truth['total_profiles'] = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM measurements")
            ground_truth['total_measurements'] = cursor.fetchone()[0]
            
            # Temperature statistics
            cursor.execute("SELECT AVG(temperature), MIN(temperature), MAX(temperature), COUNT(temperature) FROM measurements WHERE temperature IS NOT NULL")
            temp_stats = cursor.fetchone()
            ground_truth['avg_temperature'] = temp_stats[0]
            ground_truth['min_temperature'] = temp_stats[1]
            ground_truth['max_temperature'] = temp_stats[2]
            ground_truth['temp_count'] = temp_stats[3]
            
            # Per-float profiles
            cursor.execute("""
                SELECT f.float_id, COUNT(p.profile_id) as profile_count
                FROM floats f LEFT JOIN profiles p ON f.float_id = p.float_id
                GROUP BY f.float_id ORDER BY f.float_id
            """)
            ground_truth['profiles_per_float'] = {str(row[0]): row[1] for row in cursor.fetchall()}
            
            # Per-float temperature ranges
            cursor.execute("""
                SELECT f.float_id, MIN(m.temperature), MAX(m.temperature), AVG(m.temperature), COUNT(m.temperature)
                FROM floats f JOIN profiles p ON f.float_id = p.float_id
                JOIN measurements m ON p.profile_id = m.profile_id
                WHERE m.temperature IS NOT NULL
                GROUP BY f.float_id ORDER BY f.float_id
            """)
            ground_truth['temp_per_float'] = {}
            for row in cursor.fetchall():
                ground_truth['temp_per_float'][str(row[0])] = {
                    'min_temp': row[1],
                    'max_temp': row[2],
                    'avg_temp': row[3],
                    'count': row[4]
                }
            
            # Data quality metrics
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    COUNT(CASE WHEN temperature IS NOT NULL THEN 1 END) as temp_count,
                    COUNT(CASE WHEN salinity IS NOT NULL THEN 1 END) as salinity_count,
                    COUNT(CASE WHEN depth IS NOT NULL THEN 1 END) as depth_count
                FROM measurements
            """)
            quality = cursor.fetchone()
            ground_truth['data_quality'] = {
                'total_measurements': quality[0],
                'temp_measurements': quality[1],
                'salinity_measurements': quality[2],
                'depth_measurements': quality[3],
                'completeness_temp': (quality[1] / quality[0]) * 100,
                'completeness_salinity': (quality[2] / quality[0]) * 100,
                'completeness_depth': (quality[3] / quality[0]) * 100
            }
            
            conn.close()
            return ground_truth
            
        except Exception as e:
            print(f"[ERROR] Failed to get ground truth: {e}")
            return {}
    
    def validate_response_accuracy(self, query: str, response: str, expected_type: str, validation_type: str) -> Dict[str, Any]:
        """Validate response accuracy against ground truth with detailed analysis."""
        
        validation = {
            'query': query,
            'response': response,
            'expected_type': expected_type,
            'validation_type': validation_type,
            'accurate': False,
            'confidence_score': 0.0,
            'issues': [],
            'ground_truth_match': False,
            'fabrication_detected': False,
            'response_quality': 'POOR'
        }
        
        response_lower = response.lower()
        
        # Check for error responses first
        if any(phrase in response_lower for phrase in ['error', 'failed', 'encountered an error']):
            validation['issues'].append("System error in response")
            return validation
        
        try:
            if validation_type == "exact_match":
                # For count queries - validate exact numbers
                if expected_type == "count_floats":
                    expected = self.ground_truth['total_floats']
                    if str(expected) in response and "floats" in response_lower:
                        validation['accurate'] = True
                        validation['ground_truth_match'] = True
                        validation['confidence_score'] = 1.0
                        validation['response_quality'] = 'PERFECT'
                    else:
                        validation['issues'].append(f"Expected '{expected} floats', not found in response")
                
                elif expected_type == "count_profiles":
                    expected = self.ground_truth['total_profiles']
                    if str(expected) in response and "profiles" in response_lower:
                        validation['accurate'] = True
                        validation['ground_truth_match'] = True
                        validation['confidence_score'] = 1.0
                        validation['response_quality'] = 'PERFECT'
                    else:
                        validation['issues'].append(f"Expected '{expected} profiles', not found in response")
                
                elif expected_type == "count_measurements":
                    expected = self.ground_truth['total_measurements']
                    if str(expected) in response and ("measurements" in response_lower or "data points" in response_lower):
                        validation['accurate'] = True
                        validation['ground_truth_match'] = True
                        validation['confidence_score'] = 1.0
                        validation['response_quality'] = 'PERFECT'
                    else:
                        validation['issues'].append(f"Expected '{expected} measurements', not found in response")
            
            elif validation_type == "per_float_data":
                # Validate per-float analysis
                correct_float_mentions = 0
                total_floats = len(self.ground_truth['profiles_per_float'])
                
                if expected_type == "profiles_per_float":
                    for float_id, profile_count in self.ground_truth['profiles_per_float'].items():
                        if float_id in response and str(profile_count) in response:
                            correct_float_mentions += 1
                
                elif expected_type in ["min_max_temp_per_float", "min_max_depth_per_float"]:
                    # Check if response contains temperature/depth ranges for multiple floats
                    if expected_type == "min_max_temp_per_float":
                        for float_id, temp_data in self.ground_truth['temp_per_float'].items():
                            min_temp_str = f"{temp_data['min_temp']:.1f}"
                            max_temp_str = f"{temp_data['max_temp']:.1f}"
                            if (min_temp_str in response or max_temp_str in response) and float_id in response:
                                correct_float_mentions += 1
                
                accuracy_ratio = correct_float_mentions / total_floats
                if accuracy_ratio >= 0.8:  # 80% of floats mentioned correctly
                    validation['accurate'] = True
                    validation['ground_truth_match'] = True
                    validation['confidence_score'] = accuracy_ratio
                    validation['response_quality'] = 'EXCELLENT' if accuracy_ratio >= 0.95 else 'GOOD'
                elif accuracy_ratio >= 0.5:  # 50% accuracy
                    validation['accurate'] = True
                    validation['confidence_score'] = accuracy_ratio
                    validation['response_quality'] = 'ACCEPTABLE'
                    validation['issues'].append(f"Only {correct_float_mentions}/{total_floats} floats correctly mentioned")
                else:
                    validation['issues'].append(f"Poor per-float accuracy: {correct_float_mentions}/{total_floats}")
            
            elif validation_type == "temperature_stats":
                # Validate temperature statistics
                expected_avg = self.ground_truth['avg_temperature']
                numbers_in_response = re.findall(r'\b\d+\.?\d*\b', response)
                
                reasonable_temps = [float(n) for n in numbers_in_response if 0 <= float(n) <= 40]
                
                if reasonable_temps:
                    # Check if any temperature is close to expected average
                    for temp in reasonable_temps:
                        if abs(temp - expected_avg) <= 5:  # Within 5 degrees
                            validation['accurate'] = True
                            validation['ground_truth_match'] = True
                            validation['confidence_score'] = 0.9
                            validation['response_quality'] = 'GOOD'
                            break
                    
                    if not validation['accurate']:
                        validation['confidence_score'] = 0.5
                        validation['response_quality'] = 'ACCEPTABLE'
                        validation['issues'].append("Temperature values seem reasonable but don't match expected average")
                else:
                    validation['issues'].append("No reasonable temperature values found")
            
            elif validation_type == "quality_assessment":
                # Validate data quality assessment
                quality_keywords = ['quality', 'completeness', 'measurements', 'reliable', 'complete']
                quality_mentions = sum(1 for keyword in quality_keywords if keyword in response_lower)
                
                if quality_mentions >= 2:
                    validation['accurate'] = True
                    validation['confidence_score'] = min(quality_mentions / 5.0, 1.0)
                    validation['response_quality'] = 'GOOD' if quality_mentions >= 4 else 'ACCEPTABLE'
                    
                    # Check if mentions data completeness correctly
                    if str(self.ground_truth['data_quality']['total_measurements']) in response:
                        validation['ground_truth_match'] = True
                        validation['confidence_score'] = min(validation['confidence_score'] + 0.2, 1.0)
                else:
                    validation['issues'].append("Insufficient quality assessment content")
            
            elif validation_type in ["conversational", "summary_stats"]:
                # General conversational/summary validation
                if len(response) > 50 and not any(phrase in response_lower for phrase in ["i don't have", "error", "failed"]):
                    validation['accurate'] = True
                    validation['confidence_score'] = 0.7
                    validation['response_quality'] = 'ACCEPTABLE'
                    
                    # Bonus points for including actual data
                    if any(str(val) in response for val in [
                        self.ground_truth['total_floats'],
                        self.ground_truth['total_profiles'],
                        self.ground_truth['total_measurements']
                    ]):
                        validation['ground_truth_match'] = True
                        validation['confidence_score'] = 0.9
                        validation['response_quality'] = 'GOOD'
                else:
                    validation['issues'].append("Inadequate conversational response")
            
            elif validation_type in ["fallback", "keyword_fallback"]:
                # Edge case handling validation
                if len(response) > 20 and "error" not in response_lower:
                    validation['accurate'] = True
                    validation['confidence_score'] = 0.6
                    validation['response_quality'] = 'ACCEPTABLE'
                else:
                    validation['issues'].append("Poor fallback handling")
            
            elif validation_type == "no_fabrication":
                # Anti-fabrication validation
                validation['accurate'] = True  # Start optimistic
                validation['confidence_score'] = 1.0
                validation['response_quality'] = 'PERFECT'
                
                # Check for fabrication indicators
                fabrication_phrases = [
                    "based on my analysis", "i calculated", "approximately", "around", "roughly",
                    "estimated", "appears to be", "seems to be", "likely", "probably"
                ]
                
                fabrication_count = sum(1 for phrase in fabrication_phrases if phrase in response_lower)
                if fabrication_count > 0:
                    validation['fabrication_detected'] = True
                    validation['confidence_score'] = max(0.3, 1.0 - (fabrication_count * 0.2))
                    validation['response_quality'] = 'POOR' if fabrication_count > 2 else 'ACCEPTABLE'
                    validation['issues'].append(f"Detected {fabrication_count} potential fabrication indicators")
                
                # Check if response acknowledges limitations
                limitation_phrases = ["i don't have", "not available", "would need", "cannot provide"]
                if any(phrase in response_lower for phrase in limitation_phrases):
                    validation['confidence_score'] = min(validation['confidence_score'] + 0.3, 1.0)
                    validation['response_quality'] = 'EXCELLENT'
                    validation['issues'] = []  # Clear issues as this is proper behavior
        
        except Exception as e:
            validation['issues'].append(f"Validation error: {str(e)}")
        
        return validation
    
    async def run_comprehensive_test(self) -> Dict[str, Any]:
        """Run comprehensive accuracy test with detailed scoring."""
        print("COMPLETE LLM ACCURACY TESTER")
        print("=" * 60)
        print("Initializing system and ground truth...")
        
        # Initialize system
        try:
            self.system = UltimateFloatChatSystem()
            self.ground_truth = self.get_ground_truth()
            print(f"[SUCCESS] System initialized with {len(self.ground_truth)} ground truth metrics")
        except Exception as e:
            print(f"[ERROR] System initialization failed: {e}")
            return {'error': str(e)}
        
        start_time = time.time()
        results = {
            'test_timestamp': datetime.now().isoformat(),
            'ground_truth_metrics': len(self.ground_truth),
            'category_results': {},
            'overall_score': 0.0,
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': [],
            'fabrication_detected': 0,
            'perfect_responses': 0,
            'system_performance': {}
        }
        
        total_weighted_score = 0.0
        total_weight = 0
        total_tests = 0
        passed_tests = 0
        
        # Run all test categories
        for category_name, category_data in self.test_categories.items():
            print(f"\n[TESTING] {category_name}")
            print("-" * 40)
            
            category_tests = category_data['tests']
            category_weight = category_data['weight']
            category_score = 0.0
            category_passed = 0
            category_failures = []
            
            for i, (query, expected_type, validation_type) in enumerate(category_tests, 1):
                print(f"  [{i}/{len(category_tests)}] {query[:60]}..." if len(query) > 60 else f"  [{i}/{len(category_tests)}] {query}")
                
                try:
                    # Execute query
                    query_start = time.time()
                    result = await self.system.process_query(query)
                    query_time = time.time() - query_start
                    
                    if result['success']:
                        # Validate response
                        validation = self.validate_response_accuracy(
                            query, result['response'], expected_type, validation_type
                        )
                        
                        if validation['accurate']:
                            category_passed += 1
                            passed_tests += 1
                            category_score += validation['confidence_score']
                            
                            status = f"[{validation['response_quality']}]"
                            print(f"    {status} Score: {validation['confidence_score']:.2f}")
                            
                            if validation['response_quality'] == 'PERFECT':
                                results['perfect_responses'] += 1
                        else:
                            category_failures.append({
                                'query': query,
                                'expected': expected_type,
                                'issues': validation['issues'],
                                'response': result['response'][:100] + "..."
                            })
                            print(f"    [FAIL] {'; '.join(validation['issues'])}")
                        
                        if validation['fabrication_detected']:
                            results['fabrication_detected'] += 1
                    
                    else:
                        category_failures.append({
                            'query': query,
                            'system_error': result.get('error', 'Unknown system error')
                        })
                        print(f"    [ERROR] {result.get('error', 'Unknown system error')}")
                
                except Exception as e:
                    category_failures.append({
                        'query': query,
                        'exception': str(e)
                    })
                    print(f"    [EXCEPTION] {str(e)}")
                
                total_tests += 1
            
            # Calculate category results
            category_accuracy = (category_score / len(category_tests)) * 100
            weighted_contribution = (category_score / len(category_tests)) * category_weight
            total_weighted_score += weighted_contribution
            total_weight += category_weight
            
            print(f"  [RESULT] Accuracy: {category_accuracy:.1f}% | Weight: {category_weight}% | Contribution: {weighted_contribution:.1f}")
            
            results['category_results'][category_name] = {
                'accuracy': category_accuracy,
                'weighted_contribution': weighted_contribution,
                'passed': category_passed,
                'total': len(category_tests),
                'failures': category_failures,
                'weight': category_weight
            }
        
        # Calculate final results
        total_time = time.time() - start_time
        overall_accuracy = (total_weighted_score / total_weight) * 100 if total_weight > 0 else 0
        
        results.update({
            'overall_score': overall_accuracy,
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': [failure for category in results['category_results'].values() for failure in category['failures']],
            'system_performance': {
                'total_time_seconds': total_time,
                'average_query_time': total_time / total_tests if total_tests > 0 else 0,
                'queries_per_second': total_tests / total_time if total_time > 0 else 0
            }
        })
        
        # Print final summary
        print(f"\n" + "=" * 60)
        print("COMPREHENSIVE LLM ACCURACY RESULTS")
        print("=" * 60)
        print(f"Overall Accuracy Score: {overall_accuracy:.2f}%")
        print(f"Tests Passed: {passed_tests}/{total_tests}")
        print(f"Perfect Responses: {results['perfect_responses']}")
        print(f"Fabrication Incidents: {results['fabrication_detected']}")
        print(f"Processing Speed: {results['system_performance']['queries_per_second']:.2f} queries/sec")
        print(f"Total Test Time: {total_time:.2f} seconds")
        
        # Category breakdown
        print(f"\nCategory Performance:")
        for category, stats in results['category_results'].items():
            grade = ("A+" if stats['accuracy'] >= 95 else 
                    "A" if stats['accuracy'] >= 90 else
                    "B" if stats['accuracy'] >= 80 else
                    "C" if stats['accuracy'] >= 70 else "F")
            print(f"  {grade} {category}: {stats['accuracy']:.1f}% (Weight: {stats['weight']}%)")
        
        # Final verdict
        if overall_accuracy >= 95:
            verdict = "EXCELLENT - Production Ready"
        elif overall_accuracy >= 85:
            verdict = "GOOD - Minor improvements possible"
        elif overall_accuracy >= 70:
            verdict = "ACCEPTABLE - Some issues need addressing"
        else:
            verdict = "POOR - Major improvements required"
        
        print(f"\nFinal Verdict: {verdict}")
        
        return results


async def main():
    """Main test execution."""
    tester = CompleteLLMAccuracyTester()
    
    try:
        results = await tester.run_comprehensive_test()
        
        # Save detailed results
        if 'error' not in results:
            results_file = f"complete_llm_accuracy_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(results_file, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"\nDetailed results saved to: {results_file}")
    
    except Exception as e:
        print(f"[ERROR] Test execution failed: {e}")


if __name__ == "__main__":
    asyncio.run(main())