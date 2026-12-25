import re
import threading

import duckdb
import pandas as pd
import plotly.express as px
import sqlglot
from sqlglot import exp


MAX_RESULT_ROWS = 2000
MAX_TABLE_ROWS = 100
PREVIEW_ROWS = 30
QUERY_TIMEOUT = 10

ALLOWED_TABLES = {"watch_history"}

BLOCKED_FUNCTIONS = {
    "read_csv",
    "read_csv_auto",
    "read_parquet",
    "parquet_scan",
    "read_json",
    "read_json_auto",
    "read_text",
    "read_blob",
    "read_file",
    "read_xlsx",
    "query",
    "query_table",
    "glob",
    "sqlite_scan",
    "postgres_scan",
    "mysql_scan",
    "iceberg_scan",
    "delta_scan",
    "http_get",
    "http_post",
    "http_put",
    "http_delete",
    "load_extension",
}


def clean_sql(sql):
    """Remove optional Markdown SQL code fences."""

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL query cannot be empty.")

    sql = re.sub(
        r"^\s*```(?:sql)?\s*",
        "",
        sql.strip(),
        flags=re.IGNORECASE
    )

    sql = re.sub(
        r"\s*```\s*$",
        "",
        sql,
        flags=re.IGNORECASE
    )

    return sql.strip()


def validate_sql(sql):
    """
    Validate a single read-only SELECT query.

    Only watch_history and CTEs based on watch_history
    are permitted.
    """

    sql = clean_sql(sql)

    try:
        statements = sqlglot.parse(
            sql,
            read="duckdb"
        )

    except Exception as error:
        raise ValueError(
            f"Invalid SQL syntax: {error}"
        ) from error

    statements = [
        statement
        for statement in statements
        if statement is not None
    ]

    if len(statements) != 1:
        raise ValueError(
            "Only one SQL statement is permitted."
        )

    statement = statements[0]

    if not isinstance(
        statement,
        (exp.Select, exp.Union)
    ):
        raise ValueError(
            "Only SELECT queries are permitted."
        )

    # Reject SELECT INTO and similar output operations.
    into_type = getattr(exp, "Into", None)

    if into_type is not None and statement.find(into_type):
        raise ValueError(
            "Writing query results to another table is not permitted."
        )

    # Collect CTE names so they can be used as temporary
    # query references without allowing other database tables.
    cte_names = {
        cte.alias_or_name.lower()
        for cte in statement.find_all(exp.CTE)
    }

    found_watch_history = False

    for table in statement.find_all(exp.Table):

        name = table.name.lower()

        # Reject table functions such as read_csv().
        if not isinstance(table.this, exp.Identifier):
            raise ValueError(
                "Table functions are not permitted."
            )

        # Reject database-qualified references.
        if table.db or table.catalog:
            raise ValueError(
                "Database-qualified table names are not permitted."
            )

        # CTE references are allowed.
        if name in cte_names:
            continue

        if name not in ALLOWED_TABLES:
            raise ValueError(
                f"Table '{name}' is not permitted. "
                "Only watch_history can be queried."
            )

        found_watch_history = True

    if not found_watch_history:
        raise ValueError(
            "The query must use the watch_history table."
        )

    # Block known functions that can access files,
    # external databases or network resources.
    for function in statement.find_all(exp.Func):

        name = function.sql_name().lower()

        if name in BLOCKED_FUNCTIONS:
            raise ValueError(
                f"Function '{name}' is not permitted."
            )

    return statement


def private_copy(query):
    """
    Create a temporary in-memory DuckDB database containing
    only the authenticated user's watch-history data.

    The original application database is never modified.
    """

    rows = query.date_range_handler(
        as_dataframe=True
    )

    if rows is None:
        raise ValueError(
            "Could not retrieve watch-history data."
        )

    if not isinstance(rows, pd.DataFrame):
        rows = pd.DataFrame(rows)

    if len(rows.columns) == 0:
        raise ValueError(
            "Watch-history data does not contain any columns."
        )

    con = duckdb.connect(
        ":memory:",
        config={
            "memory_limit": "256MB",
            "threads": 2
        }
    )

    try:

        # Copy the authenticated user's data into memory.
        con.register(
            "_source_rows",
            rows
        )

        con.execute("""
            CREATE TABLE watch_history AS
            SELECT * FROM _source_rows
        """)

        con.unregister("_source_rows")

        # Prevent external file and database access.
        con.execute(
            "SET enable_external_access = false"
        )

        # Prevent further configuration changes.
        con.execute(
            "SET lock_configuration = true"
        )

        return con

    except Exception:
        con.close()
        raise


