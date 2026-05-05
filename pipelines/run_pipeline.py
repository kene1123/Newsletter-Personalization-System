from pipelines.daily_update import run_daily
from pipelines.score_content import run_scoring
from pipelines.personalization import run_personalization
from pipelines.churn_analysis import run_churn
from pipelines.automation import run_automation

if __name__ == "__main__":
    run_daily()
    run_scoring()
    run_personalization()
    run_churn()
    run_automation() 