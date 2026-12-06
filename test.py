from html_parser import HTML_Parser
import os
from queries.db_queries_duckdb import QueryProcessorDuck
from queries.query_connection import db

query = QueryProcessorDuck(db)
result = query.channel_trend(year=2025, video_type="video")
print(result)