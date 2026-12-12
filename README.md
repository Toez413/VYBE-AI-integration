# VYBE AI Integration

Independent FastAPI service, port 8001.

## Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

Open http://127.0.0.1:8001/docs or /health.

Starter only: AI provider and campaign endpoints are not implemented yet.
