from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import STUDENT, User
from ..repositories.user_repo import UserRepository
from .errors import AuthError, Conflict, NotFound, ValidationError
from .validation import clean_text

MIN_PASSWORD_LENGTH = 6


class AuthService:
    @staticmethod
    def register(name, email, password):
        name = clean_text(name)
        email = clean_text(email).lower()
        if not name:
            raise ValidationError("Name is required")
        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValidationError("A valid email is required")
        if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
            raise ValidationError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
        if UserRepository.get_by_email(email):
            raise Conflict("Email is already registered")

        user = User(name=name, email=email, role=STUDENT)
        user.set_password(password)  # stored hashed, never as plain text (NFR2)
        UserRepository.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise Conflict("Email is already registered")
        return user

    @staticmethod
    def login(email, password):
        user = UserRepository.get_by_email(clean_text(email).lower())
        if user is None or not isinstance(password, str) or not user.check_password(password):
            raise AuthError("Invalid email or password")
        return user

    @staticmethod
    def get(user_id):
        user = UserRepository.get(user_id)
        if user is None:
            raise NotFound("User not found")
        return user
