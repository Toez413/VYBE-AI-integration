# VYBE AI Integration

Python 3.13 and FastAPI on port 8001. The deterministic demo runs locally
without an API key, external calls or storage. Every AI response includes
`"provider": "demo"` and `"demo": true`. Show this label in the UI.

## Windows PowerShell

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

Use Python 3.13 for setup. Skip environment creation if .venv already exists.
Open [Swagger UI](http://127.0.0.1:8001/docs) for schemas and interactive requests.
The [OpenAPI document](http://127.0.0.1:8001/openapi.json) supports client generation.

## Integration

In another PowerShell terminal from the project root, run all three examples.

```powershell
foreach ($name in 'campaign', 'explain-trend', 'strategy') {
    Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8001/api/ai/$name" -ContentType 'application/json' -InFile "examples/$name.json" | ConvertTo-Json -Depth 5
}
```

| Route | Request | Result |
| --- | --- | --- |
| GET / | None | `{"service":"VYBE AI","status":"running"}` |
| GET /health | None | `{"status":"ok"}` |
| POST /api/ai/campaign | [Campaign](examples/campaign.json) | Headline, caption, release actions, USD budget plan and measurement |
| POST /api/ai/explain-trend | [Trend](examples/explain-trend.json) | Direction, signed change, percent change, summary, hypothesis and next step |
| POST /api/ai/strategy | [Strategy](examples/strategy.json) | Objective, weekly time allocation, four weekly milestones and review |

Send JSON with the exact field names in each example. Free text is trimmed and
must contain 1–120 characters. Use JSON integers for counts, days, hours and
whole dollars. Unknown fields and invalid values return HTTP 422 with a
`detail` array. Use each item's `loc` and `msg` to display field errors.

- Campaign budget defaults to zero for organic promotion.
- Trend compares consecutive equal periods of 7 days by default. Supply totals
  for streams, listeners, saves or followers. The example returns +200 streams
  and `percent_change` of 25. A zero baseline yields `null`. Two totals cannot
  establish causality. The service does not fetch platform analytics.
- Strategy accepts `new`, `emerging` or `established` and 1–80 hours per week.

## Configuration

Set process environment variables before starting Uvicorn. These are the defaults.

```powershell
$env:VYBE_AI_PROVIDER = 'demo'
$env:VYBE_CORS_ORIGINS = 'http://localhost:3000,http://localhost:5173'
```

List exact browser origins separated by commas, without trailing slashes.
Add 127.0.0.1 origins separately if needed. Restart after changing settings.
Keep the service local during the hackathon. There is no authentication.

To add a provider, implement `AIProvider` in a new module using the models in
`app/models.py` and register it in `get_provider` in `app/provider.py`.
Only `demo` is implemented. Unknown names stop startup. Inject any future
credentials through server environment variables. Never include secrets in
requests, client code or tracked files. Local .env files are ignored by Git
and are not loaded automatically.

## Tests

Stop the development server first. The suite starts and stops its own Uvicorn
server at 127.0.0.1 on port 8001 and uses the example files as request fixtures.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
