from .cache import update_cache

class userQueries:

    """
    Contains the functions for queries users table
    """

    def __init__(self, db):
        self.con = db.con

    def get_user_info_by_email(self, email):
        if not email:
            return None

        sql = (
            "SELECT first_name, last_name, password_hashed, email, user_id "
            "FROM users WHERE email = ?"
        )
        params = [email.strip().lower()]
        result = self.con.execute(sql, params).fetchone()

        return None if not result else result

    def update_password(self, user_id, hashed_password):

        sql = "UPDATE users SET password_hashed = ? WHERE user_id = ?"
        params = [hashed_password, user_id]
        self.con.execute(sql,params)


    def update_email(self, user_id, email):

        sql = "UPDATE users SET email = ? WHERE user_id = ?"
        params = [email, user_id]
        self.con.execute(sql,params)

    def insert_users(self, first_name, last_name, password_hashed, email):
        """
        Inserts parsed info into database
        """
        sql = """INSERT OR IGNORE INTO users (first_name, last_name, password_hashed, email) VALUES (?,?,?,?)"""
        params =  [first_name, last_name, password_hashed, email]
        self.con.execute(sql, params)

    def delete_user(self, user_id):
        params = [user_id]

        for table in ["watch_history", "users"]:
            self.con.execute(f"DELETE FROM {table} WHERE user_id = ?", params)
        update_cache(user_id)


    def has_history(self, user_id):

        sql = "SELECT 1 FROM watch_history WHERE user_id = ? LIMIT 1"
        params =  [user_id]
        result = self.con.execute(sql, params).fetchone()
        return result if result else None