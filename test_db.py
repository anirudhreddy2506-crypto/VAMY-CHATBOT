
from database.connection import get_connection

connection = get_connection()

if connection.is_connected():
    print("Successfully connected to MySQL!")

    cursor = connection.cursor()
    cursor.execute("SELECT DATABASE()")

    result = cursor.fetchone()

    print("Connected database:", result[0])

    cursor.close()
    connection.close()

    print("Connection closed successfully.")
