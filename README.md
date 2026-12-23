<h1 align="center">YouTube Watch History Analyser</h1>

<p align="center">
  Dashboard which turns your YouTube Watch History into interactive charts
</p>

<!-- Add a screenshot or GIF of the dashboard here, e.g.:
![Dashboard preview](docs/preview.png)
-->
Mini project for discovering YouTube watch history insights.
Export YouTube watch history and load it once, and explore what, when, which you watch and keep coming back to, and how your habits change over time.

**Pipeline:** parse HTML → enrich videos with API → DB storage → query with (SQL + pandas) → plot with Dash.

## Contents
- [Demo](#demo-video)
- [Key features](#key-features)
- [Project structure](#project-structure)
- [Installation](#installation)
- [Docker](#docker)
- [Connecting to the database (2 ways)](#connecting-to-the-database-2-ways)
- [Usage](#usage)
- [Acknowledgements](#acknowledgements)
- [Conclusion](#conclusion)

---
## Demo video

https://github.com/user-attachments/assets/8c13324d-7347-407c-a53e-016da4dc41d2

## Key features

### Data ingestion

- **Async + batch requests.** Video IDs are sent to the YouTube Data API in batches of 50 (the maximum allowed). Using `aiohttp` + `asyncio`, up to 10 requests are processed at the same time. This reduces the number of API calls and cuts processing time by roughly 20% compared to sequential requests.
- **HTML parsing with BeautifulSoup.** The Takeout file (~46 MB for my history) is parsed using `BeautifulSoup` + `lxml`, split into chunks of 40 entries and processed with a `ThreadPoolExecutor`. Ads (entries marked `Details:`) and non-video links are skipped.
- **Enrichment.** Each video is matched with its duration and category (Music, Gaming, Education, etc.). Videos of 3 minutes or less are labelled `reel`, while longer ones are labelled `video`. Deleted or private videos are kept and labelled `unavailable`.

### Two database options

It allows for DuckDB and MySQL, both using the same `watch_history` schema and a `UNIQUE (video_url, time_stamp)` constraint, so re-importing the same file never creates duplicates.

### Processing with pandas + SQL

SQL was used wherever it is preferred (aggregations, `RANK() OVER (PARTITION BY ...)` etc.), and pandas handled the rest.

Instead of pandas, polars can be used, but given the size of the file, the difference would be marginal. So, I made a decision to stick with pandas.

### Graphs, organised as a tree
The structure of Pages:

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

---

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
│   └── youtube_logo.png
├── data_folder
│   └── watch-history.html            # Your watch history
├── database
│   ├── database_connection_duckdb.py
│   ├── database_connection.py
│   └── database_creation             # Contains script for database creation (for both MySQL and DuckDB)
├── load_data.py
├── main
│   ├── html_parser.py
│   ├── html_processor.py
│   ├── organiser.py
│   ├── requests.py
│   └── visual.py                     # Contains visual funcs for figures and widgets
├── pages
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
├── queries
│   ├── db_queries_duckdb.py
│   ├── db_queries.py
│   └── query_connection.py

```

## Installation

### 1. Clone and install dependencies

`mysql-connector-python` is only needed if you choose the MySQL option.

```bash
python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

Download the NLTK stop-word list once:

```bash
python -c "import nltk; nltk.download('stopwords')"
```

### 2. Step by step on how to get your watch history

1. Go to [Google Takeout](https://takeout.google.com/).
2. Deselect everything first and then select **YouTube and YouTube Music**.
3. Export and download the archive, then find `watch-history.html` inside it.
4. Create `data_folder/` at the project root (if it isn't already there) and copy the history into it:

   ```bash
   mkdir -p data_folder
   cp /path/to/Takeout/YouTube\ and\ YouTube\ Music/history/watch-history.html data_folder/
   ```

   It should be exactly: `data_folder/watch-history.html`.

### 3. YouTube API key, Email Host and env

Create a key in the [Google Cloud Console](https://console.cloud.google.com/) (enable **YouTube Data API v3**), then create a `.env` file in the project root (it is git-ignored, so it is not part of the repo)

You will need to create a gmail app password (EMAIL_HOST_PASSWORD in env) from [Google Account App Password](https://myaccount.google.com/apppasswords?pli=1&rapt=AEjHL4NrXmNPNO-Si6UDjeAeXrtarYomuS5lAU3cMsmRQyALsybGA_p19Cd-CBH8stb00nM2JUfiT-aRkQJN832iUUkehVodm_I9-K9_X71QeDlehQkSPH0)

```env
YOUTUBE_API=your_api_key_here

# Only needed for the MySQL option
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your password
DATABASE_NAME=youtube database

SECRET_KEY = your secret key to use for flask login
EMAIL_HOST_USER= host email
EMAIL_HOST_PASSWORD= host password
DJANGO_SECRET_KEY = django secret key

```

---

## Docker

### Build

```bash
docker build -t html_processor .
```

### Run (CLI)

```bash
docker run --rm -p 8050:8050 --name html_processor html_processor
```

Open either `http://localhost:8050` or `http://127.0.0.1:8050`.

### Run with Compose

```bash
docker compose up --build
```

### Run from Docker Desktop

1. Open **Images** in Docker Desktop and click **Run** next to `html_processor`.
2. Expand **Optional settings**, set **Container name** to `html_processor`, and set **Host port** to `8050` (container port `8050`).
3. Click **Run**, then open `http://localhost:8050`.

---

## Connecting to the database (2 ways)

### Option 1: DuckDB (default, zero setup)

The database file `watch_history.duckdb` and the table are created automatically the first time `DatabaseDuck()` runs.

`queries/query_connection.py`:

```python
from database.database_connection_duckdb import DatabaseDuck
from queries.db_queries_duckdb import QueryProcessorDuck

db = DatabaseDuck()
query = QueryProcessorDuck(db)
```

Load your history once by running `load_data.py` with your file name in `data_folder` (it must exist):

```python
import os
from main.html_parser import HTML_Parser
from main.html_processor import HTML_Processor
from queries.query_connection import db

parser = HTML_Parser(os.path.join("data_folder", "watch-history.html"))
HTML_Processor(parser.history_list, db)
```

```bash
python load_data.py
```

### Option 2: MySQL

**1) Create the database and table.** Run the MySQL block from the top of the `database_creation` file (everything above the "Translated to duckDB here" comment):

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

**2) Add your credentials** to `.env` (`DATABASE_HOST`, `DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_NAME`, see above).

**3) Point `queries/query_connection.py` at the MySQL classes:**

```python
from queries.db_queries import QueryProcessor

query = QueryProcessor()   # opens the MySQL connection itself
```

**4) Load your history.** `HTML_Processor` is wired to DuckDB, so for MySQL call the insert directly:

```python
import os
from main.html_parser import HTML_Parser
from queries.query_connection import query

parser = HTML_Parser(os.path.join("data_folder", "watch-history.html"))
query.insert_history(parser.history_list)
```

---

## Usage

```bash
python load_data.py     # Running once is enough
python app.py
```

---

## Acknowledgements
- The layout is based on the example [multi_page_path_variables](https://github.com/AnnMarieW/dash-multi-page-app-demos/tree/main/multi_page_path_variables) and additional pages, navigation bars, and graphs were built on top.
- The async + batch-request approach was based on these two articles:
  - [aiohttp + asyncio vs requests: comparing Python HTTP libraries](https://dev.to/ashutoshsarangi/aiohttp-asyncio-vs-requests-comparing-python-http-libraries-46j9)
  - [Asynchronous HTTP requests with Python (GeeksforGeeks)](https://www.geeksforgeeks.org/python/asynchronous-http-requests-with-python/)
- BeautifulSoup lxml approach resources can be found here:
  - [How to Use lxml with BeautifulSoup in Python](https://www.geeksforgeeks.org/python/how-to-use-lxml-with-beautifulsoup-in-python/)
- Some of the graphs and tables were built by modifying the code the resources below provided:
  - [Clickable Hyperlinks in Plotly Dash DataTable](https://stackoverflow.com/questions/70205486/clickable-hyperlinks-in-plotly-dash-datatable)
  - [Heatmaps - A Complete Guide](https://plotly.com/blog/heatmap-guide/)
  - [Dot Plots - A Complete Guide (with 12 Examples)](https://plotly.com/blog/dot-plot-guide/)
  - [Treemap Charts in Python](https://plotly.com/python/treemaps/)
  - [dcc.DatePickerRange](https://dash.plotly.com/dash-core-components/datepickerrange)
  - [Pie Charts in Python](https://plotly.com/python/pie-charts/)
  - [Polar Charts in Python](https://plotly.com/python/polar-chart/)
  - [Bump Chart Guide](https://plotly.com/blog/bump-chart-guide/)
- Authentication pages based on:
  - [google-auth-flask-session]([https://plotly.com/blog/bump-chart-guide/](https://github.com/leberber/google-auth-flask-session/blob/main/pages/login.py))
- Some of the helper functions in utils folder were based on/inspired from:
  - [Email validity Checker](https://www.geeksforgeeks.org/python/check-if-email-address-valid-or-not-in-python/)
  - [Send digits via email](https://sendlayer.com/blog/how-to-send-email-with-django/)
  - [Password validity checker](https://stackoverflow.com/a/41118085)

---

## Conclusion

This was a fun project that helped me better understand async requests, scraping HTML files using BeautifulSoup, working with 2 different databases, and, lastly, working with Dash Plotly to build the graphs.
