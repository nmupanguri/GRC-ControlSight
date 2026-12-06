from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from grc_assurance import config

class DatabaseConnection:
    def __init__(self):
        self.sakila_engine = None
        self.assurance_engine = None
        self.assurance_session_maker = None

    def connect(self):
        """Initialize database connections."""
        config.validate_config()

        self.sakila_engine = create_engine(
            config.get_sakila_connection_string(),
            echo=False,
            pool_pre_ping=True
        )

        self.assurance_engine = create_engine(
            config.get_assurance_connection_string(),
            echo=False,
            pool_pre_ping=True
        )

        self.assurance_session_maker = sessionmaker(bind=self.assurance_engine)

    def test_sakila_connection(self):
        """Test connection to Sakila database."""
        try:
            with self.sakila_engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                return result.fetchone() is not None
        except Exception as e:
            print(f"Sakila connection test failed: {e}")
            return False

    def test_assurance_connection(self):
        """Test connection to grc_assurance database."""
        try:
            with self.assurance_engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                return result.fetchone() is not None
        except Exception as e:
            print(f"GRC Assurance connection test failed: {e}")
            return False

    def get_sakila_connection(self):
        """Get a connection to Sakila database."""
        return self.sakila_engine.connect()

    def get_assurance_connection(self):
        """Get a connection to grc_assurance database."""
        return self.assurance_engine.connect()

    def execute_query(self, query, connection_type="sakila"):
        """Execute a query and return results."""
        engine = self.sakila_engine if connection_type == "sakila" else self.assurance_engine
        with engine.connect() as conn:
            result = conn.execute(text(query))
            return result.fetchall()

db = DatabaseConnection()
