from datetime import datetime

from extensions import db


class Reading(db.Model):
    __tablename__ = 'readings'

    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey('sites.id'), nullable=False)
    temperature = db.Column(db.Float)
    humidity = db.Column(db.Float)
    wbgt_score = db.Column(db.Float)
    danger_level = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
