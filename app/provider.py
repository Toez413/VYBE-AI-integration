from typing import Protocol

from .models import (
    Campaign, CampaignRequest, Strategy, StrategyRequest, Trend, TrendRequest,
)


class AIProvider(Protocol):
    def campaign(self, data: CampaignRequest) -> Campaign: ...
    def explain_trend(self, data: TrendRequest) -> Trend: ...
    def strategy(self, data: StrategyRequest) -> Strategy: ...


def get_provider(name: str) -> AIProvider:
    if name == "demo":
        from .demo import DemoProvider

        return DemoProvider()
    raise ValueError("Unsupported VYBE_AI_PROVIDER. Available provider is demo.")
