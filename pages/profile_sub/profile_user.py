from flask import session

from queries.db_queries_duckdb import userQueries
from queries.query_connection import db


def get_current_user():
    user_info = session.get("user_info")
    query =  userQueries(db)

    if not user_info:
        return None

    result = query.get_user_info_by_email(user_info[-2])

    if not result:
        return None

    first_name, last_name, password_hashed, email, user_id = result

    return {
        "username": f"{first_name} {last_name}",
        "password_hashed": password_hashed,
        "email": email,
        "user_id": user_id,
    }
