from marshmallow import Schema, fields, validate, ValidationError, validates_schema


class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    created_at = fields.DateTime(dump_only=True)


class SignupSchema(Schema):
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    password = fields.Str(
        required=True, load_only=True, validate=validate.Length(min=6, max=128)
    )


class LoginSchema(Schema):
    username = fields.Str(required=True)
    password = fields.Str(required=True, load_only=True)


class NoteSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    content = fields.Str(load_default="")
    category = fields.Str(load_default="general", validate=validate.Length(max=50))
    is_pinned = fields.Bool(load_default=False)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    user_id = fields.Int(dump_only=True)


class NoteUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=120))
    content = fields.Str()
    category = fields.Str(validate=validate.Length(max=50))
    is_pinned = fields.Bool()

    @validates_schema
    def at_least_one(self, data, **kwargs):
        if not data:
            raise ValidationError("At least one field must be provided.")


user_schema = UserSchema()
signup_schema = SignupSchema()
login_schema = LoginSchema()
note_schema = NoteSchema()
note_update_schema = NoteUpdateSchema()
