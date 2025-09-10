
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

@dataclass
class ParsedQuery:
    intent: str
    parameters: List[str] = field(default_factory=list)
    locations: List[str] = field(default_factory=list)
    time_range: Dict[str, Any] = field(default_factory=dict)
    constraints: Dict[str, Any] = field(default_factory=dict)
    original_query: str = ""

class QueryParser:
    def __init__(self):
        self.parameter_map = {
            "temperature": "temperature",
            "salinity": "salinity",
            "pressure": "pressure",
            "temp": "temperature",
            "salt": "salinity",
            "oxygen": "oxygen",
            "o2": "oxygen",
            "bgc": "bgc_parameters", # A special case for multiple params
        }
        self.location_synonyms = {
            "arabian sea": "Arabian Sea",
            "bay of bengal": "Bay of Bengal",
            "indian ocean": "Indian Ocean",
            "equator": "Equator",
            "near the coast": "Coastal",
        }
        self.intent_keywords = {
            "show": "data_retrieval",
            "find": "data_retrieval",
            "get": "data_retrieval",
            "list": "data_retrieval",
            "what is": "data_retrieval",
            "compare": "comparison",
            "contrast": "comparison",
            "analyze": "analysis",
            "trend": "analysis",
            "average": "aggregation",
            "mean": "aggregation",
            "max": "aggregation",
            "min": "aggregation",
        }

    def parse(self, query: str) -> ParsedQuery:
        parsed = ParsedQuery(original_query=query)
        query_lower = query.lower()

        parsed.intent = self._extract_intent(query_lower)
        parsed.parameters = self._extract_parameters(query_lower)
        parsed.locations = self._extract_locations(query_lower)
        parsed.time_range = self._extract_time_range(query_lower)
        parsed.constraints = self._extract_constraints(query_lower)

        # If no parameters are found, default to all
        if not parsed.parameters:
            parsed.parameters = ['*']

        return parsed

    def _extract_intent(self, query: str) -> str:
        for keyword, intent in self.intent_keywords.items():
            if keyword in query:
                return intent
        return "data_retrieval" # Default to data retrieval

    def _extract_parameters(self, query: str) -> List[str]:
        params = []
        for token, param in self.parameter_map.items():
            if token in query:
                params.append(param)
        return list(set(params))

    def _extract_locations(self, query: str) -> List[str]:
        locations = []
        for token, loc in self.location_synonyms.items():
            if token in query:
                locations.append(loc)
        
        # Regex for coordinate pairs
        coord_pattern = r'(\d+\.?\d*\s?[NnSs],?\s*\d+\.?\d*\s?[EeWw])'
        coords = re.findall(coord_pattern, query)
        if coords:
            locations.extend(coords)
            
        return list(set(locations))

    def _extract_time_range(self, query: str) -> Dict[str, Any]:
        time_range = {}
        
        # Regex for years
        year_match = re.search(r'in the year (\d{4})', query)
        if year_match:
            year = int(year_match.group(1))
            time_range['start_date'] = f'{year}-01-01'
            time_range['end_date'] = f'{year}-12-31'
            return time_range

        # Regex for "last X days/months/years"
        last_match = re.search(r'last (\d+) (day|month|year)s?', query)
        if last_match:
            from datetime import datetime, timedelta
            
            num = int(last_match.group(1))
            unit = last_match.group(2)
            
            end_date = datetime.now()
            if unit == 'day':
                start_date = end_date - timedelta(days=num)
            elif unit == 'month':
                start_date = end_date - timedelta(days=num * 30) # Approximation
            elif unit == 'year':
                start_date = end_date - timedelta(days=num * 365) # Approximation
            
            time_range['start_date'] = start_date.strftime('%Y-%m-%d')
            time_range['end_date'] = end_date.strftime('%Y-%m-%d')
            return time_range

        # Regex for month and year (e.g., "in March 2023")
        month_year_match = re.search(r'in (january|february|march|april|may|june|july|august|september|october|november|december) (\d{4})', query)
        if month_year_match:
            from datetime import datetime
            import calendar

            month_name = month_year_match.group(1)
            year = int(month_year_match.group(2))
            month_num = datetime.strptime(month_name, "%B").month
            _, last_day = calendar.monthrange(year, month_num)

            time_range['start_date'] = f'{year}-{month_num:02d}-01'
            time_range['end_date'] = f'{year}-{month_num:02d}-{last_day}'
            return time_range
            
        return time_range

    def _extract_constraints(self, query: str) -> Dict[str, Any]:
        constraints = {}
        # Regex for depth constraints (e.g., "deeper than 1000m", "at a depth of 500m")
        depth_match = re.search(r'(deeper than|shallower than|at a depth of) (\d+)\s?m', query)
        if depth_match:
            operator = depth_match.group(1)
            value = int(depth_match.group(2))
            if operator == 'deeper than':
                constraints['depth'] = {'>': value}
            elif operator == 'shallower than':
                constraints['depth'] = {'<': value}
            else:
                constraints['depth'] = {'=': value}
        return constraints


