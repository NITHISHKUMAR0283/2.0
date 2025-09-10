#!/usr/bin/env python3
"""
Database Migration Script - Replace Fake Data with Optimal ARGO Schema
Implements the optimal schema design from OPTIMAL_ARGO_DATABASE_SCHEMA.md
"""

import sqlite3
import os
from datetime import datetime
from pathlib import Path

def examine_current_database(db_path):
    """Examine the current database structure"""
    print(f"[INFO] Examining current database: {db_path}")
    
    if not os.path.exists(db_path):
        print(f"[ERROR] Database file not found: {db_path}")
        return False
        
    file_size_mb = os.path.getsize(db_path) / (1024 * 1024)
    print(f"[INFO] Current database size: {file_size_mb:.2f} MB")
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            print(f"[INFO] Current tables ({len(tables)}):")
            
            for table in tables:
                table_name = table[0]
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"   - {table_name}: {count:,} records")
                
                # Show table schema
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                print(f"     Columns: {[col[1] for col in columns]}")
                print()
                
        return True
        
    except Exception as e:
        print(f"[ERROR] Error examining database: {e}")
        return False

def backup_current_database(db_path):
    """Create backup of current database before migration"""
    backup_path = db_path.replace('.db', f'_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db')
    
    try:
        import shutil
        shutil.copy2(db_path, backup_path)
        print(f"[SUCCESS] Database backed up to: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"[WARNING] Could not create backup: {e}")
        return None

def clear_database(db_path):
    """Clear all existing data and tables from database"""
    print(f"[INFO] Clearing existing database structure...")
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            # Disable foreign key constraints
            cursor.execute("PRAGMA foreign_keys = OFF")
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name != 'sqlite_sequence';")
            tables = cursor.fetchall()
            
            # Drop all tables
            for table in tables:
                table_name = table[0]
                cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
                print(f"   [DROP] Dropped table: {table_name}")
            
            # Clear sequence table if it exists
            try:
                cursor.execute("DELETE FROM sqlite_sequence WHERE name NOT IN (SELECT name FROM sqlite_master WHERE type='table')")
            except sqlite3.OperationalError:
                # sqlite_sequence table doesn't exist, which is fine
                pass
            
            # Re-enable foreign key constraints
            cursor.execute("PRAGMA foreign_keys = ON")
            
            conn.commit()
            print("[SUCCESS] Database cleared successfully")
            return True
            
    except Exception as e:
        print(f"[ERROR] Error clearing database: {e}")
        return False

def create_optimal_schema(db_path):
    """Create the new optimal schema for ARGO data"""
    print(f"[INFO] Creating optimal ARGO database schema...")
    
    # Note: SQLite doesn't support all PostgreSQL features, so we'll adapt the schema
    schema_sql = """
    -- Enable foreign key constraints
    PRAGMA foreign_keys = ON;
    
    -- 1. Float Master Table
    CREATE TABLE floats (
        float_id TEXT PRIMARY KEY,                  -- WMO identifier
        wmo_number INTEGER NOT NULL UNIQUE,         -- World Meteorological Organization number
        program_name TEXT,                          -- ARGO program
        platform_type TEXT,                        -- Platform type
        data_assembly_center TEXT,                 -- DAC
        deployment_date TEXT,                      -- ISO format timestamp
        deployment_latitude REAL,                  -- Deployment lat
        deployment_longitude REAL,                 -- Deployment lon
        deployment_depth REAL,                     -- Deployment depth (meters)
        current_status TEXT DEFAULT 'UNKNOWN',     -- Status
        last_latitude REAL,                        -- Last known lat
        last_longitude REAL,                       -- Last known lon
        last_update TEXT,                          -- Last data transmission
        cycle_time_days INTEGER DEFAULT 10,        -- Days between profiles
        park_pressure_dbar REAL,                   -- Parking pressure
        profile_pressure_dbar REAL,                -- Max profiling pressure
        total_profiles INTEGER DEFAULT 0,          -- Total profiles
        quality_profiles INTEGER DEFAULT 0,        -- QC profiles
        metadata_text TEXT,                        -- For embedding generation
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        
        CHECK (deployment_latitude BETWEEN -90 AND 90),
        CHECK (deployment_longitude BETWEEN -180 AND 180),
        CHECK (last_latitude IS NULL OR (last_latitude BETWEEN -90 AND 90)),
        CHECK (last_longitude IS NULL OR (last_longitude BETWEEN -180 AND 180))
    );
    
    -- 2. Profile Table
    CREATE TABLE profiles (
        profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
        float_id TEXT NOT NULL,
        cycle_number INTEGER NOT NULL,
        profile_direction TEXT DEFAULT 'A',        -- 'A'scending, 'D'escending
        profile_date TEXT NOT NULL,               -- ISO format timestamp
        latitude REAL NOT NULL,                   -- Profile location
        longitude REAL NOT NULL,
        max_pressure REAL,                        -- Maximum pressure reached
        num_levels INTEGER,                       -- Number of measurement levels
        vertical_sampling_scheme TEXT,            -- Sampling pattern
        data_mode TEXT DEFAULT 'R',              -- 'R'eal-time, 'D'elayed mode
        data_quality_flag INTEGER DEFAULT 1,     -- Overall profile quality
        processing_date TEXT,                     -- Processing timestamp
        netcdf_filename TEXT,                     -- Original NetCDF file
        file_checksum TEXT,                       -- File integrity check
        profile_summary TEXT,                     -- For embedding generation
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        
        FOREIGN KEY (float_id) REFERENCES floats(float_id) ON DELETE CASCADE,
        UNIQUE (float_id, cycle_number),
        CHECK (latitude BETWEEN -90 AND 90),
        CHECK (longitude BETWEEN -180 AND 180),
        CHECK (data_quality_flag BETWEEN 1 AND 9),
        CHECK (max_pressure IS NULL OR max_pressure >= 0)
    );
    
    -- 3. Measurements Table
    CREATE TABLE measurements (
        measurement_id INTEGER PRIMARY KEY AUTOINCREMENT,
        profile_id INTEGER NOT NULL,
        pressure REAL NOT NULL,                   -- Pressure (decibar)
        depth REAL,                               -- Calculated depth (meters)
        pressure_qc INTEGER DEFAULT 1,           -- Pressure quality flag
        temperature REAL,                         -- Temperature (Celsius)
        temperature_qc INTEGER DEFAULT 1,        -- Temperature quality flag
        salinity REAL,                           -- Practical salinity (PSU)
        salinity_qc INTEGER DEFAULT 1,          -- Salinity quality flag
        dissolved_oxygen REAL,                    -- Dissolved oxygen
        dissolved_oxygen_qc INTEGER DEFAULT 1,
        ph_in_situ REAL,                         -- pH
        ph_in_situ_qc INTEGER DEFAULT 1,
        chlorophyll_a REAL,                      -- Chlorophyll-A
        chlorophyll_a_qc INTEGER DEFAULT 1,
        particle_backscattering REAL,            -- Particle backscattering
        particle_backscattering_qc INTEGER DEFAULT 1,
        downward_irradiance REAL,                -- Downward irradiance
        downward_irradiance_qc INTEGER DEFAULT 1,
        potential_temperature REAL,              -- Potential temperature
        potential_density REAL,                  -- Potential density
        buoyancy_frequency REAL,                 -- Buoyancy frequency
        mixed_layer_depth REAL,                  -- Mixed layer depth
        processing_level TEXT DEFAULT 'L1',      -- Processing level
        interpolated INTEGER DEFAULT 0,          -- Boolean: interpolated value
        spike_test_flag INTEGER DEFAULT 1,       -- Spike test result
        gradient_test_flag INTEGER DEFAULT 1,    -- Gradient test result
        parameter_summary TEXT,                   -- For embedding generation
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        
        FOREIGN KEY (profile_id) REFERENCES profiles(profile_id) ON DELETE CASCADE,
        CHECK (pressure >= 0),
        CHECK (depth IS NULL OR depth >= 0),
        CHECK (temperature IS NULL OR temperature BETWEEN -5 AND 50),
        CHECK (salinity IS NULL OR salinity BETWEEN 0 AND 50),
        CHECK (pressure_qc BETWEEN 1 AND 9),
        CHECK (temperature_qc BETWEEN 1 AND 9),
        CHECK (salinity_qc BETWEEN 1 AND 9)
    );
    
    -- 4. Spatial Summary Table (for performance optimization)
    CREATE TABLE spatial_summaries (
        summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
        grid_lat_min INTEGER NOT NULL,            -- Grid cell bounds
        grid_lon_min INTEGER NOT NULL,
        grid_lat_max INTEGER NOT NULL,
        grid_lon_max INTEGER NOT NULL,
        time_period_start TEXT NOT NULL,          -- Period start
        time_period_end TEXT NOT NULL,            -- Period end
        temporal_resolution TEXT,                 -- 'MONTH', 'SEASON', 'YEAR'
        profile_count INTEGER DEFAULT 0,         -- Statistics
        float_count INTEGER DEFAULT 0,
        measurement_count INTEGER DEFAULT 0,
        temp_mean REAL, temp_std REAL, temp_min REAL, temp_max REAL,
        sal_mean REAL, sal_std REAL, sal_min REAL, sal_max REAL,
        max_depth REAL,
        quality_score REAL,                      -- Average data quality
        real_time_ratio REAL,                    -- Ratio of real-time data
        delayed_mode_ratio REAL,                 -- Ratio of delayed mode data
        spatial_pattern_summary TEXT,            -- For embedding generation
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        
        UNIQUE (grid_lat_min, grid_lon_min, time_period_start, temporal_resolution),
        CHECK (grid_lat_min >= -90 AND grid_lat_max <= 90),
        CHECK (grid_lon_min >= -180 AND grid_lon_max <= 180),
        CHECK (grid_lat_min < grid_lat_max),
        CHECK (grid_lon_min < grid_lon_max)
    );
    
    -- 5. Vector Index Table (for RAG system)
    CREATE TABLE vector_index (
        vector_id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_type TEXT NOT NULL,               -- 'FLOAT', 'PROFILE', 'MEASUREMENT', 'SUMMARY'
        source_id INTEGER NOT NULL,              -- ID in source table
        embedding_type TEXT NOT NULL,            -- Type of embedding
        content_text TEXT,                       -- Original text content
        metadata_json TEXT,                      -- JSON metadata
        relevance_score REAL DEFAULT 0.0,       -- Pre-computed relevance
        topic_category TEXT,                     -- Topic classification
        semantic_keywords TEXT,                  -- Comma-separated keywords
        quality_score REAL DEFAULT 1.0,         -- Content quality score
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        expires_at TEXT,                         -- When to refresh embedding
        
        CHECK (source_type IN ('FLOAT', 'PROFILE', 'MEASUREMENT', 'SUMMARY')),
        CHECK (quality_score BETWEEN 0.0 AND 1.0)
    );
    
    -- 6. Quality Control Tables
    CREATE TABLE quality_control_tests (
        test_id INTEGER PRIMARY KEY AUTOINCREMENT,
        test_name TEXT NOT NULL,
        test_description TEXT,
        test_category TEXT,
        test_parameters TEXT,                    -- JSON parameters
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    
    CREATE TABLE quality_control_results (
        result_id INTEGER PRIMARY KEY AUTOINCREMENT,
        measurement_id INTEGER NOT NULL,
        test_id INTEGER NOT NULL,
        test_result INTEGER NOT NULL,            -- 1=PASS, 2=PROBABLY_GOOD, 3=BAD, 4=MISSING
        test_details TEXT,                       -- JSON details
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        
        FOREIGN KEY (measurement_id) REFERENCES measurements(measurement_id),
        FOREIGN KEY (test_id) REFERENCES quality_control_tests(test_id),
        CHECK (test_result BETWEEN 1 AND 9)
    );
    """
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            # Execute schema creation
            cursor.executescript(schema_sql)
            
            print("[SUCCESS] Core schema created successfully")
            
            # Create indexes for performance
            indexes_sql = """
            -- Performance indexes
            CREATE INDEX idx_floats_dac ON floats (data_assembly_center);
            CREATE INDEX idx_floats_status ON floats (current_status);
            CREATE INDEX idx_floats_location ON floats (deployment_latitude, deployment_longitude);
            
            CREATE INDEX idx_profiles_float_date ON profiles (float_id, profile_date);
            CREATE INDEX idx_profiles_location ON profiles (latitude, longitude);
            CREATE INDEX idx_profiles_date ON profiles (profile_date);
            CREATE INDEX idx_profiles_quality ON profiles (data_quality_flag, data_mode);
            
            CREATE INDEX idx_measurements_profile ON measurements (profile_id);
            CREATE INDEX idx_measurements_depth ON measurements (pressure);
            CREATE INDEX idx_measurements_temperature ON measurements (temperature) WHERE temperature IS NOT NULL;
            CREATE INDEX idx_measurements_salinity ON measurements (salinity) WHERE salinity IS NOT NULL;
            CREATE INDEX idx_measurements_quality ON measurements (temperature_qc, salinity_qc, pressure_qc);
            
            CREATE INDEX idx_spatial_summaries_grid ON spatial_summaries (grid_lat_min, grid_lon_min);
            CREATE INDEX idx_spatial_summaries_time ON spatial_summaries (time_period_start, time_period_end);
            
            CREATE INDEX idx_vector_index_source ON vector_index (source_type, source_id);
            CREATE INDEX idx_vector_index_topic ON vector_index (topic_category);
            CREATE INDEX idx_vector_index_keywords ON vector_index (semantic_keywords);
            """
            
            cursor.executescript(indexes_sql)
            print("[SUCCESS] Performance indexes created successfully")
            
            # Insert default quality control tests
            default_tests_sql = """
            INSERT INTO quality_control_tests (test_name, test_description, test_category) VALUES
            ('temperature_range_test', 'Check if temperature is within valid oceanic range (-5 to 50°C)', 'range'),
            ('salinity_range_test', 'Check if salinity is within valid range (0 to 50 PSU)', 'range'),
            ('pressure_monotonic_test', 'Check if pressure increases monotonically with depth', 'consistency'),
            ('spike_detection_test', 'Detect anomalous spikes in parameter values', 'anomaly'),
            ('gradient_test', 'Check for excessive gradients between adjacent measurements', 'gradient'),
            ('density_inversion_test', 'Check for density inversions indicating data issues', 'consistency');
            """
            
            cursor.executescript(default_tests_sql)
            print("[SUCCESS] Default quality control tests added")
            
            conn.commit()
            return True
            
    except Exception as e:
        print(f"[ERROR] Error creating schema: {e}")
        return False

def create_views_and_functions(db_path):
    """Create useful views for common queries"""
    print("[INFO] Creating database views and functions...")
    
    views_sql = """
    -- View for latest profile per float
    CREATE VIEW latest_profiles AS
    SELECT f.float_id, f.platform_type, f.data_assembly_center,
           p.profile_id, p.cycle_number, p.profile_date,
           p.latitude, p.longitude, p.max_pressure, p.data_quality_flag
    FROM floats f
    JOIN profiles p ON f.float_id = p.float_id
    WHERE p.profile_date = (
        SELECT MAX(profile_date) 
        FROM profiles p2 
        WHERE p2.float_id = f.float_id
    );
    
    -- View for surface measurements (top 50m)
    CREATE VIEW surface_measurements AS
    SELECT m.*, p.float_id, p.profile_date, p.latitude, p.longitude
    FROM measurements m
    JOIN profiles p ON m.profile_id = p.profile_id
    WHERE m.pressure <= 50;
    
    -- View for deep measurements (below 1000m)
    CREATE VIEW deep_measurements AS
    SELECT m.*, p.float_id, p.profile_date, p.latitude, p.longitude
    FROM measurements m
    JOIN profiles p ON m.profile_id = p.profile_id
    WHERE m.pressure > 1000;
    
    -- View for active floats summary
    CREATE VIEW active_floats_summary AS
    SELECT f.float_id, f.platform_type, f.data_assembly_center,
           f.deployment_date, f.current_status,
           f.last_latitude, f.last_longitude, f.last_update,
           COUNT(p.profile_id) as total_profiles,
           MAX(p.profile_date) as last_profile_date,
           AVG(p.data_quality_flag) as avg_quality
    FROM floats f
    LEFT JOIN profiles p ON f.float_id = p.float_id
    GROUP BY f.float_id;
    
    -- View for data quality summary
    CREATE VIEW data_quality_summary AS
    SELECT 
        COUNT(DISTINCT f.float_id) as total_floats,
        COUNT(DISTINCT p.profile_id) as total_profiles,
        COUNT(m.measurement_id) as total_measurements,
        AVG(CASE WHEN m.temperature_qc <= 2 THEN 1.0 ELSE 0.0 END) as temp_good_ratio,
        AVG(CASE WHEN m.salinity_qc <= 2 THEN 1.0 ELSE 0.0 END) as sal_good_ratio,
        AVG(CASE WHEN m.pressure_qc <= 2 THEN 1.0 ELSE 0.0 END) as pres_good_ratio
    FROM floats f
    LEFT JOIN profiles p ON f.float_id = p.float_id
    LEFT JOIN measurements m ON p.profile_id = m.profile_id;
    """
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.executescript(views_sql)
            print("[SUCCESS] Database views created successfully")
            return True
            
    except Exception as e:
        print(f"[ERROR] Error creating views: {e}")
        return False

def validate_schema(db_path):
    """Validate the newly created schema"""
    print("[INFO] Validating new database schema...")
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            # Check tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
            tables = [table[0] for table in cursor.fetchall()]
            expected_tables = ['floats', 'profiles', 'measurements', 'spatial_summaries', 
                             'vector_index', 'quality_control_tests', 'quality_control_results']
            
            print("[INFO] Created tables:")
            for table in tables:
                if table == 'sqlite_sequence':
                    continue
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                status = "[OK]" if table in expected_tables else "[INFO]"
                print(f"   {status} {table}: {count} records")
            
            # Check views
            cursor.execute("SELECT name FROM sqlite_master WHERE type='view' ORDER BY name;")
            views = [view[0] for view in cursor.fetchall()]
            print(f"[INFO] Created views ({len(views)}):")
            for view in views:
                print(f"   [OK] {view}")
            
            # Check indexes
            cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND sql IS NOT NULL ORDER BY name;")
            indexes = [idx[0] for idx in cursor.fetchall()]
            print(f"[INFO] Created indexes ({len(indexes)}):")
            for idx in indexes[:5]:  # Show first 5
                print(f"   [OK] {idx}")
            if len(indexes) > 5:
                print(f"   ... and {len(indexes) - 5} more")
            
            print("\n[SUCCESS] Schema validation completed successfully!")
            print(f"[INFO] Database size: {os.path.getsize(db_path) / 1024:.2f} KB (empty schema)")
            
            return True
            
    except Exception as e:
        print(f"[ERROR] Error validating schema: {e}")
        return False

def main():
    """Main migration process"""
    print("=" * 60)
    print("FLOATCHAT DATABASE MIGRATION")
    print("Migrating from fake data to optimal ARGO schema")
    print("=" * 60)
    
    db_path = "floatchat_indian_ocean_enhanced.db"
    
    # Step 1: Examine current database
    if not examine_current_database(db_path):
        return False
    
    # Step 2: Backup current database
    backup_path = backup_current_database(db_path)
    
    # Step 3: Clear existing database
    if not clear_database(db_path):
        return False
    
    # Step 4: Create optimal schema
    if not create_optimal_schema(db_path):
        return False
    
    # Step 5: Create views and functions
    if not create_views_and_functions(db_path):
        return False
    
    # Step 6: Validate schema
    if not validate_schema(db_path):
        return False
    
    print("\n" + "=" * 60)
    print("[SUCCESS] DATABASE MIGRATION COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("[NEXT] Next Steps:")
    print("1. Run real ARGO data ingestion script")
    print("2. Populate vector embeddings for RAG system")
    print("3. Update application to use new schema")
    print("4. Test RAG pipeline with real data")
    if backup_path:
        print(f"5. Old database backed up to: {backup_path}")
    print("=" * 60)
    
    return True

if __name__ == "__main__":
    main()