#!/usr/bin/env python3
"""
Fixed Real ARGO Data Ingestion Script for Indian Ocean
Updated to handle actual argopy data structure
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import asyncio
import logging
from pathlib import Path
import json
import hashlib
from typing import Dict, List, Tuple, Optional
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import required libraries
try:
    import argopy
    from argopy import DataFetcher as ArgoDataFetcher
    logger.info("argopy library imported successfully")
except ImportError:
    logger.error("argopy library not found. Install with: pip install argopy")
    raise

try:
    import xarray as xr
    logger.info("xarray library imported successfully")
except ImportError:
    logger.error("xarray library not found. Install with: pip install xarray")
    raise

try:
    from sentence_transformers import SentenceTransformer
    logger.info("sentence-transformers library imported successfully")
except ImportError:
    logger.warning("sentence-transformers not found. Vector embeddings will be skipped.")

class FixedARGODataIngestion:
    """Fixed class for ARGO data ingestion handling actual argopy data structure"""
    
    def __init__(self, db_path: str = "floatchat_indian_ocean_enhanced.db"):
        self.db_path = db_path
        self.embedding_model = None
        
        # Quality control thresholds
        self.QC_ACCEPTABLE = ['1', '2', 1, 2]  # Good and probably good data
        
        # Initialize embedding model if available
        try:
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Embedding model loaded for RAG integration")
        except Exception as e:
            logger.warning(f"Could not load embedding model: {e}")
    
    def setup_argopy(self) -> bool:
        """Setup argopy configuration for optimal data fetching"""
        try:
            # Set data source to IFREMER ERDDAP for reliability
            argopy.set_options(src='erddap')
            
            # Enable caching for faster repeated queries
            argopy.set_options(cachedir='./argo_cache')
            
            # Set timeout for better server compatibility
            argopy.set_options(api_timeout=60)
            
            logger.info("argopy configuration completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup argopy: {e}")
            return False
    
    def get_indian_ocean_floats(self, max_floats: int = 200) -> List[int]:
        """Get list of known ARGO floats operating in Indian Ocean"""
        logger.info(f"Using predefined Indian Ocean ARGO floats (max: {max_floats})...")
        
        # Known active Indian Ocean ARGO floats
        indian_ocean_float_ids = [
            # Test with some reliable floats first
            2902746, 2902747, 2902748, 2902749, 2902750,
            2902751, 2902752, 2902753, 2902754, 2902755,
            2903395, 2903396, 2903397, 2903398, 2903399,
            5906000, 5906001, 5906002, 5906003, 5906004,
            4903634, 4903635, 4903636, 4903637, 4903638,
        ]
        
        # Limit to requested maximum
        selected_floats = indian_ocean_float_ids[:max_floats]
        
        logger.info(f"Selected {len(selected_floats)} predefined Indian Ocean floats")
        return selected_floats
    
    def fetch_float_data(self, float_id: int) -> Optional[xr.Dataset]:
        """Fetch comprehensive data for a single float"""
        logger.info(f"Fetching data for float {float_id}...")
        
        try:
            fetcher = ArgoDataFetcher()
            
            # Fetch all available data for this float
            float_data = fetcher.float(float_id).load()
            
            if hasattr(float_data, 'data'):
                dataset = float_data.data
                logger.info(f"Float {float_id}: {len(dataset.N_POINTS)} measurements fetched")
                return dataset
            else:
                logger.error(f"No data attribute found for float {float_id}")
                return None
            
        except Exception as e:
            logger.error(f"Error fetching data for float {float_id}: {e}")
            return None
    
    def parse_qc_flag(self, qc_val) -> int:
        """Parse quality control flags from various formats"""
        try:
            if isinstance(qc_val, bytes):
                qc_val = qc_val.decode('utf-8')
            if isinstance(qc_val, np.ndarray):
                qc_val = qc_val.item()
            return int(str(qc_val).strip())
        except:
            return 9  # Missing/unknown
    
    def process_float_data(self, dataset: xr.Dataset, float_id: int) -> Tuple[Dict, List[Dict], List[Dict]]:
        """Process float data and return float metadata, profiles, and measurements"""
        
        # Extract basic information
        n_points = len(dataset.N_POINTS)
        logger.info(f"Processing {n_points} measurements from float {float_id}")
        
        # Get coordinates and basic data
        times = pd.to_datetime(dataset.TIME.values)
        latitudes = dataset.LATITUDE.values
        longitudes = dataset.LONGITUDE.values
        cycle_numbers = dataset.CYCLE_NUMBER.values
        
        # Get measurement data
        pressures = dataset.PRES.values
        temperatures = dataset.TEMP.values if 'TEMP' in dataset.data_vars else np.full(n_points, np.nan)
        salinities = dataset.PSAL.values if 'PSAL' in dataset.data_vars else np.full(n_points, np.nan)
        
        # Get QC flags
        pres_qc = dataset.PRES_QC.values if 'PRES_QC' in dataset.data_vars else np.full(n_points, '1')
        temp_qc = dataset.TEMP_QC.values if 'TEMP_QC' in dataset.data_vars else np.full(n_points, '1')
        sal_qc = dataset.PSAL_QC.values if 'PSAL_QC' in dataset.data_vars else np.full(n_points, '1')
        
        # Extract float metadata
        platform_number = int(dataset.PLATFORM_NUMBER.values[0])
        deployment_date = times.min()
        deployment_lat = float(latitudes[0])
        deployment_lon = float(longitudes[0])
        latest_date = times.max()
        latest_lat = float(latitudes[-1])
        latest_lon = float(longitudes[-1])
        
        # Determine current status
        days_since_last = (datetime.now() - latest_date.to_pydatetime()).days
        if days_since_last < 30:
            status = 'ACTIVE'
        elif days_since_last < 180:
            status = 'INACTIVE'  
        else:
            status = 'DEAD'
        
        # Generate metadata text for embeddings
        metadata_text = f"""
        ARGO Float {float_id} (Platform {platform_number}):
        Deployed at {deployment_lat:.3f}°N, {deployment_lon:.3f}°E on {deployment_date.strftime('%Y-%m-%d')}
        Total measurements: {n_points}, Status: {status}
        Last position: {latest_lat:.3f}°N, {latest_lon:.3f}°E on {latest_date.strftime('%Y-%m-%d')}
        Operating in Indian Ocean region for oceanographic research
        Temperature range: {np.nanmin(temperatures):.2f} to {np.nanmax(temperatures):.2f}°C
        Salinity range: {np.nanmin(salinities):.2f} to {np.nanmax(salinities):.2f} PSU
        Pressure range: {np.nanmin(pressures):.1f} to {np.nanmax(pressures):.1f} dbar
        """.strip()
        
        float_metadata = {
            'float_id': str(float_id),
            'wmo_number': platform_number,
            'platform_type': 'UNKNOWN',  # Not available in this data
            'deployment_date': deployment_date.isoformat(),
            'deployment_latitude': deployment_lat,
            'deployment_longitude': deployment_lon,
            'current_status': status,
            'last_latitude': latest_lat,
            'last_longitude': latest_lon,
            'last_update': latest_date.isoformat(),
            'total_profiles': len(np.unique(cycle_numbers)),
            'metadata_text': metadata_text,
            'program_name': 'INDIAN-OCEAN-ARGO',
            'data_assembly_center': 'argo-erddap'
        }
        
        # Group data by profiles (cycle numbers)
        unique_cycles = np.unique(cycle_numbers[~np.isnan(cycle_numbers)])
        profiles = []
        all_measurements = []
        
        for cycle_num in unique_cycles:
            # Find all measurements for this cycle
            cycle_mask = cycle_numbers == cycle_num
            cycle_indices = np.where(cycle_mask)[0]
            
            if len(cycle_indices) == 0:
                continue
            
            # Profile metadata
            profile_times = times[cycle_mask]
            profile_lats = latitudes[cycle_mask]
            profile_lons = longitudes[cycle_mask]
            profile_pressures = pressures[cycle_mask]
            profile_temps = temperatures[cycle_mask]
            profile_sals = salinities[cycle_mask]
            
            # Use the first valid position for the profile
            valid_pos_mask = ~(np.isnan(profile_lats) | np.isnan(profile_lons))
            if not np.any(valid_pos_mask):
                continue
                
            profile_lat = float(profile_lats[valid_pos_mask][0])
            profile_lon = float(profile_lons[valid_pos_mask][0])
            profile_date = profile_times[valid_pos_mask][0]
            
            # Calculate profile statistics
            valid_pres_mask = ~np.isnan(profile_pressures)
            max_pressure = float(np.nanmax(profile_pressures)) if np.any(valid_pres_mask) else 0.0
            num_levels = int(np.sum(valid_pres_mask))
            
            # Calculate data quality
            cycle_temp_qc = [self.parse_qc_flag(qc) for qc in temp_qc[cycle_mask]]
            cycle_sal_qc = [self.parse_qc_flag(qc) for qc in sal_qc[cycle_mask]]
            
            good_temp = sum(1 for qc in cycle_temp_qc if qc in [1, 2])
            good_sal = sum(1 for qc in cycle_sal_qc if qc in [1, 2])
            total_measurements = len(cycle_temp_qc)
            
            if total_measurements > 0:
                good_ratio = (good_temp + good_sal) / (2 * total_measurements)
                if good_ratio > 0.8:
                    data_quality_flag = 1  # Good
                elif good_ratio > 0.6:
                    data_quality_flag = 2  # Probably good
                else:
                    data_quality_flag = 3  # Questionable
            else:
                data_quality_flag = 9  # No data
            
            # Generate profile summary
            temp_range = f"{np.nanmin(profile_temps):.2f}-{np.nanmax(profile_temps):.2f}°C"
            sal_range = f"{np.nanmin(profile_sals):.2f}-{np.nanmax(profile_sals):.2f} PSU"
            
            profile_summary = f"""
            Profile {int(cycle_num)} from Float {float_id}:
            Location: {profile_lat:.3f}°N, {profile_lon:.3f}°E, Date: {profile_date.strftime('%Y-%m-%d')}
            Depth: 0-{max_pressure:.0f} dbar ({num_levels} levels)
            Temperature: {temp_range}, Salinity: {sal_range}
            Data quality: {good_ratio:.1%} good measurements
            """.strip()
            
            profile_data = {
                'float_id': str(float_id),
                'cycle_number': int(cycle_num),
                'profile_date': profile_date.isoformat(),
                'latitude': profile_lat,
                'longitude': profile_lon,
                'max_pressure': max_pressure,
                'num_levels': num_levels,
                'data_quality_flag': data_quality_flag,
                'data_mode': 'R',  # Assume real-time for ERDDAP data
                'profile_summary': profile_summary,
                'cycle_indices': cycle_indices  # For measurement processing
            }
            
            profiles.append(profile_data)
            
            # Create measurements for this profile
            for i, idx in enumerate(cycle_indices):
                if np.isnan(pressures[idx]):
                    continue
                    
                pressure = float(pressures[idx])
                temperature = float(temperatures[idx]) if not np.isnan(temperatures[idx]) else None
                salinity = float(salinities[idx]) if not np.isnan(salinities[idx]) else None
                depth = pressure * 1.019716  # Basic conversion
                
                # QC flags
                pres_qc_flag = self.parse_qc_flag(pres_qc[idx])
                temp_qc_flag = self.parse_qc_flag(temp_qc[idx])
                sal_qc_flag = self.parse_qc_flag(sal_qc[idx])
                
                # Parameter summary
                param_desc = []
                if temperature is not None:
                    param_desc.append(f"T:{temperature:.2f}°C")
                if salinity is not None:
                    param_desc.append(f"S:{salinity:.2f}PSU")
                
                parameter_summary = f"Depth {depth:.0f}m ({pressure:.1f}dbar): {', '.join(param_desc)}"
                
                measurement_data = {
                    'profile_id': None,  # Will be set after profile insertion
                    'pressure': pressure,
                    'depth': depth,
                    'temperature': temperature,
                    'salinity': salinity,
                    'pressure_qc': pres_qc_flag,
                    'temperature_qc': temp_qc_flag,
                    'salinity_qc': sal_qc_flag,
                    'parameter_summary': parameter_summary,
                    'profile_cycle': int(cycle_num)  # For linking
                }
                
                all_measurements.append(measurement_data)
        
        logger.info(f"Float {float_id}: {len(profiles)} profiles, {len(all_measurements)} measurements")
        return float_metadata, profiles, all_measurements
    
    def generate_embeddings(self, text: str) -> Optional[str]:
        """Generate vector embeddings for RAG system"""
        if not self.embedding_model:
            return None
        
        try:
            embedding = self.embedding_model.encode(text)
            return json.dumps(embedding.tolist())
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None
    
    def insert_float_data(self, float_metadata: Dict) -> bool:
        """Insert float metadata into database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                INSERT OR REPLACE INTO floats (
                    float_id, wmo_number, program_name, platform_type, data_assembly_center,
                    deployment_date, deployment_latitude, deployment_longitude,
                    current_status, last_latitude, last_longitude, last_update,
                    total_profiles, metadata_text
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    float_metadata['float_id'],
                    float_metadata['wmo_number'],
                    float_metadata['program_name'],
                    float_metadata['platform_type'],
                    float_metadata['data_assembly_center'],
                    float_metadata['deployment_date'],
                    float_metadata['deployment_latitude'],
                    float_metadata['deployment_longitude'],
                    float_metadata['current_status'],
                    float_metadata['last_latitude'],
                    float_metadata['last_longitude'],
                    float_metadata['last_update'],
                    float_metadata['total_profiles'],
                    float_metadata['metadata_text']
                ))
                
                # Add to vector index if embedding available
                embedding_json = self.generate_embeddings(float_metadata['metadata_text'])
                if embedding_json:
                    cursor.execute("""
                    INSERT INTO vector_index (
                        source_type, source_id, embedding_type, content_text,
                        topic_category, relevance_score
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        'FLOAT',
                        float_metadata['float_id'],
                        'float_metadata',
                        float_metadata['metadata_text'],
                        'float_info',
                        1.0
                    ))
                
                conn.commit()
                return True
                
        except Exception as e:
            logger.error(f"Error inserting float data: {e}")
            return False
    
    def insert_profile_data(self, profile_data: Dict) -> Optional[int]:
        """Insert profile data and return profile ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                INSERT INTO profiles (
                    float_id, cycle_number, profile_date, latitude, longitude,
                    max_pressure, num_levels, data_quality_flag, data_mode,
                    profile_summary
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    profile_data['float_id'],
                    profile_data['cycle_number'],
                    profile_data['profile_date'],
                    profile_data['latitude'],
                    profile_data['longitude'],
                    profile_data['max_pressure'],
                    profile_data['num_levels'],
                    profile_data['data_quality_flag'],
                    profile_data['data_mode'],
                    profile_data['profile_summary']
                ))
                
                profile_id = cursor.lastrowid
                
                # Add to vector index if embedding available
                embedding_json = self.generate_embeddings(profile_data['profile_summary'])
                if embedding_json:
                    cursor.execute("""
                    INSERT INTO vector_index (
                        source_type, source_id, embedding_type, content_text,
                        topic_category, relevance_score
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        'PROFILE',
                        profile_id,
                        'profile_summary',
                        profile_data['profile_summary'],
                        'profile_info',
                        0.8
                    ))
                
                conn.commit()
                return profile_id
                
        except Exception as e:
            logger.error(f"Error inserting profile data: {e}")
            return None
    
    def insert_measurements_batch(self, measurements: List[Dict]) -> bool:
        """Insert measurement data in batch for performance"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Prepare measurement data
                measurement_tuples = []
                
                for measurement in measurements:
                    measurement_tuples.append((
                        measurement['profile_id'],
                        measurement['pressure'],
                        measurement['depth'],
                        measurement['temperature'],
                        measurement['salinity'],
                        measurement['pressure_qc'],
                        measurement['temperature_qc'],
                        measurement['salinity_qc'],
                        measurement['parameter_summary']
                    ))
                
                # Batch insert measurements
                cursor.executemany("""
                INSERT INTO measurements (
                    profile_id, pressure, depth, temperature, salinity,
                    pressure_qc, temperature_qc, salinity_qc, parameter_summary
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, measurement_tuples)
                
                conn.commit()
                return True
                
        except Exception as e:
            logger.error(f"Error inserting measurements batch: {e}")
            return False
    
    def process_single_float(self, float_id: int) -> bool:
        """Process a single float completely"""
        logger.info(f"Processing float {float_id}...")
        
        # Fetch float data
        dataset = self.fetch_float_data(float_id)
        if dataset is None:
            return False
        
        # Process data
        try:
            float_metadata, profiles, all_measurements = self.process_float_data(dataset, float_id)
        except Exception as e:
            logger.error(f"Error processing float {float_id}: {e}")
            return False
        
        # Insert float metadata
        if not self.insert_float_data(float_metadata):
            logger.error(f"Failed to insert float metadata for {float_id}")
            return False
        
        # Process each profile and its measurements
        total_measurements = 0
        profile_id_map = {}  # Map cycle numbers to database profile IDs
        
        for profile_data in profiles:
            # Insert profile and get database ID
            profile_db_id = self.insert_profile_data(profile_data)
            if profile_db_id is None:
                continue
            
            cycle_num = profile_data['cycle_number']
            profile_id_map[cycle_num] = profile_db_id
        
        # Update measurements with correct profile IDs
        measurements_by_profile = {}
        for measurement in all_measurements:
            cycle_num = measurement['profile_cycle']
            if cycle_num in profile_id_map:
                measurement['profile_id'] = profile_id_map[cycle_num]
                if cycle_num not in measurements_by_profile:
                    measurements_by_profile[cycle_num] = []
                measurements_by_profile[cycle_num].append(measurement)
        
        # Insert measurements by profile
        for cycle_num, measurements in measurements_by_profile.items():
            if self.insert_measurements_batch(measurements):
                total_measurements += len(measurements)
        
        logger.info(f"Float {float_id} processed: {len(profiles)} profiles, {total_measurements} measurements")
        return True
    
    def get_database_statistics(self) -> Dict:
        """Get comprehensive database statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                stats = {}
                
                # Count records in each table
                tables = ['floats', 'profiles', 'measurements', 'spatial_summaries', 'vector_index']
                for table in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    stats[f'{table}_count'] = cursor.fetchone()[0]
                
                # Get data quality statistics - using standard SQL functions
                cursor.execute("""
                SELECT 
                    AVG(CASE WHEN temperature_qc IN (1, 2) THEN 1.0 ELSE 0.0 END) as temp_quality_ratio,
                    AVG(CASE WHEN salinity_qc IN (1, 2) THEN 1.0 ELSE 0.0 END) as sal_quality_ratio,
                    MIN(temperature) as min_temp, MAX(temperature) as max_temp,
                    MIN(salinity) as min_sal, MAX(salinity) as max_sal,
                    MAX(pressure) as max_depth
                FROM measurements
                WHERE temperature IS NOT NULL AND salinity IS NOT NULL
                """)
                quality_stats = cursor.fetchone()
                
                if quality_stats and quality_stats[0] is not None:
                    stats.update({
                        'temperature_quality_ratio': f"{quality_stats[0]:.1%}",
                        'salinity_quality_ratio': f"{quality_stats[1]:.1%}",
                        'temperature_range': f"{quality_stats[2]:.2f} to {quality_stats[3]:.2f}°C",
                        'salinity_range': f"{quality_stats[4]:.2f} to {quality_stats[5]:.2f} PSU",
                        'max_depth': f"{quality_stats[6]:.0f} dbar"
                    })
                
                # Get temporal coverage
                cursor.execute("""
                SELECT MIN(profile_date) as earliest, MAX(profile_date) as latest
                FROM profiles
                """)
                temporal = cursor.fetchone()
                if temporal and temporal[0]:
                    stats['temporal_coverage'] = f"{temporal[0]} to {temporal[1]}"
                
                return stats
                
        except Exception as e:
            logger.error(f"Error getting database statistics: {e}")
            return {}

    async def run_ingestion(self, max_floats: int = 50) -> bool:
        """Run the complete ARGO data ingestion process"""
        logger.info("Starting ARGO data ingestion process...")
        start_time = time.time()
        
        # Setup argopy
        if not self.setup_argopy():
            return False
        
        # Get Indian Ocean floats
        float_ids = self.get_indian_ocean_floats(max_floats)
        if not float_ids:
            logger.error("No floats found in Indian Ocean region")
            return False
        
        # Process each float
        successful_floats = 0
        failed_floats = 0
        
        for i, float_id in enumerate(float_ids, 1):
            logger.info(f"Processing float {i}/{len(float_ids)}: {float_id}")
            
            try:
                if self.process_single_float(float_id):
                    successful_floats += 1
                else:
                    failed_floats += 1
                    
                # Add small delay to avoid overwhelming servers
                await asyncio.sleep(2)
                    
            except Exception as e:
                logger.error(f"Failed to process float {float_id}: {e}")
                failed_floats += 1
        
        # Get final statistics
        stats = self.get_database_statistics()
        
        elapsed_time = time.time() - start_time
        
        # Log final results
        logger.info("=" * 60)
        logger.info("ARGO DATA INGESTION COMPLETED")
        logger.info("=" * 60)
        logger.info(f"Processed: {successful_floats} floats successfully, {failed_floats} failed")
        logger.info(f"Database records:")
        for key, value in stats.items():
            logger.info(f"  {key}: {value}")
        logger.info(f"Total processing time: {elapsed_time:.1f} seconds")
        logger.info("=" * 60)
        
        return successful_floats > 0

def main():
    """Main execution function"""
    print("Fixed ARGO Data Ingestion for FloatChat RAG System")
    print("=" * 50)
    
    # Configuration
    MAX_FLOATS = 3  # Start with very small number for testing
    DB_PATH = "floatchat_indian_ocean_enhanced.db"
    
    # Create ingestion instance
    ingestion = FixedARGODataIngestion(DB_PATH)
    
    # Run ingestion
    try:
        result = asyncio.run(ingestion.run_ingestion(MAX_FLOATS))
        if result:
            print("\n[SUCCESS] ARGO data ingestion completed successfully!")
            print("The database now contains real Indian Ocean ARGO data.")
            print("You can now run the RAG system with authentic oceanographic data.")
        else:
            print("\n[ERROR] ARGO data ingestion failed.")
            print("Please check the logs and try again.")
            
    except Exception as e:
        print(f"\n[ERROR] Ingestion failed with exception: {e}")
        logger.exception("Full exception details:")

if __name__ == "__main__":
    main()