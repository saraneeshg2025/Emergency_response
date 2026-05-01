# Emergency Response Coordination System

A Django-based disaster management system with incident tracking, alerts, resources, responders, and WebSocket-powered live updates.

## Tech Stack

- Django 4.2
- SQLite by default
- Optional MongoDB support through environment settings
- Django Channels for WebSockets
- Bootstrap 5 frontend
- Django REST Framework

## Project Structure

```text
emergency_response/
|-- manage.py
|-- requirements.txt
|-- .env.example
|-- db.sqlite3
|-- emergency_response/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   `-- wsgi.py
|-- emergency_app/
|   |-- models.py
|   |-- views.py
|   |-- forms.py
|   |-- urls.py
|   |-- consumers.py
|   |-- routing.py
|   |-- management/commands/seed_data.py
|   |-- migrations/
|   `-- templates/
`-- static/
```

## Setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000)

## Default Login

- `admin` / `admin123`
- `responder1` / `pass1234`

## Optional MongoDB

The app now runs with SQLite by default. If you want MongoDB, create a `.env` file and set:

```env
DATABASE_ENGINE=mongodb
MONGODB_URI=mongodb://localhost:27017/emergency_response_db
MONGODB_USERNAME=
MONGODB_PASSWORD=
```
