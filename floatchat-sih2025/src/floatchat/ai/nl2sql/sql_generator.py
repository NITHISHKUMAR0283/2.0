
import re
from .query_parser import ParsedQuery
from typing import Tuple, List, Any

class SQLGenerator:
    def __init__(self, table_name: str = 'measurements'):
        self.table_name = table_name

    def generate_sql(self, parsed_query: ParsedQuery) -> Tuple[str, List[Any]]:
        if parsed_query.intent == 'data_retrieval':
            return self._generate_retrieval_query(parsed_query)
        elif parsed_query.intent == 'aggregation':
            return self._generate_aggregation_query(parsed_query)
        elif parsed_query.intent == 'comparison':
            return self._generate_comparison_query(parsed_query)
        else:
            # Fallback to a general retrieval query if intent is unknown
            return self._generate_retrieval_query(parsed_query)

    def _generate_retrieval_query(self, parsed_query: ParsedQuery) -> Tuple[str, List[Any]]:
        selections = ["*" if parsed_query.parameters == ['*'] else ", ".join(parsed_query.parameters)]
        query = f"SELECT {selections[0]} FROM {self.table_name}"
        
        where_clauses, params = self._build_where_clause(parsed_query)

        if where_clauses:
            query += " WHERE " + " AND ".join(where_clauses)

        query += " ORDER BY measurement_date DESC LIMIT 100;"  # Add ordering and a default limit

        return query, params

    def _generate_comparison_query(self, parsed_query: ParsedQuery) -> Tuple[str, List[Any]]:
        # For a comparison, we retrieve all the requested parameters to let the LLM do the comparison.
        if not parsed_query.parameters or len(parsed_query.parameters) < 2:
            return self._generate_retrieval_query(parsed_query) # Not a valid comparison

        selections = ", ".join(parsed_query.parameters)
        query = f"SELECT {selections} FROM {self.table_name}"

        where_clauses, params = self._build_where_clause(parsed_query)

        if where_clauses:
            query += " WHERE " + " AND ".join(where_clauses)

        query += " ORDER BY measurement_date DESC LIMIT 200;" # Get more data for comparison

        return query, params

    def _generate_aggregation_query(self, parsed_query: ParsedQuery) -> Tuple[str, List[Any]]:
        # Simple aggregation for now (e.g., AVG, MAX, MIN)
        # Assumes the query contains an aggregation keyword and a parameter
        agg_map = {
            "average": "AVG",
            "mean": "AVG",
            "max": "MAX",
            "min": "MIN",
        }

        agg_func = None
        for keyword, func in agg_map.items():
            if keyword in parsed_query.original_query.lower():
                agg_func = func
                break
        
        if not agg_func or not parsed_query.parameters or parsed_query.parameters == ['*']:
            # Fallback to retrieval if we can't form a valid aggregation
            return self._generate_retrieval_query(parsed_query)

        param_to_aggregate = parsed_query.parameters[0]
        query = f"SELECT {agg_func}({param_to_aggregate}) FROM {self.table_name}"

        where_clauses, params = self._build_where_clause(parsed_query)

        if where_clauses:
            query += " WHERE " + " AND ".join(where_clauses)
        
        query += ";"

        return query, params

    def _build_where_clause(self, parsed_query: ParsedQuery) -> Tuple[List[str], List[Any]]:
        where_clauses = []
        params = []

        # Handle time range
        if parsed_query.time_range:
            if 'start_date' in parsed_query.time_range and 'end_date' in parsed_query.time_range:
                where_clauses.append("measurement_date BETWEEN ? AND ?")
                params.extend([parsed_query.time_range['start_date'], parsed_query.time_range['end_date']])

        # Handle locations (simplified for now)
        if parsed_query.locations:
            if any(loc for loc in parsed_query.locations if not re.match(r'\d+\.?\d*\s?[NnSs],?\s*\d+\.?\d*\s?[EeWw]', loc)):
                 where_clauses.append(f"region IN ({', '.join(['?'] * len(parsed_query.locations))})")
                 params.extend(parsed_query.locations)

        # Handle constraints
        if parsed_query.constraints:
            if 'depth' in parsed_query.constraints:
                for op, val in parsed_query.constraints['depth'].items():
                    where_clauses.append(f"depth_m {op} ?")
                    params.append(val)

        return where_clauses, params
