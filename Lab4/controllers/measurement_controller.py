
from flask import Blueprint, render_template, request, redirect, url_for, abort
from models.repository import measurement_repository
from services.facade import monitoring_facade

measurement_controller = Blueprint('measurements', __name__)


@measurement_controller.route('/measurements')
def measurements():
    all_measurements = measurement_repository.get_all()

    return render_template(
        'measurements.html',
        measurements=all_measurements
    )


@measurement_controller.route('/add_measurement', methods=['GET', 'POST'])
def add_measurement():
    if request.method == 'POST':
        # Фасад зберігає вимірювання і запускає перевірку порогів
        monitoring_facade.add_measurement(
            value=float(request.form['value']),
            sensor_id=int(request.form['sensor_id'])
        )

        return redirect(url_for('measurements.measurements'))

    return render_template('add_measurement.html')


@measurement_controller.route('/delete_measurement/<int:id>')
def delete_measurement(id):
    if not measurement_repository.delete(id):
        abort(404)

    return redirect(url_for('measurements.measurements'))


@measurement_controller.route('/update_measurement/<int:id>', methods=['GET', 'POST'])
def update_measurement(id):
    measurement = measurement_repository.get_by_id(id)

    if measurement is None:
        abort(404)

    if request.method == 'POST':
        measurement_repository.update(
            id,
            value=float(request.form['value']),
            sensor_id=int(request.form['sensor_id'])
        )

        return redirect(url_for('measurements.measurements'))

    return render_template(
        'update_measurement.html',
        measurement=measurement
    )
