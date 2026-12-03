# Fee Calculator

A small fictional transaction-fee API that will serve as the application payload for the hands-on implementation lab.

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

This repository is used for a hands-on Jenkins pipeline exercise. The pipeline checks out the code, installs the application dependencies, and runs HTTP smoke checks against the health and fee endpoints.
--
demo example
