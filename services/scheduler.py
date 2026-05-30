import os
import sys
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

def check_all_sites(app):
    from extensions import db
    from models.site import Site
    from models.reading import Reading
    from models.alert import Alert
    from services.weather_service import get_site_heat_status
    from services.heat_calculator import should_alert, get_danger_message
    
    with app.app_context():
        try:
            sites = Site.query.filter_by(is_active=True).all()
            print(f"[HeatGuard] Checking {len(sites)} sites")
            
            for site in sites:
                try:
                    print(f"[HeatGuard] Checking site: {site.name}")
                    status = get_site_heat_status(site)
                    
                    if status is None:
                        print(f"[HeatGuard] Could not get weather for {site.name}")
                        continue
                    
                    reading = Reading(
                        site_id=site.id,
                        temperature=status['temperature'],
                        humidity=status['humidity'],
                        wbgt_score=status['wbgt_score'],
                        danger_level=status['danger_level'],
                        timestamp=datetime.utcnow()
                    )
                    db.session.add(reading)
                    db.session.commit()
                    print(f"[HeatGuard] Saved reading for {site.name}: {status['wbgt_score']} WBGT, {status['danger_level']}")
                    
                    previous = Reading.query.filter_by(site_id=site.id).order_by(Reading.timestamp.desc()).offset(1).first()
                    previous_level = previous.danger_level if previous else 'safe'
                    
                    if should_alert(previous_level, status['danger_level']):
                        messages = get_danger_message(status['danger_level'], site.name)
                        alert = Alert(
                            site_id=site.id,
                            alert_type=status['danger_level'],
                            message_en=messages['en'],
                            message_te=messages['te'],
                            message_hi=messages['hi'],
                            timestamp=datetime.utcnow()
                        )
                        db.session.add(alert)
                        db.session.commit()
                        print(f"[HeatGuard] Alert created for {site.name}: {status['danger_level']}")
                        
                except Exception as e:
                    print(f"[HeatGuard] Error checking site {site.name}: {e}")
                    
        except Exception as e:
            print(f"[HeatGuard] Scheduler error: {e}")

def init_scheduler(app):
    from apscheduler.schedulers.background import BackgroundScheduler
    scheduler = BackgroundScheduler()
    scheduler.add_job(func=lambda: check_all_sites(app), trigger='interval', minutes=15, id='check_sites')
    scheduler.start()
    print("[HeatGuard] Scheduler started")
    return scheduler
