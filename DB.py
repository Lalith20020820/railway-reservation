import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",       
        password="0311", 
        database="train_db"
    )
