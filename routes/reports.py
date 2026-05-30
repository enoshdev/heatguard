from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func
from datetime import datetime, timedelta

from extensions import db
from models.site import Site
from models.reading import Reading
from models.alert import Alert

reports = Blueprint('reports', __name__)

@reports.route('/reports')
@login_required
def index():
    seven_days_ago = datetime.utcnow() - timedelta(days=7)

    weekly_stats_query = db.session.query(
        func.date(Reading.timestamp).label('date'),
        func.max(Reading.temperature).label('max_temp'),
        func.max(Reading.wbgt_score).label('max_wbgt')
    ).join(Site).filter(
        Site.contractor_id == current_user.id,
        Reading.timestamp >= seven_days_ago
    ).group_by(func.date(Reading.timestamp)).order_by(func.date(Reading.timestamp)).all()

    weekly_stats = []
    for stat in weekly_stats_query:
        if isinstance(stat.date, str):
            parsed_date = datetime.strptime(stat.date, '%Y-%m-%d').date()
        else:
            parsed_date = stat.date
        weekly_stats.append({
            'date': parsed_date,
            'max_temp': stat.max_temp,
            'max_wbgt': stat.max_wbgt
        })

    total_readings = db.session.query(func.count(Reading.id)).join(Site).filter(
        Site.contractor_id == current_user.id,
        Reading.timestamp >= seven_days_ago
    ).scalar() or 0

    total_alerts = db.session.query(func.count(Alert.id)).join(Site).filter(
        Site.contractor_id == current_user.id,
        Alert.timestamp >= seven_days_ago
    ).scalar() or 0

    sites = Site.query.filter_by(contractor_id=current_user.id).all()
    site_compliance = []

    for site in sites:
        site_total = Reading.query.filter_by(site_id=site.id).filter(Reading.timestamp >= seven_days_ago).count()
        site_alerts = Alert.query.filter_by(site_id=site.id).filter(Alert.timestamp >= seven_days_ago).count()
        compliance_pct = max(0, round(((site_total - site_alerts) / site_total) * 100, 1)) if site_total > 0 else 100.0
        site_compliance.append({'name': site.name, 'compliance': compliance_pct})

    most_dangerous_day = max(weekly_stats, key=lambda x: x['max_wbgt'], default=None) if weekly_stats else None

    return render_template(
        'reports/index.html',
        weekly_stats=weekly_stats,
        site_compliance=site_compliance,
        total_readings=total_readings,
        total_alerts=total_alerts,
        most_dangerous_day=most_dangerous_day
    )