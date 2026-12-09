
from flask import Blueprint, render_template, request, redirect, url_for, abort
from models.repository import user_repository

user_controller = Blueprint('users', __name__)


@user_controller.route('/users')
def users():
    all_users = user_repository.get_all()
    return render_template('users.html', users=all_users)


@user_controller.route('/add_user', methods=['GET', 'POST'])
def add_user():
    if request.method == 'POST':
        user_repository.create(
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            middle_name=request.form['middle_name'],
            email=request.form['email']
        )

        return redirect(url_for('users.users'))

    return render_template('add_user.html')


@user_controller.route('/delete_user/<int:id>')
def delete_user(id):
    if not user_repository.delete(id):
        abort(404)

    return redirect(url_for('users.users'))


@user_controller.route('/update_user/<int:id>', methods=['GET', 'POST'])
def update_user(id):
    user = user_repository.get_by_id(id)

    if user is None:
        abort(404)

    if request.method == 'POST':
        user_repository.update(
            id,
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            middle_name=request.form['middle_name'],
            email=request.form['email']
        )

        return redirect(url_for('users.users'))

    return render_template('update_user.html', user=user)
