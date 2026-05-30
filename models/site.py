from datetime import datetime

from extensions import db


class Site(db.Model):
    __tablename__ = 'sites'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    address = db.Column(db.String(300))
    city = db.Column(db.String(100))
    worker_count = db.Column(db.Integer, default=0)
    work_start_time = db.Column(db.String(5), default='07:00')
    work_end_time = db.Column(db.String(5), default='18:00')
    supervisor_name = db.Column(db.String(100))
    supervisor_phone = db.Column(db.String(20))
    alert_threshold = db.Column(db.Float, default=32.0)
    is_active = db.Column(db.Boolean, default=True)
    contractor_id = db.Column(db.Integer, db.ForeignKey('contractors.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    readings = db.relationship(
        'Reading',
        backref='site',
        lazy=True,
        cascade='all, delete-orphan',
    )
    alerts = db.relationship(
        'Alert',
        backref='site',
        lazy=True,
        cascade='all, delete-orphan',
    )
