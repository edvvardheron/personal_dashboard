from datetime import date, datetime, timedelta, timezone
import json
import anthropic
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.observation import Observation

METRICS = [
    ('mood', 'score'),
    ('wakatime', 'coding_time'),
    ('github', 'contributions'),
    ('spotify', 'listening_time')
]

SYSTEM_PROMPT = """You write a short weekly review of my self-tracking data.
Rules:
- Only use numbers that appear in the data. Never calculate new ones.
- Correlations are not causes. If n is small or p_value is above 0.05, say the link is weak.
- If a metric is missing, say so briefly; don't guess.
- Friendly and direct, no lecturing.
- Under 200 words in total."""

class WeeklySummary(BaseModel):
    headline: str
    highlights: list[str]
    watch_outs: list[str]
    suggestions: str


def build_weekly_payload(db: Session, week_start: date) -> dict:
    week_end = week_start + timedelta(days=7)
    baseline_start = week_start - timedelta(days=28)
    payload = {'week': f'{week_start.isocalendar().year} - Week{week_start.isocalendar().week:02d}',
               'metrics': {},
               'anomalies': [],
               'correlations': []}

    for source, metric in METRICS:
        return payload