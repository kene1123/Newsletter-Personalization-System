from db.connection import get_connection
from generators.content_generator import generate_content
from generators.user_generator import generate_users

conn = get_connection()
cursor = conn.cursor()

# Insert content
cursor.executemany("""
INSERT INTO content (title, category, source, publish_date, estimated_read_time)
VALUES (%s, %s, %s, %s, %s)
""", generate_content(200))

# Insert users
cursor.executemany("""
INSERT INTO users (signup_date)
VALUES (%s)
""", generate_users(100))

conn.commit()
conn.close()