# Newsletter Personalization & Churn Prediction System

## Overview
This project simulates a real-world newsletter analytics system designed to:

- Track user engagement
- Personalize content recommendations
- Predict churn risk
- Automate retention actions

The system runs as a fully automated data pipeline with scheduled updates.

---

## Key Features

### Data Pipeline
- Daily ingestion of users, content, and interactions
- Automated scoring and updates via GitHub Actions

### Personalization Engine
- Builds user profiles (primary & secondary interests)
- Recommends content based on behavioral signals

### Content Scoring
Signal score derived from:
  - Clicks
  - Time spent
  - Scroll depth

### Churn Prediction
This Combines:
  - Inactivity
  - Engagement drop
  - Click decline

### Automation Layer
Generates action logs:
  - Retention campaigns
  - Re-engagement strategies

---

## Dashboard (Power BI)

The report is structured into:

### 1. Performance Overview
- CTR
- Engagement Score
- Weekly trends
- Churn risk segmentation

### 2. Content & Personalization
- Signal Score distribution
- Category performance
- Personalization uplift
- Action log & recommendations

---

## Automation
The pipeline runs daily via GitHub Actions:

```bash
python -m pipelines.run_pipeline