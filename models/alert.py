from datetime import datetime

from extensions import db


class Alert(db.Model):
    __tablename__ = 'alerts'

    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey('sites.id'), nullable=False)
    alert_type = db.Column(db.String(20))
    message_en = db.Column(db.Text)
    message_te = db.Column(db.Text)
    message_hi = db.Column(db.Text)
    whatsapp_sent = db.Column(db.Boolean, default=False)
    sms_sent = db.Column(db.Boolean, default=False)
    acknowledged = db.Column(db.Boolean, default=False)
    acknowledged_at = db.Column(db.DateTime)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
