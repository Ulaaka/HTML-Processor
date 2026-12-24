import pandas as pd


class VideoQueries:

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

    def find_count_max(self, df):
        result =  df[df["video_length"] > 0].groupby("video_length", as_index = False)["video_url"].apply(list)
        result["count"] = result["video_url"].apply(lambda x: len(x))

        return result, result["count"].max()

    def max_video_length(self):
        df = self.history_table.copy()
        return df["video_length"].max()
