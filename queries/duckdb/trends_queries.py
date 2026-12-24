import pandas as pd
import numpy as np


class TrendQueries:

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
