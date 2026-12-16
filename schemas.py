from marshmallow import Schema, fields, validate, ValidationError, validates_schema, EXCLUDE


class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True)
    created_at = fields.DateTime(dump_only=True)

    class Meta:
        unknown = EXCLUDE


class SignupSchema(Schema):
    username = fields.Str(required=True, validate=validate.Length(min=1, max=80))
    password = fields.Str(required=True, load_only=True, validate=validate.Length(min=1, max=128))

    class Meta:
        unknown = EXCLUDE


class LoginSchema(Schema):
    username = fields.Str(required=True)
    password = fields.Str(required=True, load_only=True)

    class Meta:
        unknown = EXCLUDE


class NoteSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    content = fields.Str(load_default="")
    category = fields.Str(load_default="general")
    is_pinned = fields.Bool(load_default=False)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    user_id = fields.Int(dump_only=True)

    class Meta:
        unknown = EXCLUDE


class NoteUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=120))
    content = fields.Str()
    category = fields.Str()
    is_pinned = fields.Bool()

    class Meta:
        unknown = EXCLUDE


user_schema = UserSchema()
signup_schema = SignupSchema()
login_schema = LoginSchema()
note_schema = NoteSchema()
note_update_schema = NoteUpdateSchema()