from .models import (
    Campaign, CampaignRequest, Strategy, StrategyRequest, Trend, TrendRequest,
)


class DemoProvider:
    """Deterministic templates using only request data."""

    def campaign(self, data: CampaignRequest) -> Campaign:
        budget = data.budget_usd
        pilot = max(1, budget // 4)
        plan = (
            f"Test the stronger clip with ${pilot}. Hold ${budget - pilot} until "
            "you measure cost per release-link click."
            if budget else "Use organic posts and artist cross-promotion only."
        )
        return Campaign(
            provider="demo", demo=True,
            headline=f"{data.artist} presents {data.track} on {data.platform}",
            caption=f"For {data.audience} who love {data.genre} — hear "
                    f"{data.track} by {data.artist}. Which line stayed with you?",
            actions=[
                f"Before release, cut two clips of {data.track}, one opening with "
                "the hook and one with a studio moment.",
                f"On release day, share both on {data.platform} with distinct "
                "tracking links to the song.",
                f"After 48 hours, invite a {data.genre} creator who reaches "
                f"{data.audience} to respond to the higher click-rate clip.",
            ],
            budget_plan=plan,
            measurement=f"Goal — {data.goal}. Compare release-link clicks per "
                        "1,000 impressions for each clip after 48 hours.",
        )

    def explain_trend(self, data: TrendRequest) -> Trend:
        delta = data.current - data.previous
        direction = "up" if delta > 0 else "down" if delta < 0 else "flat"
        percent = round(delta * 100 / data.previous, 2) if data.previous else None
        hypothesis, check = {
            "up": ("A new referral source may be bringing in fans.",
                   "Identify which source contributed the largest increase."),
            "down": ("A previous promotion may have ended.",
                     "Check whether a traffic source disappeared after a promotion."),
            "flat": ("Gains in one channel may offset losses in another.",
                     "Compare channel totals for shifts hidden by the overall count."),
        }[direction]
        return Trend(
            provider="demo", demo=True, direction=direction,
            change=delta, percent_change=percent,
            summary=f"{data.artist} recorded {data.current:,} {data.metric} on "
                    f"{data.platform} versus {data.previous:,} in the preceding "
                    f"{data.period_days}-day period ({delta:+,}).",
            hypothesis=hypothesis,
            next_step=f"Break down {data.metric} by source for both periods. {check}",
        )

    def strategy(self, data: StrategyRequest) -> Strategy:
        focus, metric = {
            "new": ("test two versions of a song hook", "listener replies"),
            "emerging": ("pitch a joint performance to a peer artist", "new followers"),
            "established": ("preview an alternate take for returning fans", "repeat listeners"),
        }[data.stage]
        minutes = data.hours_per_week * 60
        return Strategy(
            provider="demo", demo=True,
            objective=f"{data.artist} — {data.goal}",
            weekly_routine=f"Spend {minutes // 2} minutes creating music, "
                           f"{minutes // 3} engaging {data.audience} and "
                           f"{minutes // 6} reviewing results each week.",
            milestones=[
                f"Week 1 — record baseline {metric} and select a {data.genre} track.",
                f"Week 2 — {focus}.",
                f"Week 3 — share a follow-up based on feedback from {data.audience}.",
                f"Week 4 — repeat the format that generated the most {metric}.",
            ],
            review=f"Compare week 4 {metric} with week 1 and decide which format to keep.",
        )
