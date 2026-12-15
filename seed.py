from faker import Faker
from app import app
from models import db, User, Note

fake = Faker()


def seed():
    with app.app_context():
        db.drop_all()
        db.create_all()

        for _ in range(3):
            user = User(username=fake.unique.user_name()[:80])
            user.set_password("password123")
            db.session.add(user)
            db.session.flush()  # get user.id

            for _ in range(5):
                db.session.add(Note(
                    user_id=user.id,
                    title=fake.sentence(nb_words=4)[:120],
                    content=fake.paragraph(),
                    category=fake.random_element(
                        elements=("work", "personal", "ideas", "todo")
                    ),
                    is_pinned=fake.boolean(chance_of_getting_true=20),
                ))

        db.session.commit()
        print("Seeded 3 users x 5 notes = 15 notes (all passwords: 'password123')")


if __name__ == "__main__":
    seed()