# DevTrack

A small Django API for tracking engineering issues. Reporters file issues, set a priority, and change the status.

Data is saved in two JSON files, a `reporters.json` and a `issues.json`. There is no database.

## Folder layout

```
devtrack/              <- the project folder (run commands from here)
├── manage.py
├── requirements.txt
├── issues.json
├── reporters.json
├── devtrack/          <- settings.py and urls.py
└── issues/            <- models.py, views.py, urls.py
```

## How to run

Run these commands from inside the `devtrack` folder, the one that contains `manage.py`.

```bash
pip install -r requirements.txt
python manage.py runserver
```

The server runs at `http://127.0.0.1:8000/`. Test the endpoints in Postman at `http://127.0.0.1:8000/api/...`.

## Endpoints

### Reporters

- `POST /api/reporters/` creates a reporter. Send JSON with values `name`, `email` and `team`.
- `GET /api/reporters/` returns all reporters.
- `GET /api/reporters/?id=1` returns one reporter. Returns 404 if it doesn't exist.

### Issues

- `POST /api/issues/` creates an issue. Returns 201 with a `message` field. Returns 400 if validation fails.
- `GET /api/issues/` returns all issues.
- `GET /api/issues/?id=1` returns one issue. Returns 404 if it does not exist.
- `GET /api/issues/?status=open` returns only the issues with that status.

Allowed values:
- `status`: `open`, `in_progress`, `resolved`, `closed`
- `priority`: `low`, `medium`, `high`, `critical`

Example request body for `POST /api/issues/`:

```json
{
    "title": "Login button not working on mobile",
    "description": "Users on iOS 17 cannot tap the login button",
    "status": "open",
    "priority": "critical",
    "reporter_id": 1
}
```

The `reporter_id` must match a reporter that already exists. Create the reporter first.

## Postman screenshots

**Success: list all reporters (GET `/api/reporters/`, 200 OK)**

![GET reporters success](Getreporters.png)

**Success: create an issue (POST `/api/issues/`, 201 Created)**

![POST issue success](Createissue.png)

**Failure: create an issue with an empty title (POST `/api/issues/`, 400 Bad Request)**

![POST issue failure](400_inissue.png)

## Design decision

Each entity is a Python class in `issues/models.py`. The classes handle their own validation and convert themselves to a dictionary. The views only read the request, use the classes, and send back a response. This keeps the rules in one place instead of repeating them in every view. 

Priority is handled with inheritance. `CriticalIssue` and `LowPriorityIssue` override `describe()` to return a different message. Medium and high priority use the base `Issue` class.

## Troubleshooting

- **`can't open file 'manage.py'`**: you are in the wrong folder. Run `cd devtrack` first, so that `manage.py` is in the current folder. Check with `dir` (Windows) or `ls` (Mac/Linux).
- **`pip` is not recognized**: use `python -m pip install -r requirements.txt` instead.
- **Django install fails**: check your Python version with `python --version`. You need Python 3.10 or newer.
- **Port 8000 is already in use**: run `python manage.py runserver 8001` and use port 8001 instead.
