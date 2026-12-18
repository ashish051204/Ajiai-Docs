from .database import Base, engine, SessionLocal
from .models import User
from .security import hash_password

Base.metadata.create_all(bind=engine)
db = SessionLocal()
try:
    accounts = [
        ("Alex Morgan", "alex@ajaia.demo", "DemoPass123!"),
        ("Sam Taylor", "sam@ajaia.demo", "DemoPass123!"),
    ]
    for name, email, password in accounts:
        if not db.query(User).filter_by(email=email).first():
            db.add(User(name=name, email=email, password_hash=hash_password(password)))
    db.commit()
    print("Seed accounts ready: alex@ajaia.demo and sam@ajaia.demo / DemoPass123!")
finally:
    db.close()
