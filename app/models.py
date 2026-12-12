from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Count = Annotated[int, Field(ge=0, le=10**12)]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Artist(Model):
    artist: Text
    genre: Text
    audience: Text
    goal: Text


class CampaignRequest(Artist):
    track: Text
    platform: Text
    budget_usd: int = Field(default=0, ge=0, le=1_000_000)


class TrendRequest(Model):
    artist: Text
    platform: Text
    metric: Literal["streams", "listeners", "saves", "followers"]
    previous: Count
    current: Count
    period_days: int = Field(default=7, ge=1, le=365)


class StrategyRequest(Artist):
    stage: Literal["new", "emerging", "established"]
    hours_per_week: int = Field(ge=1, le=80)


class Result(Model):
    provider: Text
    demo: bool


class Campaign(Result):
    headline: str
    caption: str
    actions: list[str]
    budget_plan: str
    measurement: str


class Trend(Result):
    direction: Literal["up", "down", "flat"]
    change: int
    percent_change: float | None
    summary: str
    hypothesis: str
    next_step: str


class Strategy(Result):
    objective: str
    weekly_routine: str
    milestones: list[str]
    review: str
