
from flask import Blueprint, render_template, request, redirect, url_for, abort
from models.repository import message_repository

message_controller = Blueprint('messages', __name__)


@message_controller.route('/messages')
def messages():
    all_messages = message_repository.get_all()

    return render_template(
        'messages.html',
        messages=all_messages
    )


@message_controller.route('/add_message', methods=['GET', 'POST'])
def add_message():
    if request.method == 'POST':
        message_repository.create(
            message_type=request.form['message_type'],
            threshold_value=float(request.form['threshold_value']),
            measurement_id=int(request.form['measurement_id'])
        )

        return redirect(url_for('messages.messages'))

    return render_template('add_message.html')


@message_controller.route('/delete_message/<int:id>')
def delete_message(id):
    if not message_repository.delete(id):
        abort(404)

    return redirect(url_for('messages.messages'))


@message_controller.route('/update_message/<int:id>', methods=['GET', 'POST'])
def update_message(id):
    message = message_repository.get_by_id(id)

    if message is None:
        abort(404)

    if request.method == 'POST':
        message_repository.update(
            id,
            message_type=request.form['message_type'],
            threshold_value=float(request.form['threshold_value']),
            measurement_id=int(request.form['measurement_id'])
        )

        return redirect(url_for('messages.messages'))

    return render_template(
        'update_message.html',
        message=message
    )
