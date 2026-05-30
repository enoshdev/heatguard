import io
from datetime import datetime

from flask import render_template, send_file
from flask_login import current_user, login_required
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

from models.alert import Alert
from models.reading import Reading
from models.site import Site
from blueprints.reports import reports_bp


@reports_bp.route('/')
@login_required
def index():
    sites = Site.query.filter_by(contractor_id=current_user.id).order_by(Site.name).all()
    return render_template('reports/index.html', sites=sites)


@reports_bp.route('/site/<int:site_id>/pdf')
@login_required
def site_pdf(site_id):
    site = Site.query.filter_by(id=site_id, contractor_id=current_user.id).first_or_404()
    readings = (
        Reading.query.filter_by(site_id=site.id)
        .order_by(Reading.timestamp.desc())
        .limit(50)
        .all()
    )
    alerts = (
        Alert.query.filter_by(site_id=site.id)
        .order_by(Alert.timestamp.desc())
        .limit(20)
        .all()
    )

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 2 * cm

    pdf.setFont('Helvetica-Bold', 16)
    pdf.drawString(2 * cm, y, f'HeatGuard Report — {site.name}')
    y -= 1 * cm

    pdf.setFont('Helvetica', 11)
    location = ', '.join(part for part in [site.address, site.city] if part) or 'N/A'
    pdf.drawString(2 * cm, y, f'Location: {location}')
    y -= 0.6 * cm
    pdf.drawString(2 * cm, y, f'Workers on site: {site.worker_count}')
    y -= 0.6 * cm
    pdf.drawString(2 * cm, y, f'Generated: {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}')
    y -= 1.2 * cm

    pdf.setFont('Helvetica-Bold', 12)
    pdf.drawString(2 * cm, y, 'Recent Heat Readings')
    y -= 0.8 * cm
    pdf.setFont('Helvetica', 10)

    if readings:
        for reading in readings:
            if y < 3 * cm:
                pdf.showPage()
                y = height - 2 * cm
                pdf.setFont('Helvetica', 10)
            line = (
                f'{reading.timestamp.strftime("%Y-%m-%d %H:%M")} — '
                f'{reading.temperature:.1f}°C, humidity {reading.humidity:.0f}%, '
                f'WBGT {reading.wbgt_score:.1f} ({reading.danger_level})'
            )
            pdf.drawString(2 * cm, y, line)
            y -= 0.5 * cm
    else:
        pdf.drawString(2 * cm, y, 'No readings recorded yet.')
        y -= 0.8 * cm

    y -= 0.5 * cm
    pdf.setFont('Helvetica-Bold', 12)
    pdf.drawString(2 * cm, y, 'Recent Alerts')
    y -= 0.8 * cm
    pdf.setFont('Helvetica', 10)

    if alerts:
        for alert in alerts:
            if y < 3 * cm:
                pdf.showPage()
                y = height - 2 * cm
                pdf.setFont('Helvetica', 10)
            status = 'Acknowledged' if alert.acknowledged else 'Open'
            message = alert.message_en or ''
            line = (
                f'{alert.timestamp.strftime("%Y-%m-%d %H:%M")} [{alert.alert_type}] '
                f'({status}) — {message[:80]}'
            )
            pdf.drawString(2 * cm, y, line)
            y -= 0.5 * cm
    else:
        pdf.drawString(2 * cm, y, 'No alerts recorded.')

    pdf.save()
    buffer.seek(0)

    filename = f'heatguard_{site.id}_{datetime.utcnow().strftime("%Y%m%d")}.pdf'
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype='application/pdf',
    )
