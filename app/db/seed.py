from sqlalchemy.orm import Session
from faker import Faker
from app.db import models

fake = Faker()


def seed(db: Session, books_per_category: int = 6):  # создадим админа, если пусто
    if db.query(models.User).count() == 0:
        from app.core.security import hash_password
        db.add(models.User(email="admin@example.com", password_hash=hash_password("admin123"), role="admin"))
        db.add(models.User(email="user@example.com", password_hash=hash_password("user123"), role="user"))

    if db.query(models.Category).count() > 0:
        db.commit()
        return

    categories = [
        ("Fiction", "fiction"),
        ("Fantasy", "fantasy"),
        ("Sci-Fi", "sci-fi"),
    ]

    for name, slug in categories:
        c = models.Category(name=name, slug=slug)
        db.add(c)
        db.flush()
        for _ in range(books_per_category):
            db.add(models.Book(
                title=fake.sentence(nb_words=3).rstrip('.'),
                author=fake.name(),
                description=fake.text(200),
                amount=fake.random_int(50000, 400000)/100,
                category_id=c.id,
            ))
    db.commit()
