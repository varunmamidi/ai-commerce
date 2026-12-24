from getpass import getpass

from app.core.security import hash_password
from app.db.database import SessionLocal
from app.models.user import User, UserRole
from app.repositories import user_repository

def main():

    name = input("Enter name: ").strip()

    email = input("Enter email: ").strip().lower()

    password = getpass("Enter password: ")

    role = input(
        "Enter role (ADMIN/SELLER): "
    ).strip().upper()

    if role not in ("ADMIN", "SELLER"):

        print("Invalid role")
        return

    if not name or not email or len(password) < 8:

        print("Invalid user details")
        return

    with SessionLocal() as db:

        existing_user = user_repository.find_by_email(
            db,
            email
        )

        if existing_user:

            print("Email already registered")
            return

        user = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole(role)
        )

        try:

            db.add(user)
            db.commit()

            print(f"{role} created successfully")

        except Exception:

            db.rollback()
            raise

if __name__ == "__main__":

    main()