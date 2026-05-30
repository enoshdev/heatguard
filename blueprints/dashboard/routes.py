from flask import render_template
from flask_login import current_user, login_required
from sqlalchemy import func

from models.alert import Alert
from models.reading import Reading
from models.site import Site
from blueprints.dashboard import dashboard_bp


@dashboard_bp.route('/')
@login_required
def index():
    sites = Site.query.filter_by(contractor_id=current_user.id).all()
    site_ids = [site.id for site in sites]

    active_alerts = 0
    latest_reading = None
    if site_ids:
        active_alerts = Alert.query.filter(
            Alert.site_id.in_(site_ids),
            Alert.acknowledged.is_(False),
        ).count()
        latest_reading = (
            Reading.query.filter(Reading.site_id.in_(site_ids))
            .order_by(Reading.timestamp.desc())
            .first()
        )

    avg_wbgt = None
    if site_ids:
        avg_wbgt = (
            Reading.query.with_entities(func.avg(Reading.wbgt_score))
            .filter(Reading.site_id.in_(site_ids))
            .scalar()
        )

    return render_template(
        'dashboard/index.html',
        sites=sites,
        active_alerts=active_alerts,
        latest_reading=latest_reading,
        avg_wbgt=round(avg_wbgt, 1) if avg_wbgt is not None else None,
    )
