from typing import Optional
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from .models import User

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    return pwd_context.verify(plain_password, password_hash)


def register_user(db: Session, username: str, email: str, password: str) -> User:
    existing_username = db.query(User).filter(User.username == username).one_or_none()
    if existing_username:
        raise ValueError("El usuario ya existe")
    existing_email = db.query(User).filter(User.email == email).one_or_none()
    if existing_email:
        raise ValueError("El correo ya está registrado")
    user = User(username=username, email=email, password_hash=get_password_hash(password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    user = db.query(User).filter(User.username == username).one_or_none()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user
