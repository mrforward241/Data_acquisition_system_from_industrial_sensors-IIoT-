
from flask import Flask, render_template

# Імпорт контролерів
from controllers.user_controller import user_controller
from controllers.location_controller import location_controller
from controllers.device_controller import device_controller
from controllers.sensor_controller import sensor_controller
from controllers.measurement_controller import measurement_controller
from controllers.message_controller import message_controller
from controllers.dashboard_controller import dashboard_controller


# Створення Flask-застосунку
app = Flask(__name__)


# Реєстрація контролерів
app.register_blueprint(user_controller)
app.register_blueprint(location_controller)
app.register_blueprint(device_controller)
app.register_blueprint(sensor_controller)
app.register_blueprint(measurement_controller)
app.register_blueprint(message_controller)
app.register_blueprint(dashboard_controller)


# Головна сторінка
@app.route('/')
def index():
    return render_template('index.html')


# Запуск застосунку
if __name__ == '__main__':
    app.run(debug=True)
