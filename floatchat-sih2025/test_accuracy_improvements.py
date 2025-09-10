#!/usr/bin/env python3
"""
Test Accuracy Improvements
Tests the enhanced LLM system with advanced reasoning and post-processing
"""

import asyncio
from ultimate_floatchat_system import UltimateFloatChatSystem

async def test_accuracy_improvements():
    """Test the enhanced accuracy improvements."""
    
    print("TESTING LLM ACCURACY IMPROVEMENTS")
    print("=" * 60)
    
    system = UltimateFloatChatSystem()
    
    # Test complex queries that benefit from enhanced reasoning
    test_cases = [
        {
            "category": "ADVANCED_REASONING",
            "queries": [
                "Which float shows the most temperature variation and what might this indicate?",
                "Compare the data quality between different floats",
                "What can we learn about ocean patterns from this temperature data?"
            ]
        },
        {
            "category": "SCIENTIFIC_INTERPRETATION", 
            "queries": [
                "Why might some floats have higher maximum temperatures than others?",
                "Explain the significance of the temperature ranges we see",
                "What does this data tell us about climate change?"
            ]
        },
        {
            "category": "CONTEXTUAL_ENHANCEMENT",
            "queries": [
                "give me float which has temperature above 32 degree",
                "What is the quality of the data?",
                "Which float has better data?"
            ]
        }
    ]
    
    improvements_detected = {
        "reasoning_steps": 0,
        "domain_knowledge": 0,
        "confidence_indicators": 0,
        "contextual_notes": 0,
        "scientific_accuracy": 0
    }
    
    total_tests = 0
    
    for category_data in test_cases:
        category = category_data["category"]
        queries = category_data["queries"]
        
        print(f"\n[TESTING] {category}")
        print("-" * 40)
        
        for i, query in enumerate(queries, 1):
            print(f"  [{i}/{len(queries)}] {query}")
            
            try:
                result = await system.process_query(query, verbose=False)
                response = result['response']
                
                # Analyze improvements in response
                analysis = analyze_response_quality(response, query)
                
                for improvement, detected in analysis.items():
                    if detected:
                        improvements_detected[improvement] += 1
                
                print(f"    Strategy: {result.get('matched_strategy', 'Unknown')}")
                print(f"    Confidence: {result.get('confidence', 0):.1%}")
                print(f"    Quality Score: {calculate_quality_score(response)}/10")
                
                # Show key improvements detected
                detected_improvements = [k for k, v in analysis.items() if v]
                if detected_improvements:
                    print(f"    Improvements: {', '.join(detected_improvements)}")
                
                total_tests += 1
                
            except Exception as e:
                print(f"    Error: {e}")
                total_tests += 1
    
    # Summary
    print(f"\n{'='*60}")
    print("ACCURACY IMPROVEMENT ANALYSIS")
    print("=" * 60)
    
    for improvement, count in improvements_detected.items():
        percentage = (count / total_tests) * 100 if total_tests > 0 else 0
        print(f"{improvement.replace('_', ' ').title()}: {count}/{total_tests} ({percentage:.1f}%)")
    
    overall_improvement = sum(improvements_detected.values()) / (len(improvements_detected) * total_tests) * 100
    print(f"\nOverall Enhancement Score: {overall_improvement:.1f}%")
    
    if overall_improvement >= 70:
        print("🚀 EXCELLENT - Major accuracy improvements detected!")
    elif overall_improvement >= 50:
        print("✅ GOOD - Significant improvements implemented!")
    elif overall_improvement >= 30:
        print("⚠️ MODERATE - Some improvements visible!")
    else:
        print("❌ LIMITED - More work needed on accuracy improvements!")

def analyze_response_quality(response: str, query: str) -> dict:
    """Analyze response for quality improvements."""
    
    analysis = {
        "reasoning_steps": False,
        "domain_knowledge": False, 
        "confidence_indicators": False,
        "contextual_notes": False,
        "scientific_accuracy": False
    }
    
    response_lower = response.lower()
    
    # Check for reasoning steps
    if any(phrase in response for phrase in ['1. ', '2. ', '3. ', 'first', 'second', 'because', 'therefore']):
        analysis["reasoning_steps"] = True
    
    # Check for domain knowledge
    if any(word in response_lower for word in ['oceanographic', 'argo', 'float', 'temperature', 'salinity', 'depth', 'profile']):
        analysis["domain_knowledge"] = True
    
    # Check for confidence indicators
    if any(phrase in response for phrase in ['[Note:', '[Context:', '[Data coverage:', '[Scientific Note:']):
        analysis["confidence_indicators"] = True
    
    # Check for contextual enhancement  
    if '[Context:' in response or '[Note:' in response:
        analysis["contextual_notes"] = True
    
    # Check for scientific accuracy language
    if any(word in response_lower for word in ['indicates', 'suggests', 'appears', 'based on', 'analysis']):
        analysis["scientific_accuracy"] = True
    
    return analysis

def calculate_quality_score(response: str) -> int:
    """Calculate response quality score out of 10."""
    
    score = 0
    response_lower = response.lower()
    
    # Length and detail (2 points)
    if len(response) > 200:
        score += 2
    elif len(response) > 100:
        score += 1
    
    # Scientific language (2 points)
    scientific_terms = ['temperature', 'depth', 'salinity', 'oceanographic', 'measurements']
    if sum(1 for term in scientific_terms if term in response_lower) >= 3:
        score += 2
    elif sum(1 for term in scientific_terms if term in response_lower) >= 1:
        score += 1
    
    # Specific data references (2 points)
    if any(char.isdigit() for char in response) and 'float' in response_lower:
        score += 2
    
    # Uncertainty/confidence language (2 points)
    if any(word in response_lower for word in ['indicates', 'suggests', 'based on', 'analysis']):
        score += 2
    
    # Contextual notes (2 points)
    if '[' in response and ']' in response:
        score += 2
    
    return min(score, 10)

if __name__ == "__main__":
    asyncio.run(test_accuracy_improvements())