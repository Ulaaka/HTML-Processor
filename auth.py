
from flask import Blueprint, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

from database.database_connection_duckdb import connection

auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["POST"])
def register_user():
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not username or not email or not password:
        return "Please complete all fields.", 400

    if len(password) < 8:
        return "Password must be at least 8 characters.", 400

    try:
        user_id = connection.execute(
            """
            INSERT INTO users (username, email, password)
            VALUES (?, ?, ?)
            RETURNING id
            """,
            (
                username,
                email,
                generate_password_hash(password),
            ),
        ).fetchone()[0]

        session.clear()
        session["user_id"] = user_id
        session["username"] = username
        session["email"] = email

        return redirect("/home")

    except Exception as error:
        if "Duplicate key" in str(error):
            return "An account with this email already exists.", 409
        raise


@auth.route("/login", methods=["POST"])
def login_user():
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    user = connection.execute(
        """
        SELECT id, username, email, password
        FROM users
        WHERE email = ?
        """,
        (email,),
    ).fetchone()

    if user and check_password_hash(user[3], password):
        session.clear()
        session["user_id"] = user[0]
        session["username"] = user[1]
        session["email"] = user[2]

        return redirect("/home")

    return "Invalid email or password.", 401


@auth.route("/logout")
def logout_user():
    session.clear()
    return redirect("/")
