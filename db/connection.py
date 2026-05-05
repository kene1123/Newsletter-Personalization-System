import psycopg2
from dotenv import load_dotenv
load_dotenv()
from utils.config import DB_CONFIG

def get_connection():
    return psycopg2.connect(**DB_CONFIG, sslmode='require')