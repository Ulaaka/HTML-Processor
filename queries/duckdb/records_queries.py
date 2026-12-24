import pandas as pd
import numpy as np


class RecordQueries:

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

    def binge_watch_detection(self, lower_range=None, upper_range=None):
        pass
