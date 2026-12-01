
from database.connection import get_connection


def create_conversation(user_id, title="New Chat"):
    """Create a new conversation for a specific user."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO conversations (user_id, title)
            VALUES (%s, %s)
            """,
            (user_id, title)
        )

        connection.commit()

        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def save_message(user_id, conversation_id, role, content):
    """Save a message only if the conversation belongs to the user."""

    if role not in ("user", "assistant"):
        raise ValueError("Invalid message role.")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO messages (conversation_id, role, content)
            SELECT id, %s, %s
            FROM conversations
            WHERE id = %s AND user_id = %s
            """,
            (role, content, conversation_id, user_id)
        )

        if cursor.rowcount == 0:
            raise ValueError("Conversation not found or access denied.")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_conversations(user_id):
    """Get all conversations belonging to a user."""

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, title, created_at, updated_at
            FROM conversations
            WHERE user_id = %s
            ORDER BY updated_at DESC
            """,
            (user_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def get_messages(user_id, conversation_id):
    """Load messages only from the user's own conversation."""

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT m.id, m.role, m.content, m.created_at
            FROM messages AS m
            INNER JOIN conversations AS c
                ON m.conversation_id = c.id
            WHERE c.id = %s AND c.user_id = %s
            ORDER BY m.id ASC
            """,
            (conversation_id, user_id)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def update_conversation_title(user_id, conversation_id, title):
    """Update a conversation title belonging to the user."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE conversations
            SET title = %s
            WHERE id = %s AND user_id = %s
            """,
            (title[:100], conversation_id, user_id)
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def delete_conversation(user_id, conversation_id):
    """Delete a user's conversation and its messages."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            DELETE FROM conversations
            WHERE id = %s AND user_id = %s
            """,
            (conversation_id, user_id)
        )

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
