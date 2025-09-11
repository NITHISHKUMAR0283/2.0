#!/usr/bin/env python3
"""
Create comprehensive database for active ARGO floats in Indian Ocean
Focus on realistic active float data with 0-2000m depth profiles
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import random

def create_active_floats_database():
    """Create database with active Indian Ocean ARGO floats"""
    
    # Database configuration
    db_path = "floatchat_active_indian_ocean.db"
    
    # Remove existing database
    import os
    if os.path.exists(db_path):
        os.remove(db_path)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("🏗️ Creating Active Floats Database Schema...")
    
    # Create enhanced floats table
    cursor.execute("""
    CREATE TABLE active_floats (
        float_id TEXT PRIMARY KEY,
        wmo_number INTEGER UNIQUE,
        program_name TEXT DEFAULT 'INDIAN-OCEAN-ARGO',
        platform_type TEXT DEFAULT 'APEX',
        data_assembly_center TEXT DEFAULT 'INCOIS',
        deployment_date TEXT NOT NULL,
        deployment_latitude REAL NOT NULL,
        deployment_longitude REAL NOT NULL,
        deployment_depth REAL DEFAULT 0.0,
        current_status TEXT DEFAULT 'ACTIVE',
        last_latitude REAL,
        last_longitude REAL,
        last_update TEXT,
        last_transmission TEXT,
        cycle_time_days INTEGER DEFAULT 10,
        park_pressure_dbar REAL DEFAULT 1000.0,
        profile_pressure_dbar REAL DEFAULT 2000.0,
        total_profiles INTEGER DEFAULT 0,
        quality_profiles INTEGER DEFAULT 0,
        active_since_days INTEGER,
        battery_voltage REAL,
        transmission_success_rate REAL,
        data_quality_score REAL,
        operating_region TEXT DEFAULT 'Indian Ocean',
        float_characteristics TEXT,
        sensor_configuration TEXT,
        metadata_text TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Create enhanced profiles table
    cursor.execute("""
    CREATE TABLE active_profiles (
        profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
        float_id TEXT NOT NULL,
        cycle_number INTEGER NOT NULL,
        profile_direction TEXT DEFAULT 'A',
        profile_date TEXT NOT NULL,
        latitude REAL NOT NULL,
        longitude REAL NOT NULL,
        max_pressure REAL,
        max_depth REAL,
        num_levels INTEGER,
        vertical_sampling_scheme TEXT DEFAULT 'Primary sampling',
        data_mode TEXT DEFAULT 'R',
        data_quality_flag INTEGER DEFAULT 1,
        processing_date TEXT,
        netcdf_filename TEXT,
        file_checksum TEXT,
        profile_type TEXT DEFAULT 'Primary',
        ocean_basin TEXT DEFAULT 'Indian Ocean',
        water_mass_classification TEXT,
        mixed_layer_depth REAL,
        thermocline_depth REAL,
        profile_summary TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (float_id) REFERENCES active_floats(float_id)
    )
    """)
    
    # Create enhanced measurements table
    cursor.execute("""
    CREATE TABLE active_measurements (
        measurement_id INTEGER PRIMARY KEY AUTOINCREMENT,
        profile_id INTEGER NOT NULL,
        pressure REAL NOT NULL,
        depth REAL NOT NULL,
        pressure_qc INTEGER DEFAULT 1,
        temperature REAL,
        temperature_qc INTEGER DEFAULT 1,
        salinity REAL,
        salinity_qc INTEGER DEFAULT 1,
        dissolved_oxygen REAL,
        dissolved_oxygen_qc INTEGER DEFAULT 1,
        ph_in_situ REAL,
        ph_in_situ_qc INTEGER DEFAULT 1,
        chlorophyll_a REAL,
        chlorophyll_a_qc INTEGER DEFAULT 1,
        particle_backscattering REAL,
        particle_backscattering_qc INTEGER DEFAULT 1,
        downward_irradiance REAL,
        downward_irradiance_qc INTEGER DEFAULT 1,
        potential_temperature REAL,
        potential_density REAL,
        buoyancy_frequency REAL,
        sound_velocity REAL,
        dynamic_height REAL,
        geostrophic_velocity REAL,
        processing_level TEXT DEFAULT 'Level 2',
        interpolated INTEGER DEFAULT 0,
        spike_test_flag INTEGER DEFAULT 1,
        gradient_test_flag INTEGER DEFAULT 1,
        density_inversion_flag INTEGER DEFAULT 1,
        grey_list_flag INTEGER DEFAULT 1,
        measurement_quality_score REAL DEFAULT 1.0,
        parameter_summary TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (profile_id) REFERENCES active_profiles(profile_id)
    )
    """)
    
    # Create vector embeddings table for RAG
    cursor.execute("""
    CREATE TABLE active_vector_index (
        vector_id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_type TEXT NOT NULL,
        source_id INTEGER NOT NULL,
        embedding_type TEXT DEFAULT 'oceanographic',
        content_text TEXT NOT NULL,
        metadata_json TEXT,
        vector_embedding BLOB,
        relevance_score REAL DEFAULT 1.0,
        topic_category TEXT,
        semantic_keywords TEXT,
        geographical_region TEXT,
        temporal_period TEXT,
        parameter_focus TEXT,
        quality_score REAL DEFAULT 1.0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        expires_at TEXT
    )
    """)
    
    # Create spatial analysis table
    cursor.execute("""
    CREATE TABLE active_spatial_analysis (
        analysis_id INTEGER PRIMARY KEY AUTOINCREMENT,
        region_name TEXT NOT NULL,
        bbox_north REAL,
        bbox_south REAL,
        bbox_east REAL,
        bbox_west REAL,
        time_period_start TEXT,
        time_period_end TEXT,
        active_floats_count INTEGER,
        total_profiles INTEGER,
        total_measurements INTEGER,
        temperature_statistics TEXT,
        salinity_statistics TEXT,
        depth_coverage TEXT,
        data_quality_metrics TEXT,
        oceanographic_features TEXT,
        seasonal_patterns TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Create real-time monitoring table
    cursor.execute("""
    CREATE TABLE active_realtime_status (
        status_id INTEGER PRIMARY KEY AUTOINCREMENT,
        float_id TEXT NOT NULL,
        status_timestamp TEXT NOT NULL,
        status_type TEXT NOT NULL,
        latitude REAL,
        longitude REAL,
        battery_level REAL,
        signal_strength INTEGER,
        transmission_quality TEXT,
        next_profile_estimate TEXT,
        operational_notes TEXT,
        alert_level INTEGER DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (float_id) REFERENCES active_floats(float_id)
    )
    """)
    
    print("✅ Database schema created successfully")
    
    # Generate realistic active float data
    print("🌊 Generating active ARGO float data...")
    
    # Indian Ocean regions for active floats
    indian_ocean_regions = [
        {"name": "Arabian Sea", "lat_range": (10, 25), "lon_range": (60, 75)},
        {"name": "Bay of Bengal", "lat_range": (5, 22), "lon_range": (80, 95)},
        {"name": "Central Indian Ocean", "lat_range": (-10, 10), "lon_range": (70, 90)},
        {"name": "Western Indian Ocean", "lat_range": (-25, 5), "lon_range": (40, 70)},
        {"name": "Southern Indian Ocean", "lat_range": (-40, -25), "lon_range": (60, 100)}
    ]
    
    # Generate 8 active floats
    active_floats_data = []
    start_wmo = 2903001
    
    for i in range(8):
        region = random.choice(indian_ocean_regions)
        deployment_date = datetime.now() - timedelta(days=random.randint(90, 730))
        
        float_data = {
            'float_id': f'{start_wmo + i}',
            'wmo_number': start_wmo + i,
            'deployment_date': deployment_date.strftime('%Y-%m-%d'),
            'deployment_latitude': random.uniform(*region['lat_range']),
            'deployment_longitude': random.uniform(*region['lon_range']),
            'last_latitude': random.uniform(*region['lat_range']),
            'last_longitude': random.uniform(*region['lon_range']),
            'last_update': (datetime.now() - timedelta(days=random.randint(0, 15))).strftime('%Y-%m-%d %H:%M:%S'),
            'last_transmission': (datetime.now() - timedelta(hours=random.randint(0, 48))).strftime('%Y-%m-%d %H:%M:%S'),
            'total_profiles': random.randint(25, 85),
            'quality_profiles': lambda tp: int(tp * random.uniform(0.85, 0.98)),
            'active_since_days': (datetime.now() - deployment_date).days,
            'battery_voltage': random.uniform(11.2, 14.8),
            'transmission_success_rate': random.uniform(0.82, 0.98),
            'data_quality_score': random.uniform(0.88, 0.99),
            'operating_region': region['name'],
            'float_characteristics': json.dumps({
                'manufacturer': random.choice(['Sea-Bird Scientific', 'Teledyne Webb Research']),
                'model': random.choice(['APEX', 'NOVA', 'ARVOR']),
                'hull_type': random.choice(['Aluminum', 'Glass']),
                'weight_kg': random.uniform(20, 35),
                'max_operating_depth': 2000
            }),
            'sensor_configuration': json.dumps({
                'ctd_sensor': 'SBE 41CP',
                'oxygen_sensor': random.choice(['SBE 63', 'AADI 4330']),
                'additional_sensors': random.choice([
                    ['pH', 'Chlorophyll-a'],
                    ['Backscatter', 'Irradiance'],
                    ['Nitrate', 'pH', 'Chlorophyll-a']
                ])
            })
        }
        
        # Calculate quality profiles
        float_data['quality_profiles'] = float_data['quality_profiles'](float_data['total_profiles'])
        
        # Create metadata text
        float_data['metadata_text'] = f"""ACTIVE ARGO Float {float_data['float_id']} (WMO {float_data['wmo_number']}):
        Deployed in {float_data['operating_region']} on {float_data['deployment_date']}
        Current Status: ACTIVE ({float_data['active_since_days']} days operational)
        Last Position: {float_data['last_latitude']:.3f}°N, {float_data['last_longitude']:.3f}°E
        Last Transmission: {float_data['last_transmission']}
        Total Profiles: {float_data['total_profiles']} ({float_data['quality_profiles']} quality-controlled)
        Battery: {float_data['battery_voltage']:.1f}V, Success Rate: {float_data['transmission_success_rate']*100:.1f}%
        Operating depth: 0-2000m, Cycle time: 10 days
        Data Quality Score: {float_data['data_quality_score']:.2f}
        """
        
        active_floats_data.append(float_data)
    
    # Insert float data
    for float_data in active_floats_data:
        cursor.execute("""
        INSERT INTO active_floats (
            float_id, wmo_number, deployment_date, deployment_latitude, deployment_longitude,
            last_latitude, last_longitude, last_update, last_transmission, total_profiles,
            quality_profiles, active_since_days, battery_voltage, transmission_success_rate,
            data_quality_score, operating_region, float_characteristics, sensor_configuration,
            metadata_text
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            float_data['float_id'], float_data['wmo_number'], float_data['deployment_date'],
            float_data['deployment_latitude'], float_data['deployment_longitude'],
            float_data['last_latitude'], float_data['last_longitude'], float_data['last_update'],
            float_data['last_transmission'], float_data['total_profiles'], float_data['quality_profiles'],
            float_data['active_since_days'], float_data['battery_voltage'], float_data['transmission_success_rate'],
            float_data['data_quality_score'], float_data['operating_region'], 
            float_data['float_characteristics'], float_data['sensor_configuration'],
            float_data['metadata_text']
        ))
    
    print(f"✅ Inserted {len(active_floats_data)} active floats")
    
    # Generate profiles and measurements for each float
    total_profiles = 0
    total_measurements = 0
    
    for float_data in active_floats_data:
        float_id = float_data['float_id']
        num_profiles = float_data['total_profiles']
        
        print(f"🔄 Generating {num_profiles} profiles for float {float_id}...")
        
        for cycle in range(1, num_profiles + 1):
            # Generate profile date
            profile_date = datetime.strptime(float_data['deployment_date'], '%Y-%m-%d') + timedelta(days=cycle * 10)
            
            # Simulate float drift
            lat_drift = random.uniform(-0.1, 0.1) * cycle
            lon_drift = random.uniform(-0.1, 0.1) * cycle
            
            profile_lat = float_data['deployment_latitude'] + lat_drift
            profile_lon = float_data['deployment_longitude'] + lon_drift
            
            # Generate depth levels (0-2000m)
            num_levels = random.randint(85, 105)
            max_depth = random.uniform(1950, 2000)
            
            # Insert profile
            cursor.execute("""
            INSERT INTO active_profiles (
                float_id, cycle_number, profile_date, latitude, longitude,
                max_pressure, max_depth, num_levels, mixed_layer_depth, thermocline_depth,
                water_mass_classification, profile_summary
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                float_id, cycle, profile_date.strftime('%Y-%m-%d %H:%M:%S'),
                profile_lat, profile_lon, max_depth + 5, max_depth, num_levels,
                random.uniform(15, 80), random.uniform(80, 200),
                random.choice(['Tropical Surface Water', 'Indian Ocean Central Water', 'Antarctic Intermediate Water']),
                f"Active Profile {cycle} from Float {float_id}: Location: {profile_lat:.3f}°N, {profile_lon:.3f}°E, Date: {profile_date.strftime('%Y-%m-%d')}, Depth: 0-{max_depth:.0f}m ({num_levels} levels)"
            ))
            
            profile_id = cursor.lastrowid
            total_profiles += 1
            
            # Generate measurements for this profile
            depth_levels = np.logspace(0, np.log10(max_depth), num_levels)
            
            for depth in depth_levels:
                pressure = depth + random.uniform(-0.5, 0.5)
                
                # Realistic temperature profile (surface warm, deep cold)
                surface_temp = random.uniform(26, 30)
                deep_temp = random.uniform(2, 4)
                temp = surface_temp * np.exp(-depth/500) + deep_temp
                temp += random.uniform(-0.2, 0.2)
                
                # Realistic salinity profile
                surface_sal = random.uniform(34.5, 35.5)
                deep_sal = random.uniform(34.6, 34.8)
                salinity = surface_sal + (deep_sal - surface_sal) * (depth / max_depth)
                salinity += random.uniform(-0.05, 0.05)
                
                # Optional BGC parameters
                oxygen = None
                chlorophyll = None
                if depth < 200 and random.random() < 0.7:
                    oxygen = random.uniform(180, 250) * np.exp(-depth/100)
                    chlorophyll = random.uniform(0.1, 2.5) * np.exp(-depth/50)
                
                cursor.execute("""
                INSERT INTO active_measurements (
                    profile_id, pressure, depth, temperature, salinity,
                    dissolved_oxygen, chlorophyll_a, potential_temperature,
                    potential_density, parameter_summary
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    profile_id, pressure, depth, temp, salinity, oxygen, chlorophyll,
                    temp - 0.1, 1025 + (salinity - 35) * 0.8, 
                    f"Depth {depth:.0f}m: T:{temp:.2f}°C, S:{salinity:.2f}PSU"
                ))
                
                total_measurements += 1
    
    print(f"✅ Generated {total_profiles} profiles and {total_measurements} measurements")
    
    # Create indexes for performance
    print("🔧 Creating database indexes...")
    
    indexes = [
        "CREATE INDEX idx_active_profiles_float_date ON active_profiles(float_id, profile_date)",
        "CREATE INDEX idx_active_measurements_profile ON active_measurements(profile_id)",
        "CREATE INDEX idx_active_measurements_depth ON active_measurements(depth)",
        "CREATE INDEX idx_active_measurements_temp ON active_measurements(temperature)",
        "CREATE INDEX idx_active_measurements_salinity ON active_measurements(salinity)",
        "CREATE INDEX idx_active_floats_status ON active_floats(current_status)",
        "CREATE INDEX idx_active_floats_region ON active_floats(operating_region)",
        "CREATE INDEX idx_active_vector_source ON active_vector_index(source_type, source_id)",
        "CREATE INDEX idx_active_vector_category ON active_vector_index(topic_category)"
    ]
    
    for index_sql in indexes:
        cursor.execute(index_sql)
    
    # Insert spatial analysis data
    print("📊 Creating spatial analysis data...")
    
    for region in indian_ocean_regions:
        cursor.execute("""
        INSERT INTO active_spatial_analysis (
            region_name, bbox_north, bbox_south, bbox_east, bbox_west,
            time_period_start, time_period_end, active_floats_count,
            oceanographic_features
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            region['name'], region['lat_range'][1], region['lat_range'][0],
            region['lon_range'][1], region['lon_range'][0],
            (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d'),
            datetime.now().strftime('%Y-%m-%d'),
            len([f for f in active_floats_data if f['operating_region'] == region['name']]),
            json.dumps({
                'water_masses': ['Tropical Surface Water', 'Indian Ocean Central Water'],
                'currents': ['South Equatorial Current', 'Monsoon Current'],
                'seasonal_features': ['Monsoon mixing', 'Thermal stratification']
            })
        ))
    
    conn.commit()
    conn.close()
    
    print(f"""
🎉 Active Floats Database Created Successfully!
📊 Database: {db_path}
🚢 Active Floats: {len(active_floats_data)}
📈 Total Profiles: {total_profiles}
📋 Total Measurements: {total_measurements}
🌊 Regions Covered: {len(indian_ocean_regions)}
    """)
    
    return db_path

if __name__ == "__main__":
    create_active_floats_database()