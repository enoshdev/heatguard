from datetime import datetime

from extensions import bcrypt, db


class Contractor(db.Model):
    __tablename__ = 'contractors'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    company_name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    language = db.Column(db.String(10), default='english')
    whatsapp_enabled = db.Column(db.Boolean, default=True)
    sms_enabled = db.Column(db.Boolean, default=True)
    morning_briefing_time = db.Column(db.String(5), default='06:00')
    evening_summary_time = db.Column(db.String(5), default='19:00')
    alert_threshold = db.Column(db.Float, default=32.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sites = db.relationship('Site', backref='contractor', lazy=True)

    def get_id(self):
        return str(self.id)

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)
