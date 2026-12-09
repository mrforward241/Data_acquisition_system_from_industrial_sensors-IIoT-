
from flask import Blueprint, render_template, request, redirect, url_for, abort
from models.repository import location_repository

location_controller = Blueprint('locations', __name__)


@location_controller.route('/locations')
def locations():
    all_locations = location_repository.get_all()

    return render_template(
        'locations.html',
        locations=all_locations
    )


@location_controller.route('/add_location', methods=['GET', 'POST'])
def add_location():
    if request.method == 'POST':
        location_repository.create(
            location_name=request.form['location_name'],
            location_type=request.form['location_type']
        )

        return redirect(url_for('locations.locations'))

    return render_template('add_location.html')


@location_controller.route('/delete_location/<int:id>')
def delete_location(id):
    if not location_repository.delete(id):
        abort(404)

    return redirect(url_for('locations.locations'))


@location_controller.route('/update_location/<int:id>', methods=['GET', 'POST'])
def update_location(id):
    location = location_repository.get_by_id(id)

    if location is None:
        abort(404)

    if request.method == 'POST':
        location_repository.update(
            id,
            location_name=request.form['location_name'],
            location_type=request.form['location_type']
        )

        return redirect(url_for('locations.locations'))

    return render_template(
        'update_location.html',
        location=location
    )
