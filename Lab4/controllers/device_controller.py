
from flask import Blueprint, render_template, request, redirect, url_for, abort
from models.repository import device_repository
from services.facade import monitoring_facade

device_controller = Blueprint('devices', __name__)


@device_controller.route('/devices')
def devices():
    all_devices = device_repository.get_all()

    return render_template(
        'devices.html',
        devices=all_devices
    )


@device_controller.route('/add_device', methods=['GET', 'POST'])
def add_device():
    if request.method == 'POST':
        device_repository.create(
            device_name=request.form['device_name'],
            ip_address=request.form['ip_address'],
            status=request.form['status'],
            user_id=int(request.form['user_id']),
            location_id=int(request.form['location_id'])
        )

        return redirect(url_for('devices.devices'))

    return render_template('add_device.html')


@device_controller.route('/delete_device/<int:id>')
def delete_device(id):
    if not device_repository.delete(id):
        abort(404)

    return redirect(url_for('devices.devices'))


@device_controller.route('/update_device/<int:id>', methods=['GET', 'POST'])
def update_device(id):
    device = device_repository.get_by_id(id)

    if device is None:
        abort(404)

    if request.method == 'POST':
        device_repository.update(
            id,
            device_name=request.form['device_name'],
            ip_address=request.form['ip_address'],
            status=request.form['status'],
            user_id=int(request.form['user_id']),
            location_id=int(request.form['location_id'])
        )

        return redirect(url_for('devices.devices'))

    return render_template(
        'update_device.html',
        device=device
    )

@device_controller.route('/device_monitoring/<int:id>')
def device_monitoring(id):
    data = monitoring_facade.get_device_monitoring_data(id)

    if data is None:
        abort(404)

    return render_template(
        'device_monitoring.html',
        device=data["device"],
        summary=data["summary"],
        sensors_data=data["sensors_data"],
        recent_messages=data["recent_messages"]
    )