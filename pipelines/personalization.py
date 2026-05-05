import pandas as pd
from db.connection import get_connection

def fetch_data():
    conn = get_connection()

    interactions = pd.read_sql("SELECT * FROM interactions", conn)
    content = pd.read_sql("SELECT * FROM content", conn)
    scores = pd.read_sql("SELECT * FROM content_scores", conn)

    conn.close()
    return interactions, content, scores


# USER INTENT DETECTION
def build_user_profiles(interactions, content):
    df = interactions.merge(content, on="content_id")

    # Focus only on meaningful engagement
    df = df[df["clicked"] == 1]

    # Count engagement per category per user
    user_cat = df.groupby(["user_id", "category"]).size().reset_index(name="count")

    # Rank categories per user
    user_cat["rank"] = user_cat.groupby("user_id")["count"].rank(ascending=False, method="first")

    primary = user_cat[user_cat["rank"] == 1][["user_id", "category"]]
    secondary = user_cat[user_cat["rank"] == 2][["user_id", "category"]]

    primary.rename(columns={"category": "primary_interest"}, inplace=True)
    secondary.rename(columns={"category": "secondary_interest"}, inplace=True)

    profiles = primary.merge(secondary, on="user_id", how="left")

    return profiles


# CONTENT MATCHING
def build_personalized_feed(profiles, content, scores):
    df = content.merge(scores, on="content_id")

    personalized = []

    for _, user in profiles.iterrows():
        user_id = user["user_id"]
        primary = user["primary_interest"]
        secondary = user["secondary_interest"]

        # Handle missing secondary interest
        if pd.isna(secondary):
            user_content = df[df["category"] == primary]
        else:
            user_content = df[
                (df["category"] == primary) |
                (df["category"] == secondary)
            ]

        # Fallback: if no matching content, use global top content
        if user_content.empty:
            user_content = df.copy()

        # Rank by signal score
        top_content = user_content.sort_values("signal_score", ascending=False).head(5)

        for _, row in top_content.iterrows():
            personalized.append((
                user_id,
                row["content_id"],
                row["signal_score"]
            ))

    return pd.DataFrame(personalized, columns=["user_id", "content_id", "score"])

# SAVE RESULTS
def save_user_profiles(profiles):
    conn = get_connection()
    cursor = conn.cursor()

    for _, row in profiles.iterrows():
        cursor.execute("""
            INSERT INTO user_profiles (user_id, primary_interest, secondary_interest)
            VALUES (%s, %s, %s)
            ON CONFLICT (user_id)
            DO UPDATE SET 
                primary_interest = EXCLUDED.primary_interest,
                secondary_interest = EXCLUDED.secondary_interest,
                last_updated = CURRENT_TIMESTAMP
        """, (int(row["user_id"]), row["primary_interest"], row["secondary_interest"]))

    conn.commit()
    conn.close()


from psycopg2.extras import execute_values

def save_recommendations(recommendations):
    conn = get_connection()
    cursor = conn.cursor()

    # Ensure table exists
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            user_id INT,
            content_id INT,
            score FLOAT
        )
    """)

    # Clear old state (important for fresh daily recomputation)
    cursor.execute("DELETE FROM recommendations")

    # Convert dataframe → list of tuples
    data = [
        (int(row["user_id"]), int(row["content_id"]), float(row["score"]))
        for _, row in recommendations.iterrows()
    ]

    # Batch insert for efficiency
    execute_values(
        cursor,
        """
        INSERT INTO recommendations (user_id, content_id, score)
        VALUES %s
        """,
        data
    )

    conn.commit()
    conn.close()


# RUN PIPELINE
def run_personalization():
    interactions, content, scores = fetch_data()

    profiles = build_user_profiles(interactions, content)
    recommendations = build_personalized_feed(profiles, content, scores)

    save_user_profiles(profiles)
    save_recommendations(recommendations)


if __name__ == "__main__":
    run_personalization()