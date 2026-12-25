import inspect

import pandas as pd

ANALYSES = {
    "the_most_watched_channel_pareto": "top channels and their share of all views",
    "most_watched_channel_alternative": "top channels split by video type",
    "most_watched_channel_per_month": "favourite channel in each month",
    "the_longest_untouched_channel": "channels not watched for a long time",
    "number_of_unique_channels_watched_month": "channels watched in one month (year, month)",
    "channel_trend": "top channels over time",
    "channels_network": "channels often watched one after another",
    "the_most_watched_videos": "most rewatched videos",
    "the_most_repeated_words": "most common words in titles",
    "the_longest_titled_video": "longest video titles",
    "first_last_videos_ever_watched": "first (or newest) videos watched",
    "unavailable_videos": "videos no longer available",
    "video_length_preference": "views by video type",
    "video_length_trend_over_month": "video types month by month",
    "video_length_distribution": "views by video length",
    "max_video_length": "longest video length",
    "last_days_trend": "daily views for the latest days",
    "daily_trend": "what was watched on one day, by hour (day)",
    "weekly_trend_updated": "trend over recent weeks",
    "monthly_trend_updated": "trend over recent months",
    "quarter_trend_updated": "trend by quarter (year)",
    "yearly_trend_update": "trend by year",
    "interest_trend": "category interests over time",
    "weekly_forecast": "forecast of views for coming weeks",
    "time_of_the_day": "views by hour of day",
    "date_type_time_func": "videos watched at a time of day (time_of_day)",
    "weekday_vs_weekend": "weekday compared with weekend",
    "weekday_vs_weekend_alternative": "which categories differ most between weekday and weekend",
    "streak_analysis": "longest runs of days in a row",
    "longest_rabbit_hole": "longest single binge session",
    "average_number_videos_per_session": "typical videos per sitting",
    "the_busiest_day": "days with the most views",
    "most_watched_week": "weeks with the most views",
    "calendar_heatmap": "each day of one month (year, month)",
    "calendar_heatmap_generic": "each day of one year (year)",
    "all_months": "months that have data (year)",
    "random_day_discovery": "what was watched on a random day",
    "interest_analysis": "top categories",
    "distinct_categories": "number of different categories",
    "unique_type_find": "kinds of YouTube link watched",
    "find_total_videos": "unique videos per type, then the total",
    "total_number_days": "time between first and last view",
    "total_channels": "number of different channels",
    "first_day": "date of the first view",
    "last_day": "date of the latest view",
    "all_years": "years that have data",
}
MAX_CHARS = 3000


def to_text(value):
    """Turn whatever a query method returns into short text for the model."""
    if isinstance(value, pd.DataFrame):
        rows = value.head(20).to_json(orient="records", date_format="iso")
        return f"{len(value)} rows. First 20: {rows}" if len(value) > 20 else rows
    if isinstance(value, dict):
        top = sorted(value.items(), key=lambda item: item[1], reverse=True)[:20]
        return str(top)
    if isinstance(value, tuple):
        return "\n".join(to_text(part)[:900] for part in value)
    if isinstance(value, (list, set)):
        return str(list(value)[:50])
    return str(value)


def make_analysis_tool(query, shown=None):
    def run_analysis(name: str, start_date: str = "", end_date: str = "", year: int = 0,
                     month: str = "", day: str = "", category: str = "", video_type: str = "",
                     breakdown: str = "Category", time_of_day: str = "", limit: int = 10,
                     show_table: bool = False) -> str:
        if name not in ANALYSES:
            return "Unknown analysis. Choose from: " + ", ".join(ANALYSES)
        if not query.first_day():
            return "No history."

        method = getattr(query, name)
        wanted = inspect.signature(method).parameters
        limit = max(1, min(int(limit), 20))
        asked_year, year = int(year), int(year) or query.last_year()
        day = day or str(query.last_day())
        available = {
            "lower_range": start_date or None,
            "upper_range": f"{end_date} 23:59:59.999999" if end_date else None,
            "video_category": category or None,
            "video_type": video_type or None,
            "category_or_type": "Type" if breakdown.lower() == "type" else "Category",
            "time": time_of_day.lower() or None,
            "limit": limit,
            "video_limit": limit,
            "current_date": day,
            "random_date": query.random_date() if name == "random_day_discovery" else None,
        }
        # these two cover all years unless the user names one
        all_time = name in ("channel_trend", "interest_trend") and not asked_year
        available["year"] = None if all_time else year
        if name == "number_of_unique_channels_watched_month":
            number = pd.to_datetime(month, format="%B").month if month else query.last_day().month
            available.update(year_choice=year, month_choice=number)
        if name == "calendar_heatmap":
            available["month"] = month.title() or query.last_day().strftime("%B")

        result = method(**{k: v for k, v in available.items() if k in wanted})
        # some methods return several things; the first table is the main one
        parts = result if isinstance(result, tuple) else (result,)
        table = next((part for part in parts if isinstance(part, pd.DataFrame)), None)
        result = method(
            **{
                k: v
                for k, v in available.items()
                if k in wanted
            }
        )

        parts = (
            result
            if isinstance(result, tuple)
            else (result,)
        )

        table = next(
            (
                part
                for part in parts
                if isinstance(part, pd.DataFrame)
            ),
            None
        )

        if table is not None and show_table and shown is not None:
            shown.append((
                "table",
                ANALYSES[name].capitalize(),
                table.head(50)
            ))

        return to_text(result)[:MAX_CHARS]

    menu = "\n".join(f"{name}: {about}" for name, about in ANALYSES.items())
    run_analysis.__doc__ = f"""Run one of the app's built-in analyses of the user's history.

Analyses:
{menu}

Args:
    name: One analysis name from the list.
    start_date: YYYY-MM-DD, or empty.
    end_date: YYYY-MM-DD, or empty.
    year: For analyses marked (year). 0 means the latest.
    month: Month name such as March, or empty.
    day: YYYY-MM-DD for one day, or empty.
    category: Video category filter, or empty.
    video_type: Video type filter, or empty.
    breakdown: Category or Type.
    time_of_day: morning, afternoon, evening, night, or empty.
    limit: How many results, at most 20.
    show_table: True when the user asks to see a table.
"""
    return run_analysis