"""Black-box tests for Assignment 3.

The tests use Flask's test client and interact with the application through HTTP
routes. They do not depend on the internal implementation of the validation
functions.
"""

import os
import tempfile
import unittest

import app as app_module


class LoginBlackBoxTests(unittest.TestCase):
    def setUp(self):
        file_handle, self.database_path = tempfile.mkstemp(suffix=".db")
        os.close(file_handle)
        os.unlink(self.database_path)

        app_module.DATABASE = self.database_path
        app_module.app.config.update(TESTING=True, SECRET_KEY="assignment-3-test-key")
        app_module.init_db()
        self.client = app_module.app.test_client()

    def tearDown(self):
        if os.path.exists(self.database_path):
            os.remove(self.database_path)

    def register_user(self, email="student@example.com", password="Password1!", username="Testing"):
        return self.client.post(
            "/register",
            data={
                "username": username,
                "email": email,
                "password": password,
                "confirm_password": password,
            },
            follow_redirects=False,
        )

    def login_user(self, email, password, follow_redirects=True):
        return self.client.post(
            "/login",
            data={"email": email, "password": password},
            follow_redirects=follow_redirects,
        )

    def assert_page_contains(self, response, text):
        self.assertIn(text, response.get_data(as_text=True))

    # Equivalence Partitioning - email validation
    def test_tc01_empty_email_is_rejected(self):
        response = self.login_user("", "Password1!")
        self.assert_page_contains(response, "Email address and password are required.")

    def test_tc02_email_without_at_symbol_is_rejected(self):
        response = self.login_user("studentexample.com", "Password1!")
        self.assert_page_contains(response, "Please enter a valid email address.")

    def test_tc03_email_with_consecutive_dots_is_rejected(self):
        response = self.login_user("student@example..com", "Password1!")
        self.assert_page_contains(response, "Please enter a valid email address.")

    def test_tc04_normal_valid_email_is_accepted(self):
        response = self.register_user(email="valid.student@example.com")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/login"))

    # Boundary Value Analysis - email length: 119, 120, and 121
    def test_tc05_email_length_119_is_accepted(self):
        email = ("a" * 107) + "@example.com"
        self.assertEqual(len(email), 119)
        response = self.register_user(email=email)
        self.assertEqual(response.status_code, 302)

    def test_tc06_email_length_120_is_accepted(self):
        email = ("a" * 108) + "@example.com"
        self.assertEqual(len(email), 120)
        response = self.register_user(email=email)
        self.assertEqual(response.status_code, 302)

    def test_tc07_email_length_121_is_rejected(self):
        email = ("a" * 109) + "@example.com"
        self.assertEqual(len(email), 121)
        response = self.login_user(email, "Password1!")
        self.assert_page_contains(response, "Email address must be 120 characters or fewer.")

    # Equivalence Partitioning and BVA - password validation
    def test_tc08_empty_password_is_rejected(self):
        response = self.login_user("student@example.com", "")
        self.assert_page_contains(response, "Email address and password are required.")

    def test_tc09_password_length_7_is_rejected(self):
        response = self.login_user("student@example.com", "1234567")
        self.assert_page_contains(response, "Password must contain at least 8 characters.")

    def test_tc10_password_length_8_is_accepted(self):
        password = "Abc12345"
        self.register_user(password=password)
        response = self.login_user("student@example.com", password, follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/dashboard"))

    def test_tc11_password_length_128_is_accepted(self):
        password = "A" * 128
        self.register_user(password=password)
        response = self.login_user("student@example.com", password, follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/dashboard"))

    def test_tc12_password_length_129_is_rejected(self):
        response = self.login_user("student@example.com", "A" * 129)
        self.assert_page_contains(response, "Password must be 128 characters or fewer.")

    # Login outcomes
    def test_tc13_valid_login_opens_dashboard(self):
        self.register_user()
        response = self.login_user("student@example.com", "Password1!")
        self.assert_page_contains(response, "Welcome, Testing.")
        self.assertEqual(response.request.path, "/dashboard")

    def test_tc14_wrong_password_is_rejected(self):
        self.register_user()
        response = self.login_user("student@example.com", "WrongPass1!")
        self.assert_page_contains(response, "Incorrect email address or password.")
        self.assertEqual(response.request.path, "/login")

    def test_tc15_unregistered_email_is_rejected(self):
        response = self.login_user("unknown@example.com", "Password1!")
        self.assert_page_contains(response, "Incorrect email address or password.")
        self.assertEqual(response.request.path, "/login")

    def test_tc16_email_spaces_and_case_are_normalized(self):
        self.register_user(email="student@example.com")
        response = self.login_user("  STUDENT@EXAMPLE.COM  ", "Password1!")
        self.assert_page_contains(response, "Welcome, Testing.")
        self.assertEqual(response.request.path, "/dashboard")

    def test_tc17_unauthorized_dashboard_access_is_blocked(self):
        response = self.client.get("/dashboard", follow_redirects=True)
        self.assert_page_contains(response, "Please log in to access the dashboard.")
        self.assertEqual(response.request.path, "/login")


if __name__ == "__main__":
    unittest.main(verbosity=2)
