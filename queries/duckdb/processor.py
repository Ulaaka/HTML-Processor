from .channels_queries import ChannelQueries
from .videos_queries import VideoQueries
from .trends_queries import TrendQueries
from .forecast_queries import ForecastQueries
from .activity_queries import ActivityQueries
from .records_queries import RecordQueries
from .overview_queries import OverviewQueries
from .base_queries import BaseQueries


class QueryProcessorDuck(
    ChannelQueries,
    VideoQueries,
    TrendQueries,
    ForecastQueries,
    ActivityQueries,
    RecordQueries,
    OverviewQueries,
    BaseQueries,
):
    """
    Contains the functions for querying the watch history table
    """
