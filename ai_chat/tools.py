from datetime import date


def make_tools(query):
    """query is a QueryProcessorDuck already tied to the logged-in user."""

    def history(start_date="", end_date=""):
        low = date.fromisoformat(start_date).isoformat() if start_date else None
        # end of day, otherwise most of the last day is left out
        high = f"{date.fromisoformat(end_date)} 23:59:59.999999" if end_date else None
        return query.date_range_handler(low, high, as_dataframe=True)

    def top(columns, start_date, end_date, limit):
        limit = max(1, min(int(limit), 20))
        counts = history(start_date, end_date).groupby(columns).size()
        return counts.sort_values(ascending=False).head(limit).reset_index(name="views").to_json(orient="records")

    def watch_summary(start_date: str = "", end_date: str = "") -> str:
        """Count views, unique videos and unique channels.

        Args:
            start_date: First day, YYYY-MM-DD. Empty for no limit.
            end_date: Last day, YYYY-MM-DD. Empty for no limit.
        """
        df = history(start_date, end_date)
        return str({"views": len(df), "unique_videos": df["video_url"].nunique(),
                    "unique_channels": df["channel_url"].nunique()})

    def top_channels(start_date: str = "", end_date: str = "", limit: int = 5) -> str:
        """List the most watched channels.

        Args:
            start_date: First day, YYYY-MM-DD. Empty for no limit.
            end_date: Last day, YYYY-MM-DD. Empty for no limit.
            limit: How many to return, at most 20.
        """
        return top(["channel_name"], start_date, end_date, limit)

    def top_categories(start_date: str = "", end_date: str = "", limit: int = 5) -> str:
        """List the most watched video categories.

        Args:
            start_date: First day, YYYY-MM-DD. Empty for no limit.
            end_date: Last day, YYYY-MM-DD. Empty for no limit.
            limit: How many to return, at most 20.
        """
        return top(["video_category"], start_date, end_date, limit)

    def search_titles(keyword: str, limit: int = 10) -> str:
        """Find watched videos whose title contains a word or phrase.

        Args:
            keyword: Text to look for in titles.
            limit: How many examples to return, at most 20.
        """
        df = history()
        found = df[df["video_name"].str.contains(keyword, case=False, regex=False)]
        limit = max(1, min(int(limit), 20))
        examples = found["video_name"].drop_duplicates().head(limit).tolist()
        return str({"matching_views": len(found), "example_titles": examples})

    def top_videos(start_date: str = "", end_date: str = "", limit: int = 5) -> str:
        """List the titles of videos watched in a date range, most watched first.

        Args:
            start_date: First day, YYYY-MM-DD. Empty for no limit.
            end_date: Last day, YYYY-MM-DD. Empty for no limit.
            limit: How many to return, at most 20.
        """
        return top(["video_name"], start_date, end_date, limit)

    return [watch_summary, top_channels, top_categories, search_titles, top_videos]