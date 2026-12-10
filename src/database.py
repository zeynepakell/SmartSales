import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    connection = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        database=os.getenv("DB_NAME", "smartsales"),
        user=os.getenv("DB_USER", "kullanici_adim"),
        password=os.getenv("DB_PASSWORD", "sifrem123")
    )

    return connection
