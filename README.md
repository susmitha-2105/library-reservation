Library Book Reservation Service

A web service where students search for library books and reserve them, and librarians manage the catalogue and mark pickups. Built as an ABL Activity 1 micro-project and delivered through a GitHub, Jenkins, Docker and Kubernetes pipeline.

## Team

| Member | Name  |
| --- | --- |
| Member 1 |Sharadhi N | 
| Member 2 |Shreshta T P  |
| Member 3 |Susmitha Samvardhini l |


## Project links.

- JIRA board: (paste the board link here)
- Project report: (paste the report link here)

## Features

- Register, log in and log out
- Search books by title, author or category
- Reserve a book (maximum 3 active reservations per student)
- Cancel a reservation and view reservation history
- Librarian: add, edit and remove books, mark a pickup, view all reservations
- Reservations expire automatically after 2 days if not collected

## Tech stack

Python (Flask), PostgreSQL (SQLite for local development), pytest, Docker, Jenkins, Kubernetes, GitHub, JIRA.

## Run locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
flask --app app run
```

## Run the tests

```bash
pytest -v
```

## Run with Docker

```bash
docker build -t your-dockerhub-user/library-app:v1.0 .
docker run -p 5000:5000 your-dockerhub-user/library-app:v1.0
```

## Deploy to Kubernetes

```bash
kubectl apply -f k8s/
```

## Branches

- `main`: always working, deployed by Jenkins
- `develop`: integration branch
- `feature/<JIRA-key>-<name>`: one branch per JIRA story

See CONTRIBUTING.md for the full workflow.
