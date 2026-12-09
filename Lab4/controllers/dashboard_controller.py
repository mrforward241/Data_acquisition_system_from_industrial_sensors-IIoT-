from flask import Blueprint, render_template
from services.facade import monitoring_facade

dashboard_controller = Blueprint('dashboard', __name__)


@dashboard_controller.route('/dashboard')
def dashboard():
    return render_template(
        'dashboard.html',
        summary=monitoring_facade.get_system_summary(),
        devices=monitoring_facade.get_devices_overview()
    )
