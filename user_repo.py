from ..extensions import db
from ..models import User


class UserRepository:
    @staticmethod
    def get(user_id):
        return db.session.get(User, user_id)

    @staticmethod
    def get_by_email(email):
        return db.session.query(User).filter_by(email=email).first()

    @staticmethod
    def add(user):
        db.session.add(user)
        return user
