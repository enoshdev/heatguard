from datetime import datetime, timedelta

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from extensions import db
from models.alert import Alert
from models.site import Site

alerts = Blueprint('alerts', __name__, url_prefix='/alerts')

CRITICAL_LEVELS = ('danger', 'emergency')


def _contractor_site_ids():
    return [
        site.id
        for site in Site.query.filter_by(contractor_id=current_user.id).all()
    ]


def _format_alert_timestamp(timestamp):
    if not timestamp:
        return ''

    now = datetime.utcnow()
    alert_date = timestamp.date()
    today = now.date()
    time_part = timestamp.strftime('%I:%M %p').lstrip('0')

    if alert_date == today:
        return f'Today {time_part}'
    if alert_date == today - timedelta(days=1):
        return f'Yesterday {time_part}'
    return timestamp.strftime('%d %b %Y, %I:%M %p').lstrip('0')


@alerts.route('/')
@login_required
def index():
    site_ids = _contractor_site_ids()
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    alerts_list = []
    total_today = 0
    unacknowledged_count = 0
    critical_count = 0

    if site_ids:
        db_alerts = (
            Alert.query.filter(Alert.site_id.in_(site_ids))
            .order_by(Alert.timestamp.desc())
            .all()
        )

        for alert in db_alerts:
            danger_level = (alert.alert_type or 'caution').lower()
            is_today = alert.timestamp and alert.timestamp >= today_start

            if is_today:
                total_today += 1
            if not alert.acknowledged:
                unacknowledged_count += 1
                if danger_level in CRITICAL_LEVELS:
                    critical_count += 1

            alerts_list.append({
                'id': alert.id,
                'site_name': alert.site.name,
                'timestamp': alert.timestamp,
                'timestamp_display': _format_alert_timestamp(alert.timestamp),
                'danger_level': danger_level,
                'message': alert.message_en or '—',
                'acknowledged': alert.acknowledged,
                'is_today': is_today,
            })

    return render_template(
        'alerts/index.html',
        alerts=alerts_list,
        total_today=total_today,
        unacknowledged_count=unacknowledged_count,
        critical_count=critical_count,
    )


@alerts.route('/<int:alert_id>/acknowledge')
@login_required
def acknowledge(alert_id):
    alert = Alert.query.get_or_404(alert_id)
    site = Site.query.filter_by(id=alert.site_id, contractor_id=current_user.id).first()
    if not site:
        flash('You do not have permission to update this alert.', 'danger')
        return redirect(url_for('alerts.index'))

    alert.acknowledged = True
    alert.acknowledged_at = datetime.utcnow()
    db.session.commit()
    flash('Alert marked as read.', 'success')
    return redirect(url_for('alerts.index'))
