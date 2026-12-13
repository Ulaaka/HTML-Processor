

https://github.com/user-attachments/assets/ad1271b2-090f-4b9e-8ffa-80e5a206c359

<h1 align="center">YouTube Watch History Analyser</h1>

<p align="center">
  Dashboard which turns your Youtube Watch History into interactive charts
</p>

<!-- Add a screenshot or GIF of the dashboard here, e.g.:
![Dashboard preview](docs/preview.png)
-->
 Mini project for discovering youtube watch history insights.
 Export YouTube watch history and load it once, and explore what, when, which you watch and keeps coming back to and how your habits change over time.

**Pipeline:** parse HTML → enrich videos with API→ DB storage → query with (SQL + pandas) → plot with Dash.

## Contents
- [Demo](#demo-video)
- [Key features](#key-features)
- [Project structure](#project-structure)
- [Installation](#installation)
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
- 
### Two database options

It allows for DuckDB and MySQL, both using the same `watch_history` schema and a `UNIQUE (video_url, time_stamp)` constraint, so re-importing the same file never creates duplicates.

### Processing with pandas + SQL

SQL was used wherever it is preferred (aggregations, `RANK() OVER (PARTITION BY ...)` etc., and pandas handled the rest.

Instead of pandas, polars can be used, but given the size of the file, the difference would be marginal.So, i made a decision to stuck with pandas.

### Graphs, organised as a tree
The structure of Pages:

```
Home
├── Highlights
│   ├── First watched
│   ├── Last watched
│   ├── Longest titles
│   └── Random day
├── Channels
│   ├── Most watched
│   ├── Channel of the month
|   ├── Forgotten favourites
|   ├── Channel Trend
|   ├── Channel Network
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

```
.
├── app.py                  # Dash entry
├── requests.py             # YouTube Data API calls
├── html_parser.py          # BeautifulSoup parsing and enrichment
├── html_processor.py       # Inserts the parsed list into DuckDB
├── query_connection.py     # Allows for using the same 'query' connection
├── organiser.py            # Temp file with a func for organising page IDs
├── load_data.py            # Loads HTML history
├── database/
│   ├── database_connection_duckdb.py # DuckDB
│   ├── database_creation             # MySQL schema and DuckDB translation
│   └── database_connection.py        # MySQL
├── queries/
│   ├── db_queries_duckdb.py
│   └── db_queries.py                 # MySQL
├── assets/
│   └── style.css                     # App style
├── pages/
│   ├── home.py
│   ├── highlight.py
│   ├── highlight_sub/
│   ├── channels.py
│   ├── channels_sub/
│   ├── content.py
│   ├── content_sub/
│   ├── time_patterns.py
│   ├── time_patterns_sub/
│   ├── habits.py
│   └── habits_sub/
├── watch_history.duckdb              # Created automatically on first run
├── .env
└── data_folder/
    └── watch-history.html            # Your watch history
```

## Installation

### 1. Clone and install dependencies

`mysql-connector-python` is only needed if you choose the MySQL option.

```bash
python -m venv .venv
source .venv/bin/activate 

pip install dash dash-bootstrap-components pandas numpy nltk \
            beautifulsoup4 lxml python-dateutil aiohttp requests \
            python-decouple duckdb mysql-connector-python
```

Download the NLTK stop-word list once:

```bash
python -c "import nltk; nltk.download('stopwords')"
```

### 2. Step by step on how to get your watch history

1. Go to [Google Takeout](https://takeout.google.com/).
2. Deselect everything first and then select the last **YouTube and YouTube Music**.
3. Export and download the archive, then find `watch-history.html` inside it.
4. In the main, create a folder named `data_folder` and copy the history into it:

   ```bash
   mkdir data_folder
   cp /path/to/Takeout/YouTube\ and\ YouTube\ Music/history/watch-history.html data_folder/
   ```

  It should be exactly:  `data_folder/watch-history.html`.

### 3. Youtube API key and env

Create a key in the [Google Cloud Console](https://console.cloud.google.com/) (enable **YouTube Data API v3**), then create a `.env` file in the project root (it is git-ignored, so it is not part of the repo):

```env
YOUTUBE_API=your_api_key_here

# Only needed for the MySQL option
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your_password
DATABASE_NAME=youtube_database
```
---

## Connecting to the database (2 ways)

### Option 1: DuckDB (default, zero setup)

The database file `watch_history.duckdb` and the table are created automatically the first time `DatabaseDuck()` runs.

`query_connection.py`:

```python
from database.database_connection_duckdb import DatabaseDuck
from queries.db_queries_duckdb import QueryProcessorDuck

db = DatabaseDuck()
query = QueryProcessorDuck(db)
```

Load your history once by running load_data.py with your file name in data_folder (It must exist)

```python
import os
from html_parser import HTML_Parser
from html_processor import HTML_Processor
from query_connection import db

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

**3) Point `query_connection.py` at the MySQL classes:**

```python
from queries.db_queries import QueryProcessor

query = QueryProcessor()   # opens the MySQL connection itself
```

**4) Load your history.** `HTML_Processor` is wired to DuckDB, so for MySQL call the insert directly:

```python
import os
from html_parser import HTML_Parser
from query_connection import query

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
- The layout is based on the example [multi_page_path_variables](https://github.com/AnnMarieW/dash-multi-page-app-demos/tree/main/multi_page_path_variables) and additional pages,  navigation bars, and graphs were built on top.
- The async + batch-request approach was based on these two articles:
  - [aiohttp + asyncio vs requests: comparing Python HTTP libraries](https://dev.to/ashutoshsarangi/aiohttp-asyncio-vs-requests-comparing-python-http-libraries-46j9)
  - [Asynchronous HTTP requests with Python (GeeksforGeeks)](https://www.geeksforgeeks.org/python/asynchronous-http-requests-with-python/)
- BeautifulSoup Lxml appraoch resources can be found here:
  -  [How to Use lxml with BeautifulSoup in Python](https://www.geeksforgeeks.org/python/how-to-use-lxml-with-beautifulsoup-in-python/)
- Some of the graphs and tables were by modifying the code the resources below provided:
  - [Clickable Hyperlinks in Plotly Dash DataTable](https://stackoverflow.com/questions/70205486/clickable-hyperlinks-in-plotly-dash-datatable)
  - [Heatmaps - A Complete Guide](https://plotly.com/blog/heatmap-guide/)
  - [Dot Plots - A Complete Guide (with 12 Examples)](https://plotly.com/blog/dot-plot-guide/)
  - [Treemap Charts in Python](https://plotly.com/python/treemaps/)
  - [dcc.DatePickerRange](https://dash.plotly.com/dash-core-components/datepickerrange)
  - [Pie Charts in Python](https://plotly.com/python/pie-charts/)
  - [Polar Charts in Python](https://plotly.com/python/polar-chart/)
  - [Bump Chart Guide]( https://plotly.com/blog/bump-chart-guide/?utm_source=chatgpt.com)



---

## Conclusion

This was a fun project that helped me better understand async requests, scraping HTML files using Beautifulsoup, working with 2 different databases, and, lastly, working with Dash Plotly to build the graphs.




