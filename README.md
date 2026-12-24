<h1 align="center">YouTube Watch History Analyser</h1>

<p align="center">
  Dashboard which turns your YouTube watch history into interactive charts
</p>

<!-- Add a screenshot or GIF of the dashboard here, e.g.:
![Dashboard preview](docs/preview.png)
-->

A mini project for discovering insights in your YouTube watch history. Export it, load it once, then explore what you watch, when you watch it, what you keep coming back to, and how your habits change over time.

**Pipeline:** parse HTML → enrich videos with API → store in DB → query with SQL + pandas → plot with Dash

## Contents

- [Demo](#demo)
- [Key features](#key-features)
- [Getting started](#getting-started)
  1. [Clone the repository](#1-clone-the-repository)
  2. [Export your watch history](#2-export-your-watch-history)
  3. [Get your credentials](#3-get-your-credentials)
  4. [Create the .env file](#4-create-the-env-file)
  5. [Choose a database](#5-choose-a-database)
  6. [Run the app](#6-run-the-app)
- [Dashboard pages](#dashboard-pages)
- [Project structure](#project-structure)
- [Acknowledgements](#acknowledgements)
- [Conclusion](#conclusion)

---

## Demo

https://github.com/user-attachments/assets/8c13324d-7347-407c-a53e-016da4dc41d2

## Key features

### Data ingestion

- **Async + batch requests.** Video IDs are sent to the YouTube Data API in batches of 50 (the maximum allowed). Using `aiohttp` + `asyncio`, up to 10 requests are processed at the same time. This reduces the number of API calls and cuts processing time by roughly 20% compared to sequential requests.
- **HTML parsing with BeautifulSoup.** The Takeout file (~46 MB for my history) is parsed using `BeautifulSoup` + `lxml`, split into chunks of 40 entries and processed with a `ThreadPoolExecutor`. Ads (entries marked `Details:`) and non-video links are skipped.
- **Enrichment.** Each video is matched with its duration and category (Music, Gaming, Education, etc.). Videos of 3 minutes or less are labelled `reel`, while longer ones are labelled `video`. Deleted or private videos are kept and labelled `unavailable`.

### Two database options

DuckDB works now; MySQL support is [coming later](#mysql-status). Both are designed to use the same `watch_history` schema and a `UNIQUE (video_url, time_stamp)` constraint, so re-importing the same file never creates duplicates.

### Processing with SQL + pandas

SQL is used wherever it is preferred (aggregations, `RANK() OVER (PARTITION BY ...)`, etc.), and pandas handles the rest. Polars could be used instead of pandas, but given the size of the file the difference would be marginal, so I stuck with pandas.

---

## Getting started

Follow the steps in order. Steps 1–5 are setup, and apply whether you run the app locally or with Docker.

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd <your-repo-folder>
```

### 2. Export your watch history

1. Go to [Google Takeout](https://takeout.google.com/).
2. Deselect everything, then select **YouTube and YouTube Music**.
3. Export and download the archive, then find `watch-history.html` inside it.
4. Copy it into `data_folder/` at the project root:

   ```bash
   mkdir -p data_folder
   cp "/path/to/Takeout/YouTube and YouTube Music/history/watch-history.html" data_folder/
   ```

   The final path should be exactly `data_folder/watch-history.html`.

### 3. Get your credentials

- **YouTube API key:** create one in the [Google Cloud Console](https://console.cloud.google.com/) and enable **YouTube Data API v3**.
- **Gmail app password:** create one under [Google Account App Passwords](https://myaccount.google.com/apppasswords). It is used to send verification emails.

### 4. Create the .env file

Create a `.env` file in the project root. It is git-ignored, so it is not part of the repo.

```env
YOUTUBE_API=your_api_key_here

# Flask login and Django email
SECRET_KEY=your_flask_secret_key
DJANGO_SECRET_KEY=your_django_secret_key
EMAIL_HOST_USER=your_gmail_address
EMAIL_HOST_PASSWORD=your_gmail_app_password

# Only needed for the MySQL option
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your_database_password
DATABASE_NAME=youtube_database
```

### 5. Choose a database

#### MySQL status

**The MySQL version is not working at the moment.** Some files have not been updated yet.So please use DuckDB for now.

#### Option A: DuckDB (default, zero setup)

The database file `watch_history.duckdb` and its table are created automatically the first time `DatabaseDuck()` runs.

`queries/query_connection.py` should contain:

<!-- TODO: check this snippet against query_connection.py -->
```python
from database.database_connection_duckdb import DatabaseDuck
from queries.db_queries_duckdb import QueryProcessorDuck

db = DatabaseDuck()
```

#### Option B: MySQL (not working yet)

These steps are kept for when support is added.

1. Create the database and table by running the MySQL block from the top of the `database_creation` file (everything above the "Translated to duckDB here" comment):

   ```sql
   CREATE DATABASE IF NOT EXISTS youtube_database;
   USE youtube_database;

   CREATE TABLE IF NOT EXISTS watch_history (
       historyID      INT AUTO_INCREMENT PRIMARY KEY,
       video_url      VARCHAR(255) NOT NULL,
       video_name     VARCHAR(255) NOT NULL,
       video_type     VARCHAR(255) NOT NULL,
       video_category VARCHAR(255) NOT NULL,
       channel_url    VARCHAR(255) NOT NULL,
       channel_name   VARCHAR(255) NOT NULL,
       time_stamp     DATETIME,
       INDEX video_index (video_name),
       INDEX channel_date_index (channel_name, time_stamp)
   );

   ALTER TABLE watch_history
   ADD UNIQUE KEY uq_video_time (video_url, time_stamp);
   ```

2. Fill in the `DATABASE_*` values in `.env` (step 4).
3. Point `queries/query_connection.py` at the MySQL classes:

   ```python
   from queries.db_queries import QueryProcessor

   query = QueryProcessor()   # opens the MySQL connection itself
   ```

> **Using MySQL with Docker?** Inside a container, `localhost` means the container itself. If MySQL runs on your own machine, set `DATABASE_HOST=host.docker.internal`. On Linux, also add `--add-host=host.docker.internal:host-gateway` to `docker run`.

### 6. Run the app

Pick **one** of the following, then open <http://localhost:8050>.

#### Run locally

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -c "import nltk; nltk.download('stopwords')"   # first time only
python app.py
```

`mysql-connector-python` is only needed for the MySQL option.

#### Run with Docker Compose

```bash
docker compose up --build
```

#### Run with Docker

```bash
docker build -t html_processor .
docker run --rm -p 8050:8050 --env-file .env --name html_processor html_processor
```

#### Run from Docker Desktop

1. Build the image with the `docker build` command above.
2. Open **Images** and click **Run** next to `html_processor`.
3. Expand **Optional settings**, set **Container name** to `html_processor` and **Host port** to `8050`, and add the variables from your `.env` under **Environment variables**.
4. Click **Run**.

---

## Dashboard pages

```text
Home
├── Highlights
│   ├── First watched
│   ├── Last watched
│   ├── Longest titles
│   └── Random day
├── Channels
│   ├── Most watched
│   ├── Channel of the month
│   ├── Forgotten favourites
│   ├── Channel Trend
│   ├── Channel Network
│   └── Rabbit Hole
├── Content
│   ├── Most watched content
│   ├── Format mix (video vs reel)
│   ├── Format trend
│   ├── Heatmap
│   ├── Interests (categories)
│   ├── Favorite words
│   ├── Interest Trend
│   └── Unavailable videos
├── Time Patterns
│   ├── Time of day
│   ├── Day trend
│   ├── Last days
│   ├── Weeks trend
│   ├── Months trend
│   ├── Quarters trend
│   └── Years trend
└── Habits
    ├── Explorer
    ├── Busiest days
    ├── Busiest weeks
    ├── Weekend vs weekday
    └── Streaks
```

## Project structure

```text
.
├── app.py
├── requirements.txt
├── README.md
├── Dockerfile
├── compose.yaml
├── .env
├── .gitignore
├── .dockerignore
├── assets
│   ├── style.css
│   ├── reset_form.html               # Verification email content form
│   └── youtube_logo.png
├── utils
│   └── helpers                       # Password, email verification and page ID funcs
├── database
│   ├── database_connection_duckdb.py
│   ├── database_connection.py
│   └── database_creation             # Database scripts (MySQL and DuckDB)
├── main
│   ├── html_parser.py
│   ├── html_processor.py
│   ├── requests.py
│   └── visual.py                     # Visual funcs for figures and widgets
├── pages
│   ├── login
│   ├── register
│   ├── reset_code                    # Verification code page
│   ├── reset_password                # Password reset page
│   ├── upload                        # Watch history upload page
│   ├── channels_sub
│   │   ├── channel_month_topic.py
│   │   ├── channel_trend_topic.py
│   │   ├── channels_network_topic.py
│   │   ├── channels_side_bar.py
│   │   ├── forgotten_favorites_topic.py
│   │   ├── most_watched_topic.py
│   │   └── rabbit_hole.py
│   ├── channels.py
│   ├── content_sub
│   │   ├── content_side_bar.py
│   │   ├── favorite_words_topic.py
│   │   ├── format_mix_topic.py
│   │   ├── format_trend_topic.py
│   │   ├── heatmap_topic_former.py
│   │   ├── heatmap_topic.py
│   │   ├── interest_trend_topic.py
│   │   ├── interests_topic.py
│   │   ├── length_distribution_topic.py
│   │   ├── most_watched_content_topic.py
│   │   └── unavailable_topic.py
│   ├── content.py
│   ├── habits_sub
│   │   ├── busiest_days_topic.py
│   │   ├── busiest_weeks_topic.py
│   │   ├── explorer_topic.py
│   │   ├── habits_sidebar.py
│   │   ├── streaks_topic.py
│   │   └── weekend_weekday_topic.py
│   ├── habits.py
│   ├── highlight_sub
│   │   ├── first_watched_topic.py
│   │   ├── highlight_side_bar.py
│   │   ├── last_watched_topic.py
│   │   ├── longest_titles_topic.py
│   │   └── random_day_topic.py
│   ├── highlight.py
│   ├── home.py
│   ├── time_patterns_sub
│   │   ├── day_trend_topic.py
│   │   ├── last_days_topic.py
│   │   ├── months_trend_topic.py
│   │   ├── quarters_trend_topic.py
│   │   ├── time_day_topic.py
│   │   ├── time_patterns_sidebar.py
│   │   ├── weeks_trend_topic.py
│   │   └── years_trend_topic.py
│   └── time_patterns.py
└── queries
    ├── db_queries_duckdb.py
    ├── db_queries.py
    └── query_connection.py
```

---

## Acknowledgements

- The layout is based on the [multi_page_path_variables](https://github.com/AnnMarieW/dash-multi-page-app-demos/tree/main/multi_page_path_variables) example, with additional pages, navigation bars and graphs built on top.
- The async + batch-request approach was based on these two articles:
  - [aiohttp + asyncio vs requests: comparing Python HTTP libraries](https://dev.to/ashutoshsarangi/aiohttp-asyncio-vs-requests-comparing-python-http-libraries-46j9)
  - [Asynchronous HTTP requests with Python (GeeksforGeeks)](https://www.geeksforgeeks.org/python/asynchronous-http-requests-with-python/)
- BeautifulSoup + lxml:
  - [How to Use lxml with BeautifulSoup in Python](https://www.geeksforgeeks.org/python/how-to-use-lxml-with-beautifulsoup-in-python/)
- Some of the graphs and tables were built by modifying code from these resources:
  - [Clickable Hyperlinks in Plotly Dash DataTable](https://stackoverflow.com/questions/70205486/clickable-hyperlinks-in-plotly-dash-datatable)
  - [Heatmaps - A Complete Guide](https://plotly.com/blog/heatmap-guide/)
  - [Dot Plots - A Complete Guide (with 12 Examples)](https://plotly.com/blog/dot-plot-guide/)
  - [Treemap Charts in Python](https://plotly.com/python/treemaps/)
  - [dcc.DatePickerRange](https://dash.plotly.com/dash-core-components/datepickerrange)
  - [Pie Charts in Python](https://plotly.com/python/pie-charts/)
  - [Polar Charts in Python](https://plotly.com/python/polar-chart/)
  - [Bump Chart Guide](https://plotly.com/blog/bump-chart-guide/)
- Authentication pages are based on:
  - [google-auth-flask-session](https://github.com/leberber/google-auth-flask-session/blob/main/pages/login.py)
- Some helper functions in the utils folder were based on or inspired by:
  - [Email validity checker](https://www.geeksforgeeks.org/python/check-if-email-address-valid-or-not-in-python/)
  - [Send digits via email](https://sendlayer.com/blog/how-to-send-email-with-django/)
  - [Password validity checker](https://stackoverflow.com/a/41118085)

---

## Conclusion

This was a fun project that helped me better understand async requests, scraping HTML files with BeautifulSoup, working with two different databases and, lastly, building graphs with Dash and Plotly.