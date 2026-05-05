import pandas as pd
from datetime import datetime
from db.connection import get_connection


def fetch_data():
    conn = get_connection()
    interactions = pd.read_sql("SELECT * FROM interactions", conn)
    conn.close()
    return interactions


def compute_churn(interactions):
    interactions["interaction_date"] = pd.to_datetime(interactions["interaction_date"])
    today = pd.to_datetime(datetime.today())

    # LAST ACTIVITY
    last_activity = interactions.groupby("user_id")["interaction_date"].max().reset_index()
    last_activity.rename(columns={"interaction_date": "last_active"}, inplace=True)

    last_activity["days_inactive"] = (
        today - last_activity["last_active"]
    ).dt.days

    # ENGAGEMENT TREND
    interactions["recent"] = interactions["interaction_date"] > (today - pd.Timedelta(days=3))
    interactions["past"] = interactions["interaction_date"] <= (today - pd.Timedelta(days=3))

    recent = interactions[interactions["recent"]].groupby("user_id")["clicked"].mean().reset_index(name="recent_ctr")
    past = interactions[interactions["past"]].groupby("user_id")["clicked"].mean().reset_index(name="past_ctr")

    churn_df = last_activity.merge(recent, on="user_id", how="left")
    churn_df = churn_df.merge(past, on="user_id", how="left")

    churn_df.fillna(0, inplace=True)

    # COMPONENTS
    churn_df["inactivity_score"] = churn_df["days_inactive"] / 7
    churn_df["engagement_drop"] = churn_df["past_ctr"] - churn_df["recent_ctr"]
    churn_df["click_decline"] = (churn_df["past_ctr"] > churn_df["recent_ctr"]).astype(int)

    # FINAL CHURN SCORE
    churn_df["churn_risk"] = (
        0.5 * churn_df["inactivity_score"] +
        0.3 * churn_df["engagement_drop"] +
        0.2 * churn_df["click_decline"]
    )

    # RISK LEVEL
    churn_df["risk_level"] = pd.cut(
        churn_df["churn_risk"],
        bins=[-1, 0.3, 0.6, 1],
        labels=["Low", "Medium", "High"]
    )

    return churn_df[[
        "user_id",
        "churn_risk",
        "last_active",
        "days_inactive",
        "risk_level"
    ]]


def save_churn(churn_df):
    conn = get_connection()
    cursor = conn.cursor()

    for _, row in churn_df.iterrows():
        cursor.execute("""
            INSERT INTO churn_scores (user_id, churn_risk, last_active, days_inactive, risk_level)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (user_id)
            DO UPDATE SET 
                churn_risk = EXCLUDED.churn_risk,
                last_active = EXCLUDED.last_active,
                days_inactive = EXCLUDED.days_inactive,
                risk_level = EXCLUDED.risk_level,
                last_updated = CURRENT_TIMESTAMP
        """, (
            int(row["user_id"]),
            float(row["churn_risk"]),
            row["last_active"],
            int(row["days_inactive"]),
            str(row["risk_level"])
        ))

    conn.commit()
    conn.close()


def run_churn():
    interactions = fetch_data()
    churn_df = compute_churn(interactions)
    save_churn(churn_df)


if __name__ == "__main__":
    run_churn()