from app import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(255), nullable=False)
    nim_nip = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Integer, nullable=False)  # 0 = siswa, 1 = guru
    token = db.Column(db.String(45), nullable=True)  # Token disimpan langsung di user
    img = db.Column(db.String(255), nullable=True, default='profile.png')
    progres = db.Column(db.Integer, default=0, nullable=True)
    last_submission = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relasi
    class_relation = db.relationship('UserClasses', backref='user', cascade='all, delete-orphan')
    scores = db.relationship('Score', backref='user', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.full_name}>'

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)
