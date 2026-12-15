import os

from flask import Flask, request, session
from flask_migrate import Migrate

from models import db, bcrypt, User, Note

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key'  # signs the session cookie
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URI', 'sqlite:///app.db')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

db.init_app(app)
bcrypt.init_app(app)
migrate = Migrate(app, db)


# Simple CORS so the frontend on another port can talk to us with cookies
@app.after_request
def add_cors_headers(response):
    origin = request.headers.get('Origin')
    if origin:
        response.headers['Access-Control-Allow-Origin'] = origin
        response.headers['Access-Control-Allow-Credentials'] = 'true'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PATCH, DELETE, OPTIONS'
    return response


def get_data():
    # Use an empty dictionary if no proper JSON was sent
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {}
    return data


def get_current_user():
    user_id = session.get('user_id')
    if user_id is None:
        return None
    return db.session.get(User, user_id)


def is_blank(value):
    return not isinstance(value, str) or value.strip() == ''


# ---------- Auth routes ----------

@app.route('/signup', methods=['POST'])
def signup():
    data = get_data()
    username = data.get('username')
    password = data.get('password')

    if is_blank(username) or is_blank(password):
        return {'errors': ['Username and password are required']}, 422
    if len(username) > 50 or len(password.encode('utf-8')) > 72:
        return {'errors': ['Username or password is too long']}, 422
    if password != data.get('password_confirmation'):
        return {'errors': ['Passwords do not match']}, 422
    if User.query.filter_by(username=username).first():
        return {'errors': ['Username is already taken']}, 422

    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    session['user_id'] = user.id
    return user.to_dict(), 201


@app.route('/login', methods=['POST'])
def login():
    data = get_data()
    username = data.get('username')
    password = data.get('password')

    if is_blank(username) or is_blank(password):
        return {'errors': ['Invalid username or password']}, 401

    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        session['user_id'] = user.id
        return user.to_dict(), 200

    return {'errors': ['Invalid username or password']}, 401


@app.route('/check_session', methods=['GET'])
def check_session():
    user = get_current_user()
    if user is None:
        return {'errors': ['Not logged in']}, 401
    return user.to_dict(), 200


@app.route('/logout', methods=['DELETE'])
def logout():
    if get_current_user() is None:
        return {'errors': ['Not logged in']}, 401
    session.pop('user_id', None)
    return '', 204


# ---------- Note routes ----------

@app.route('/notes', methods=['GET'])
def get_notes():
    user = get_current_user()
    if user is None:
        return {'errors': ['Not logged in']}, 401

    # Just grab all of this user's notes — no pages
    notes = Note.query.filter_by(user_id=user.id).order_by(Note.id).all()

    return {'notes': [note.to_dict() for note in notes]}, 200


@app.route('/notes', methods=['POST'])
def create_note():
    user = get_current_user()
    if user is None:
        return {'errors': ['Not logged in']}, 401

    data = get_data()
    title = data.get('title')
    content = data.get('content')
    category = data.get('category', 'general')

    if is_blank(title) or is_blank(content) or is_blank(category) or len(title) > 100:
        return {'errors': ['Title (up to 100 chars), content and category are required']}, 422

    note = Note(title=title, content=content, category=category, user_id=user.id)
    db.session.add(note)
    db.session.commit()
    return note.to_dict(), 201


@app.route('/notes/<int:note_id>', methods=['GET', 'PATCH', 'DELETE'])
def one_note(note_id):
    user = get_current_user()
    if user is None:
        return {'errors': ['Not logged in']}, 401

    note = db.session.get(Note, note_id)
    if note is None:
        return {'errors': ['Note not found']}, 404
    if note.user_id != user.id:
        return {'errors': ['This is not your note']}, 403

    if request.method == 'DELETE':
        db.session.delete(note)
        db.session.commit()
        return '', 204

    if request.method == 'PATCH':
        data = get_data()

        if 'title' in data:
            title = data['title']
            if is_blank(title) or len(title) > 100:
                return {'errors': ['Title is required (up to 100 chars)']}, 422
            note.title = title

        if 'content' in data:
            content = data['content']
            if is_blank(content):
                return {'errors': ['Content is required']}, 422
            note.content = content

        if 'category' in data:
            category = data['category']
            if is_blank(category):
                return {'errors': ['Category is required']}, 422
            note.category = category

        db.session.commit()

    return note.to_dict(), 200


if __name__ == '__main__':
    app.run(port=5555, debug=True)