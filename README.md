# Productivity App: Notes API

Flask REST API with session-based auth. Users sign up, log in, and manage
their own private notes. Users can only access their own notes (403 otherwise).

## Setup

```bash
pipenv install
pipenv shell
flask db upgrade
python seed.py
```

## Run

```bash
flask run --port 5555
```

## Test

```bash
pytest
```

## Endpoints

### Auth

| Method | Endpoint | Description |
|---|---|---|
| POST | `/signup` | Create user + log in (`username`, `password`, `password_confirmation`) |
| POST | `/login` | Log in (`username`, `password`) |
| GET | `/check_session` | Get logged-in user |
| DELETE | `/logout` | Log out |

### Notes (require login)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/notes` | List all your notes |
| POST | `/notes` | Create a note (`title`, `content`, `category`) |
| GET | `/notes/<id>` | Get one note |
| PATCH | `/notes/<id>` | Update a note |
| DELETE | `/notes/<id>` | Delete a note |

## Status Codes

`200` OK · `201` Created · `204` No Content · `401` Not logged in · `403` Not your note · `404` Not found · `422` Invalid data

## Seeded Users

`wanjiru`, `otieno`, `achieng` — password `password123`

## Tech Stack

Flask 2.2.2 · Flask-SQLAlchemy 3.0.3 · Flask-Bcrypt · Flask-Migrate · Faker · Pytest

## License

MIT License

Copyright (c) 2026 Sandra Wanjiru

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
## Validation Errors

Request bodies are validated with Marshmallow schemas. Invalid input returns 400 with field-level errors.

    {"errors": {"password": ["Shorter than minimum length 6."]}}

## Database Schema

**User** — id, username (unique), password_hash (bcrypt), created_at. Owns many notes.

**Note** — id, title, content, category, is_pinned, created_at, updated_at, user_id (FK -> users.id, cascade delete).
