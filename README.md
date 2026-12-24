# YouTube Watch History Analyser

A Dash application that turns your YouTube watch history into interactive charts. It helps you explore what you watch, which channels you spend the most time on, and how your watching habits change over time.

**Pipeline:** HTML parsing → YouTube API → DuckDB → SQL + pandas → Dash + Plotly

## Demo

https://github.com/user-attachments/assets/8c13324d-7347-407c-a53e-016da4dc41d2

## Key Features

### Data Processing
- **HTML parsing:** Uses BeautifulSoup and lxml to extract video information from Google Takeout.
- **Async requests:** Uses aiohttp and asyncio to retrieve video information in batches of 50, with up to 10 requests running at the same time.
- **Data enrichment:** Retrieves video duration and category using the YouTube Data API.
- **Data cleaning:** Removes ads and invalid links. Deleted or private videos are kept and marked as unavailable.
- **Duplicate handling:** Uses a unique constraint to prevent the same video from being imported twice.

### Database
- Uses DuckDB as the default database.
- SQL is used for queries and aggregations, while pandas handles additional data processing.
- MySQL support is not currently working.

### Dashboard
The dashboard is divided into five main sections:

- **Home:** Overview of your watch history.
- **Highlights:** First and last watched videos, longest titles and random days.
- **Channels:** Most watched channels, channel trends and forgotten favourites.
- **Content:** Video categories, favourite words, video formats and unavailable videos.
- **Time Patterns:** Watching activity by hour, day, week, month and year.
- **Habits:** Busiest days, weekend vs weekday activity and watching streaks.

## Getting Started

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd youtube_processor
```

### 2. Export your YouTube history

1. Go to [Google Takeout](https://takeout.google.com/).
2. Deselect everything and select **YouTube and YouTube Music**.
3. Export and download your data.
4. Find `watch-history.html` inside the downloaded folder.
5. Place it inside `data_folder/`.

Your file should be located at:

```text
data_folder/watch-history.html
```

### 3. Get your credentials

You will need:

- **YouTube API Key:** Create one through the [Google Cloud Console](https://console.cloud.google.com/) and enable YouTube Data API v3.
- **Gmail App Password:** Create one through [Google Account](https://myaccount.google.com/apppasswords). This is used for verification emails.

### 4. Create your .env file

Create a `.env` file in the root directory.

```env
YOUTUBE_API=your_api_key

SECRET_KEY=your_flask_secret_key
DJANGO_SECRET_KEY=your_django_secret_key

EMAIL_HOST_USER=your_gmail_address
EMAIL_HOST_PASSWORD=your_gmail_app_password
```

### 5. Install dependencies

Create and activate a virtual environment:

```bash
python -m venv .venv

# Mac / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Download the NLTK stopwords (first time only):

```bash
python -c "import nltk; nltk.download('stopwords')"
```

### 6. Run the application

```bash
python app.py
```

Open the application at:

http://localhost:8050

### Run with Docker

Alternatively, you can run the application using Docker:

```bash
docker compose up --build
```

Or build and run it manually:

```bash
docker build -t html_processor .

docker run --rm -p 8050:8050 --env-file .env html_processor
```

## Project Structure

```text
.
├── app.py
├── requirements.txt
├── README.md
├── Dockerfile
├── compose.yaml
│
├── assets/
│   ├── style.css
│   └── youtube_logo.png
│
├── database/
│   ├── database_connection_duckdb.py
│   ├── database_connection.py
│   └── database_creation
│
├── main/
│   ├── html_parser.py
│   ├── html_processor.py
│   ├── requests.py
│   └── visual.py
│
├── pages/
│   ├── login/
│   ├── register/
│   ├── reset_code/
│   ├── reset_password/
│   ├── upload/
│   ├── channels_sub/
│   ├── content_sub/
│   ├── habits_sub/
│   ├── highlight_sub/
│   ├── time_patterns_sub/
│   ├── channels.py
│   ├── content.py
│   ├── habits.py
│   ├── highlight.py
│   ├── home.py
│   └── time_patterns.py
│
├── queries/
│   ├── db_queries_duckdb.py
│   ├── db_queries.py
│   └── query_connection.py
│
└── utils/
    └── helpers.py
```

## Acknowledgements

Some parts of this project were based on or inspired by the following resources:

- [Dash Multi Page App Examples](https://github.com/AnnMarieW/dash-multi-page-app-demos/tree/main/multi_page_path_variables)
- [aiohttp and asyncio vs requests](https://dev.to/ashutoshsarangi/aiohttp-asyncio-vs-requests-comparing-python-http-libraries-46j9)
- [BeautifulSoup with lxml](https://www.geeksforgeeks.org/python/how-to-use-lxml-with-beautifulsoup-in-python/)
- [Plotly Documentation](https://plotly.com/python/)
- [Dash Documentation](https://dash.plotly.com/)

## Conclusion

This project helped me learn more about working with large HTML files, asynchronous API requests, SQL, DuckDB and data visualisation using Dash and Plotly. It was also a good opportunity to explore my own YouTube watch history and find patterns in my watching habits.