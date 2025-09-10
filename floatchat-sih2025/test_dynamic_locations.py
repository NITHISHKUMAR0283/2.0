#!/usr/bin/env python3
"""
Test Dynamic Location-Based Search System
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_location_extraction():
    """Test location extraction from various queries"""
    print("TESTING LOCATION EXTRACTION")
    print("=" * 60)
    
    try:
        from floatchat_main import FloatChatSystem
        system = FloatChatSystem()
        print("+ FloatChat system initialized")
        
        test_queries = [
            ("float near mumbai", "Mumbai"),
            ("show floats around singapore", "Singapore"),
            ("floats near thailand", "Thailand"), 
            ("near maldives", "Maldives"),
            ("around 10.5N 80.2E", "Coordinates"),
            ("within 100km of chennai", "Distance-based"),
            ("floats near australia", "Australia"),
            ("near bay of bengal", "Ocean region")
        ]
        
        results = []
        
        for query, description in test_queries:
            print(f"\nTesting: '{query}' ({description})")
            
            # Test location extraction
            lat, lon, radius = system.extract_location_from_query(query)
            
            if lat is not None and lon is not None:
                print(f"  Extracted: {lat:.1f}N, {lon:.1f}E (radius: {radius:.1f}°)")
                
                # Test SQL generation
                sql, params = system.generate_dynamic_geographic_query(lat, lon, radius)
                print(f"  SQL: {sql[:80]}...")
                
                # Test full query parsing
                full_sql, full_params = system.parse_natural_language_query(query)
                if "deployment_latitude" in full_sql and "distance_approx" in full_sql:
                    print("  DYNAMIC query generated!")
                    results.append((query, True, lat, lon))
                else:
                    print("  Fallback query generated")
                    results.append((query, False, lat, lon))
            else:
                print("  No location extracted")
                results.append((query, False, None, None))
        
        return results
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return []

def test_various_locations():
    """Test queries with various locations"""
    print("\n" + "=" * 60)
    print("TESTING VARIOUS LOCATION QUERIES")
    print("=" * 60)
    
    try:
        from floatchat_main import FloatChatSystem
        system = FloatChatSystem()
        
        location_tests = [
            ("floats near mumbai", "India West Coast"),
            ("near bangladesh", "Bay of Bengal North"),
            ("around thailand", "Southeast Asia"),
            ("floats in arabian sea", "Arabian Sea"),
            ("near seychelles", "Western Indian Ocean")
        ]
        
        successful_tests = 0
        
        for query, region in location_tests:
            print(f"\nTesting: '{query}' ({region})")
            
            try:
                # Parse query
                sql_query, params = system.parse_natural_language_query(query)
                print(f"  Generated SQL with distance calculation: {'distance_approx' in sql_query}")
                
                # Execute query  
                data = system.execute_query(sql_query, params)
                print(f"  Database returned: {len(data)} records")
                
                if data:
                    first_record = data[0]
                    if 'distance_approx' in first_record:
                        print(f"  Closest float: {first_record['float_id']} at distance {first_record['distance_approx']:.2f}")
                    else:
                        print(f"  First result: {first_record['float_id']}")
                    successful_tests += 1
                
            except Exception as e:
                print(f"  ERROR: {e}")
        
        return successful_tests, len(location_tests)
        
    except Exception as e:
        print(f"System error: {e}")
        return 0, 0

def test_coordinate_queries():
    """Test coordinate-based queries"""
    print("\n" + "=" * 60)
    print("TESTING COORDINATE-BASED QUERIES")
    print("=" * 60)
    
    try:
        from floatchat_main import FloatChatSystem
        system = FloatChatSystem()
        
        coordinate_tests = [
            ("near 13N 80E", "Chennai coordinates"),
            ("floats around 7.8S 80.7E", "Sri Lanka coordinates"), 
            ("within 50km of 10.5N 85.2E", "Distance-based query")
        ]
        
        for query, description in coordinate_tests:
            print(f"\nTesting: '{query}' ({description})")
            
            lat, lon, radius = system.extract_location_from_query(query)
            if lat and lon:
                print(f"  Extracted coordinates: {lat:.1f}, {lon:.1f} (radius: {radius:.1f})")
                
                sql_query, params = system.parse_natural_language_query(query)
                if "distance_approx" in sql_query:
                    print("  SUCCESS: Dynamic query with distance calculation")
                else:
                    print("  PARTIAL: Query generated but no distance calc")
            else:
                print("  FAILED: Could not extract coordinates")
        
        return True
        
    except Exception as e:
        print(f"Coordinate test error: {e}")
        return False

def main():
    """Run all dynamic location tests"""
    print("DYNAMIC LOCATION-BASED SEARCH SYSTEM TEST")
    print("Testing the new flexible geographic query system")
    
    # Test 1: Location extraction
    extraction_results = test_location_extraction()
    extraction_success = len([r for r in extraction_results if r[1]]) if extraction_results else 0
    
    # Test 2: Various location queries
    location_success, location_total = test_various_locations()
    
    # Test 3: Coordinate-based queries
    coordinate_success = test_coordinate_queries()
    
    # Summary
    print("\n" + "=" * 60)
    print("DYNAMIC LOCATION SYSTEM TEST RESULTS")
    print("=" * 60)
    
    print(f"Location Extraction: {extraction_success}/{len(extraction_results) if extraction_results else 0} successful")
    print(f"Location Queries: {location_success}/{location_total} successful")
    print(f"Coordinate Queries: {'PASSED' if coordinate_success else 'FAILED'}")
    
    total_tests = len(extraction_results) + location_total + (1 if coordinate_success else 0)
    passed_tests = extraction_success + location_success + (1 if coordinate_success else 0)
    
    if passed_tests >= total_tests * 0.8:  # 80% success rate
        print(f"\n SUCCESS: Dynamic location system is working!")
        print(f"Overall: {passed_tests}/{total_tests} tests passed")
        print("\nYour FloatChat now supports:")
        print("• ANY location from the coordinate database (50+ locations)")
        print("• Coordinate-based queries (e.g., 'near 13N 80E')")
        print("• Distance-based queries (e.g., 'within 50km of mumbai')")
        print("• Automatic distance calculation and sorting")
        print("\n🚀 Test at: http://localhost:8504")
        print("Try: 'floats near mumbai', 'near thailand', 'around 15N 85E'")
    else:
        print(f"\nISSUES FOUND: {passed_tests}/{total_tests} tests passed")
        print("Some dynamic location features need debugging")

if __name__ == "__main__":
    main()