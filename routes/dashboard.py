from datetime import datetime

from flask import Blueprint, render_template
from flask_login import current_user, login_required
from sqlalchemy import func

from models.alert import Alert
from models.reading import Reading
from models.site import Site

dashboard = Blueprint('dashboard', __name__)

RISK_LEVELS = ('caution', 'warning', 'danger', 'emergency')


@dashboard.route('/')
@login_required
def index():
    sites = Site.query.filter_by(contractor_id=current_user.id).all()
    site_ids = [site.id for site in sites]

    sites_at_risk = 0
    alerts_today = 0
    avg_wbgt = None

    sites_json = []
    recent_readings = []

    for site in sites:
        latest = (
            Reading.query.filter_by(site_id=site.id)
            .order_by(Reading.timestamp.desc())
            .first()
        )
        danger_level = (latest.danger_level if latest else 'safe') or 'safe'
        if danger_level in RISK_LEVELS:
            sites_at_risk += 1

        latest_reading = None
        if latest:
            latest_reading = {
                'temperature': round(latest.temperature, 1) if latest.temperature else None,
                'danger_level': danger_level,
                'wbgt_score': round(latest.wbgt_score, 1) if latest.wbgt_score else None,
            }
            recent_readings.append({
                'site_name': site.name,
                'temperature': round(latest.temperature, 1) if latest.temperature else None,
                'wbgt_score': round(latest.wbgt_score, 1) if latest.wbgt_score else None,
                'danger_level': danger_level,
                'timestamp': latest.timestamp,
            })

        sites_json.append({
            'id': site.id,
            'name': site.name,
            'latitude': site.latitude,
            'longitude': site.longitude,
            'latest_reading': latest_reading,
        })

    if site_ids:
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        alerts_today = Alert.query.filter(
            Alert.site_id.in_(site_ids),
            Alert.timestamp >= today_start,
        ).count()

        avg_wbgt = (
            Reading.query.with_entities(func.avg(Reading.wbgt_score))
            .filter(Reading.site_id.in_(site_ids))
            .scalar()
        )

    recent_readings = sorted(recent_readings, key=lambda x: x['timestamp'], reverse=True)[:5]

    return render_template(
        'dashboard/index.html',
        total_sites=len(sites),
        sites_at_risk=sites_at_risk,
        alerts_today=alerts_today,
        avg_wbgt=round(avg_wbgt, 1) if avg_wbgt is not None else 0,
        recent_readings=recent_readings,
        sites=sites_json,
    )