from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
bcrypt = Bcrypt()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    firstName = db.Column(db.String(20), unique=False, nullable=False)
    middleNames = db.Column(db.String(20), unique=False, nullable=True)
    lastName = db.Column(db.String(20), unique=False, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    date_of_birth = db.Column(db.String(10), nullable=False)
    company = db.Column(db.String(150), nullable=True)
    job_title = db.Column(db.String(150), nullable=True)
    profile_photo = db.Column(db.String(150), nullable=True)

    def __repr__(self):
        return f"User('{self.firstName} {self.lastName}', '{self.email}')"
