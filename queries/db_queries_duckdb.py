from nltk.corpus import stopwords
import re
import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA

class userQueries:

    """
    Contains the functions for queries users table
    """

    def __init__(self, db):
        self.con = db.con

    def get_user_info_by_email(self, email):
        if not email:
            return None

        sql = (
            "SELECT first_name, last_name, password_hashed, email, user_id "
            "FROM users WHERE email = ?"
        )
        params = [email.strip().lower()]
        result = self.con.execute(sql, params).fetchone()

        return None if not result else result

    def update_password(self, user_id, hashed_password):
        self.con.begin()
        try:
            sql = "UPDATE users SET password_hashed = ? WHERE user_id = ?"
            params = [hashed_password, user_id]
            self.con.execute(sql,params)
        except:
            self.con.rollback()

    def update_email(self, user_id, email):
        self.con.begin()
        try:
            sql = "UPDATE users SET email = ? WHERE user_id = ?"
            params = [email, user_id]
            self.con.execute(sql,params)
        except:
            self.con.rollback()


    def insert_users(self, first_name, last_name, password_hashed, email):
        """
        Inserts parsed info into database
        """
        sql = """INSERT OR IGNORE INTO users (first_name, last_name, password_hashed, email) VALUES (?,?,?,?)"""
        params =  [first_name, last_name, password_hashed, email]

        self.con.begin()
        try:
            self.con.execute(sql, params)
        except:
            self.con.rollback()


    def delete_user(self, user_id):
        params = [user_id]
        self.con.begin()
        try:
            for table in ["watch_history", "users"]:
                self.con.execute(f"DELETE FROM {table} WHERE user_id = ?", params)
        except:
            self.con.rollback()

    def has_history(self, user_id):

        sql = "SELECT 1 FROM watch_history WHERE user_id = ? LIMIT 1"
        params =  [user_id]
        result = self.con.execute(sql, params).fetchone()
        return result if result else None

