from sqlalchemy import func

from models.database import SessionLocal
from models import User, Location, Device, Sensor, Measurement, Message
from models.repository import sensor_repository, measurement_repository, message_repository
from services.strategies import AlertContext, STRATEGIES


class MonitoringFacade:
    """
    Фасад: єдина точка входу для отримання зведених даних системи.

    Усі підрахунки (кількість, мін/макс/середнє, останні значення)
    виконуються в самій БД одним-кількома запитами, а не перебором
    усіх записів таблиць у Python. Методи повертають прості словники,
    тому шаблони не залежать від сесій SQLAlchemy.
    """

    # Скільки останніх вимірювань показувати для кожного датчика
    RECENT_PER_SENSOR = 5

    # ------------------------------------------------------------------
    # 0. Операції запису з бізнес-логікою
    # ------------------------------------------------------------------
    def add_measurement(self, value, sensor_id):
        """
        Зберігає вимірювання і перевіряє його стратегією, обраною для
        датчика. Якщо значення порушує правило, створюється повідомлення.
        """
        measurement = measurement_repository.create(
            value=value,
            sensor_id=sensor_id
        )

        self._check_alert(measurement)

        return measurement

    def get_alert_strategies(self):
        """Ключі доступних стратегій (для випадаючого списку у формах)."""
        return list(STRATEGIES.keys())

    # ------------------------------------------------------------------
    # 1. Загальна статистика системи (для головної / дашборду)
    # ------------------------------------------------------------------
    def get_system_summary(self):
        session = SessionLocal()

        try:
            def count(column, *filters):
                return session.query(func.count(column)).filter(*filters).scalar()

            last_message = (
                session.query(Message)
                .order_by(Message.message_time.desc())
                .first()
            )

            return {
                "users": count(User.user_id),
                "locations": count(Location.location_id),
                "devices": count(Device.device_id),
                "active_devices": count(Device.device_id, Device.status == "active"),
                "sensors": count(Sensor.sensor_id),
                "measurements": count(Measurement.measurement_id),
                "messages": count(Message.message_id),
                "last_message": None if last_message is None else {
                    "type": last_message.message_type,
                    "time": last_message.message_time,
                    "threshold": last_message.threshold_value,
                },
            }
        finally:
            session.close()

    # ------------------------------------------------------------------
    # 2. Огляд усіх пристроїв: одна стрічка = один пристрій
    # ------------------------------------------------------------------
    def get_devices_overview(self):
        session = SessionLocal()

        try:
            rows = (
                session.query(
                    Device.device_id,
                    Device.device_name,
                    Device.ip_address,
                    Device.status,
                    Location.location_name,
                    User.first_name,
                    User.last_name,
                    func.count(func.distinct(Sensor.sensor_id)),
                    func.count(func.distinct(Measurement.measurement_id)),
                    func.max(Measurement.measurement_time),
                    func.count(func.distinct(Message.message_id)),
                )
                .outerjoin(Location, Device.location_id == Location.location_id)
                .outerjoin(User, Device.user_id == User.user_id)
                .outerjoin(Sensor, Sensor.device_id == Device.device_id)
                .outerjoin(Measurement, Measurement.sensor_id == Sensor.sensor_id)
                .outerjoin(Message, Message.measurement_id == Measurement.measurement_id)
                .group_by(Device.device_id, Location.location_id, User.user_id)
                .order_by(Device.device_id)
                .all()
            )

            return [
                {
                    "device_id": r[0],
                    "device_name": r[1],
                    "ip_address": r[2],
                    "status": r[3],
                    "location_name": r[4],
                    "owner": self._full_name(r[5], r[6]),
                    "sensors_count": r[7],
                    "measurements_count": r[8],
                    "last_measurement_time": r[9],
                    "messages_count": r[10],
                }
                for r in rows
            ]
        finally:
            session.close()

    # ------------------------------------------------------------------
    # 3. Моніторинг одного пристрою
    # ------------------------------------------------------------------
    def get_device_monitoring_data(self, device_id):
        session = SessionLocal()

        try:
            row = (
                session.query(Device, Location.location_name, User.first_name, User.last_name)
                .outerjoin(Location, Device.location_id == Location.location_id)
                .outerjoin(User, Device.user_id == User.user_id)
                .filter(Device.device_id == device_id)
                .first()
            )

            if row is None:
                return None

            device, location_name, first_name, last_name = row

            sensors_data = self._get_sensors_data(session, device_id)

            return {
                "device": {
                    "device_id": device.device_id,
                    "device_name": device.device_name,
                    "ip_address": device.ip_address,
                    "status": device.status,
                    "location_name": location_name,
                    "owner": self._full_name(first_name, last_name),
                },
                "summary": {
                    "sensors_count": len(sensors_data),
                    "measurements_count": sum(s["count"] for s in sensors_data),
                    "messages_count": self._count_device_messages(session, device_id),
                },
                "sensors_data": sensors_data,
                "recent_messages": self._get_device_messages(session, device_id, limit=5),
            }
        finally:
            session.close()

    # ------------------------------------------------------------------
    # Допоміжні методи
    # ------------------------------------------------------------------
    def _get_sensors_data(self, session, device_id):
        # Статистика по кожному датчику одним запитом (LEFT JOIN: датчики
        # без вимірювань теж потраплять у результат)
        stats = (
            session.query(
                Sensor.sensor_id,
                Sensor.sensor_name,
                Sensor.sensor_type,
                Sensor.unit,
                Sensor.status,
                func.count(Measurement.measurement_id),
                func.min(Measurement.value),
                func.max(Measurement.value),
                func.avg(Measurement.value),
            )
            .outerjoin(Measurement, Measurement.sensor_id == Sensor.sensor_id)
            .filter(Sensor.device_id == device_id)
            .group_by(Sensor.sensor_id)
            .order_by(Sensor.sensor_id)
            .all()
        )

        # Останні N вимірювань кожного датчика одним запитом (віконна функція)
        ranked = (
            session.query(
                Measurement.sensor_id.label("sensor_id"),
                Measurement.value.label("value"),
                Measurement.measurement_time.label("time"),
                func.row_number().over(
                    partition_by=Measurement.sensor_id,
                    order_by=Measurement.measurement_time.desc()
                ).label("rn"),
            )
            .join(Sensor, Measurement.sensor_id == Sensor.sensor_id)
            .filter(Sensor.device_id == device_id)
            .subquery()
        )

        recent_rows = (
            session.query(ranked.c.sensor_id, ranked.c.value, ranked.c.time)
            .filter(ranked.c.rn <= self.RECENT_PER_SENSOR)
            .order_by(ranked.c.sensor_id, ranked.c.time.desc())
            .all()
        )

        recent = {}
        for sensor_id, value, time in recent_rows:
            recent.setdefault(sensor_id, []).append({"value": value, "time": time})

        result = []
        for s in stats:
            measurements = recent.get(s[0], [])

            result.append({
                "sensor_id": s[0],
                "sensor_name": s[1],
                "sensor_type": s[2],
                "unit": s[3] or "",
                "status": s[4],
                "count": s[5],
                "min": s[6],
                "max": s[7],
                "avg": None if s[8] is None else round(float(s[8]), 2),
                "last": measurements[0] if measurements else None,
                "recent": measurements,
            })

        return result

    def _device_messages_query(self, session, device_id):
        return (
            session.query(Message)
            .join(Measurement, Message.measurement_id == Measurement.measurement_id)
            .join(Sensor, Measurement.sensor_id == Sensor.sensor_id)
            .filter(Sensor.device_id == device_id)
        )

    def _count_device_messages(self, session, device_id):
        return self._device_messages_query(session, device_id).count()

    def _get_device_messages(self, session, device_id, limit):
        messages = (
            self._device_messages_query(session, device_id)
            .order_by(Message.message_time.desc())
            .limit(limit)
            .all()
        )

        return [
            {
                "type": m.message_type,
                "time": m.message_time,
                "threshold": m.threshold_value,
            }
            for m in messages
        ]

    def _check_alert(self, measurement):
        sensor = sensor_repository.get_by_id(measurement.sensor_id)

        if sensor is None:
            return None

        context = AlertContext.for_key(sensor.alert_strategy)

        result = context.evaluate(
            measurement.value,
            sensor.min_threshold,
            sensor.max_threshold
        )

        if result is None:
            return None

        return message_repository.create(
            message_type=result.message_type,
            threshold_value=result.threshold_value,
            measurement_id=measurement.measurement_id
        )

    @staticmethod
    def _full_name(first_name, last_name):
        name = " ".join(part for part in (first_name, last_name) if part)
        return name or "—"


monitoring_facade = MonitoringFacade()
