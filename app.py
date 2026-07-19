from contextlib import contextmanager
from functools import wraps
import os
import re
import sqlite3

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "users.db")
EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9.!#$%&'()*+/=?^_`{|}~-]+@"
    r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)
MAX_USERNAME_LENGTH = 50
MAX_EMAIL_LENGTH = 120
MAX_PASSWORD_LENGTH = 128


app = Flask(__name__)

# Use SECRET_KEY from the environment in real deployments.
# This fallback is for local student development only and must not be used in production.
app.secret_key = os.environ.get("SECRET_KEY", "assignment-2-development-secret-key")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False


@contextmanager
def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()


def init_db():
    with get_db_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.commit()


def login_required(view_function):
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access the dashboard.", "error")
            return redirect(url_for("login"))

        try:
            with get_db_connection() as connection:
                user = connection.execute(
                    "SELECT id, username, email FROM users WHERE id = ?",
                    (session["user_id"],),
                ).fetchone()
        except sqlite3.Error:
            session.clear()
            flash("Your session could not be verified. Please log in again.", "error")
            return redirect(url_for("login"))

        if user is None:
            session.clear()
            flash("Your account could not be found. Please log in again.", "error")
            return redirect(url_for("login"))

        g.user = user
        return view_function(*args, **kwargs)

    return wrapped_view


def is_valid_email(email):
    """Return True when the email has a reasonable structure for this project."""
    if not EMAIL_PATTERN.fullmatch(email):
        return False

    # Dots cannot be repeated or placed at the ends of the local part.
    if ".." in email:
        return False

    local_part, domain_part = email.rsplit("@", 1)
    if local_part.startswith(".") or local_part.endswith("."):
        return False

    # Domain labels cannot begin or end with a hyphen.
    domain_labels = domain_part.split(".")
    if any(label.startswith("-") or label.endswith("-") for label in domain_labels):
        return False

    # Require a top-level domain with at least two alphabetic characters.
    top_level_domain = domain_labels[-1]
    if len(top_level_domain) < 2 or not top_level_domain.isalpha():
        return False

    return True


def is_debug_enabled():
    return os.environ.get("FLASK_DEBUG", "").lower() in ("1", "true", "yes", "on")


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password or not confirm_password:
            flash("All fields are required.", "error")
            return render_template("register.html", username=username, email=email)

        if len(username) > MAX_USERNAME_LENGTH:
            flash("Username must be 50 characters or fewer.", "error")
            return render_template("register.html", username=username, email=email)

        if len(email) > MAX_EMAIL_LENGTH:
            flash("Email address must be 120 characters or fewer.", "error")
            return render_template("register.html", username=username, email=email)

        if not is_valid_email(email):
            flash("Please enter a valid email address.", "error")
            return render_template("register.html", username=username, email=email)

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return render_template("register.html", username=username, email=email)

        if len(password) > MAX_PASSWORD_LENGTH or len(confirm_password) > MAX_PASSWORD_LENGTH:
            flash("Password must be 128 characters or fewer.", "error")
            return render_template("register.html", username=username, email=email)

        if password != confirm_password:
            flash("Password and confirm password must match.", "error")
            return render_template("register.html", username=username, email=email)

        password_hash = generate_password_hash(password)

        try:
            with get_db_connection() as connection:
                connection.execute(
                    "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                    (username, email, password_hash),
                )
                connection.commit()
        except sqlite3.IntegrityError:
            flash("An account with that email address already exists.", "error")
            return render_template("register.html", username=username, email=email)
        except sqlite3.Error:
            flash("Registration could not be completed. Please try again.", "error")
            return render_template("register.html", username=username, email=email)

        flash("Registration successful. You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Email address and password are required.", "error")
            return render_template("login.html", email=email)

        if len(email) > MAX_EMAIL_LENGTH:
            flash("Email address must be 120 characters or fewer.", "error")
            return render_template("login.html", email=email)

        if not is_valid_email(email):
            flash("Please enter a valid email address.", "error")
            return render_template("login.html", email=email)

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return render_template("login.html", email=email)

        if len(password) > MAX_PASSWORD_LENGTH:
            flash("Password must be 128 characters or fewer.", "error")
            return render_template("login.html", email=email)

        try:
            with get_db_connection() as connection:
                user = connection.execute(
                    "SELECT id, username, email, password_hash FROM users WHERE email = ?",
                    (email,),
                ).fetchone()
        except sqlite3.Error:
            flash("Login could not be completed. Please try again.", "error")
            return render_template("login.html", email=email)

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Incorrect email address or password.", "error")
            return render_template("login.html", email=email)

        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=g.user["username"])


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


init_db()


if __name__ == "__main__":
    app.run(debug=is_debug_enabled())