class QueryProcessorDuck:

    """
    Contains the functions for querying the watch history table
    """

    USER_FILTER = "user_id = ?"

    def __init__(self, db, user_id):
        """
        Constructor for database querying class
        """

        self.stop_words = set(stopwords.words('english'))
        self.con = db.con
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

        self.con.begin()
        try:
            self.con.executemany(sql, history_list)
        except:
            self.con.rollback()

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
            return self.con.execute(query, params).df()

        return time_query, params

    def the_most_watched_channel_pareto(self, limit = 20, lower_range = None, upper_range = None):
        """
        Finds the most watched channel with the addition of pareto (showing how many percent of total watch do these channels represent)
        :param lower_range: Defines the lower range of dates to consider
        :param upper_range: Defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args with the addition of cumulative percentage
        """


        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)

        df = df.groupby(['channel_name', 'channel_url'], as_index = False).size()\
                .rename(columns = {'channel_name' : 'Channel Name', 'channel_url' : "URL", 'size' : 'Total Watch'})\
                .sort_values('Total Watch', ascending = False)

        df['cum_pct'] = df['Total Watch'].cumsum() / df['Total Watch'].sum() * 100

        df.index = np.arange(1, len(df) + 1)
        return df.reset_index().head(limit)

    def distinct_categories(self):
        """
        Finds distinct categories found in watch history
        """

        df = self.history_table.copy()
        result = df['video_category'].nunique()
        return result

    def most_watched_channel_alternative(self, limit = 20, lower_range = None, upper_range = None):
        """
        Finds the most watched channel
        :param lower_range: Defines the lower range of dates to consider
        :param upper_range: Defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)

        df = df.groupby(['channel_name', 'channel_url', 'video_type'], as_index = False).size()\
                .rename(columns = {'channel_name' : 'Channel Name', 'channel_url' : "URL", 'video_type': 'Type', 'size' : 'Total Watch'})\
                .sort_values('Total Watch', ascending = False)

        return self.add_index_col(df=df, video_limit=limit)

    def most_watched_channel_per_month(self, lower_range = None, upper_range = None):
        """
        Finds the most watched channel for each month
        :param lower_range: Defines the lower range of dates to consider
        :param upper_range: Defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """

        time_query, params = self.date_range_handler(lower_range, upper_range, as_dataframe=False)

        sql = f"""
            select month, channel_name, channel_url, total_watched, category
            from (
                select *, rank() over (partition by month order by  total_watched desc) as ranked
                from (
                        select
                            strftime(time_stamp, '%Y-%m') as month,
                            channel_name,
                            channel_url,
                            count(*) as total_watched,
                            mode(video_category) as category
                        from watch_history
                        {time_query}
                        group by strftime(time_stamp, '%Y-%m'), channel_name, channel_url
                ) as t
            ) as t1
            where ranked =  1
            order by month asc
        """


        df =  self.con.execute(sql, params).df().rename(columns = {'month' : 'Year - Month', 'channel_name' : 'Channel Name', 'channel_url' : 'Channel URL' , 'total_watched' : 'Total Watch', 'category' : 'Category'})

        return self.add_index_col(df=df)

    def the_most_watched_videos(self, limit = 20, video_category = None, video_type =  None, lower_range = None, upper_range = None):
        """
        Finds the most watched videos
        :param limit: Defines the number of most watched videos to show
        :param video_category: If given, filters the dataframe to this exact video category (Music, Blogs etc)
        :param video_type: If given, filters the dataframe to this exact video type (reel, video, unavailable)
        :param lower_range: Defines the lower range of dates to consider
        :param upper_range: Defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)


        default_group = ['video_name', 'video_url']
        columns = {'video_name' : 'Name', 'video_url' : 'URL', 'size' : 'Total Watch'}

        if video_type:
            df = df[df['video_type'] == video_type]

        if video_category:
            df = df[df['video_category'] == video_category]

        df = df.groupby(default_group, as_index = False).size().sort_values("size", ascending = False).rename(columns = columns)

        return self.add_index_col(df=df, video_limit=limit)


    def the_most_repeated_words(self, limit=20, video_category=None, video_type=None, lower_range=None, upper_range=None):
        """
        Finds the most used words
        :param limit: Defines the number of most used words to show
        :param video_category: If given, filters the dataframe to this exact video category (Music, Blogs etc)
        :param video_type: If given, filters the dataframe to this exact video type (reel, video, unavailable)
        :param lower_range: Defines the lower range of dates to consider
        :param upper_range: Defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)

        if 'video_name' not in df.columns:
            return pd.DataFrame(columns=['Word', 'Total Count'])

        if video_category:
            df = df[df['video_category'] == video_category]

        if video_type:
            df = df[df['video_type'] == video_type]

        df['video_name'] = (df['video_name'].fillna('').astype(str).str.strip().str.lower().str.split())

        df = df.explode('video_name')

        df['video_name'] = df['video_name'].str.replace(
            r'[^\w]', '', regex=True
        )

        df = df[(df['video_name'].str.len() >= 2) &(~df['video_name'].isin(self.stop_words))]

        df = (df.groupby('video_name').size().reset_index(name='Total Count').sort_values('Total Count', ascending=False).rename(columns={'video_name': 'Word'}))

        return self.add_index_col(df=df, video_limit=limit)


    def last_days_trend(self, category_or_type, limit = 7):
        """
        Finds the trend for the 7 days
        :param category_or_type: Defines whether to show the graph in terms of categories or video types
        :param limit: Defines the number of latest days to show
        :return df: Filtered dataframe to the given args
        """

        chosen = "video_category" if category_or_type == "Category" else "video_type"

        df = self.history_table.copy()

        last_day = self.last_day()
        if last_day is None:
            return pd.DataFrame(columns=['Date', 'Day of Week', category_or_type, 'Sub Count', 'Total Count'])

        df['time_stamp'] = df['time_stamp'].dt.normalize()

        df = pd.merge(
                pd.DataFrame(pd.date_range(last_day - pd.Timedelta(days=limit - 1), last_day), columns=['time_stamp']),
                df,
                on = 'time_stamp'
        )

        df["week_day"] = df["time_stamp"].dt.day_name()
        daily = df.groupby(["time_stamp", "week_day", chosen]).size().reset_index(name="type_count")
        daily["total_count"] = daily.groupby("time_stamp")["type_count"].transform("sum")
        daily["time_stamp"] = daily["time_stamp"].dt.strftime("%Y-%m-%d")
        result = daily.rename(columns={"time_stamp": "Date", "week_day": "Day of Week",
                                    chosen: category_or_type,   "type_count": "Sub Count",
                                    "total_count": "Total Count"
                                    })\
                    .sort_values('Date').reset_index(drop = True)
        return result

    def unique_type_find(self):

        type_set = set()
        sql = f"SELECT video_url FROM watch_history WHERE {self.USER_FILTER}"
        output = self.con.execute(sql, [self.user_id]).fetchall()

        for i in output:
            match = re.search(r"(?:https?://)?(?:www\.)?youtube\.com/([^/?#]+)", i[0] or "")
            if match:
                type_set.add(match.group(1))

        return type_set


    def date_type_time_func(self, limit = 2, video_type = None, video_category = None, time = None, lower_range=None, upper_range=None):

        """
        Should show the result based on the user's toggles (used in explorer page)
        :param video_type: Defines the video type to filter the dataframe to (reel, video, unavailable)
        :param time: Defines the time of the day to filter the dataframe to (Morning, Afternoon, Evening, Night)
        :param video_category: Defines the video category to filter the dataframe to (Music, blogs etc)
        :param lower_range: Defines the lower range of dates to consider
        :param upper_range: Defines the upper range of dates to consider
        :return df: Dataframe adjusted according to args
        """

        time_dictionary = {
            "morning" : [i for i in range(5, 12)],
            "afternoon": [i for i in range(12, 18)],
            "evening": [i for i in range(18, 21)],
            "night": [i for i in range(21, 25)] + [i for i in range(1, 5)]
        }

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)
        if video_type:
            df = df[df['video_type'] == video_type]

        if video_category:
            df = df[df['video_category'] == video_category]
        if time:
            df['hour'] = df['time_stamp'].dt.hour
            df['time'] =   np.where(df['hour'].isin(time_dictionary['afternoon']), 'afternoon',
                            np.where(df['hour'].isin(time_dictionary['morning']), 'morning',
                            np.where(df['hour'].isin(time_dictionary['evening']), 'evening', 'night')))
            df = df[df['time'] == time]

        df = df.sort_values('time_stamp', ascending = False).drop(columns = 'historyID')\
                .rename(columns = {
                            'video_url' : 'Video URL',
                            'video_name' : 'Video Name',
                            'video_type' : 'Type',
                            'video_category' : 'Category',
                            'channel_name' : 'Channel Name',
                            'channel_url' : 'Channel URL',
                            'time_stamp' : 'Timestamp'
                            })

        return self.add_index_col(df=df, video_limit=limit)

    def last_day(self):
        """
        Finds the last recorded day (None if the user has no history)
        """

        sql_last_date = f"SELECT MAX(time_stamp) FROM watch_history WHERE {self.USER_FILTER}"
        last_date = self.con.execute(sql_last_date, [self.user_id]).fetchone()[0]
        return last_date.date() if last_date else None

    def first_day(self):
        """
        Finds the first recorded day (None if the user has no history)
        """

        sql_first_date = f"SELECT MIN(time_stamp) FROM watch_history WHERE {self.USER_FILTER}"
        first_day = self.con.execute(sql_first_date, [self.user_id]).fetchone()[0]
        return first_day.date() if first_day else None


    def daily_trend(self, category_or_type, current_date):
        """
        Finds the trend over the given date, show in hours
        :param category_or_type: Defines whether to show the graph in terms of categories or video types
        :param current_date: Defines the date to filter to
        :return df: Filtered dataframe to the given args
        """

        sql = f"""
            SELECT video_name, video_url, video_type, video_category, time_stamp
            FROM watch_history
            WHERE {self.USER_FILTER}
            AND time_stamp >= CAST(? AS DATE)
            AND time_stamp <  CAST(? AS DATE) + INTERVAL 1 DAY
            ORDER BY time_stamp ASC
        """

        df = self.con.execute(sql, [self.user_id, current_date, current_date]).df()\
            .rename(columns={'video_name': 'Name', 'video_url': 'URL', 'video_category': 'Category',
                            'video_type': 'Type', 'time_stamp': 'Timestamp'})

        pivoted = (
            pd.crosstab(df['Timestamp'].dt.hour, df[category_or_type])
            .reindex(range(24), fill_value=0)
            .rename_axis('Hour')
        )

        return self.add_index_col(df=df), pivoted


    def weekly_trend_updated(self, category_or_type, limit = 4):
        """
        Finds the trend over the last given number of weeks
        :param category_or_type: Defines whether to show the graph in terms of categories or video types
        :param limit: Defines number of latest months to show
        :return df: Filtered dataframe to the given args
        """

        chosen = "video_category" if category_or_type == "Category" else "video_type"

        df = self.history_table.copy()

        df['time_stamp'] = df['time_stamp'].dt.normalize()

        df['first_day'] = df['time_stamp'] - df['time_stamp'].dt.weekday * pd.Timedelta(days=1)
        df['combined'] = df['first_day'].astype(str) + ' - ' +(df['first_day'] + pd.Timedelta(days=6)).astype(str)

        df['ranked'] = df['first_day'].rank(method = 'dense', ascending = False)

        df = df[df['ranked'] <= limit]
        daily = df.groupby(['combined', chosen]).size().reset_index(name="type_count")

        daily["total_count"] = daily.groupby(['combined'])['type_count'].transform('sum')


        result = daily.sort_values(["combined", "total_count", "type_count"])\
                    .rename(columns={
                        "combined": "Week",
                        chosen: category_or_type,
                        "type_count": "Sub Count",
                        "total_count": "Total Count"
                    })\
                    .reset_index(drop=True)

        return result

    def monthly_trend_updated(self, category_or_type, limit = 4):
        """
        Finds the trend over the last given number of months
        :param category_or_type: Defines whether to show the graph in terms of categories or video types
        :param limit: Defines number of latest months to show
        :return df: Filtered dataframe to the given args
        """
        chosen = "video_category" if category_or_type == "Category" else "video_type"

        df = self.history_table.copy()

        df['combined'] = df['time_stamp'].dt.strftime("%Y-%m")
        df['ranked'] =  df['combined'].rank(method = 'dense', ascending = False)

        df = df[df['ranked'] <= limit]
        daily = df.groupby(['combined', chosen]).size().reset_index(name="type_count")

        daily["total_count"] = daily.groupby(['combined'])['type_count'].transform('sum')

        result = daily.sort_values(["combined", "total_count", "type_count"])\
                    .rename(columns={
                        "combined": "Month",
                        chosen: category_or_type,
                        "type_count": "Sub Count",
                        "total_count": "Total Count"
                    })\
                    .reset_index(drop=True)

        return result

    def quarter_trend_updated(self, category_or_type, year):
        """
        Finds the trend over each quarters of the given year
        :param category_or_type: Defines whether to show the graph in terms of categories or video types
        :return df: Filtered dataframe to the given args
        """
        chosen = "video_category" if category_or_type == "Category" else "video_type"

        df = self.history_table.copy()

        df = df.assign(Year=df['time_stamp'].dt.year, month=df['time_stamp'].dt.month)

        df['Quarter'] = np.where(df['month'].isin(self.quarter_month_map[1]), 1,
                        np.where(df['month'].isin(self.quarter_month_map[2]), 2,
                        np.where(df['month'].isin(self.quarter_month_map[3]), 3, 4)))


        df['Quarter_Start'] = df.groupby(['Year', 'Quarter'])['time_stamp'].transform('min').dt.strftime("%Y-%m-%d")
        df['Quarter_End'] = df.groupby(['Year', 'Quarter'])['time_stamp'].transform('max').dt.strftime("%Y-%m-%d")

        daily = df.groupby(['Year', 'Quarter', chosen]).agg(
            type_count=('historyID', 'nunique'), 
            min_date=('Quarter_Start', 'first'), 
            max_date=('Quarter_End', 'first')
        ).reset_index()

        daily["total_count"] = daily.groupby(['Year', 'Quarter'])['type_count'].transform('sum')

        daily = daily[daily['Year'] == year]

        result = daily.sort_values(['Year', 'Quarter', "total_count", "type_count"])\
                    .rename(columns={
                        'min_date': 'Start Date',
                        'max_date': 'End Date',
                        chosen: category_or_type,
                        "type_count": "Sub Count",
                        "total_count": "Total Count"
                    })\
                    .reset_index(drop=True)

        result['Year-Quarter'] = result['Year'].astype('str') + " - " + result['Quarter'].astype('str')
        return result.drop(columns=['Year', 'Quarter'])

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

    def yearly_trend_update(self, category_or_type, limit = 6):
        """
        Finds the trend over the distinct found years in watch history
        :param category_or_type: Defines whether to show the graph in terms of categories or video types
        :param limit: Defines the latest number of years to show
        :return df: Filtered dataframe to the given args
        """

        chosen = "video_category" if category_or_type == "Category" else "video_type"

        df = self.history_table.copy()

        df['year'] = df['time_stamp'].dt.year

        df['ranked'] =  df['year'].rank(method = 'dense', ascending = False)

        df = df[df['ranked'] <= limit]

        df['yearly_start'] = df.groupby('year')['time_stamp'].transform('min').dt.strftime("%Y-%m-%d")
        df['yearly_end'] = df.groupby('year')['time_stamp'].transform('max').dt.strftime("%Y-%m-%d")

        daily = df.groupby(['year', chosen]).agg(
            type_count=('historyID', 'nunique'), 
            min_date=('yearly_start', 'first'), 
            max_date=('yearly_end', 'first')
        ).reset_index()

        daily["total_count"] = daily.groupby('year')['type_count'].transform('sum')

        result = daily.sort_values(["year", "total_count", "type_count"])\
                    .rename(columns={
                        "year": "Year",
                        chosen: category_or_type,
                        "type_count": "Sub Count",
                        "total_count": "Total Count",
                        "min_date" : 'Year Start',
                        "max_date" : "Year End"
                    })\
                    .reset_index(drop=True)

        return result

    def interest_analysis(self, limit = 20, video_type=None, lower_range = None, upper_range = None):
        """
        Finds the most common categories given time duration
        :param limit: Defines total number of most common categories to show
        :param lower_range: If given, defines the lower range of dates to consider
        :param upper_range:  If given, defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """
        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)

        if video_type:
            df = df[df['video_type'] == video_type]

        df = df.groupby('video_category', as_index = False).size()\
                .rename(columns = {'video_category' : 'Category', 'size' : 'Total Count'})\
                .sort_values('Total Count', ascending = False)

        return self.add_index_col(df=df, video_limit=limit)

    def number_of_unique_channels_watched_month(self, year_choice=None, month_choice=None):
        """
        Finds the number of unique channels within the given month
        :param year_choice: Year to filter to (defaults to the year of the last recorded day)
        :param month_choice: Month number to filter to (defaults to the month of the last recorded day)
        :return df: Filtered dataframe to the given args
        """
        last_day = self.last_day()
        if year_choice is None and last_day:
            year_choice = last_day.year
        if month_choice is None and last_day:
            month_choice = last_day.month

        sql = f"""
            SELECT channel_name, channel_url, COUNT(*) as count
            FROM watch_history
            WHERE {self.USER_FILTER}
            AND YEAR(time_stamp) = ? AND MONTH(time_stamp) = ?
            GROUP BY channel_name, channel_url
            ORDER BY count DESC
        """
        df = self.con.execute(sql, [self.user_id, year_choice, month_choice]).df().rename(columns = {'channel_name' : 'Channel Name', 'channel_url' : 'URL', 'count' : 'Total Count'})
        return df

    def time_of_the_day(self, lower_range=None, upper_range=None, video_type=None, video_category = None):
        """
        Finds total count of videos for each of the hour adjusted to the args
        :param lower_range: If given, defines the lower range of dates to consider
        :param lower_range: If given, defines the upper range of dates to consider
        :param video_type: If given, filters the dataframe set to the given video type (reel, video, unavailable)
        :param video_category: If given, filters the dataframe set to the given video category (Music, Blogs etc)
        :return df: Filtered dataframe to the given args
        """

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)
        if video_type:
            df = df[df['video_type'] == video_type]

        if video_category:
            df = df[df['video_category'] == video_category]

        result = df.assign(hour = df['time_stamp'].dt.hour).groupby('hour', as_index = False).size()\
                .sort_values('size', ascending=False).rename(columns={'size' : 'Total Count'}).reset_index(drop = True)
        return result

    def weekday_vs_weekend(self, category_or_type, lower_range=None, upper_range=None):
        """
        Finds the average number of videos watched for weekend and weekdays
        :param category_or_type: Defines whether to show the graph in terms of category or type
        :param lower_range: If given, defines the lower range of dates to consider
        :param lower_range: If given, defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """
        time_query , params  = self.date_range_handler(lower_range, upper_range, as_dataframe=False)

        chosen = 'video_category' if category_or_type == 'Category' else 'video_type'

        sql_define_days = f"""
            select
                {chosen},
                sum(case when day_type = 'weekday' then avg else 0 end) as weekday_avg,
                sum(case when day_type = 'weekend' then avg else 0 end) as weekend_avg
            from (
                    select
                        day_type,
                        {chosen},
                        round(count(*) / (case when day_type = 'weekday' then 5 else 2 end), 2) as avg
                    from (
                            select
                                *,
                                case
                                    when weekday(time_stamp) < 5 THEN 'weekday'
                                    else 'weekend'
                                    end AS day_type
                            from watch_history
                            {time_query}
                        ) as t
                    group by day_type, {chosen}
                ) as t
            group by {chosen}
        """

        df = self.con.execute(sql_define_days, params).df().rename(columns = {'video_type' : 'Type', "video_category" : 'Category',  'weekday_avg' : 'Weekday Average', 'weekend_avg' : 'Weekend Average'})
        return df

    def binge_watch_detection(self, lower_range=None, upper_range=None):
        pass

    def streak_analysis(self, limit = 20, lower_range=None, upper_range=None):
        """
        Finds the longest streaks over given data range
        :param limit: Defines total number of longest streaks to show
        :param lower_range: If given, defines the lower range of dates to consider
        :param lower_range: If given, defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """

        time_query , params = self.date_range_handler(lower_range, upper_range, as_dataframe=False)

        sql = f"""
            SELECT
                MIN(d) AS streak_start,
                MAX(d) AS streak_end,
                COUNT(*) AS streak
            FROM (
                    SELECT
                        d,
                        d - (ROW_NUMBER() OVER (ORDER BY d) * INTERVAL 1 DAY) AS grouped
                    FROM (
                            SELECT DISTINCT DATE(time_stamp) AS d
                            FROM watch_history
                            {time_query}  
                        ) AS days
                ) AS t
            GROUP BY grouped
            ORDER BY streak DESC
        """

        df = self.con.execute(sql, params).df().rename(columns = {'streak_start' : 'Start', 'streak_end' : 'End', 'streak' : 'Total Days'})
        return self.add_index_col(df=df, video_limit=limit)

    def video_length_preference(self, video_category = None, lower_range=None, upper_range=None):
        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)

        if video_category:
            df = df[df['video_category'] == video_category]

        df = df.groupby('video_type', as_index = False).size()\
                .rename(columns = {'video_type' : 'Type', 'size' : 'Total Count'})\
                .sort_values('Total Count', ascending = False)

        return df

    def video_length_trend_over_month(self, video_category = None):
        """
        Finds video type trend (video, reel, unavailable) over the entire history (in months)
        :param video_category: If given, filters the dataframe to that video category (Music, Blogs etc)
        :return df: Filtered dataframe to the given args
        """

        time_query, params = self.date_range_handler()

        if video_category:
            time_query += " AND video_category = ?"
            params.append(video_category)

        sql = f"""
            select
                strftime(time_stamp, '%Y-%m') as Month,
                video_type,
                count(*) as video_type_month_total
            from watch_history
            {time_query}
            group by month, video_type
            order by month
        """

        df = self.con.execute(sql, params).df().rename(columns = {'video_type' : 'Video Type', 'video_type_month_total' : 'Month Total'})

        pivoted = pd.pivot_table(df, index='Video Type', columns='Month', values='Month Total').reset_index()
        return pivoted.fillna(0)

    def unavailable_videos(self, lower_range=None, upper_range=None):
        """
        Finds the first or last number of videos videos watched
        :param lower_range: Lower range of dates
        :param upper_range: Upper range of dates
        :return df: Filtered dataframe to the given args
        """

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)

        df = df[df['video_type'] == 'unavailable'][['video_name', 'video_type', 'channel_url', 'channel_name', 'time_stamp']]\
                .rename(columns = {'video_name' : 'Name',  'video_type' : 'Type', 'channel_name' : 'Channel Name', 'channel_url' : 'Channel URL', 'time_stamp' : 'Timestamp'})\
                .sort_values('Timestamp', ascending = False)

        return self.add_index_col(df=df)

    def first_last_videos_ever_watched(self, video_limit=20, video_category = None, video_type = None, first_or_last = True):
        """
        Finds the first or last number of videos videos watched
        :param video_limit: Defines total number of videos to show
        :param video_category: If given, filters the dataframe to that video category (Music, Blogs etc)
        :param video_type:  If given, filters the dataframe to that video type (reel, video, unavailable)
        :param first_or_last: Defines whether to find first or last videos (If true, find first, else, last)
        :return df: Filtered dataframe to the given args
        """

        df = self.history_table.copy()

        if video_type:
            df = df[df['video_type'] == video_type]

        if video_category:
            df = df[df['video_category'] == video_category]

        df = df.sort_values("time_stamp", ascending = first_or_last)[['video_name', 'video_url', 'video_type', 'video_category', 'time_stamp']]\
                .rename(columns = {'video_name' : 'Name', 'video_url' : 'URL', 'video_type' : 'Type', 'video_category' : 'Category', 'time_stamp' : 'Timestamp'})

        return self.add_index_col(df=df, video_limit=video_limit)

    def the_longest_untouched_channel(self, limit = 20, lower_range=None, upper_range=None):
        """
        Needs to have a neglect score where the user can discover channels they used to watch long before
        Calculation: number of days since the last video was watched * the total number videos watched by a channel
        :param video_limit: Defines total number of longest unwatched channels to show
        :param lower_range: If given, defines the lower range of dates to consider
        :param upper_range:  If given, defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """

        time_query , params = self.date_range_handler(lower_range, upper_range, as_dataframe=False)

        custom_table = f"""
            SELECT COUNT(*) AS total_count, 
            MAX(time_stamp) AS last_watch,
            channel_name,
            channel_url
            FROM watch_history
            {time_query}
            GROUP BY channel_name, channel_url
        """

        sql = f"""
            SELECT
            channel_name,
            channel_url,
            total_count,
            DATEDIFF('day', last_watch, now()) AS days_since_last,
            DATEDIFF('day', last_watch, now()) * total_count AS neglect_score
            FROM ({custom_table}) AS custom
            ORDER BY neglect_score DESC
        """

        df = self.con.execute(sql, params).df()\
            .rename(columns = {'channel_name': 'Channel Name', 'channel_url' : 'URL', 'total_count' : 'Total Watch', 'days_since_last' : 'Since Last Watched', 'neglect_score' : 'Neglect Score'})

        return self.add_index_col(df=df, video_limit=limit)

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

    def random_date(self):
        """
        Selects random date from known dates in the watch history (used as a helper function for random day discovery page and its accompanies by random_day_discovery)
        :returns string:  String of random date (None if the user has no history)
        """

        sql = f"""
            SELECT d FROM (
                SELECT DISTINCT DATE(time_stamp) AS d
                FROM watch_history
                WHERE {self.USER_FILTER}
            ) AS days
            ORDER BY random()
            LIMIT 1
        """
        row = self.con.execute(sql, [self.user_id]).fetchone()
        return str(row[0]) if row else None

    def random_day_discovery(self, category_or_type, random_date):
        """
        Finds the itinerary of videos for randomly selected date
        :param category_or_type: Defines whether to show the graph in terms of video types or video categories
        :param random_date: Defines randomly selected date (it set before calling this func in the respective page)
        :return df: Filtered dataframe to the given args (to be used for the table)
        :return pivot: Filtered dataframe to the given args (to be used for the graph)
        """

        sql = f"""
            SELECT video_name, video_url, video_type, video_category, time_stamp, channel_url, channel_name
            FROM watch_history
            WHERE {self.USER_FILTER}
            AND time_stamp >= CAST(? AS DATE)
            AND time_stamp <  CAST(? AS DATE) + INTERVAL 1 DAY
            ORDER BY time_stamp ASC
        """
        df = self.con.execute(sql, [self.user_id, random_date, random_date]).df()\
            .rename(columns = {'video_url' : 'Video URL', 'video_name' : 'Name',
                                'video_type' : 'Type', 'channel_url' : 'Channel URL',
                                'channel_name' : 'Channel Name', 'time_stamp' : 'Timestamp',
                                'video_category' : 'Category'}
                    )

        pivoted = (
            pd.crosstab(df['Timestamp'].dt.hour, df[category_or_type])
            .reindex(range(24), fill_value=0)
            .rename_axis('Hour')
        )

        return self.add_index_col(df=df), pivoted

    def the_longest_titled_video(self, video_limit=20, video_category = None, video_type=None, lower_range = None, upper_range = None):
        """
        Finds the longest titles video
        :param video_limit: Defines total number of longest titles videos to show
        :param video_category: If given, filters the dataframe to that video category (Music, Blogs etc)
        :param video_type:  If given, filters the dataframe to that video type (reel, video, unavailable)
        :param lower_range: If given, defines the lower range of dates to consider
        :param upper_range:  If given, defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)

        if video_type:
            df = df[df['video_type'] == video_type]

        if video_category:
            df = df[df['video_category'] == video_category]

        df = df.assign(length_video = df['video_name'].str.len())[['video_name', 'video_url', 'video_type', 'length_video', 'time_stamp']]\
                .sort_values('length_video', ascending = False)\
                .rename(columns = {'video_name' : 'Name', 'video_url' : 'URL', 'length_video' : 'Title Length', 'time_stamp' : 'Timestamp'})

        return self.add_index_col(df=df, video_limit=video_limit)

    def calendar_heatmap(self, year, month, video_category = None, video_type = None):
        """
        Heatmap query that can be used for year and also month selection
        :param year: Filters the dataframe to that year
        :param month: Filters the dataframe to that month
        :param video_category: If given, filters the dataframe to that video category (Music, Blogs etc)
        :param video_type:  If given, filters the dataframe to that video type (reel, video, unavailable)
        :return df: Filtered dataframe to the given args
        """


        df = self.history_table.copy()
        df = df[(df['time_stamp'].dt.year == year) & (df['time_stamp'].dt.month_name() == month)]

        if video_category:
            df = df[df['video_category'] == video_category]

        if video_type:
            df = df[df['video_type'] == video_type]

        if df.empty:
            return pd.DataFrame(0, index=pd.CategoricalIndex(self.day_order, categories=self.day_order, ordered=True),
                columns=pd.CategoricalIndex(self.month_order, categories=self.month_order, ordered=True)
            )

        df['Date'] = df['time_stamp'].dt.normalize()

        df = df.groupby('Date').size()

        dates = pd.date_range(start=df.index.min(), end=df.index.max())

        df = df.reindex(dates, fill_value=0).rename_axis('Date').reset_index(name='Total Count')

        df = df.assign(
            week_number = df['Date'].apply(lambda x : (x.day - 1)//7+1),
            day_name = pd.Categorical(df['Date'].dt.day_name(), categories=self.day_order, ordered=True),
        )

        pivot_df = df.pivot_table(
            index="day_name",
            columns="week_number",
            values="Total Count",
            aggfunc='sum',
            fill_value=0
        )

        return pivot_df

    def calendar_heatmap_generic(self, year, video_category = None, video_type = None):
        """
        Finds totals number of videos watched for each day recorded in the given year
        :param year: Filters the dataframe to that year
        :param video_category: If given, filters the dataframe to that video category (Music, Blogs etc)
        :param video_type:  If given, filters the dataframe to that video type (reel, video, unavailable)
        :return df: Filtered dataframe to the given args
        """

        df = self.history_table.copy()

        if year:
            df = df[(df['time_stamp'].dt.year == year)]

        if video_category:
            df = df[df['video_category'] == video_category]

        if video_type:
            df = df[df['video_type'] == video_type]

        df['Date'] = df['time_stamp'].dt.normalize()

        df = df.groupby('Date').size()

        dates = pd.date_range(start=df.index.min(), end=df.index.max())

        df = df.reindex(dates, fill_value=0).rename_axis('Date').reset_index(name='Total Count')

        return df

    def all_months(self, year):
        df = self.history_table.copy()
        df = df[df['time_stamp'].dt.year == year]
        df = df.assign(
            month_name = df['time_stamp'].dt.month_name(),
            month_number = df['time_stamp'].dt.month
            ).sort_values("month_number").drop_duplicates(subset = 'month_number')[['month_name']].reset_index(drop = True)
        return df['month_name'].to_list()

    def longest_rabbit_hole(self, lower_range=None, upper_range=None):
        """
        Finds the longest uninterrupted watching session (the break is no more than 20  = THRESHOLD)
        :param lower_range: Lower range of dates
        :param upper_range: Upper range of dates
        :return result: Dataframe containing number of videos and their correlating info (Video Name, Video Category, Video URL, Channel Name, Channel URL) within that session
        :return top_5: Top channels which were watched the most during the session
        :return len(result): Total number of videos during the session
        :return minutes: Total minutes found as a difference between Last video timestamp vs First video timestamp
        :return first_video_stamp: Timestamp of the first video of the session
        """

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)
        df = self.create_session_groups(df)

        result = df[df["group"] == df["group"].value_counts().idxmax()].drop(columns = ['diff_mins', 'group', 'historyID']).sort_values("time_stamp", ascending=True)
        result = result.rename(columns = {'video_url' : 'Video URL', 'video_name' : 'Name',
                                        'video_type' : 'Type', 'channel_url' : 'Channel URL',
                                        'channel_name' : 'Channel Name', 'time_stamp' : 'Timestamp', 'video_category' : 'Category'})
        result.index = np.arange(1, len(result) + 1)

        first_video_stamp  = result["Timestamp"].iloc[0]
        last_video_stamp = result["Timestamp"].iloc[-1]

        minutes = int((last_video_stamp - first_video_stamp).total_seconds() // 60)

        top_5 = result.groupby(["Channel Name", 'Channel URL'], as_index = False)\
                .agg(video=("Name", "size"), category=("Category", lambda c: c.mode().iat[0]))\
                .nlargest(5, "video")


        return result.reset_index(), top_5, len(result), minutes, first_video_stamp

    def channel_trend(self, limit=20, year=None, video_type=None, video_category=None):
        """
        Finds channel trend over the selected year (split into months) or the whole time (years)

        THRESHOLD defines in the top given channels, how many times does the channel have to appear to show it as highlighted.
        Basically, what number should justify that channel to be highlighted.

        :param limit: Defines the number of top channels to show (Top 10, 20 etc)
        :param year: If given, the result is in months, else, in distinct number of years found.
        :param video_type: if given, filters the dataframe to video type (reel, video, unavailable)
        :param video_category: if given, filters the dataframe to video category (Music, Blogs etc)
        :return df, channels_top :  Filtered dataframe and a list of channels to be highlighted
        """

        THRESHOLD = 60

        df = self.history_table.copy()
        df = df.assign(Year=df['time_stamp'].dt.year, Month=pd.Categorical(df['time_stamp'].dt.month_name(), categories=self.month_order, ordered=True))

        df = df[df['Year'] == year] if year else df
        df = df[df["video_type"] == video_type] if video_type else df
        df = df[df["video_category"] == video_category] if video_category else df

        month_or_year = "Month" if year else "Year"

        df = df.groupby([month_or_year, "channel_name", "channel_url"], as_index=False, observed=True).size()
        df["Rank"] = df.groupby(month_or_year, observed=True)["size"].rank(method="first", ascending=False).astype(int)
        df = df.rename(columns={"channel_name": "Channel Name", "channel_url": "Channel URL", "size": "Count"})

        df = df[df["Rank"] <= limit]

        threshold = df[month_or_year].nunique() * THRESHOLD // 100
        periods_in_top = df.groupby("Channel Name", observed=True)[month_or_year].nunique()
        channels_top = periods_in_top[periods_in_top >= threshold].index.tolist()

        df = df.sort_values([month_or_year, "Rank"]).reset_index(drop=True)
        return df, channels_top

    def channels_network(self):
        """
        Finds clusters of channels connected to each other based on user's watch pattern
        :return dict: Containing pair of channels with corresponding visit number counts
        """

        score_board = dict()

        MIN_EDGE = 2

        df = self.create_session_groups(self.history_table.copy())

        df = df[(df["channel_name"] != df["channel_name"].shift()) | (df["group"] != df["group"].shift())]
        result = df.groupby("group", as_index = False)["channel_name"].agg(list)
        result = result["channel_name"].to_list()

        for sub_list in result:
            for index in range(len(sub_list) - 1):
                temp = (sub_list[index], sub_list[index + 1])
                if temp not in score_board:
                    score_board[temp] = 1
                else:
                    score_board[temp] += 1


        filtered = {k: v for k, v in score_board.items() if v > MIN_EDGE}
        return filtered

    def average_number_videos_per_session(self, lower_range = None, upper_range = None,  video_type = None, video_category = None):
        """
        Finds average number of videos watched per session
        """

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)
        df = self.create_session_groups(df)

        if video_type:
            df = df[df['video_type'] == video_type]
        if video_category:
            df = df[df['video_category'] == video_category]

        result = df.groupby("group", as_index = False)['historyID'].count()["historyID"].mean().astype("int")
        return result

    def create_session_groups(self, df):
        THRESHOLD = 20
        df = df.sort_values("time_stamp", ascending=True)

        df["diff_mins"] = (df["time_stamp"].diff().dt.total_seconds() / 60).fillna(0)
        df["group"] = (df["diff_mins"] > THRESHOLD).cumsum()

        return df

    def interest_trend(self, limit, year=None, video_type=None):
        """
        Finds category trend over the selected year (split into months) or the whole time (years)

        THRESHOLD defines in the top given categories, how many times does the category have to appear to show it as highlighted.
        Basically, what number should justify that channel to be highlighted.

        :param limit: Defines the number of top channels to show (Top 10, 20 etc)
        :param year: If given, the result is in months, else, in distinct number of years found.
        :param video_type: if given, filters the dataframe to video type (reel, video, unavailable)
        :param video_category: if given, filters the dataframe to video category (Music, Blogs etc)
        :return df, channels_top :  Filtered dataframe and a list of channels to be highlighted
        """

        THRESHOLD = 100

        df = self.history_table.copy()
        df = df.assign(Year=df['time_stamp'].dt.year, Month=pd.Categorical(df['time_stamp'].dt.month_name(), categories=self.month_order, ordered=True))

        df = df[df['Year'] == year] if year else df
        df = df[df["video_type"] == video_type] if video_type else df

        month_or_year = "Month" if year else "Year"

        df = df.groupby([month_or_year, "video_category"], as_index=False, observed=True).size()
        df["Rank"] = df.groupby(month_or_year, observed=True)["size"].rank(method="first", ascending=False).astype(int)
        df = df.rename(columns={"video_category": "Video Category",  "size": "Count"})
        df = df[df["Rank"] <= limit]

        threshold = df[month_or_year].nunique() * THRESHOLD // 100
        periods_in_top = df.groupby("Video Category", observed=True)[month_or_year].nunique()
        top_interest = periods_in_top[periods_in_top >= threshold].index.tolist()

        df = df.sort_values([month_or_year, "Rank"]).reset_index(drop=True)
        return df, top_interest

    def find_total_videos(self):
        """
        Total number of unique videos by type
        """

        df = self.history_table.copy()
        result= (
            df.drop_duplicates(subset = "video_url")
            .groupby("video_type", as_index = False)["historyID"].count()
            .rename(columns = {"historyID" : "Count"})
        )
        return result["Count"].to_list() + [result["Count"].sum()]

    def total_number_days(self):
        """
        Finds total number of days
        :return datetime object:
        """

        df = self.history_table.copy()
        result  = df["time_stamp"].max() - df["time_stamp"].min()
        return result

    def total_channels(self):
        """
        Total number of unique channels
        """

        df = self.history_table.copy()
        result = df["channel_url"].nunique()
        return result

    def weekly_forecast(self, periods=4, order=(1, 1, 1), drop_partial_week=True):
        """
        Forecast total weekly counts with ARIMA.
        :return df: history + forecast rows with Week label, value, lower/upper bounds
        """

        df = self.history_table.copy()
        ts = df['time_stamp'].dt.normalize()
        df['week_start'] = ts - pd.to_timedelta(ts.dt.weekday, unit='D')

        series = df.groupby('week_start').size()
        series = series.asfreq('W-MON', fill_value=0)

        if drop_partial_week and ts.max() < series.index[-1] + pd.Timedelta(days=6):
            series = series.iloc[:-1]

        fit = ARIMA(series, order=order).fit()
        fc = fit.get_forecast(steps=periods)
        pred = fc.predicted_mean.clip(lower=0)
        ci = fc.conf_int().clip(lower=0)

        def label(starts):
            return starts.astype(str) + ' - ' + (starts + pd.Timedelta(days=6)).astype(str)

        history = pd.DataFrame({
            'Week': label(series.index), 'Count': series.values, 'Type': 'Actual',
            'Lower': None, 'Upper': None,
        })
        forecast = pd.DataFrame({
            'Week': label(pred.index), 'Count': pred.values, 'Type': 'Forecast',
            'Lower': ci.iloc[:, 0].values, 'Upper': ci.iloc[:, 1].values,
        })

        return pd.concat([history, forecast], ignore_index=True)

    def the_busiest_day(self, category_or_type, limit=20, lower_range=None, upper_range=None, weekday=None):
            """
            Finds the busiest days recorded (pandas version)
            :param category_or_type: Defines whether to show the graph in terms of categories or video types
            :param limit: Defines the number of latest days to show
            :param lower_range: Defines the lower range of dates to consider
            :param upper_range: Defines the upper range of dates to consider
            :return df: Filtered dataframe to the given args
            """

            chosen = "video_category" if category_or_type == "Category" else "video_type"

            df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)
            df["time_stamp"] = pd.to_datetime(df["time_stamp"])
            df["date"] = df["time_stamp"].dt.date
            df["week_day"] = df["time_stamp"].dt.day_name()

            if weekday:
                df = df[df['week_day'] == weekday]

            daily = df.groupby(["date", "week_day", chosen]).size().reset_index(name="type_count")
            daily["total_count"] = daily.groupby("date")["type_count"].transform("sum")

            top_days = daily[["date", "total_count"]].drop_duplicates()\
                        .sort_values(["total_count", "date"], ascending=False).head(limit)["date"]

            result = daily[daily["date"].isin(top_days)].sort_values(["total_count", "date", "type_count"], ascending=False)\
                        .rename(columns={"date": "Date", "week_day": "Day of Week",
                                        chosen: category_or_type,   "type_count": "Sub Count",
                                        "total_count": "Total Count"
                                        })\
                        .reset_index(drop=True)

            dropped = result.drop_duplicates(subset="Date")["Total Count"]

            weekday_total = result.drop_duplicates(subset="Date").groupby("Day of Week", as_index = False)["Total Count"].sum()
            weekday_total["Day of Week"] = pd.Categorical(weekday_total["Day of Week"], categories=self.day_order, ordered=True)

            weekday_total = weekday_total.sort_values("Day of Week").reset_index(drop = True)

            selected_total = (
                result.groupby(category_or_type, as_index=False)["Sub Count"].sum()
                    .sort_values("Sub Count", ascending=False)
            )
            return result, weekday_total, selected_total.sort_values("Sub Count", ascending = False), dropped.sum(), np.ceil(dropped.mean())

    def most_watched_week(self, category_or_type, limit = 20, lower_range=None, upper_range=None):
        """
        Finds start and end of the week where the user watched the most (depending on video type)
        :param lower_range: If given, defines the lower range of dates to consider
        :param lower_range: If given, defines the upper range of dates to consider
        :param category_or_type: Defines whether to show the graph in terms of category or type
        :param limit: Defines number of busiest weeks to show
        :return df: Filtered dataframe to the given args
        """
        chosen = "video_category" if category_or_type == "Category" else "video_type"

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)

        df['time_stamp'] = df['time_stamp'].dt.normalize()

        df['first_day'] = df['time_stamp'] - df['time_stamp'].dt.weekday * pd.Timedelta(days=1)
        df['combined'] = df['first_day'].astype(str) + ' - ' +(df['first_day'] + pd.Timedelta(days=6)).astype(str)

        daily = df.groupby(['combined', chosen]).size().reset_index(name="type_count")

        daily["total_count"] = daily.groupby(['combined'])['type_count'].transform('sum')

        top_weeks = daily[['combined', 'total_count']].drop_duplicates().sort_values(["total_count", "combined"], ascending=False).head(limit)["combined"]

        result = (
            daily[daily["combined"].isin(top_weeks)]
            .sort_values(["total_count", "combined", "type_count"], ascending=False)
            .rename(columns={
                "combined": "Week",
                chosen: category_or_type,
                "type_count": "Sub Count",
                "total_count": "Total Count"
            })
            .reset_index(drop=True)
        )

        dropped = result.drop_duplicates(subset="Week")["Total Count"]

        selected_total = (
            result.groupby(category_or_type, as_index=False)["Sub Count"].sum()
                .sort_values("Sub Count", ascending=False)
        )
        return result, selected_total.sort_values("Sub Count", ascending = False), dropped.sum(), np.ceil(dropped.mean())

    def weekday_vs_weekend_alternative(self, category_or_type, lower_range=None, upper_range=None):
        """
        Finds the average number of videos watched for weekend and weekdays
        :param category_or_type: Defines whether to show the graph in terms of category or type
        :param lower_range: If given, defines the lower range of dates to consider
        :param lower_range: If given, defines the upper range of dates to consider
        :return df: Filtered dataframe to the given args
        """
        time_query , params  = self.date_range_handler(lower_range, upper_range, as_dataframe=False)

        chosen = 'video_category' if category_or_type == 'Category' else 'video_type'

        sql_define_days = f"""
            select
                {chosen},
                round(sum(case when day_type = 'weekday' then avg else 0 end)) as weekday_avg,
                round(sum(case when day_type = 'weekend' then avg else 0 end)) as weekend_avg
            from (
                    select
                        day_type,
                        {chosen},
                        round(count(*) / (case when day_type = 'weekday' then 5 else 2 end), 2) as avg
                    from (
                            select
                                *,
                                case
                                    when weekday(time_stamp) < 5 THEN 'weekday'
                                    else 'weekend'
                                    end AS day_type
                            from watch_history
                            {time_query}
                        ) as t
                    group by day_type, {chosen}
                ) as t
            group by {chosen}
        """

        df = self.con.execute(sql_define_days, params).df().rename(columns = {'video_type' : 'Type', "video_category" : 'Category',  'weekday_avg' : 'Weekday Average', 'weekend_avg' : 'Weekend Average'})

        chosen = 'Category' if category_or_type == 'Category' else 'Type'
        temp = df.assign(Difference = df['Weekday Average'] - df['Weekend Average'])
        avg_diff = temp["Difference"].abs().mean().round(2)

        temp["abs_diff"] = temp["Difference"].abs().round(2)
        max_diff = temp[temp["abs_diff"] == temp["abs_diff"].max()][[chosen, "abs_diff"]]
        min_diff = temp[temp["abs_diff"] == temp["abs_diff"].min()][[chosen, "abs_diff"]]

        df_comp = temp.assign(
            sign = np.where(temp["Difference"] > 0, 'Weekday',
                   np.where(temp["Difference"] < 0, "Weekend", "Equal"))
            ).groupby("sign", as_index = False).size().rename(columns = {"size" : "count"})

        return df, df_comp, avg_diff, self.difference_helper(max_diff, chosen), self.difference_helper(min_diff, chosen)

    def video_length_distribution(
            self,
            lower_range = None,
            upper_range = None,
            video_type = None,
            video_category = None,
            min_count = None,
            max_count = None,
            min_mins = None,
            max_mins = None
        ):
        bins = [0, 2, 6, 11, 21, 31, 61, 101, 201, 301, 601, 1201, float("inf")]

        df = self.date_range_handler(lower_range, upper_range, as_dataframe=True)
        if video_type:
            df = df[df["video_type"] == video_type]

        if video_category:
              df = df[df["video_category"] == video_category]

        result, _ = self.find_count_max(df)

        if min_count:
            result = result[result["count"] >= min_count]

        if max_count:
            result = result[result["count"] <= max_count]

        if min_mins:
            result = result[result["video_length"] >= min_mins]

        if max_mins:
            result = result[result["video_length"] <= max_mins]

        new_df = result.copy()

        result["range"] = pd.cut(result["video_length"], bins=bins, right=False, include_lowest=True)
        new_df = result.groupby(result["range"], as_index = False)["count"].sum().rename(columns = {"count" : 'Total'})
        new_df["range"] = [f"{i.left} to {i.right - 1}" for i in new_df["range"]]

        result["range"] = result["range"].astype(str)
        return result.drop(columns = ["video_url"]), new_df

    def max_video_length(self):
        df = self.history_table.copy()
        return df["video_length"].max()

    def find_count_max(self, df):
        result =  df[df["video_length"] > 0].groupby("video_length", as_index = False)["video_url"].apply(list)
        result["count"] = result["video_url"].apply(lambda x: len(x))

        return result, result["count"].max()

    def difference_helper(self, df, chosen):
        result = [df["abs_diff"].iloc[0], df[chosen].to_list()]
        return result