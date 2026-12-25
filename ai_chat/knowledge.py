import re


ALWAYS = """
Facts about the data:

- One row represents one viewing record.
- COUNT(*) counts viewing records.
- video_length is measured in minutes.
- video_length represents the video's full duration,
  not necessarily how long the user watched it.
- time_stamp records when the viewing event occurred.
- Do not claim that video duration equals actual watching time.
"""


NOTES = {
    r"streak|in a row|consecutive":
        "Use run_analysis name=streak_analysis. Calculate streaks using "
        "distinct viewing dates.",

    r"binge|rabbit hole|session|in one sitting":
        "A session is views with gaps of 20 minutes or less. "
        "Use longest_rabbit_hole or average_number_videos_per_session.",

    r"neglect|forgot|stopped watching|used to watch":
        "Use run_analysis name=the_longest_untouched_channel.",

    r"forecast|predict|next (week|month)":
        "Use weekly_forecast. Clearly label the result as an estimate.",

    r"busiest":
        "Use the_busiest_day or most_watched_week.",

    r"weekend|weekday":
        "Use weekday_vs_weekend.",

    r"hours watched|watching hours|time spent watching":
        "IMPORTANT: video_length is the full duration of a video, not "
        "actual watch duration. Do not calculate watching hours using "
        "SUM(video_length). Use COUNT(*) to analyse viewing activity "
        "instead, and explicitly explain that it is a proxy.",

    r"top 30|favourite channels|favorite channels":
        "For category rankings among the top 30 channels, first identify "
        "the 30 channels with the most viewing records. Then assign each "
        "channel its most frequently watched video_category. Count "
        "distinct channels by that primary category. Explain this "
        "classification method.",

    r"animated|animation|anime|cartoon":
        "Do not assume Film & Animation means an individual video is "
        "animated. Exclude reels when requested using video_type. "
        "Use titles and categories to find likely candidates, but "
        "clearly label heuristic classifications as unverified."
}


def notes_for(text):

    found = [
        note
        for pattern, note in NOTES.items()
        if re.search(pattern, text, re.IGNORECASE)
    ]

    return "\n".join([
        ALWAYS,
        *found
    ])