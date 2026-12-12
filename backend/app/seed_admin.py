"""Create the first admin from the command line.

Run from the backend folder:  python -m app.seed_admin
"""
import getpass

from app import services
from app.database import Base, SessionLocal, engine
from app.schemas import UserRegister


def main() -> None:
    email = input("Admin email: ").strip()
    password = getpass.getpass("Admin password (hidden): ")
    UserRegister(email=email, password=password)  # same checks as registration

    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        services.create_admin(db, email, password)
    print(f"{email} is now an admin.")


if __name__ == "__main__":
    main()
