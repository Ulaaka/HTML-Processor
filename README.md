# YouTube Watch History Analyser

Dash app to turn YouTube watch history into interactive charts. See what you watch, which channels you spend the most time on, and how your habits have changed over time.

**Pipeline:** HTML parsing → YouTube API → DuckDB → SQL + pandas → Dash + Plotly

## What it does

### Data processing
- **HTML parsing:** BeautifulSoup and lxml to get the video information from Google Takeout file.
- **Async requests:** aiohttp and asyncio to fetch video details in batches of 50, with up to 10 requests running at once.
- **Extra details:** The YouTube Data API adds each video's duration and category.
- **Cleaning:** Ads and invalid links are removed in the process and deleted or private videos are kept and marked as unavailable.
- **Duplicates:** A unique constraint stops the same video being imported twice.

### Database
DuckDB was used for Database as its easy to setup. SQL does the work wherever it was suited such as aggregations and ranking etc, and pandas handles the rest of the processing.

### Accounts
- **Signup:** Create an account with email and password validation. Email uniqueness is checked during registration.
- **Login:** Sign in using email and password or Google OAuth.
- **Password recovery:** Reset forgotten passwords using an email verification code.
- **Profile management:** Change your email or password, with email verification where required, or delete your account with password confirmation.
- **Sessions:** User sessions are handled by Flask.

### Dashboard
- **Home:** A general view of your watch history.
- **Highlights:** First and last watched videos, longest titles and random days.
- **Channels:** Most watched channels, channel trends and forgotten favourites.
- **Content:** Categories, favourite words, video formats and unavailable videos.
- **Time Patterns:** Activity by hour, day, week, month and year.
- **Habits:** Busiest days, weekends vs weekdays and watching streaks.

### Interactive Features
- **Filters:** Date ranges, sliders and dropdowns to explore specific parts of your watch history.
- **Dynamic updates:** Charts and tables update based on the selected filters.
- **Downloads:** Download individual charts and export tables based on the currently applied filters.
- **Themes:** Switch between dark and light mode.

## App Demo Videos

### 1. Full Application Demo (Small Dataset)

Shows the main features and functionality of the application using a smaller dataset. Some graphs may not appear due to the limited size of data.

https://github.com/user-attachments/assets/27b25212-4e07-4524-822b-9fe8c9afed24

### 2. Extended Data Visualisation Demo (Large Dataset)

Shows the application's filters, interactive graphs, and their usages

https://github.com/user-attachments/assets/c0bf2866-02d8-44eb-bd94-23608dc2f8e6

## Getting started

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd youtube_processor
```

### 2. Export your YouTube history

1. Go to [Google Takeout](https://takeout.google.com/).
2. Deselect everything, then select **YouTube and YouTube Music** (at the bottom).
3. Export and download your data. You'll later upload it in the app.

### 3. Get your credentials

- **YouTube API key:** Create it in the [Google Cloud Console](https://console.cloud.google.com/) and enable YouTube Data API v3.
- **Gmail app password:** Create it in your [Google Account](https://myaccount.google.com/apppasswords). It's used to send the verification emails.
- **Google sign-in:** Follow the Google section of the [provider setup guide](https://github.com/budescode/dash-social-signin/blob/main/docs/PROVIDERS.md).

### 4. Create your .env file

Create a `.env` file in the root folder:

```env
YOUTUBE_API=your_api_key

SECRET_KEY=your_flask_secret_key
DJANGO_SECRET_KEY=your_django_secret_key

EMAIL_HOST_USER=your_gmail_address
EMAIL_HOST_PASSWORD=your_gmail_app_password

GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
BASE_URL=http://localhost:8050
```

### 5. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Download the NLTK stopwords (first time only):

```bash
python -c "import nltk; nltk.download('stopwords')"
```

### 6. Run it

```bash
python app.py
```

Then open http://localhost:8050

### Or run it with Docker

```bash
docker compose up --build
```

Or build and run it yourself:

```bash
docker build -t html_processor .
docker run --rm -p 8050:8050 --env-file .env html_processor
```

## Project structure

```text
.
youtube_processor/
│
├── app.py
├── settings.py
├── requirements.txt
├── README.md
├── Dockerfile
├── compose.yaml
│
├── assets/
│   ├── css/
│   │   ├── style.css
│   │   └── dash-social-signin.css
│   ├── js/
│   │   └── dash-social-signin.js
│   ├── logos/
│   │   ├── google.png
│   │   └── youtube.png
│   └── reset_form.html
│
├── authentication/
│   └── social_back.py
│
├── database/
│   └── database_connection_duckdb.py
│
├── main/
│   ├── html_parser.py
│   ├── html_processor.py
│   └── requests.py
│
├── pages/
│   ├── channels/
│   │   ├── __init__.py
│   │   ├── page.py
│   │   └── topics/
│   │       ├── channel_month.py
│   │       ├── channel_trend.py
│   │       ├── channels_network.py
│   │       ├── channels_sidebar.py
│   │       ├── forgotten_favorites.py
│   │       ├── most_watched.py
│   │       └── rabbit_hole.py
│   │
│   ├── content/
│   │   ├── __init__.py
│   │   ├── page.py
│   │   └── topics/
│   │       ├── content_sidebar.py
│   │       ├── favorite_words.py
│   │       ├── format_mix.py
│   │       ├── format_trend.py
│   │       ├── heatmap.py
│   │       ├── interest_trend.py
│   │       ├── interests.py
│   │       ├── length_distribution.py
│   │       ├── most_watched.py
│   │       └── unavailable.py
│   │
│   ├── habits/
│   │   ├── __init__.py
│   │   ├── page.py
│   │   └── topics/
│   │       ├── busiest_days.py
│   │       ├── busiest_weeks.py
│   │       ├── explorer.py
│   │       ├── habits_sidebar.py
│   │       ├── streaks.py
│   │       └── weekend_weekday.py
│   │
│   ├── highlights/
│   │   ├── __init__.py
│   │   ├── page.py
│   │   └── topics/
│   │       ├── first_watched.py
│   │       ├── highlight_sidebar.py
│   │       ├── last_watched.py
│   │       ├── longest_titles.py
│   │       └── random_day.py
│   │
│   ├── profile/
│   │   ├── __init__.py
│   │   ├── page.py
│   │   └── topics/
│   │       ├── delete.py
│   │       ├── email.py
│   │       ├── password.py
│   │       ├── profile_sidebar.py
│   │       └── profile_user.py
│   │
│   ├── time_patterns/
│   │   ├── __init__.py
│   │   ├── page.py
│   │   └── topics/
│   │       ├── day_trend.py
│   │       ├── last_days.py
│   │       ├── months_trend.py
│   │       ├── quarters_trend.py
│   │       ├── time_day.py
│   │       ├── time_patterns_sidebar.py
│   │       ├── weeks_trend.py
│   │       └── years_trend.py
│   │
│   ├── home.py
│   ├── login.py
│   ├── register.py
│   ├── reset_code.py
│   ├── reset_password.py
│   └── upload.py
│
├── queries/
│   ├── __init__.py
│   ├── query_connection.py
│   └── duckdb/
│       ├── __init__.py
│       ├── activity_queries.py
│       ├── base_queries.py
│       ├── channels_queries.py
│       ├── forecast_queries.py
│       ├── overview_queries.py
│       ├── processor.py
│       ├── records_queries.py
│       ├── trends_queries.py
│       ├── users.py
│       └── videos_queries.py
│
├── utils/
│   ├── __init__.py
│   └── helpers.py
│
├── visual/
│   ├── __init__.py
│   ├── advanced_graphs.py
│   ├── basic_graphs.py
│   ├── components.py
│   ├── inputs.py
│   └── theme.py

```

## Acknowledgements

- The layout is based on the [multi_page_path_variables](https://github.com/AnnMarieW/dash-multi-page-app-demos/tree/main/multi_page_path_variables) example, with my own pages, navigation bars and graphs on top.
- The async and batch request approach comes from these two articles:
  - [aiohttp + asyncio vs requests](https://dev.to/ashutoshsarangi/aiohttp-asyncio-vs-requests-comparing-python-http-libraries-46j9)
  - [Asynchronous HTTP requests with Python](https://www.geeksforgeeks.org/python/asynchronous-http-requests-with-python/)
- BeautifulSoup + lxml: [How to use lxml with BeautifulSoup](https://www.geeksforgeeks.org/python/how-to-use-lxml-with-beautifulsoup-in-python/)
- Some graphs and tables were adapted from:
  - [Clickable hyperlinks in Dash DataTable](https://stackoverflow.com/questions/70205486/clickable-hyperlinks-in-plotly-dash-datatable)
  - [Heatmaps](https://plotly.com/blog/heatmap-guide/)
  - [Dot plots](https://plotly.com/blog/dot-plot-guide/)
  - [Treemap charts](https://plotly.com/python/treemaps/)
  - [dcc.DatePickerRange](https://dash.plotly.com/dash-core-components/datepickerrange)
  - [Pie charts](https://plotly.com/python/pie-charts/)
  - [Polar charts](https://plotly.com/python/polar-chart/)
  - [Bump charts](https://plotly.com/blog/bump-chart-guide/)
- Authentication pages are based on [google-auth-flask-session](https://github.com/leberber/google-auth-flask-session/blob/main/pages/login.py).
- Some helper functions were based on or inspired by:
  - [Email validity checker](https://www.geeksforgeeks.org/python/check-if-email-address-valid-or-not-in-python/)
  - [Send digits via email](https://sendlayer.com/blog/how-to-send-email-with-django/)
  - [Password validity checker](https://stackoverflow.com/a/41118085)
- Google sign-in is based on [Add Social Sign-In to Your Dash App](https://plotly.com/university/plotly-dash-social-signin/).

## Conclusion

This project taught me a lot about working with large HTML files, async API requests, SQL, DuckDB and data visualisation with Dash and Plotly. It was also a fun way to explore my own watch history and see patterns in what I watch.
