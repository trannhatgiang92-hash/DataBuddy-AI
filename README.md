# DataBuddy-AI

DataBuddy-AI is a modular Polymarket market scanner that monitors the top markets by volume, logs market history, sends Telegram notifications, detects whale markets, and provides a Streamlit dashboard for real-time visibility.

## Features

- Top 5 Polymarket market scanning
- CSV persistence of market history (`market_history.csv`)
- Text logging to `logs.txt`
- Telegram notifications on top-5 changes and whale alerts
- Whale market detection by volume threshold
- Streamlit dashboard for analytics and logs
- Ready-to-run architecture for 24/7 operation

## Requirements

- Python 3.14+
- Packages listed in `requirements.txt`

## Install

1. Create or activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Configuration

Create the following environment variables before running the app:

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_CHAT_ID`
- `WHALE_MIN_USD`
- `WHALE_ALERT_API_KEY` (optional)
- `TWITTER_BEARER_TOKEN`

Example:

```powershell
$env:TELEGRAM_BOT_TOKEN = '123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11'
$env:TELEGRAM_CHAT_ID = '987654321'
$env:WHALE_ALERT_API_KEY = 'YOUR_WHALE_ALERT_API_KEY'
$env:WHALE_MIN_USD = '100000.0'
$env:TWITTER_BEARER_TOKEN = 'AAAAAAAAAAAAAAAAAAAAA%2FAAAAAAAAAAAAAAAAAAAAAAA'
```

## Run Scanner

```powershell
python main.py
```

Run a single scan for testing:

```powershell
python main.py --once
```

## Run Dashboard

```powershell
streamlit run dashboard.py
```

## 24/7 Deployment

For continuous operation, run the scanner as a background service or scheduled task.

Example Windows scheduled task configuration:

- Action: `python C:\Users\Lenovo\Desktop\DataBuddy-AI\main.py`
- Trigger: At startup or every 5 minutes
- Conditions: Allow task to run on AC power

Automated Task Scheduler helpers (Windows):

- `DataBuddyAI_ScheduledTask.xml` — example Task Scheduler XML export that runs `run_scanner_restart.bat` at boot/logon and allows restart behavior.
- `register_task.ps1` — PowerShell helper to create/update a scheduled task named "DataBuddyAI Scanner" (runs at logon with highest privileges).
- `unregister_task.ps1` — PowerShell helper to remove the scheduled task.

To register the task (run as Administrator):

```powershell
.\register_task.ps1
```

To remove the task:

```powershell
.\unregister_task.ps1
```

Notes for unattended operation:

- Ensure `.venv` is created and dependencies installed prior to registering the task.
- Place API credentials in Windows environment variables (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `TWITTER_BEARER_TOKEN`) for the user the task runs as.
- `run_scanner_restart.bat` will restart the scanner if it exits with a non-zero code.

## Railway Deployment (GitHub + Railway)

Quick steps to deploy to Railway using the GitHub integration:

1. Commit the repository to a GitHub repo.
2. On Railway, create a new project and connect your GitHub repo.
3. Set the following environment variables in the Railway project settings:
	- `TELEGRAM_BOT_TOKEN`
	- `TELEGRAM_CHAT_ID`
	- `WHALE_MIN_USD`
	- `WHALE_ALERT_API_KEY` (optional)
	- `TWITTER_BEARER_TOKEN` (optional)
4. Railway will detect the `Procfile`:
	- `web` runs the Streamlit dashboard (exposes HTTP port)
	- `worker` runs the scanner in a background process

Notes:
- Railway exposes the web process with an environment variable `PORT`; the `Procfile` passes it to Streamlit.
- Keep secrets in Railway's environment variables — do not store API keys in the repo.
- If you prefer Docker, Railway supports Docker deployments and the repository can be containerized.

## Logs and Data

- `logs.txt` — application diagnostics and alert history
- `market_history.csv` — timestamped top market snapshots

## Notes

- `twitter_bot.py` is provided as a safe placeholder architecture and is not enabled by default.
- The dashboard reads the same CSV file used by the scanner, so data appears automatically once scans run.
