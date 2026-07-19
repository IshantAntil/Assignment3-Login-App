# Assignment 2 Login and Registration App

This is the final revised version of a web-based login and registration application for Individual Assignment 2.

## Technology Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python with Flask
- Database: SQLite

## Features

- Register a new user with username, email address, password, and confirm password
- Log in with email address and password
- Redirect authenticated users to a protected dashboard
- Display the logged-in user's username on the dashboard
- Log out and redirect back to the login page
- Block unauthenticated users from accessing the dashboard
- Validate empty fields, email format, password length, matching passwords, and duplicate email addresses
- Validate maximum lengths for username, email address, and password
- Hash passwords before storing them
- Use Flask sessions for authentication
- Use parameterized SQLite queries
- Confirm that the logged-in user still exists before displaying the dashboard

## Project Structure

```text
Assignment2_Login_App/
|-- app.py
|-- .gitignore
|-- requirements.txt
|-- README.md
|-- static/
|   |-- css/
|   |   `-- styles.css
|   `-- js/
|       `-- main.js
`-- templates/
    |-- base.html
    |-- dashboard.html
    |-- login.html
    |-- register.html
    `-- partials/
        `-- messages.html
```

The SQLite database file `users.db` is created automatically the first time the app runs.

## Windows Setup and Run Instructions

Open PowerShell in the project folder:

```powershell
cd C:\Users\Ishan\Desktop\Assignment2_Login_App
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this command once for the current PowerShell window and then activate again:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
```

Install the required package:

```powershell
pip install -r requirements.txt
```

Run the Flask application:

```powershell
python app.py
```

Optional: enable debug mode during local development:

```powershell
$env:FLASK_DEBUG = "1"
python app.py
```

Open the app in a browser:

```text
http://127.0.0.1:5000
```

## How the System Works

1. The user opens the application and is redirected to the login page.
2. A new user can open the registration page and submit a username, email address, password, and confirm password.
3. The Flask backend validates the submitted data.
4. If registration is valid, the password is hashed with Werkzeug and saved to SQLite.
5. If the user logs in with the correct email address and password, Flask stores the user's ID and username in the session.
6. The dashboard checks the session before allowing access.
7. The logout form clears the session and redirects the user to the login page.

## Validation and Security Notes

- Passwords are never saved in plain text.
- Email addresses are stored in lowercase to help prevent duplicate accounts with different capitalization.
- SQLite queries use placeholders instead of string formatting.
- Database errors are handled with friendly messages instead of technical details.
- The dashboard route uses a login-required wrapper to prevent unauthorized access.
- The Flask secret key should be set with the `SECRET_KEY` environment variable for production. The included fallback is only for local development.

## Testing the App

The first AI-generated version passed these manual test cases, and they should still pass in the final revised version:

| Test case | Steps | Expected result |
| --- | --- | --- |
| Valid login opens dashboard | Register a user, then log in with the registered email address and correct password. | The user is redirected to `/dashboard`, and the dashboard displays the logged-in username. |
| Incorrect password is rejected | Try to log in with a registered email address and the wrong password. | The login page shows a clear error message: `Incorrect email address or password.` |
| Unauthorized dashboard access is blocked | Open `/dashboard` without being logged in. | The user is redirected to `/login` and shown a friendly message asking them to log in. |
