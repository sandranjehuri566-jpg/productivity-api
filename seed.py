from faker import Faker

from app import app
from models import db, User, Note

fake = Faker()

categories = ['work', 'personal', 'ideas', 'shopping', 'health']

with app.app_context():
    # Clear old data first so we do not get duplicates
    Note.query.delete()
    User.query.delete()

    for username in ['wanjiru', 'otieno', 'achieng']:
        user = User(username=username)
        user.set_password('password123')
        db.session.add(user)

        for number in range(8):
            note = Note(
                title=fake.sentence(nb_words=3),
                content=fake.paragraph(),
                category=fake.random_element(categories),
                user=user,
            )
            db.session.add(note)

    db.session.commit()
    print('Database seeded!')