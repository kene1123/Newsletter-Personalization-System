import pandas as pd
from db.connection import get_connection

def fetch_data():
    conn = get_connection()

    churn = pd.read_sql("SELECT * FROM churn_scores", conn)
    recommendations = pd.read_sql("SELECT * FROM recommendations", conn)

    conn.close()
    return churn, recommendations


def generate_actions(churn, recommendations):
    actions = []

    for _, user in churn.iterrows():
        user_id = user["user_id"]
        risk = user["churn_risk"]

        user_recs = recommendations[recommendations["user_id"] == user_id]

        if risk > 0.7:
            action = "SEND_HIGH_VALUE_ONLY"
            content = user_recs.sort_values("score", ascending=False).head(3)

        elif risk > 0.4:
            action = "SEND_PERSONALIZED_DIGEST"
            content = user_recs.head(5)

        else:
            action = "STANDARD_FEED"
            content = user_recs.head(5)

        for _, row in content.iterrows():
            actions.append((user_id, row["content_id"], action))

    return pd.DataFrame(actions, columns=["user_id", "content_id", "action"])


def run_automation():
    churn, recommendations = fetch_data()

    conn = get_connection()
    cursor = conn.cursor()

    for _, user in churn.iterrows():
        user_id = user["user_id"]
        risk = user["churn_risk"]

        user_recs = recommendations[recommendations["user_id"] == user_id]

        if risk > 0.7:
            action = "SEND_HIGH_VALUE_ONLY"
            selected = user_recs.sort_values("score", ascending=False).head(3)

        elif risk > 0.4:
            action = "SEND_PERSONALIZED_DIGEST"
            selected = user_recs.head(5)

        else:
            action = "STANDARD_FEED"
            selected = user_recs.head(5)

        for _, row in selected.iterrows():
            cursor.execute("""
                INSERT INTO action_log 
                (user_id, content_id, action_type, churn_risk, signal_score)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                int(user_id),
                int(row["content_id"]),
                action,
                float(risk),
                float(row["score"])
            ))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    run_automation()