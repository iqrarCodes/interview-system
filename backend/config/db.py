import mysql.connector
from mysql.connector import Error

def get_db():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Mymomdad@1",   # Change this if your password is different
            database="ai_interview"
        )
        return connection
    except Error as e:
        print(f"Database Error: {e}")
        return None