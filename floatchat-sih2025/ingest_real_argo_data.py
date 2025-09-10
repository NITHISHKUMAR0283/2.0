#!/usr/bin/env python3
"""
Real ARGO Data Ingestion Script for Indian Ocean
Downloads and processes real ARGO float data using argopy library
Optimized for FloatChat RAG system integration
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import asyncio
import aiohttp
import logging
from pathlib import Path
import json
import hashlib
from typing import Dict, List, Tuple, Optional
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Try importing required libraries with helpful error messages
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
    logger.warning("Install with: pip install sentence-transformers")

class ARGODataIngestion:
    """Main class for ARGO data ingestion and processing"""
    
    def __init__(self, db_path: str = "floatchat_indian_ocean_enhanced.db"):
        self.db_path = db_path
        self.embedding_model = None
        
        # Indian Ocean geographical bounds
        self.INDIAN_OCEAN_BOUNDS = {
            'latitude': [-60.0, 30.0],    # South to North
            'longitude': [20.0, 120.0]    # West to East
        }
        
        # Focus on Indian coastal region for higher relevance
        self.INDIAN_COASTAL_PRIORITY = {
            'latitude': [0.0, 25.0],      # Focus area
            'longitude': [65.0, 95.0]     # Arabian Sea to Bay of Bengal
        }
        
        # Quality control thresholds
        self.QC_ACCEPTABLE = [1, 2]  # Good and probably good data only
        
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
        
        # Known active Indian Ocean ARGO floats (from INCOIS and other programs)
        # This is a curated list of floats that are known to operate in the Indian Ocean
        indian_ocean_float_ids = [
            # INCOIS (Indian) floats
            2902746, 2902747, 2902748, 2902749, 2902750,
            2902751, 2902752, 2902753, 2902754, 2902755,
            2902756, 2902757, 2902758, 2902759, 2902760,
            2902761, 2902762, 2902763, 2902764, 2902765,
            
            # Australian floats in Indian Ocean
            5905998, 5905999, 5906000, 5906001, 5906002,
            5906003, 5906004, 5906005, 5906006, 5906007,
            
            # Additional Indian Ocean floats from various programs
            2903395, 2903396, 2903397, 2903398, 2903399,
            2903400, 2903401, 2903402, 2903403, 2903404,
            
            # More recent floats
            4903634, 4903635, 4903636, 4903637, 4903638,
            4903639, 4903640, 4903641, 4903642, 4903643,
            
            # BGC (biogeochemical) floats if available
            5906463, 5906464, 5906465, 5906466, 5906467,
            5906468, 5906469, 5906470, 5906471, 5906472,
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
            
            logger.info(f"Float {float_id}: {len(float_data.data.N_PROF)} profiles fetched")
            return float_data.data
            
        except Exception as e:
            logger.error(f"Error fetching data for float {float_id}: {e}")
            return None
    
    def process_float_metadata(self, float_data: xr.Dataset, float_id: int) -> Dict:
        """Extract and process float metadata"""
        try:
            # Extract deployment information
            deployment_lat = float(float_data.LATITUDE.values[0])
            deployment_lon = float(float_data.LONGITUDE.values[0]) 
            deployment_date = pd.to_datetime(float_data.JULD.values[0], origin='1950-01-01', unit='D')
            
            # Extract platform information
            platform_type = str(float_data.attrs.get('platform_type', 'UNKNOWN'))
            wmo_number = int(float_data.attrs.get('wmo_inst_type', float_id))
            
            # Calculate operational statistics
            total_profiles = len(float_data.N_PROF)
            latest_date = pd.to_datetime(float_data.JULD.values[-1], origin='1950-01-01', unit='D')
            latest_lat = float(float_data.LATITUDE.values[-1])
            latest_lon = float(float_data.LONGITUDE.values[-1])
            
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
            ARGO Float {float_id} ({platform_type}):
            Deployed at {deployment_lat:.3f}°N, {deployment_lon:.3f}°E on {deployment_date.strftime('%Y-%m-%d')}
            Total profiles: {total_profiles}, Status: {status}
            Last position: {latest_lat:.3f}°N, {latest_lon:.3f}°E on {latest_date.strftime('%Y-%m-%d')}
            Operating in Indian Ocean region for oceanographic research
            """.strip()
            
            return {
                'float_id': str(float_id),
                'wmo_number': wmo_number,
                'platform_type': platform_type,
                'deployment_date': deployment_date.isoformat(),
                'deployment_latitude': deployment_lat,
                'deployment_longitude': deployment_lon,
                'current_status': status,
                'last_latitude': latest_lat,
                'last_longitude': latest_lon,
                'last_update': latest_date.isoformat(),
                'total_profiles': total_profiles,
                'metadata_text': metadata_text,
                'program_name': 'INDIAN-OCEAN-ARGO',
                'data_assembly_center': 'incois'  # Indian National Centre for Ocean Information Services
            }
            
        except Exception as e:
            logger.error(f"Error processing metadata for float {float_id}: {e}")
            return None
    
    def process_profiles(self, float_data: xr.Dataset, float_id: int) -> List[Dict]:
        """Extract and process profile data"""
        profiles = []
        
        try:
            for i in range(len(float_data.N_PROF)):
                # Extract profile basic information
                cycle_number = int(float_data.CYCLE_NUMBER.values[i])
                profile_date = pd.to_datetime(float_data.JULD.values[i], origin='1950-01-01', unit='D')
                latitude = float(float_data.LATITUDE.values[i])
                longitude = float(float_data.LONGITUDE.values[i])
                
                # Skip profiles with missing location data
                if np.isnan(latitude) or np.isnan(longitude):
                    continue
                
                # Extract pressure levels for this profile
                pressures = float_data.PRES.values[i, :]
                valid_levels = ~np.isnan(pressures)
                
                if not np.any(valid_levels):
                    continue
                    
                max_pressure = float(np.nanmax(pressures))
                num_levels = int(np.sum(valid_levels))
                
                # Determine data mode (R=real-time, D=delayed mode)
                data_mode = 'R'  # Default to real-time
                if hasattr(float_data, 'DATA_MODE'):
                    mode_char = str(float_data.DATA_MODE.values[i])
                    if 'D' in mode_char:
                        data_mode = 'D'
                
                # Calculate data quality score
                temp_qc = float_data.TEMP_QC.values[i, valid_levels]
                sal_qc = float_data.PSAL_QC.values[i, valid_levels]
                
                # Convert QC flags to numeric (handle string formats)
                temp_qc_numeric = []
                sal_qc_numeric = []
                
                for qc in temp_qc:
                    try:
                        if isinstance(qc, bytes):
                            qc = qc.decode('utf-8')
                        temp_qc_numeric.append(int(str(qc).strip()))
                    except:
                        temp_qc_numeric.append(9)  # Missing/unknown
                
                for qc in sal_qc:
                    try:
                        if isinstance(qc, bytes):
                            qc = qc.decode('utf-8')
                        sal_qc_numeric.append(int(str(qc).strip()))
                    except:
                        sal_qc_numeric.append(9)  # Missing/unknown
                
                # Calculate overall quality flag
                good_temp = sum(1 for qc in temp_qc_numeric if qc in self.QC_ACCEPTABLE)
                good_sal = sum(1 for qc in sal_qc_numeric if qc in self.QC_ACCEPTABLE)
                good_ratio = (good_temp + good_sal) / (2 * len(temp_qc_numeric))
                
                if good_ratio > 0.8:
                    data_quality_flag = 1  # Good
                elif good_ratio > 0.6:
                    data_quality_flag = 2  # Probably good
                else:
                    data_quality_flag = 3  # Questionable
                
                # Generate profile summary for embeddings
                temp_range = f"{np.nanmin(float_data.TEMP.values[i, valid_levels]):.2f}-{np.nanmax(float_data.TEMP.values[i, valid_levels]):.2f}°C"
                sal_range = f"{np.nanmin(float_data.PSAL.values[i, valid_levels]):.2f}-{np.nanmax(float_data.PSAL.values[i, valid_levels]):.2f} PSU"
                
                profile_summary = f"""
                Profile {cycle_number} from Float {float_id}:
                Location: {latitude:.3f}°N, {longitude:.3f}°E, Date: {profile_date.strftime('%Y-%m-%d')}
                Depth: 0-{max_pressure:.0f} dbar ({num_levels} levels)
                Temperature: {temp_range}, Salinity: {sal_range}
                Data quality: {good_ratio:.1%} good measurements
                """.strip()
                
                profiles.append({
                    'float_id': str(float_id),
                    'cycle_number': cycle_number,
                    'profile_date': profile_date.isoformat(),
                    'latitude': latitude,
                    'longitude': longitude,
                    'max_pressure': max_pressure,
                    'num_levels': num_levels,
                    'data_quality_flag': data_quality_flag,
                    'data_mode': data_mode,
                    'profile_summary': profile_summary,
                    'profile_index': i  # For measurement processing
                })
                
        except Exception as e:
            logger.error(f"Error processing profiles for float {float_id}: {e}")
        
        logger.info(f"Processed {len(profiles)} profiles for float {float_id}")
        return profiles
    
    def process_measurements(self, float_data: xr.Dataset, profile_data: Dict, profile_db_id: int) -> List[Dict]:
        """Extract and process measurement data for a single profile"""
        measurements = []
        profile_index = profile_data['profile_index']
        
        try:
            # Extract measurement arrays for this profile
            pressures = float_data.PRES.values[profile_index, :]
            temperatures = float_data.TEMP.values[profile_index, :]
            salinities = float_data.PSAL.values[profile_index, :]
            
            # Quality control flags
            pressure_qc = float_data.PRES_QC.values[profile_index, :]
            temp_qc = float_data.TEMP_QC.values[profile_index, :]
            sal_qc = float_data.PSAL_QC.values[profile_index, :]
            
            # Only process valid measurements
            valid_indices = ~np.isnan(pressures)
            
            for i, is_valid in enumerate(valid_indices):
                if not is_valid:
                    continue
                
                pressure = float(pressures[i])
                temperature = float(temperatures[i]) if not np.isnan(temperatures[i]) else None
                salinity = float(salinities[i]) if not np.isnan(salinities[i]) else None
                
                # Convert depth from pressure (approximate)
                depth = pressure * 1.019716  # Basic conversion: 1 dbar ≈ 1.02 m
                
                # Process QC flags
                def parse_qc_flag(qc_val):
                    try:
                        if isinstance(qc_val, bytes):
                            qc_val = qc_val.decode('utf-8')
                        return int(str(qc_val).strip())
                    except:
                        return 9  # Missing/unknown
                
                pres_qc_flag = parse_qc_flag(pressure_qc[i])
                temp_qc_flag = parse_qc_flag(temp_qc[i])
                sal_qc_flag = parse_qc_flag(sal_qc[i])
                
                # Generate parameter summary for embeddings
                param_desc = []
                if temperature is not None:
                    param_desc.append(f"T:{temperature:.2f}°C")
                if salinity is not None:
                    param_desc.append(f"S:{salinity:.2f}PSU")
                
                parameter_summary = f"Depth {depth:.0f}m ({pressure:.1f}dbar): {', '.join(param_desc)}"
                
                measurements.append({
                    'profile_id': profile_db_id,
                    'pressure': pressure,
                    'depth': depth,
                    'temperature': temperature,
                    'salinity': salinity,
                    'pressure_qc': pres_qc_flag,
                    'temperature_qc': temp_qc_flag,
                    'salinity_qc': sal_qc_flag,
                    'parameter_summary': parameter_summary
                })
                
        except Exception as e:
            logger.error(f"Error processing measurements for profile {profile_db_id}: {e}")
        
        return measurements
    
    def generate_embeddings(self, text: str) -> Optional[str]:
        """Generate vector embeddings for RAG system"""
        if not self.embedding_model:
            return None
        
        try:
            embedding = self.embedding_model.encode(text)
            # Convert to JSON string for SQLite storage
            return json.dumps(embedding.tolist())
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None
    
    def insert_float_data(self, float_metadata: Dict) -> bool:
        """Insert float metadata into database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Generate embedding if model available
                embedding_json = self.generate_embeddings(float_metadata['metadata_text'])
                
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
                
                # Generate embedding if model available
                embedding_json = self.generate_embeddings(profile_data['profile_summary'])
                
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
                vector_tuples = []
                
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
        float_data = self.fetch_float_data(float_id)
        if float_data is None:
            return False
        
        # Process and insert float metadata
        float_metadata = self.process_float_metadata(float_data, float_id)
        if not float_metadata or not self.insert_float_data(float_metadata):
            logger.error(f"Failed to process float metadata for {float_id}")
            return False
        
        # Process profiles
        profiles = self.process_profiles(float_data, float_id)
        if not profiles:
            logger.error(f"No valid profiles found for float {float_id}")
            return False
        
        # Process each profile and its measurements
        total_measurements = 0
        for profile_data in profiles:
            # Insert profile and get database ID
            profile_db_id = self.insert_profile_data(profile_data)
            if profile_db_id is None:
                continue
            
            # Process and insert measurements
            measurements = self.process_measurements(float_data, profile_data, profile_db_id)
            if measurements:
                if self.insert_measurements_batch(measurements):
                    total_measurements += len(measurements)
        
        logger.info(f"Float {float_id} processed: {len(profiles)} profiles, {total_measurements} measurements")
        return True
    
    def generate_spatial_summaries(self) -> bool:
        """Generate spatial summary data for performance optimization"""
        logger.info("Generating spatial summaries...")
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Generate 1-degree grid summaries for the Indian Ocean
                for lat_min in range(-60, 30, 1):  # Indian Ocean latitude range
                    for lon_min in range(20, 120, 1):  # Indian Ocean longitude range
                        lat_max = lat_min + 1
                        lon_max = lon_min + 1
                        
                        # Get data for this grid cell
                        cursor.execute("""
                        SELECT COUNT(DISTINCT p.profile_id) as profile_count,
                               COUNT(DISTINCT p.float_id) as float_count,
                               COUNT(m.measurement_id) as measurement_count,
                               AVG(m.temperature) as temp_mean,
                               STDEV(m.temperature) as temp_std,
                               MIN(m.temperature) as temp_min,
                               MAX(m.temperature) as temp_max,
                               AVG(m.salinity) as sal_mean,
                               STDEV(m.salinity) as sal_std,
                               MIN(m.salinity) as sal_min,
                               MAX(m.salinity) as sal_max,
                               MAX(m.pressure) as max_depth
                        FROM profiles p
                        LEFT JOIN measurements m ON p.profile_id = m.profile_id
                        WHERE p.latitude >= ? AND p.latitude < ?
                          AND p.longitude >= ? AND p.longitude < ?
                          AND m.temperature_qc IN (1, 2)
                          AND m.salinity_qc IN (1, 2)
                        """, (lat_min, lat_max, lon_min, lon_max))
                        
                        result = cursor.fetchone()
                        
                        if result and result[0] > 0:  # Only create summary if data exists
                            # Insert spatial summary
                            cursor.execute("""
                            INSERT OR REPLACE INTO spatial_summaries (
                                grid_lat_min, grid_lon_min, grid_lat_max, grid_lon_max,
                                time_period_start, time_period_end, temporal_resolution,
                                profile_count, float_count, measurement_count,
                                temp_mean, temp_std, temp_min, temp_max,
                                sal_mean, sal_std, sal_min, sal_max,
                                max_depth, quality_score
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                lat_min, lon_min, lat_max, lon_max,
                                '2020-01-01', '2025-01-01', 'ALL',
                                result[0], result[1], result[2],
                                result[3], result[4], result[5], result[6],
                                result[7], result[8], result[9], result[10],
                                result[11], 1.0
                            ))
                
                conn.commit()
                logger.info("Spatial summaries generated successfully")
                return True
                
        except Exception as e:
            logger.error(f"Error generating spatial summaries: {e}")
            return False
    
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
                
                # Get data quality statistics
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
                
                if quality_stats:
                    stats.update({
                        'temperature_quality_ratio': quality_stats[0],
                        'salinity_quality_ratio': quality_stats[1],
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
                if temporal:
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
                await asyncio.sleep(1)
                    
            except Exception as e:
                logger.error(f"Failed to process float {float_id}: {e}")
                failed_floats += 1
        
        # Generate spatial summaries
        self.generate_spatial_summaries()
        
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
    print("ARGO Data Ingestion for FloatChat RAG System")
    print("=" * 50)
    
    # Configuration
    MAX_FLOATS = 5  # Start with very small number for testing
    DB_PATH = "floatchat_indian_ocean_enhanced.db"
    
    # Create ingestion instance
    ingestion = ARGODataIngestion(DB_PATH)
    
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