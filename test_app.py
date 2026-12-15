import os

# Use a separate in-memory database so tests do not touch app.db
os.environ['DATABASE_URI'] = 'sqlite:///:memory:'

import pytest

from app import app
from models import db


@pytest.fixture
def client():
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def signup(client, username):
    return client.post('/signup', json={
        'username': username,
        'password': 'password123',
        'password_confirmation': 'password123'
    })


def test_signup_logout_login(client):
    assert signup(client, 'wanjiru').status_code == 201
    assert signup(client, 'wanjiru').status_code == 422
    assert client.get('/check_session').status_code == 200
    assert client.delete('/logout').status_code == 204
    assert client.get('/check_session').status_code == 401

    wrong = client.post('/login', json={'username': 'wanjiru', 'password': 'wrong'})
    assert wrong.status_code == 401
    right = client.post('/login', json={'username': 'wanjiru', 'password': 'password123'})
    assert right.status_code == 200


def test_notes_crud(client):
    assert client.get('/notes').status_code == 401

    signup(client, 'wanjiru')

    # Create 3 notes
    for i in range(3):
        response = client.post('/notes', json={
            'title': f'Note {i}',
            'content': f'Content {i}',
            'category': 'work',
        })
        assert response.status_code == 201

    # All 3 should come back at once (no pagination)
    data = client.get('/notes').json
    assert len(data['notes']) == 3

    # Update one
    note_id = data['notes'][0]['id']
    response = client.patch(f'/notes/{note_id}', json={'title': 'Changed'})
    assert response.status_code == 200
    assert response.json['title'] == 'Changed'

    # Delete one
    response = client.delete(f'/notes/{note_id}')
    assert response.status_code == 204

    # Now there should be 2 left
    assert len(client.get('/notes').json['notes']) == 2


def test_notes_protection(client):
    signup(client, 'wanjiru')
    created = client.post('/notes', json={
        'title': 'Shopping', 'content': 'Buy milk', 'category': 'personal',
    })
    url = '/notes/' + str(created.json['id'])
    assert created.status_code == 201

    assert client.patch(url, json={'title': 'Market'}).json['title'] == 'Market'

    client.delete('/logout')
    signup(client, 'otieno')

    assert client.get(url).status_code == 403
    assert client.patch(url, json={'title': 'Hack'}).status_code == 403
    assert client.delete(url).status_code == 403
    assert client.get('/notes').json['notes'] == []

    client.delete('/logout')
    client.post('/login', json={'username': 'wanjiru', 'password': 'password123'})
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404