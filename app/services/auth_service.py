from app.extensions import SessionLocal
from app.models.user import User

# Akun bawaan — tidak ada registrasi untuk mencegah token AI terkuras
SEED_ACCOUNTS = [
    {"username": "admin",  "password": "sepatu2026"},
    {"username": "dosen",  "password": "praktikum9"},
]


def seed_users():
    session = SessionLocal()
    try:
        for acc in SEED_ACCOUNTS:
            if not session.query(User).filter_by(username=acc["username"]).first():
                session.add(User(username=acc["username"], password=acc["password"]))
        session.commit()
    finally:
        session.close()


def login_user(username: str, password: str):
    session = SessionLocal()
    try:
        user = session.query(User).filter_by(
            username=username, password=password
        ).first()
        if user:
            return {"id": user.id, "username": user.username}
        return None
    finally:
        session.close()
