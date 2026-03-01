from clinic_cms import create_app, db
from clinic_cms.models import Role
from sqlalchemy.exc import IntegrityError

app = create_app()

def seed_roles():
    with app.app_context():
        roles_to_add = ['Admin', 'Doctor', 'Staff', 'Patient']
        
        for role_name in roles_to_add:
            if not Role.query.filter_by(name=role_name).first():
                role = Role(name=role_name)
                db.session.add(role)
                print(f"Role '{role_name}' added.")
        
        try:
            db.session.commit()
            print("Roles seeding complete.")
        except IntegrityError:
            db.session.rollback()
            print("Roles already exist or an integrity error occurred.")

if __name__ == '__main__':
    seed_roles()
