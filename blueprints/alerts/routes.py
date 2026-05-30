from datetime import datetime

from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from extensions import db
from models.alert import Alert
from models.site import Site
from blueprints.alerts import alerts_bp


@alerts_bp.route('/')
@login_required
def list_alerts():
    site_ids = [
        site.id for site in Site.query.filter_by(contractor_id=current_user.id).all()
    ]
    alerts = []
    if site_ids:
        alerts = (
            Alert.query.filter(Alert.site_id.in_(site_ids))
            .order_by(Alert.timestamp.desc())
            .all()
        )
    return render_template('alerts/list.html', alerts=alerts)


@alerts_bp.route('/<int:alert_id>/acknowledge', methods=['POST'])
@login_required
def acknowledge_alert(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    site = Site.query.filter_by(id=alert.site_id, contractor_id=current_user.id).first()
    if not site:
        flash('You do not have permission to update this alert.', 'danger')
        return redirect(url_for('alerts.list_alerts'))

    alert.acknowledged = True
    alert.acknowledged_at = datetime.utcnow()
    db.session.commit()
    flash('Alert acknowledged.', 'success')
    return redirect(url_for('alerts.list_alerts'))
