#!/usr/bin/env python3
"""
Data visualization tools for FloatChat oceanographic data.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import sqlite3
import os
from typing import Dict, List, Optional, Any, Tuple
import streamlit as st
from datetime import datetime
import io
import json

class OceanographicVisualizer:
    """Create visualizations for oceanographic data."""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or self._find_database()
        
    def _find_database(self) -> str:
        """Find the database file."""
        potential_paths = [
            "floatchat_indian_ocean_enhanced.db",
            os.path.join(os.getcwd(), "floatchat_indian_ocean_enhanced.db")
        ]
        
        for path in potential_paths:
            if os.path.exists(path):
                return path
        
        return potential_paths[0]  # Default
    
    def get_connection(self):
        """Get database connection."""
        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"Database not found: {self.db_path}")
        
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def query_to_dataframe(self, query: str, params: Optional[List] = None) -> pd.DataFrame:
        """Execute query and return as DataFrame."""
        try:
            conn = self.get_connection()
            df = pd.read_sql_query(query, conn, params=params or [])
            conn.close()
            return df
        except Exception as e:
            st.error(f"Database query failed: {e}")
            return pd.DataFrame()
    
    def create_temperature_depth_profile(self, limit: int = 1000) -> go.Figure:
        """Create temperature vs depth profile."""
        query = """
        SELECT depth_m, temperature_c, salinity_psu, measurement_date
        FROM measurements 
        WHERE temperature_c IS NOT NULL AND depth_m IS NOT NULL
        ORDER BY depth_m
        LIMIT ?
        """
        
        df = self.query_to_dataframe(query, [limit])
        
        if df.empty:
            return go.Figure().add_annotation(text="No temperature data available")
        
        fig = px.scatter(
            df, 
            x='temperature_c', 
            y='depth_m',
            color='salinity_psu',
            title=f'Temperature vs Depth Profile ({len(df)} measurements)',
            labels={
                'temperature_c': 'Temperature (°C)',
                'depth_m': 'Depth (m)',
                'salinity_psu': 'Salinity (PSU)'
            },
            hover_data=['measurement_date']
        )
        
        # Invert y-axis (depth increases downward)
        fig.update_layout(yaxis=dict(autorange='reversed'))
        
        return fig
    
    def create_spatial_distribution_map(self, limit: int = 5000) -> go.Figure:
        """Create map showing spatial distribution of measurements."""
        query = """
        SELECT p.latitude, p.longitude, 
               COUNT(m.id) as measurement_count,
               AVG(m.temperature_c) as avg_temperature,
               AVG(m.salinity_psu) as avg_salinity,
               MAX(m.depth_m) as max_depth
        FROM profiles p
        JOIN measurements m ON p.id = m.profile_id
        WHERE p.latitude IS NOT NULL AND p.longitude IS NOT NULL
        GROUP BY p.latitude, p.longitude
        LIMIT ?
        """
        
        df = self.query_to_dataframe(query, [limit])
        
        if df.empty:
            return go.Figure().add_annotation(text="No spatial data available")
        
        fig = px.scatter_mapbox(
            df,
            lat='latitude',
            lon='longitude',
            size='measurement_count',
            color='avg_temperature',
            hover_name='measurement_count',
            hover_data={
                'avg_temperature': ':.1f',
                'avg_salinity': ':.1f', 
                'max_depth': ':.0f'
            },
            title=f'Measurement Locations ({len(df)} locations)',
            mapbox_style='open-street-map',
            zoom=3,
            center={"lat": 10, "lon": 70}  # Indian Ocean focus
        )
        
        fig.update_layout(height=600)
        
        return fig
    
    def create_time_series_chart(self, parameter: str = 'temperature_c', limit: int = 2000) -> go.Figure:
        """Create time series chart for a parameter."""
        query = f"""
        SELECT p.measurement_date, m.{parameter}, m.depth_m, p.latitude, p.longitude
        FROM measurements m
        JOIN profiles p ON m.profile_id = p.id
        WHERE m.{parameter} IS NOT NULL AND p.measurement_date IS NOT NULL
        ORDER BY p.measurement_date
        LIMIT ?
        """
        
        df = self.query_to_dataframe(query, [limit])
        
        if df.empty:
            return go.Figure().add_annotation(text=f"No {parameter} data available")
        
        # Convert date string to datetime if needed
        df['measurement_date'] = pd.to_datetime(df['measurement_date'])
        
        fig = px.scatter(
            df,
            x='measurement_date',
            y=parameter,
            color='depth_m',
            title=f'{parameter.title()} Over Time ({len(df)} measurements)',
            labels={
                parameter: parameter.replace('_', ' ').title(),
                'measurement_date': 'Date',
                'depth_m': 'Depth (m)'
            }
        )
        
        return fig
    
    def create_parameter_correlation_matrix(self) -> go.Figure:
        """Create correlation matrix of oceanographic parameters."""
        query = """
        SELECT temperature_c, salinity_psu, pressure_db, depth_m, oxygen_ml_l
        FROM measurements
        WHERE temperature_c IS NOT NULL 
        AND salinity_psu IS NOT NULL 
        AND pressure_db IS NOT NULL
        LIMIT 5000
        """
        
        df = self.query_to_dataframe(query)
        
        if df.empty:
            return go.Figure().add_annotation(text="No correlation data available")
        
        # Calculate correlation matrix
        corr_matrix = df.corr()
        
        fig = px.imshow(
            corr_matrix,
            title='Oceanographic Parameter Correlations',
            color_continuous_scale='RdBu',
            aspect='auto'
        )
        
        return fig
    
    def create_depth_distribution_histogram(self) -> go.Figure:
        """Create histogram of depth distribution."""
        query = """
        SELECT depth_m
        FROM measurements
        WHERE depth_m IS NOT NULL
        """
        
        df = self.query_to_dataframe(query)
        
        if df.empty:
            return go.Figure().add_annotation(text="No depth data available")
        
        fig = px.histogram(
            df,
            x='depth_m',
            nbins=50,
            title=f'Depth Distribution ({len(df)} measurements)',
            labels={'depth_m': 'Depth (m)', 'count': 'Number of Measurements'}
        )
        
        return fig
    
    def create_seasonal_analysis(self, parameter: str = 'temperature_c') -> go.Figure:
        """Create seasonal analysis chart."""
        query = f"""
        SELECT p.measurement_date, m.{parameter},
               CASE 
                   WHEN strftime('%m', p.measurement_date) IN ('12', '01', '02') THEN 'Winter'
                   WHEN strftime('%m', p.measurement_date) IN ('03', '04', '05') THEN 'Spring'
                   WHEN strftime('%m', p.measurement_date) IN ('06', '07', '08') THEN 'Summer'
                   WHEN strftime('%m', p.measurement_date) IN ('09', '10', '11') THEN 'Autumn'
               END as season
        FROM measurements m
        JOIN profiles p ON m.profile_id = p.id
        WHERE m.{parameter} IS NOT NULL AND p.measurement_date IS NOT NULL
        LIMIT 3000
        """
        
        df = self.query_to_dataframe(query)
        
        if df.empty:
            return go.Figure().add_annotation(text=f"No seasonal {parameter} data available")
        
        fig = px.box(
            df,
            x='season',
            y=parameter,
            title=f'Seasonal {parameter.title()} Distribution',
            labels={parameter: parameter.replace('_', ' ').title()}
        )
        
        return fig
    
    def export_data_to_csv(self, query: str, filename: str, params: Optional[List] = None) -> str:
        """Export query results to CSV."""
        try:
            df = self.query_to_dataframe(query, params)
            
            if df.empty:
                return "No data to export"
            
            # Create CSV in memory
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue()
            
            return csv_data
            
        except Exception as e:
            return f"Export failed: {str(e)}"
    
    def export_data_to_json(self, query: str, filename: str, params: Optional[List] = None) -> str:
        """Export query results to JSON."""
        try:
            df = self.query_to_dataframe(query, params)
            
            if df.empty:
                return "No data to export"
            
            # Convert to JSON
            json_data = df.to_json(orient='records', date_format='iso', indent=2)
            
            return json_data
            
        except Exception as e:
            return f"Export failed: {str(e)}"
    
    def get_data_summary(self) -> Dict[str, Any]:
        """Get comprehensive data summary."""
        try:
            conn = self.get_connection()
            
            summary = {}
            
            # Basic counts
            cursor = conn.cursor()
            
            # Table counts
            for table in ['measurements', 'profiles', 'floats']:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                summary[f"{table}_count"] = cursor.fetchone()[0]
            
            # Parameter availability
            params = ['temperature_c', 'salinity_psu', 'pressure_db', 'depth_m', 'oxygen_ml_l']
            for param in params:
                cursor.execute(f"SELECT COUNT(*) FROM measurements WHERE {param} IS NOT NULL")
                summary[f"{param}_available"] = cursor.fetchone()[0]
            
            # Depth range
            cursor.execute("SELECT MIN(depth_m), MAX(depth_m) FROM measurements WHERE depth_m IS NOT NULL")
            result = cursor.fetchone()
            summary['depth_range'] = {'min': result[0], 'max': result[1]}
            
            # Date range
            cursor.execute("SELECT MIN(measurement_date), MAX(measurement_date) FROM profiles WHERE measurement_date IS NOT NULL")
            result = cursor.fetchone()
            summary['date_range'] = {'start': result[0], 'end': result[1]}
            
            # Spatial coverage
            cursor.execute("SELECT MIN(latitude), MAX(latitude), MIN(longitude), MAX(longitude) FROM profiles WHERE latitude IS NOT NULL AND longitude IS NOT NULL")
            result = cursor.fetchone()
            summary['spatial_coverage'] = {
                'lat_range': [result[0], result[1]],
                'lon_range': [result[2], result[3]]
            }
            
            conn.close()
            return summary
            
        except Exception as e:
            return {"error": str(e)}

def create_dashboard_charts(visualizer: OceanographicVisualizer) -> Dict[str, go.Figure]:
    """Create a set of dashboard charts."""
    charts = {}
    
    with st.spinner("Generating visualizations..."):
        try:
            # Temperature-Depth Profile
            charts['temp_depth'] = visualizer.create_temperature_depth_profile(1000)
            
            # Spatial Map
            charts['spatial_map'] = visualizer.create_spatial_distribution_map(2000)
            
            # Time Series
            charts['time_series'] = visualizer.create_time_series_chart('temperature_c', 1500)
            
            # Depth Distribution
            charts['depth_hist'] = visualizer.create_depth_distribution_histogram()
            
            # Seasonal Analysis
            charts['seasonal'] = visualizer.create_seasonal_analysis('temperature_c')
            
        except Exception as e:
            st.error(f"Error creating charts: {e}")
    
    return charts

def test_visualization():
    """Test visualization tools."""
    print("Testing Oceanographic Visualizations")
    print("=" * 40)
    
    viz = OceanographicVisualizer()
    
    # Test data summary
    summary = viz.get_data_summary()
    print(f"Data Summary: {json.dumps(summary, indent=2, default=str)}")
    
    # Test simple query
    df = viz.query_to_dataframe("SELECT COUNT(*) as total FROM measurements")
    print(f"Total measurements: {df.iloc[0]['total']}")
    
    print("Visualization tools ready!")

if __name__ == "__main__":
    test_visualization()