import os
from flask import Flask, request, jsonify
from flask_migrate import Migrate
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
)
from marshmallow import ValidationError

from models import db, bcrypt, User, Note
from schemas import (
    user_schema,
    signup_schema,
    login_schema,
    note_schema,
    note_update_schema,
)

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///app.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-me")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret-change-me")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = False

db.init_app(app)
bcrypt.init_app(app)
Migrate(app, db)
JWTManager(app)


# ---------------- root ----------------
@app.get("/")
def index():
    return jsonify({"message": "Productivity App API"}), 200


# ---------------- auth ----------------
@app.post("/auth/signup")
def signup():
    try:
        data = signup_schema.load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    username = data["username"].strip()
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already taken"}), 409

    user = User(username=username)
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()
    return jsonify(user_schema.dump(user)), 201


@app.post("/auth/login")
def login():
    try:
        data = login_schema.load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    user = User.query.filter_by(username=data["username"].strip()).first()
    if not user or not user.check_password(data["password"]):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(identity=str(user.id))
    return jsonify({"access_token": token, "user": user_schema.dump(user)}), 200


@app.get("/auth/me")
@jwt_required()
def me():
    uid = int(get_jwt_identity())
    user = db.session.get(User, uid)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user_schema.dump(user)), 200


@app.post("/auth/logout")
@jwt_required()
def logout():
    return "", 204


# ---------------- notes ----------------
@app.get("/notes")
@jwt_required()
def list_notes():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    per_page = max(1, min(per_page, 100))

    stmt = (
        db.select(Note)
        .where(Note.user_id == int(get_jwt_identity()))
        .order_by(Note.is_pinned.desc(), Note.created_at.desc())
    )
    pagination = db.paginate(stmt, page=page, per_page=per_page, error_out=False)

    return jsonify({
        "items": [note_schema.dump(n) for n in pagination.items],
        "page": pagination.page,
        "per_page": pagination.per_page,
        "total": pagination.total,
        "pages": pagination.pages,
    }), 200


@app.get("/notes/<int:note_id>")
@jwt_required()
def get_note(note_id):
    note = db.session.get(Note, note_id)
    if not note:
        return jsonify({"error": "Note not found"}), 404
    if note.user_id != int(get_jwt_identity()):
        return jsonify({"error": "Forbidden"}), 403
    return jsonify(note_schema.dump(note)), 200


@app.post("/notes")
@jwt_required()
def create_note():
    try:
        data = note_schema.load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    note = Note(
        user_id=int(get_jwt_identity()),
        title=data["title"],
        content=data.get("content", ""),
        category=data.get("category", "general"),
        is_pinned=bool(data.get("is_pinned", False)),
    )
    db.session.add(note)
    db.session.commit()
    return jsonify(note_schema.dump(note)), 201


@app.patch("/notes/<int:note_id>")
@jwt_required()
def update_note(note_id):
    note = db.session.get(Note, note_id)
    if not note:
        return jsonify({"error": "Note not found"}), 404
    if note.user_id != int(get_jwt_identity()):
        return jsonify({"error": "Forbidden"}), 403

    try:
        data = note_update_schema.load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    for field in ("title", "content", "category", "is_pinned"):
        if field in data:
            setattr(note, field, data[field])

    db.session.commit()
    return jsonify(note_schema.dump(note)), 200


@app.delete("/notes/<int:note_id>")
@jwt_required()
def delete_note(note_id):
    note = db.session.get(Note, note_id)
    if not note:
        return jsonify({"error": "Note not found"}), 404
    if note.user_id != int(get_jwt_identity()):
        return jsonify({"error": "Forbidden"}), 403

    db.session.delete(note)
    db.session.commit()
    return "", 204


if __name__ == "__main__":
    app.run(port=5555, debug=True)