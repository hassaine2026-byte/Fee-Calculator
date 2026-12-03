# Fee Calculator

A FastAPI service that calculates transaction fees.

It calculates a fee from a transaction amount and percentage rate using decimal arithmetic, then rounds to cents. All examples are fictional.

## Run locally

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API page. Send a `POST /fees` request with JSON such as:

```json
{"amount": "99.99", "rate_percent": "2"}
```

The expected fee is `2.00`. The `/health` endpoint returns a simple status for later deployment checks.

## Continuous integration

Jenkins checks out the source code, installs dependencies, and runs HTTP smoke checks against the health and fee endpoints. After the checks pass, Jenkins builds a Docker image, publishes it to GitHub Container Registry, and triggers deployment to UAT.
