
from flask import Blueprint, render_template, request, redirect, url_for, abort
from models.repository import sensor_repository
from services.facade import monitoring_facade

sensor_controller = Blueprint('sensors', __name__)


def optional_float(value):
    # Порожнє поле форми -> поріг не задано (NULL)
    return float(value) if value else None


def sensor_form_data():
    return dict(
        sensor_name=request.form['sensor_name'],
        sensor_type=request.form['sensor_type'],
        unit=request.form['unit'],
        status=request.form['status'],
        min_threshold=optional_float(request.form['min_threshold']),
        max_threshold=optional_float(request.form['max_threshold']),
        alert_strategy=request.form['alert_strategy'],
        device_id=int(request.form['device_id'])
    )


@sensor_controller.route('/sensors')
def sensors():
    all_sensors = sensor_repository.get_all()

    return render_template(
        'sensors.html',
        sensors=all_sensors
    )


@sensor_controller.route('/add_sensor', methods=['GET', 'POST'])
def add_sensor():
    if request.method == 'POST':
        sensor_repository.create(**sensor_form_data())

        return redirect(url_for('sensors.sensors'))

    return render_template('add_sensor.html', strategies=monitoring_facade.get_alert_strategies())


@sensor_controller.route('/delete_sensor/<int:id>')
def delete_sensor(id):
    if not sensor_repository.delete(id):
        abort(404)

    return redirect(url_for('sensors.sensors'))


@sensor_controller.route('/update_sensor/<int:id>', methods=['GET', 'POST'])
def update_sensor(id):
    sensor = sensor_repository.get_by_id(id)

    if sensor is None:
        abort(404)

    if request.method == 'POST':
        sensor_repository.update(id, **sensor_form_data())

        return redirect(url_for('sensors.sensors'))

    return render_template(
        'update_sensor.html',
        sensor=sensor,
        strategies=monitoring_facade.get_alert_strategies()
    )
