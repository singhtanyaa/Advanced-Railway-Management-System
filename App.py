import mysql.connector
from random import randint

con = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Tanu@123",
    database="Railways_db"
)
cur = con.cursor()

# ---------------- ACCOUNT ----------------
def create_account():
    name = input("Enter Name: ")
    password = input("Enter Password: ")
    gender = input("Gender (M/F): ")
    age = int(input("Age: "))
    phone = input("Phone: ")

    cur.execute(
        "INSERT INTO users (name, password, gender, age, phone) VALUES (%s,%s,%s,%s,%s)",
        (name, password, gender, age, phone)
    )
    con.commit()
    print("Account Created!")

def login():
    user_input = input("Enter User ID or Name: ")
    password = input("Enter Password: ")

    if user_input.isdigit():
        cur.execute("SELECT user_id, name FROM users WHERE user_id=%s AND password=%s",
                    (int(user_input), password))
    else:
        cur.execute("SELECT user_id, name FROM users WHERE name=%s AND password=%s",
                    (user_input, password))

    user = cur.fetchone()

    if user:
        print(f"Welcome {user[1]}!")
        main_menu(user[0])
    else:
        print("Invalid Login")

# ---------------- TRAIN ----------------
def search_trains():
    src = input("From: ")
    dest = input("To: ")

    cur.execute("SELECT * FROM trains WHERE source=%s AND destination=%s", (src, dest))
    trains = cur.fetchall()

    if trains:
        for t in trains:
            print(f"Train ID: {t[0]} | {t[1]}")
    else:
        print("No trains found")

# ---------------- AVAILABILITY ----------------
def show_availability(train_id, date):

    cur.execute(
        "SELECT available_seats FROM seat_availability WHERE train_id=%s AND journey_date=%s",
        (train_id, date)
    )

    data = cur.fetchone()

    if data:
        print(f"Available Seats: {data[0]}")
    else:
        cur.execute("SELECT total_seats FROM trains WHERE train_id=%s", (train_id,))
        total = cur.fetchone()[0]

        cur.execute(
            "INSERT INTO seat_availability VALUES (%s,%s,%s)",
            (train_id, date, total)
        )
        con.commit()

        print(f"Available Seats: {total}")

# ---------------- BOOK ----------------
def book_ticket(user_id):
    train_id = int(input("Train ID: "))
    date = input("Date (YYYY-MM-DD): ")

    show_availability(train_id, date)  # ✅ pass values

    cur.execute(
        "SELECT available_seats FROM seat_availability WHERE train_id=%s AND journey_date=%s",
        (train_id, date)
    )

    seats = cur.fetchone()[0]

    if seats > 0:
        pnr = randint(100000, 999999)

        cur.execute(
            "INSERT INTO bookings (user_id, train_id, journey_date, seat_number, pnr, status) VALUES (%s,%s,%s,%s,%s,'CONFIRMED')",
            (user_id, train_id, date, seats, pnr)
        )

        con.commit()

        print(f"PNR: {pnr}")

        cur.execute(
            "SELECT available_seats FROM seat_availability WHERE train_id=%s AND journey_date=%s",
            (train_id, date)
        )
        print(f"Remaining Seats: {cur.fetchone()[0]}")
    else:
        print("No seats available!")

# ---------------- PNR ----------------
def check_pnr(user_id):
    pnr = input("Enter PNR: ")

    cur.execute(
        "SELECT train_id, journey_date, seat_number, status FROM bookings WHERE pnr=%s AND user_id=%s",
        (pnr, user_id)
    )

    data = cur.fetchone()

    if data:
        print(f"Train: {data[0]}")
        print(f"Date: {data[1]}")
        print(f"Seat: {data[2]}")
        print(f"Status: {data[3]}")
    else:
        print("Invalid PNR")

# ---------------- CANCEL ----------------
def cancel_ticket(user_id):
    pnr = input("Enter PNR: ")

    cur.execute(
        "SELECT train_id, journey_date FROM bookings WHERE pnr=%s AND user_id=%s",
        (pnr, user_id)
    )

    data = cur.fetchone()

    if data:
        confirm = input("Cancel? (Y/N): ")

        if confirm.upper() == 'Y':
            train_id, date = data

            cur.execute("UPDATE bookings SET status='CANCELLED' WHERE pnr=%s", (pnr,))
            con.commit()

            print("Cancelled!")

            cur.execute(
                "SELECT available_seats FROM seat_availability WHERE train_id=%s AND journey_date=%s",
                (train_id, date)
            )
            print(f"Updated Seats: {cur.fetchone()[0]}")
    else:
        print("Invalid PNR")

# ---------------- MENU ----------------
def main_menu(user_id):
    while True:
        print("\n1. Search Trains")
        print("2. Check Availability")
        print("3. Book Ticket")
        print("4. Check PNR")
        print("5. Cancel Ticket")
        print("6. Logout")

        ch = input("Choice: ")

        if ch == '1':
            search_trains()
        elif ch == '2':
            show_availability()
        elif ch == '3':
            book_ticket(user_id)
        elif ch == '4':
            check_pnr(user_id)
        elif ch == '5':
            cancel_ticket(user_id)
        elif ch == '6':
            break

# ---------------- START ----------------
while True:
    print("\n1. Create Account")
    print("2. Login")
    print("3. Exit")

    ch = input("Choice: ")

    if ch == '1':
        create_account()
    elif ch == '2':
        login()
    else:
        break