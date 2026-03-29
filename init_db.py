from app.core.database import Base, engine
from app.models import document, job, result  # noqa: F401 - Must import to register models


if __name__ == "__main__":
    print("Dropping existing tables...")
    Base.metadata.drop_all(bind=engine)
    print("Creating fresh tables...")
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables initialized successfully!")
