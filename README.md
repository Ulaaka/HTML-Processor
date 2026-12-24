# YouTube Watch History Analyser

A Dash application to turn your YouTube watch history into interactive charts to help explore what you watch, which channels you spend the most time on, and how your watching habits changed over time.

**Pipeline:** HTML parsing → YouTube API → (DuckDB and MySQL) → SQL + pandas → Dash + Plotly

## Key Features

### Data Processing
- **HTML parsing:** Uses BeautifulSoup and lxml to extract video information from Google Takeout.
- **Async requests:** Uses aiohttp and asyncio to retrieve video information in batches of 50, with up to 10 requests running at the same time.
- **Data enrichment:** Retrieves video duration and category using the YouTube Data API.
- **Data cleaning:** Removes ads and invalid links. Deleted or private videos are kept and marked as unavailable.
- **Duplicate handling:** Uses a unique constraint to prevent the same video from being imported twice.

### Database
- Uses DuckDB as the default database.
- SQL is used for wherever it was deemed suitable such as aggregation, ranking etc , while pandas handled additional data processing.
- MySQL support has not been updated up to part with Duck, so its not working yet.

### Authentication
- **Accounts:** Users can register and log in, with sessions handled by Flask. Also, google log in is enabled, making it easier to log in.
- **Account recovery and changes:** Passwords can be reset, and password or email changes are verified with a code sent by email.
- **Profile:** Users have a profile page for their account.

### Dashboard
The dashboard is divided into five main sections:

- **Home:** Offers general view of your watch history.
- **Highlights:** First and last watched videos, longest titles and random days.
- **Channels:** Most watched channels, channel trends and forgotten favourites.
- **Content:** Video categories, favourite words, video formats and unavailable videos.
- **Time Patterns:** Watching activity by hour, day, week, month and year.
- **Habits:** Busiest days, weekend vs weekday activity and watching streaks.

## How to get started?

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd youtube_processor
```

### 2. Export your YouTube history

1. Go to [Google Takeout](https://takeout.google.com/).
2. Deselect everything and select **YouTube and YouTube Music** (at the bottom)
3. Export and download your data (It will later be submitted on the app).

### 3. Get your credentials

You will need:

- **YouTube API Key:** Create it through the [Google Cloud Console](https://console.cloud.google.com/) and enable YouTube Data API v3.

- **Gmail App Password:** Create it through [Google Account](https://myaccount.google.com/apppasswords). This is used for sending verification emails for password/email change.

- **Google Authentication:** Create it by following the steps for google section [Provider setup (step-by-step)](https://github.com/budescode/dash-social-signin/blob/main/docs/PROVIDERS.md). This will be used to log the user in with their google account.

### 4. Create your .env file

Create a `.env` file in the root directory.

```env
YOUTUBE_API=your_api_key

SECRET_KEY=your_flask_secret_key
DJANGO_SECRET_KEY=your_django_secret_key

EMAIL_HOST_USER=your_gmail_address
EMAIL_HOST_PASSWORD=your_gmail_app_password

GOOGLE_CLIENT_ID= google client id
GOOGLE_CLIENT_SECRET= google secret id
BASE_URL= your domain
```

### 5. Install dependencies

Create and activate a virtual environment:

```bash
python -m venv .venv

source .venv/bin/activate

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
│   ├── channels_sub/
│   ├── content_sub/
│   ├── habits_sub/
│   ├── highlight_sub/
│   ├── time_patterns_sub/
│   ├── profile_sub/
│   ├── channels.py
│   ├── content.py
│   ├── habits.py
│   ├── highlight.py
│   ├── time_patterns.py
│   ├── home.py
│   ├── login/py
│   ├── register.py
│   ├── reset_code.py
│   ├── reset_password.py
│   ├── profile.py
│   └── upload.py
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
- Google Authentication is based on:
  - [Add Social Sign-In to Your Dash App](https://plotly.com/university/plotly-dash-social-signin/)
## Conclusion

This project helped me learn more about working with large HTML files, asynchronous API requests, SQL, DuckDB and data visualisation using Dash and Plotly. It was also a good opportunity to explore my own YouTube watch history and find patterns in my watching habits.