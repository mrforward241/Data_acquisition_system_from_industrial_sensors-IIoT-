from models.database import SessionLocal


class Repository:
    def __init__(self, model, primary_key):
        self.model = model
        self.primary_key = primary_key

    # Отримання всіх записів
    def get_all(self):
        session = SessionLocal()

        try:
            return session.query(self.model).all()
        finally:
            session.close()

    # Отримання запису за ID
    def get_by_id(self, record_id):
        session = SessionLocal()

        try:
            return session.query(self.model).filter(
                getattr(self.model, self.primary_key) == record_id
            ).first()
        finally:
            session.close()

    # Додавання нового запису
    def create(self, **data):
        session = SessionLocal()

        try:
            record = self.model(**data)

            session.add(record)
            session.commit()
            session.refresh(record)

            return record

        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    # Оновлення запису
    def update(self, record_id, **data):
        session = SessionLocal()

        try:
            record = session.query(self.model).filter(
                getattr(self.model, self.primary_key) == record_id
            ).first()

            if record is None:
                return None

            for key, value in data.items():
                if hasattr(self.model, key):
                    setattr(record, key, value)

            session.commit()
            session.refresh(record)

            return record

        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    # Видалення запису
    def delete(self, record_id):
        session = SessionLocal()

        try:
            record = session.query(self.model).filter(
                getattr(self.model, self.primary_key) == record_id
            ).first()

            if record is None:
                return False

            session.delete(record)
            session.commit()

            return True

        except Exception:
            session.rollback()
            raise
        finally:
            session.close()



from models.entities import (
    User,
    Location,
    Device,
    Sensor,
    Measurement,
    Message
)


user_repository = Repository(User, 'user_id')

location_repository = Repository(Location, 'location_id')

device_repository = Repository(Device, 'device_id')

sensor_repository = Repository(Sensor, 'sensor_id')

measurement_repository = Repository(Measurement, 'measurement_id')

message_repository = Repository(Message, 'message_id')
