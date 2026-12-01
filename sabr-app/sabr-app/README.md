# SABR

Habit-quitting web app: streak tracking, panic mode, mood journal, and an AI coach.
Single-file frontend (`index.html`) + small Flask backend (`app.py`) that proxies chat
requests to Claude so the API key stays on the server.

## Run locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sk-ant-..."   # Windows PowerShell: $env:ANTHROPIC_API_KEY="sk-ant-..."
python app.py
```

Open http://localhost:5000

## Deploy (Render)

1. Push this repo to GitHub.
2. Render → New → Web Service → connect the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Environment → add `ANTHROPIC_API_KEY`.

## Notes

- `POST /api/chat` takes `{ "system": "...", "messages": [{role, content}] }` and returns `{ "reply": "..." }`.
- Input is validated and capped (40 messages, 4000 chars each).
- Never commit your API key. Before going live, lock CORS to your domain in `app.py`.
