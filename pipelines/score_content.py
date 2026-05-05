import pandas as pd
from db.connection import get_connection

def fetch_data():
    conn = get_connection()

    content = pd.read_sql("SELECT * FROM content", conn)
    interactions = pd.read_sql("SELECT * FROM interactions", conn)

    conn.close()
    return content, interactions


def compute_scores(content, interactions):
    # Join interactions to content
    df = interactions.merge(content, on="content_id")

    # Engagement metrics
    df["engagement"] = (
        0.5 * df["clicked"] +
        0.3 * df["time_spent"] +
        0.2 * df["scroll_depth"]
    )

    # Aggregate per content
    grouped = df.groupby("content_id").agg({
        "clicked": "mean",
        "engagement": "mean"
    }).reset_index()

    grouped.rename(columns={
        "clicked": "ctr",
        "engagement": "avg_engagement"
    }, inplace=True)

    # Signal Score
    grouped["signal_score"] = (
        0.4 * grouped["ctr"] +
        0.4 * grouped["avg_engagement"] +
        0.2 * 1 
    )

    return grouped


def save_scores(scores):
    conn = get_connection()
    cursor = conn.cursor()

    for _, row in scores.iterrows():
        cursor.execute("""
            INSERT INTO content_scores (content_id, signal_score)
            VALUES (%s, %s)
            ON CONFLICT (content_id)
            DO UPDATE SET signal_score = EXCLUDED.signal_score
        """, (int(row["content_id"]), float(row["signal_score"])))

    conn.commit()
    conn.close()


def run_scoring():
    content, interactions = fetch_data()
    scores = compute_scores(content, interactions)
    save_scores(scores)


if __name__ == "__main__":
    run_scoring()