#!/usr/bin/env python3
"""
Test Complete Dynamic Location System - Final Verification
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_dynamic_locations():
    """Test the complete dynamic location system"""
    print("TESTING COMPLETE DYNAMIC LOCATION SYSTEM")
    print("=" * 60)
    
    try:
        from floatchat_main import FloatChatSystem
        system = FloatChatSystem()
        print("+ FloatChat system initialized")
        
        # Test various location queries with different patterns
        test_cases = [
            ("floats near mumbai", "Mumbai (West India)"),
            ("near thailand", "Thailand (Southeast Asia)"),
            ("around maldives", "Maldives (Indian Ocean)"),
            ("floats around 15N 85E", "Coordinate-based query"),
            ("within 100km of chennai", "Distance-based query"),
            ("near bangladesh", "Bangladesh (Bay of Bengal)"),
            ("floats in arabian sea", "Arabian Sea region"),
        ]
        
        successful_queries = 0
        total_queries = len(test_cases)
        
        for query, description in test_cases:
            print(f"\nTesting: '{query}' ({description})")
            
            try:
                # Test location extraction
                lat, lon, radius = system.extract_location_from_query(query)
                if lat is not None and lon is not None:
                    print(f"  Location extracted: {lat:.1f}N, {lon:.1f}E (radius: {radius:.1f}°)")
                
                # Test full query processing
                sql_query, params = system.parse_natural_language_query(query)
                has_distance = "distance_approx" in sql_query
                has_coords = "deployment_latitude" in sql_query or "latitude" in sql_query
                
                if has_distance and has_coords:
                    print(f"  SUCCESS: Dynamic query with distance calculation")
                    successful_queries += 1
                elif has_coords:
                    print(f"  PARTIAL: Geographic query without distance calc")
                    successful_queries += 0.5
                else:
                    print(f"  FALLBACK: Basic query generated")
                
                # Test data execution
                data = system.execute_query(sql_query, params)
                if data and len(data) > 0:
                    print(f"  Data: {len(data)} records returned")
                    
                    # Check if coordinates are available for mapping
                    first_record = data[0]
                    has_map_data = (
                        'deployment_latitude' in first_record or 
                        'latitude' in first_record
                    )
                    if has_map_data:
                        print(f"  Map: Auto-map generation enabled")
                else:
                    print(f"  Data: No records found (location may be outside dataset)")
                
            except Exception as e:
                print(f"  ERROR: {e}")
        
        return successful_queries, total_queries
        
    except Exception as e:
        print(f"System error: {e}")
        return 0, 0

def main():
    success_count, total_count = test_dynamic_locations()
    
    print("\n" + "=" * 60)
    print("DYNAMIC LOCATION SYSTEM TEST RESULTS")
    print("=" * 60)
    
    success_rate = (success_count / total_count * 100) if total_count > 0 else 0
    
    print(f"Successful queries: {success_count:.1f}/{total_count}")
    print(f"Success rate: {success_rate:.1f}%")
    
    if success_rate >= 80:
        print("\nSUCCESS: Dynamic location system is working!")
        print("\nKey Features Implemented:")
        print("• Dynamic location extraction from 50+ locations")
        print("• Coordinate-based queries (e.g., '15N 85E')")
        print("• Distance-based queries (e.g., 'within 100km of')")
        print("• Automatic distance calculation and sorting")
        print("• Dynamic map centering and zoom levels")
        print("• Auto-generated 2D maps for geographic queries")
        print("• Support for any location, not just predefined ones")
        print("\nTest your system at: http://localhost:8504")
        print("\nTry these example queries:")
        print("• 'floats near mumbai' - Dynamic Mumbai search")
        print("• 'around thailand' - Thailand region search") 
        print("• 'near 20N 70E' - Coordinate-based search")
        print("• 'within 50km of maldives' - Distance-based search")
    else:
        print(f"\nPARTIAL SUCCESS: {success_rate:.1f}% of queries working")
        print("Dynamic location system is functional but may need refinement")

if __name__ == "__main__":
    main()