import re
import pandas as pd


class OverviewQueries:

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

    def distinct_categories(self):
        """
        Finds distinct categories found in watch history
        """

        df = self.history_table.copy()
        result = df['video_category'].nunique()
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
