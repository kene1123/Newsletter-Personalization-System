from db.connection import get_connection
from generators.content_generator import generate_content
from generators.user_generator import generate_users
from generators.interaction_generator import generate_interactions
import random


def run_daily():
    conn = get_connection()
    cursor = conn.cursor()

    # Add new content
    cursor.executemany("""
    INSERT INTO content (title, category, source, publish_date, estimated_read_time)
    VALUES (%s, %s, %s, %s, %s)
    """, generate_content(10))

    # Add new users
    cursor.executemany("""
    INSERT INTO users (signup_date)
    VALUES (%s)
    """, generate_users(5))

    # Fetch IDs
    cursor.execute("SELECT user_id FROM users")
    users = [u[0] for u in cursor.fetchall()]

    cursor.execute("SELECT content_id FROM content")
    contents = [c[0] for c in cursor.fetchall()]

    # Select active users (70%)
    active_user_count = int(len(users) * 0.7)
    active_users = random.sample(users, active_user_count) if len(users) > 0 else []

    # Generate interactions ONLY for active users
    interactions = generate_interactions(active_users, contents, 1000)

    # Insert interactions
    cursor.executemany("""
    INSERT INTO interactions 
    (user_id, content_id, clicked, time_spent, scroll_depth, interaction_date)
    VALUES (%s, %s, %s, %s, %s, %s)
    """, interactions)

    conn.commit()
    conn.close()


# Optional: allows running this file directly
if __name__ == "__main__":
    run_daily()