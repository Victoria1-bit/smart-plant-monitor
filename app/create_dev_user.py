# Makes one account for trying the app on your own computer.
# Run with:  python -m app.create_dev_user
# It asks for the password, so no password is stored in the code.
# Never use this account or its password on the live server.

from getpass import getpass

from app import models  # noqa: F401
from app.database import Base, SessionLocal, engine
from app.services.auth import create_user, find_user_by_email

EMAIL = "plant@example.com"


def ask_for_password():
    while True:
        password = getpass("Password for " + EMAIL + " (at least 8 characters): ")
        if len(password) < 8:
            print("Too short, try again.")
        elif password != getpass("Type it again: "):
            print("The passwords don't match, try again.")
        else:
            return password


Base.metadata.create_all(engine)
with SessionLocal() as db:
    if find_user_by_email(db, EMAIL):
        print("The development account already exists:", EMAIL)
    else:
        create_user(db, "Plant Owner", EMAIL, ask_for_password())
        print("Created", EMAIL)
