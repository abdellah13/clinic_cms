from clinic_cms import create_app, db
from clinic_cms.models import * # Import models to ensure they are registered with SQLAlchemy

app = create_app()

with app.app_context():
    db.create_all()
    print("Database tables created successfully.")
