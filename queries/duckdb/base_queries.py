import numpy as np
from nltk.corpus import stopwords

class BaseQueries:

    USER_FILTER = "user_id = ?"

    def __init__(self, db, user_id):
        """
        Constructor for database querying class
        """

        self.stop_words = set(stopwords.words('english'))
        self.con = db.con.cursor()
        self.user_id = user_id
        self.history_table = self.con.execute(f"SELECT * FROM watch_history WHERE {self.USER_FILTER}", [user_id]).df()
        self.users_table = self.con.execute(f"SELECT * FROM users WHERE {self.USER_FILTER}", [user_id]).df()

        self.quarter_month_map = { 
            1: [1, 2, 3],
            2: [4, 5, 6],
            3: [7, 8, 9],
            4: [10, 11, 12]
        }
        self.month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                    'July', 'August', 'September', 'October', 'November', 'December']

        self.day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    def insert_history(self, history_list):
        """
        Inserts parsed info into database
        """
        sql = """INSERT OR IGNORE INTO watch_history (user_id, video_url, video_name, video_type, video_category, video_length, channel_url, channel_name, time_stamp) VALUES (?,?,?,?,?,?,?,?,?)"""
        self.con.executemany(sql, history_list)

    def date_range_handler(self, lower_range=None, upper_range=None, as_dataframe=False):
        """
        Builds a WHERE clause that always filters by the current user, plus the optional date range
        :param lower_range: lower boundary of date range
        :param upper_range: upper boundary of data range
        :param as_dataframe: if want to return as dataframe or not
        :return df: when as_dataframe is set to True, returns the filtered df
        :return time_query, params: string to use into a sql statement and parameters needed to execute
        """
        conditions = [self.USER_FILTER]
        params = [self.user_id]

        if lower_range:
            conditions.append("time_stamp >= ?")
            params.append(lower_range)

        if upper_range:
            conditions.append("time_stamp <= ?")
            params.append(upper_range)

        time_query = f"WHERE {' AND '.join(conditions)}"

        if as_dataframe:
            query = "SELECT * FROM watch_history " + time_query
            return self.con.execute(query, params).df().drop(columns = "user_id")

        return time_query, params

    def add_index_col(self, df, video_limit=None):
        """
        Adds index column to a dataframe to show it in the tables
        :param df: Dataframe to modify
        :param video_limit: If given, limits number of videos to return
        :return df: Dataframe adjusted to the given args
        """
        df.index = np.arange(1, len(df) + 1)
        if video_limit:
            return df.reset_index().head(video_limit)
        return df.reset_index()

    def create_session_groups(self, df):
        THRESHOLD = 20
        df = df.sort_values("time_stamp", ascending=True)

        df["diff_mins"] = (df["time_stamp"].diff().dt.total_seconds() / 60).fillna(0)
        df["group"] = (df["diff_mins"] > THRESHOLD).cumsum()

        return df

    def first_day(self):
        """
        Finds the first recorded day (None if the user has no history)
        """

        sql_first_date = f"SELECT MIN(time_stamp) FROM watch_history WHERE {self.USER_FILTER}"
        first_day = self.con.execute(sql_first_date, [self.user_id]).fetchone()[0]
        return first_day.date() if first_day else None

    def last_day(self):
        """
        Finds the last recorded day (None if the user has no history)
        """

        sql_last_date = f"SELECT MAX(time_stamp) FROM watch_history WHERE {self.USER_FILTER}"
        last_date = self.con.execute(sql_last_date, [self.user_id]).fetchone()[0]
        return last_date.date() if last_date else None

    def last_year(self):
        """
        Finds the last year recorded
        """

        sql_last_date = f"SELECT YEAR(MAX(time_stamp)) FROM watch_history WHERE {self.USER_FILTER}"
        last_year = self.con.execute(sql_last_date, [self.user_id]).fetchone()[0]
        return last_year

    def all_years(self):
        """
        Finds all yeas found in watch history and returned as sorted
        """

        sql_last_date = f"""
            SELECT DISTINCT YEAR(time_stamp) FROM watch_history
            WHERE {self.USER_FILTER}
            ORDER BY YEAR(time_stamp) DESC
        """
        return [row[0] for row in self.con.execute(sql_last_date, [self.user_id]).fetchall()]
