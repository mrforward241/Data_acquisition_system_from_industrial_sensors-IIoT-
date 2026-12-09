from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker, declarative_base

from config import DB_CONFIG


class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        database_url = URL.create(
            drivername=DB_CONFIG["drivername"],
            username=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            host=DB_CONFIG["host"],
            port=int(DB_CONFIG["port"]),
            database=DB_CONFIG["db_name"]
        )

        self.engine = create_engine(database_url)

        self.SessionLocal = sessionmaker(
            bind=self.engine,
            autoflush=False,
            autocommit=False
        )

        self.Base = declarative_base()
        self._initialized = True


database = Database()

engine = database.engine
SessionLocal = database.SessionLocal
Base = database.Base