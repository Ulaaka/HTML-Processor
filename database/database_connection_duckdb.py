import duckdb

class DatabaseDuck:
    """
    Creates non-persistent database using duckdb
    """

    def __init__(self):

        """
        Constructor for database creation
        """

        self.con = duckdb.connect("watch_history.duckdb")
        # create users table
        self.con.execute("CREATE SEQUENCE IF NOT EXISTS seq_user_id START 1")
        self.con.execute("""
        CREATE TABLE IF NOT EXISTS users (
                user_id         INTEGER PRIMARY KEY DEFAULT nextval('seq_user_id'),
                first_name      VARCHAR(255) NOT NULL,
                last_name       VARCHAR(255) NOT NULL,
                password_hashed VARCHAR(255) NOT NULL,
                email           VARCHAR(255) NOT NULL UNIQUE
        )
        """)

        # create watch history table
        self.con.execute("CREATE SEQUENCE IF NOT EXISTS seq_historyID START 1")
        self.con.execute("""
        CREATE TABLE IF NOT EXISTS watch_history (
                historyID       INTEGER PRIMARY KEY DEFAULT nextval('seq_historyID'),
                user_id         INTEGER REFERENCES   users(user_id),
                video_url       VARCHAR(255) NOT NULL,
                video_name      VARCHAR(255) NOT NULL,
                video_type      VARCHAR(255) NOT NULL,
                video_category  VARCHAR(255) NOT NULL,
                video_length    FLOAT        NOT NULL,
                channel_url     VARCHAR(255) NOT NULL,
                channel_name    VARCHAR(255) NOT NULL,
                time_stamp      DATETIME,
                UNIQUE (video_url, time_stamp)
        )
        """)