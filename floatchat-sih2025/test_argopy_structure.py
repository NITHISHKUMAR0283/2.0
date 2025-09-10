#!/usr/bin/env python3
"""
Test script to examine argopy data structure
"""

import argopy
from argopy import DataFetcher as ArgoDataFetcher
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_single_float():
    """Test fetching a single float to understand data structure"""
    
    try:
        # Setup argopy
        argopy.set_options(src='erddap')
        argopy.set_options(cachedir='./argo_cache')
        
        # Test with one float
        test_float_id = 2902746
        logger.info(f"Testing float {test_float_id}")
        
        fetcher = ArgoDataFetcher()
        float_data = fetcher.float(test_float_id).load()
        
        logger.info(f"Data type: {type(float_data)}")
        logger.info(f"Has .data attribute: {hasattr(float_data, 'data')}")
        
        if hasattr(float_data, 'data'):
            dataset = float_data.data
            logger.info(f"Dataset type: {type(dataset)}")
            logger.info(f"Dataset dimensions: {dataset.dims}")
            logger.info(f"Dataset coordinates: {list(dataset.coords.keys())}")
            logger.info(f"Dataset data variables: {list(dataset.data_vars.keys())}")
            
            # Check for profile dimension
            if 'N_PROF' in dataset.dims:
                logger.info(f"Found N_PROF dimension with size: {dataset.dims['N_PROF']}")
            else:
                logger.info("N_PROF dimension not found")
                logger.info(f"Available dimensions: {list(dataset.dims.keys())}")
                
            # Check for common ARGO variables
            argo_vars = ['PLATFORM_NUMBER', 'LATITUDE', 'LONGITUDE', 'JULD', 'PRES', 'TEMP', 'PSAL']
            for var in argo_vars:
                if var in dataset.data_vars:
                    logger.info(f"Found variable {var} with shape: {dataset[var].shape}")
                else:
                    logger.info(f"Variable {var} not found")
            
            # Try to get some sample data
            if 'LATITUDE' in dataset.data_vars:
                lats = dataset['LATITUDE'].values
                logger.info(f"Sample latitudes: {lats[:5] if len(lats) > 5 else lats}")
                
            if 'PRES' in dataset.data_vars:
                pres_shape = dataset['PRES'].shape
                logger.info(f"Pressure data shape: {pres_shape}")
                
                # Get first profile's pressure data
                if len(pres_shape) >= 2:
                    first_profile_pres = dataset['PRES'].values[0, :]
                    valid_pres = first_profile_pres[~np.isnan(first_profile_pres)]
                    logger.info(f"First profile valid pressure levels: {len(valid_pres)}")
                
        return True
        
    except Exception as e:
        logger.error(f"Error testing float: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Testing argopy data structure...")
    print("=" * 40)
    
    import numpy as np
    
    success = test_single_float()
    if success:
        print("\n[SUCCESS] Data structure analysis completed")
    else:
        print("\n[ERROR] Failed to analyze data structure")