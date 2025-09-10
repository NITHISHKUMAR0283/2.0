
import pytest
from src.floatchat.ai.nl2sql.query_parser import QueryParser
from src.floatchat.ai.nl2sql.sql_generator import SQLGenerator

@pytest.fixture
def query_parser():
    return QueryParser()

@pytest.fixture
def sql_generator():
    return SQLGenerator()

def test_parse_simple_retrieval(query_parser):
    query = "show me the temperature in the arabian sea"
    parsed = query_parser.parse(query)
    assert parsed.intent == "data_retrieval"
    assert "temperature" in parsed.parameters
    assert "Arabian Sea" in parsed.locations

def test_parse_aggregation(query_parser):
    query = "what is the average salinity"
    parsed = query_parser.parse(query)
    assert parsed.intent == "aggregation"
    assert "salinity" in parsed.parameters

def test_generate_simple_retrieval_sql(sql_generator, query_parser):
    query = "show me the temperature in the arabian sea"
    parsed = query_parser.parse(query)
    sql, params = sql_generator.generate_sql(parsed)
    assert "SELECT temperature" in sql
    assert "FROM measurements" in sql
    assert "WHERE region IN (?)" in sql
    assert "Arabian Sea" in params

def test_generate_aggregation_sql(sql_generator, query_parser):
    query = "what is the average salinity in the bay of bengal"
    parsed = query_parser.parse(query)
    sql, params = sql_generator.generate_sql(parsed)
    assert "SELECT AVG(salinity)" in sql
    assert "FROM measurements" in sql
    assert "WHERE region IN (?)" in sql
    assert "Bay of Bengal" in params
