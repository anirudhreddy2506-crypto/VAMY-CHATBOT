
import bcrypt
from database.connection import get_connection


def register_user(username, email, password):
    """Register a new user with a securely hashed password."""

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Check whether email already exists
        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            return False, "Email already registered."

        # Hash password
        password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        # Insert new user
        cursor.execute(
            """
            INSERT INTO users (username, email, password_hash)
            VALUES (%s, %s, %s)
            """,
            (username, email, password_hash)
        )

        connection.commit()

        return True, "Registration successful!"

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def login_user(email, password):
    """Authenticate user using email and password."""

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, username, email, password_hash
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        user = cursor.fetchone()

        if not user:
            return None

        # Verify password against stored bcrypt hash
        password_matches = bcrypt.checkpw(
            password.encode("utf-8"),
            user["password_hash"].encode("utf-8")
        )

        if password_matches:
            return {
                "id": user["id"],
                "username": user["username"],
                "email": user["email"]
            }

        return None

    finally:
        cursor.close()
        connection.close()