def make_sql_tool(query, shown):
    """
    Create a generic SQL analysis tool for the logged-in user.

    The model can generate new SQL queries dynamically,
    even when no predefined analysis function exists.
    """

    con = private_copy(query)

    def run_sql(
        sql: str,
        display: str = "none",
        title: str = ""
    ) -> str:

        """
        Generate and execute a new analytical DuckDB SELECT query.

        Use this tool when an existing analysis function
        does not directly answer the user's question.

        You can create new:
        - Rankings
        - Groupings
        - Filters
        - Comparisons
        - Averages
        - Percentages
        - Monthly trends
        - Quarterly trends
        - Yearly trends

        DATABASE:

        Table: watch_history

        One row represents one viewing record.

        Columns:
        - video_name: Video title
        - video_url: Video URL
        - video_type: Type of YouTube content
        - video_category: Video category
        - video_length: Full video duration in minutes
        - channel_name: Channel name
        - channel_url: Channel URL
        - time_stamp: Time of the viewing event

        IMPORTANT:
        - COUNT(*) counts viewing records.
        - COUNT(DISTINCT video_url) counts unique videos.
        - video_length is in minutes, not seconds.
        - video_length is the full video duration, not
          necessarily the time actually watched.

        EXAMPLE 1: Top channels in 2025

        SELECT
            channel_name,
            COUNT(*) AS views
        FROM watch_history
        WHERE CAST(time_stamp AS DATE) >= DATE '2025-01-01'
          AND CAST(time_stamp AS DATE) < DATE '2026-01-01'
          AND channel_name IS NOT NULL
        GROUP BY channel_name
        ORDER BY views DESC
        LIMIT 10;

        EXAMPLE 2: Monthly viewing records

        SELECT
            DATE_TRUNC(
                'month',
                CAST(time_stamp AS TIMESTAMP)
            ) AS month,
            COUNT(*) AS views
        FROM watch_history
        GROUP BY month
        ORDER BY month;

        EXAMPLE 3: Month-to-month changes

        WITH monthly AS (
            SELECT
                DATE_TRUNC(
                    'month',
                    CAST(time_stamp AS TIMESTAMP)
                ) AS month,
                COUNT(*) AS views
            FROM watch_history
            GROUP BY month
        )

        SELECT
            month,
            views,
            LAG(views) OVER (
                ORDER BY month
            ) AS previous_month,
            views - LAG(views) OVER (
                ORDER BY month
            ) AS difference
        FROM monthly
        ORDER BY month;

        EXAMPLE 4: Top categories

        SELECT
            video_category,
            COUNT(*) AS views
        FROM watch_history
        GROUP BY video_category
        ORDER BY views DESC
        LIMIT 10;

        GRAPH INSTRUCTIONS:

        For a bar or line graph:
        - Select the category or date column first.
        - Select the numeric column last.
        - Use display='bar' or display='line'.

        Args:
            sql: One SELECT query using watch_history.
            display: none, table, bar or line.
            title: Title displayed above the result.
        """

        if display not in (
            "none",
            "table",
            "bar",
            "line"
        ):
            raise ValueError(
                "Display must be none, table, bar or line."
            )

        # Validate the generated query.
        statement = validate_sql(sql)

        # Convert the validated SQL back to DuckDB syntax.
        validated_sql = statement.sql(
            dialect="duckdb"
        )

        # Apply a maximum output size, even when the model
        # requests a very large LIMIT.
        bounded_sql = (
            f"SELECT * FROM ({validated_sql}) "
            f"AS _ai_result "
            f"LIMIT {MAX_RESULT_ROWS}"
        )

        timer = threading.Timer(
            QUERY_TIMEOUT,
            con.interrupt
        )

        timer.start()

        try:

            df = con.execute(
                bounded_sql
            ).df()

        finally:
            timer.cancel()

        if df.empty:
            return "The query returned no rows."

        # Show a table in the Dash interface.
        if display == "table":

            shown.append((
                "table",
                title or "Analysis results",
                df.head(MAX_TABLE_ROWS)
            ))

        # Generate a Plotly graph.
        elif display in ("bar", "line"):

            if len(df.columns) < 2:
                raise ValueError(
                    "A graph requires at least two columns."
                )

            x_column = df.columns[0]
            y_column = df.columns[-1]

            if not pd.api.types.is_numeric_dtype(
                df[y_column]
            ):
                raise ValueError(
                    "The final SQL column must be numeric. "
                    "Select the category or date first "
                    "and the numeric result last."
                )

            draw = (
                px.bar
                if display == "bar"
                else px.line
            )

            fig = draw(
                df,
                x=x_column,
                y=y_column,
                title=title or "YouTube Watch History Analysis"
            )

            shown.append((
                "graph",
                title or "Analysis",
                fig
            ))

        # Return a compact result to the language model.
        preview = df.head(
            PREVIEW_ROWS
        ).to_json(
            orient="records",
            date_format="iso"
        )

        return (
            f"Query successfully executed. "
            f"Returned {len(df)} rows. "
            f"Maximum result size: {MAX_RESULT_ROWS}.\n"
            f"Columns: {', '.join(map(str, df.columns))}.\n"
            f"Results: {preview}"
        )

    run_sql.close = con.close

    return run_sql