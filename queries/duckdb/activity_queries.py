import numpy as np


class ActivityQueries:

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

    def difference_helper(self, df, chosen):
        result = [df["abs_diff"].iloc[0], df[chosen].to_list()]
        return result
