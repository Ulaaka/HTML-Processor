from queries.db_queries_duckdb import QueryProcessorDuck

class HTML_Processor:
    def __init__(self, history_list, db, user_id):
        self.history_list = history_list
        self.query = QueryProcessorDuck(db, user_id)
        self.query.insert_history(self.history_list)
