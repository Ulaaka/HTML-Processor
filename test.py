
from queries.query_connection import db
from queries.db_queries_duckdb import QueryProcessorDuck

query = QueryProcessorDuck(db)

print(query.longest_rabbit_hole())

