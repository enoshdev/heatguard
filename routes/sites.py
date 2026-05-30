from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from flask_wtf import FlaskForm
from wtforms import FloatField, IntegerField, StringField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Optional

from extensions import db
from models.reading import Reading
from models.site import Site

sites = Blueprint('sites', __name__, url_prefix='/sites')


class SiteForm(FlaskForm):
    name = StringField('Site Name', validators=[DataRequired()])
    latitude = FloatField('Latitude', validators=[DataRequired(), NumberRange(min=-90, max=90)])
    longitude = FloatField('Longitude', validators=[DataRequired(), NumberRange(min=-180, max=180)])
    address = StringField('Address', validators=[Optional()])
    city = StringField('City', validators=[Optional()])
    worker_count = IntegerField(
        'Worker Count',
        validators=[DataRequired(), NumberRange(min=0)],
        default=0,
    )
    work_start_time = StringField('Work Start Time', validators=[DataRequired()], default='07:00')
    work_end_time = StringField('Work End Time', validators=[DataRequired()], default='18:00')
    supervisor_name = StringField('Supervisor Name', validators=[Optional()])
    supervisor_phone = StringField('Supervisor Phone', validators=[Optional()])
    alert_threshold = FloatField(
        'Alert Threshold (WBGT)',
        validators=[DataRequired(), NumberRange(min=0)],
        default=38.0,
    )
    submit = SubmitField('Save Site')


def _get_contractor_site(site_id):
    return Site.query.filter_by(id=site_id, contractor_id=current_user.id).first_or_404()


def _apply_form_to_site(site, form):
    site.name = form.name.data.strip()
    site.latitude = form.latitude.data
    site.longitude = form.longitude.data
    site.address = form.address.data.strip() if form.address.data else None
    site.city = form.city.data.strip() if form.city.data else None
    site.worker_count = form.worker_count.data
    site.work_start_time = form.work_start_time.data.strip()
    site.work_end_time = form.work_end_time.data.strip()
    site.supervisor_name = form.supervisor_name.data.strip() if form.supervisor_name.data else None
    site.supervisor_phone = form.supervisor_phone.data.strip() if form.supervisor_phone.data else None
    site.alert_threshold = form.alert_threshold.data


@sites.route('/')
@login_required
def list_sites():
    sites_list = (
        Site.query.filter_by(contractor_id=current_user.id)
        .order_by(Site.name)
        .all()
    )
    sites_data = []
    for site in sites_list:
        latest = (
            Reading.query.filter_by(site_id=site.id)
            .order_by(Reading.timestamp.desc())
            .first()
        )
        latest_reading = None
        if latest:
            latest_reading = {
                'temperature': round(latest.temperature, 1) if latest.temperature else None,
                'danger_level': (latest.danger_level or 'safe'),
                'wbgt_score': round(latest.wbgt_score, 1) if latest.wbgt_score else None,
            }
        sites_data.append({
            'id': site.id,
            'name': site.name,
            'city': site.city,
            'worker_count': site.worker_count,
            'supervisor_name': site.supervisor_name,
            'latest_reading': latest_reading,
        })
    return render_template('sites/index.html', sites=sites_data)


@sites.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    form = SiteForm()
    if form.validate_on_submit():
        site = Site(contractor_id=current_user.id)
        _apply_form_to_site(site, form)
        db.session.add(site)
        db.session.commit()
        flash(f'Site "{site.name}" has been added.', 'success')
        return redirect(url_for('sites.list_sites'))
    return render_template('sites/add.html', form=form)


@sites.route('/<int:site_id>')
@login_required
def detail(site_id):
    site = _get_contractor_site(site_id)
    recent_readings = (
        Reading.query.filter_by(site_id=site.id)
        .order_by(Reading.timestamp.desc())
        .limit(10)
        .all()
    )
    return render_template('sites/detail.html', site=site, recent_readings=recent_readings, recent_alerts=[])


@sites.route('/<int:site_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(site_id):
    site = _get_contractor_site(site_id)
    form = SiteForm(obj=site)
    if form.validate_on_submit():
        _apply_form_to_site(site, form)
        db.session.commit()
        flash(f'Site "{site.name}" has been updated.', 'success')
        return redirect(url_for('sites.detail', site_id=site.id))
    return render_template('sites/edit.html', form=form, site=site)


@sites.route('/<int:site_id>/delete', methods=['POST'])
@login_required
def delete(site_id):
    site = _get_contractor_site(site_id)
    site_name = site.name
    db.session.delete(site)
    db.session.commit()
    flash(f'Site "{site_name}" has been deleted.', 'success')
    return redirect(url_for('sites.list_sites'))