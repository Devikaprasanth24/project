# # organizer.py
import getpass
from modules.db import connect_db, get_dict_cursor, hash_password
from models import (
    ORGANIZERS_TABLE,
    EVENTS_TABLE,
    SUBEVENTS_TABLE,
    RESULTS_TABLE,
    REGISTRATIONS_TABLE,
    USERS_TABLE,
)

# ---------------------------
# SIGNUP
# ---------------------------
def signup():
    fullname = input("Full Name: ").strip()
    username = input("Choose a username: ").strip()
    dob = input("Date of Birth (YYYY-MM-DD): ").strip()

    # phone: loop until valid
    while True:
        phone = input("Phone Number (must contain 10 digits): ").strip()
        if phone.isdigit() and len(phone) == 10:
            break
        print("⚠️ Invalid Phone Number. It must contain exactly 10 digits.")

    # email: loop until valid
    while True:
        email = input("Email (must contain @gmail.com): ").strip()
        if email and email.lower().endswith("@gmail.com"):
            break
        print("⚠️ Invalid Email. It must be a Gmail address ending with @gmail.com.")

    address = input("Address: ").strip()

    # aadhaar: loop until valid
    while True:
        adhaar = input("Aadhaar Number (must contain 12 digits): ").strip()
        if adhaar.isdigit() and len(adhaar) == 12:
            break
        print("⚠️ Invalid Aadhaar Number. It must contain exactly 12 digits.")

    db = connect_db()
    cursor = get_dict_cursor(db)
    cursor.execute(f'SELECT id FROM "{ORGANIZERS_TABLE}" WHERE username=%s', (username,))
    if cursor.fetchone():
        db.close()
        print("⚠️ Username already taken. Please choose a different username.")
        return

    cursor.execute(f'SELECT id FROM "{ORGANIZERS_TABLE}" WHERE email=%s', (email,))
    if cursor.fetchone():
        db.close()
        print("⚠️ Email already registered. Try logging in or use a different email.")
        return

    password = getpass.getpass("Choose a password: ")

    try:
        cursor.execute(
            f'''
            INSERT INTO "{ORGANIZERS_TABLE}"
            (fullname, username, dob, phone, email, address, adhaar, password, status)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ''',
            (fullname, username, dob, phone, email, address, adhaar, hash_password(password), "pending"),
        )
        db.commit()
        print("✅ Signup successful!\n")
    except Exception as e:
        print("⚠️ Error:", e)
    finally:
        db.close()


# ---------------------------
# LOGIN + DASHBOARD
# ---------------------------
def login():
    username = input("Enter username: ")
    password = getpass.getpass("Enter password: ")

    db = connect_db()
    cursor = get_dict_cursor(db)
    cursor.execute(
        f'SELECT * FROM "{ORGANIZERS_TABLE}" WHERE username=%s AND password=%s',
        (username, hash_password(password)),
    )
    result = cursor.fetchone()
    db.close()

    if result:
        print(f"✅ Welcome, {result['fullname']}!\n")
        organizer_dashboard(result)
    else:
        print("❌ Invalid credentials.")


# ---------------------------
# VIEW & UPDATE PROFILE
# ---------------------------
def view_profile(org_id):
    db = connect_db()
    cursor = get_dict_cursor(db)
    cursor.execute(f'SELECT * FROM "{ORGANIZERS_TABLE}" WHERE id=%s', (org_id,))
    organizer = cursor.fetchone()
    db.close()

    if organizer:
        print("\n--- Organizer Profile ---")
        for key, value in organizer.items():
            if key != "password":
                print(f"{key.capitalize()}: {value}")


def update_profile(org_id):
    print("\n--- Update Profile ---")
    phone = input("New Phone (leave blank to skip): ")
    email = input("New Email (leave blank to skip): ")
    address = input("New Address (leave blank to skip): ")
    password = getpass.getpass("New Password (leave blank to skip): ")

    db = connect_db()
    cursor = db.cursor()

    updates, values = [], []
    if phone:
        updates.append("phone=%s"); values.append(phone)
    if email:
        updates.append("email=%s"); values.append(email)
    if address:
        updates.append("address=%s"); values.append(address)
    if password:
        updates.append("password=%s"); values.append(hash_password(password))

    if updates:
        sql = f'UPDATE "{ORGANIZERS_TABLE}" SET {", ".join(updates)} WHERE id=%s'
        values.append(org_id)
        cursor.execute(sql, tuple(values))
        db.commit()
        print("✅ Profile updated successfully.")
    else:
        print("⚠️ No changes made.")
    db.close()


# ---------------------------
# CREATE EVENT + SUB-EVENTS
# ---------------------------
def create_event(org_id):
    db = connect_db()
    cursor = db.cursor()

    print("\n--- Create Event ---")
    event_name = input("Event Name: ")
    days = int(input("How many days? "))

    if days == 1:
        event_date = input("Enter the Date (YYYY-MM-DD): ")
        from_date = event_date
        to_date = event_date
    else:
        from_date = input("From Date (YYYY-MM-DD): ")
        to_date = input("To Date (YYYY-MM-DD): ")

    venue = input("Venue: ")

    cursor.execute(
        f'INSERT INTO "{EVENTS_TABLE}" (organizer_id, name, from_date, to_date, venue) VALUES (%s, %s, %s, %s, %s)',
        (org_id, event_name, from_date, to_date, venue),
    )
    db.commit()

    # PostgreSQL: get last inserted id
    cursor.execute("SELECT LASTVAL()")
    event_id = cursor.fetchone()[0]

    sub_count = int(input("How many sub-events/programs: "))
    for i in range(sub_count):
        print(f"\n--- Sub-Event {i + 1} ---")
        sub_name = input("Sub-Event Name: ")
        sub_time = input("Time (HH:MM): ")
        sub_date = input("Date (YYYY-MM-DD): ")
        sub_venue = input("Venue: ")
        criteria = input("Participation Criteria: ")
        reg_limit = int(input("Registration Limit: "))
        fees = input("Registration Fees: ")
        desc = input("Description: ")
        first_prize = input("First Prize: ")
        second_prize = input("Second Prize: ")
        third_prize = input("Third Prize: ")

        cursor.execute(
            f'''
            INSERT INTO "{SUBEVENTS_TABLE}"
            (event_id, name, time, date, venue, criteria, reg_limit, registration_fees,
             description, first_prize, second_prize, third_prize)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''',
            (event_id, sub_name, sub_time, sub_date, sub_venue, criteria, reg_limit,
             fees, desc, first_prize, second_prize, third_prize),
        )
        db.commit()

    print("✅ Event and Sub-events created successfully!")
    db.close()
# ---------------------------
# DASHBOARD
# ---------------------------
def organizer_dashboard(organizer):
    while True:
        print("\n--- Organizer Dashboard ---")
        print("1. View Profile")
        print("2. Update Profile")
        print("3. Create Event")
        print("4. Logout")

        choice = input("Enter your choice: ")

        if choice == "1":
            view_profile(organizer["id"])
        elif choice == "2":
            update_profile(organizer["id"])
        elif choice == "3":
            create_event(organizer["id"])
        elif choice == "4":
            print("👋 Logged out.")
            break
        else:
            print("⚠️ Invalid choice.")


# ---------------------------
# MAIN ENTRY (Organizer Module Menu)
# ---------------------------
def organizer_module_menu():
    while True:
        print("\n--- Organizer Module ---")
        print("1. Sign Up")
        print("2. Log In")
        print("3. Back to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":
            signup()
        elif choice == "2":
            login()
        elif choice == "3":
            break
        else:
            print("⚠️ Invalid choice.")
