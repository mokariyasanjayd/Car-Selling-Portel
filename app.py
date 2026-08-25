import streamlit as st
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
import os
import re
from collections import deque

# ==========================================
# DATA STRUCTURES
# ==========================================

car_list_ds = []        # LIST
booking_stack = []      # STACK (LIFO)
booking_queue = deque() # QUEUE (FIFO)
car_name_set = set()    # SET (Unique Car Names)

# ==========================================
# FILE HANDLING - ACTIVITY LOG
# ==========================================

def write_log(message):
    try:
        with open("activity.log", "a") as f:
            f.write(f"{datetime.now()} - {message}\n")
    except Exception as e:
        print("Log Error:", e)

def write_sales_report(data):
    try:
        with open("sales_report.txt", "w") as f:
            f.write("===== CAR SALES REPORT =====\n")
            f.write(f"Generated On: {datetime.now()}\n\n")

            for row in data:
                car_name = row[0]
                total_sales = row[1]
                f.write(f"Car Name: {car_name}\n")
                f.write(f"Total Sales: {total_sales}\n")
                f.write("--------------------------\n")

        write_log("Sales report generated")
    except Exception as e:
        write_log(f"Sales Report Error: {e}")

# ==========================================
# VALIDATION FUNCTIONS
# ==========================================

def is_valid_username(username):
    return username.isalpha()

def is_valid_car_name(name):
    return bool(re.match("^[A-Za-z ]+$", name))

def is_valid_url(url):
    return url.startswith("http://") or url.startswith("https://")

def validate_password(password):
    if len(password) < 8:
        return "Password must be at least 8 characters long."

    if not re.search("[A-Z]", password):
        return "Password must contain at least one uppercase letter."

    if not re.search("[a-z]", password):
        return "Password must contain at least one lowercase letter."

    if not re.search("[0-9]", password):
        return "Password must contain at least one digit."

    if not re.search("[@#$%^&*!]", password):
        return "Password must contain at least one special character (@#$%^&*!)."

    return None  # Valid password

# ==========================================
# DATABASE CONNECTION
# ==========================================

def connect_db():
    
    try:
        return sqlite3.connect("car_showroom.db", check_same_thread=False)
    except Exception as e:
        st.error("Database Connection Failed")
        write_log(f"DB Connection Error: {e}")

conn = connect_db()
cursor = conn.cursor()

# ==========================================
# CREATE TABLES
# ==========================================

try:
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        username TEXT PRIMARY KEY,
        password TEXT,
        role TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cars(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price INTEGER,
        year INTEGER,
        fuel TEXT,
        image TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        car_name TEXT,
        date TEXT,
        payment_status TEXT,
        payment_type TEXT,
        down_payment INTEGER,
        loan_amount INTEGER,
        total_amount INTEGER,
        emi_months INTEGER,
        emi_amount REAL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reviews(
        username TEXT,
        car_name TEXT,
        rating INTEGER,
        review TEXT
    )
    """)

    conn.commit()

except Exception as e:
    write_log(f"Table Creation Error: {e}")


# ==========================================
# DEFAULT ADMIN
# ==========================================

try:
    cursor.execute("SELECT * FROM users WHERE username='admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users VALUES(?,?,?)",
                       ("admin", "admin123", "admin"))
        conn.commit()
        write_log("Default admin created")
except Exception as e:
    write_log(f"Admin Insert Error: {e}")

# ==========================================
# SESSION
# ==========================================

if "login" not in st.session_state:
    st.session_state.login = False
    st.session_state.username = ""
    st.session_state.role = ""

# ==========================================
# LOGIN / SIGNUP
# ==========================================

if not st.session_state.login:

    st.title("🚗 Car Selling Website")

    option = st.radio("Select Option", ["Login", "Signup"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if option=="Signup":
        st.info("""
            Password must contain:
            - Minimum 8 characters
            - 1 Uppercase letter
            - 1 Lowercase letter
            - 1 Number
            - 1 Special character (@#$%^&*!)
            """)

    # ==========================================
    # SIGNUP
    # ==========================================

    if option == "Signup":
        if st.button("Create Account"):

            try:
                if username.strip() == "" or password.strip() == "":
                    st.error("All fields are required ❌")

                elif not is_valid_username(username):
                    st.error("Username must contain only letters (No numbers allowed) ❌")

                else:
                    password_error = validate_password(password)

                    if password_error:
                        st.error(password_error)

                    else:
                        cursor.execute(
                            "INSERT INTO users VALUES(?,?,?)",
                            (username, password, "user")
                        )
                        conn.commit()

                        write_log(f"New user created: {username}")
                        st.success("Account created ✅")

            except sqlite3.IntegrityError:
                st.error("Username already exists ❌")

            except sqlite3.Error as db_error:
                st.error(f"Database error: {db_error}")

            except Exception as e:
                st.error(f"Unexpected error: {e}")

    # ==========================================
    # LOGIN
    # ==========================================

    if option == "Login":
        if st.button("Login"):

            if username.strip() == "" or password.strip() == "":
                st.error("Enter Username and Password ❌")

            elif not is_valid_username(username):
                st.error("Invalid Username Format ❌")

            else:
                try:
                    cursor.execute("SELECT * FROM users WHERE username=? AND password=?",
                                (username, password))
                    user = cursor.fetchone()

                    if user:
                        st.session_state.login = True
                        st.session_state.username = user[0]
                        st.session_state.role = user[2]
                        write_log(f"User Logged In: {username}")
                        st.success("Login successful 🎉")
                    else:
                        st.error("Invalid credentials ❌")
                except Exception as e:
                    write_log(f"Login Error: {e}")

# ==========================================
# MAIN APP
# ==========================================

else:

    st.sidebar.title(f"Welcome {st.session_state.username}")

    # ==========================================
    # USER PANEL
    # ==========================================

    if st.session_state.role == "user":

        menu = st.sidebar.radio("Menu",
                                ["Home", "Search Cars", "View All Cars", "Book Car",
                                "Booking History", "Review Car", "Logout"])
        
        # ==========================================
        # HOME
        # ==========================================

        if menu == "Home":
            st.title("🚘 Welcome to CarZone")
            st.subheader("Buy Your Dream Car at the Best Price")
            st.write("""
            ✔ Trusted Cars  
            ✔ Affordable Prices  
            ✔ Easy Booking  
            """)
            st.image(
                "bmw-m4.avif",
                width=700
            )

            st.subheader("📦 Data Structure Info")

            if booking_stack:
                st.write("Last Booked Car (Stack - LIFO):", booking_stack[-1])

            if booking_queue:
                st.write("Next Booking in Queue (FIFO):", booking_queue[0])
            
            st.subheader("🤖 Recommended For You")

            cursor.execute("""
            SELECT car_name, COUNT(*) as total
            FROM bookings
            GROUP BY car_name
            ORDER BY total DESC
            LIMIT 1
            """)

            top_car = cursor.fetchone()

            if top_car:
                st.write("🔥 Most Popular Car:", top_car[0])

        # ==========================================
        # SEARCH CAR
        # ==========================================

        elif menu == "Search Cars":
            st.title("🔍 Search Cars")

            search_name = st.text_input("Search by Car Name")

            fuel_filter = st.selectbox(
                "Filter by Fuel",
                ["All", "Petrol", "Diesel", "Electric", "CNG"]
            )

            min_price = st.number_input("Min Price", 0, 10000000, 0)
            max_price = st.number_input("Max Price", 0, 10000000, 10000000)

            cursor.execute("SELECT * FROM cars")
            cars = cursor.fetchall()

            car_list_ds.clear()

            for car in cars:
                car_dict = {
                    "id": car[0],
                    "name": car[1],
                    "price": car[2],
                    "year": car[3],
                    "fuel": car[4],
                    "image": car[5]
                }
                car_list_ds.append(car_dict)

            found = False

            for car in car_list_ds:

                # Name Filter
                if search_name and search_name.lower() not in car["name"].lower():
                    continue

                # Fuel Filter
                if fuel_filter != "All" and car["fuel"] != fuel_filter:
                    continue

                # Price Filter
                if not (min_price <= car["price"] <= max_price):
                    continue

                # If passed all filters → show car
                found = True

                st.subheader(car["name"])
                st.write("💰 Price:", car["price"])
                st.write("📅 Year:", car["year"])
                st.write("⛽ Fuel:", car["fuel"])
                st.write("---")

            if not found:
                st.warning("No cars found matching your criteria.")

        # ==========================================
        # VIEW ALL CARS
        # ==========================================

        elif menu == "View All Cars":
            st.title("🚗 All Available Cars")

            cursor.execute("SELECT * FROM cars")
            cars = cursor.fetchall()

            if cars:
                for car in cars:
                    with st.container():
                        col1, col2 = st.columns([1, 2])

                        with col1:
                            if car[5]:
                                try:
                                    st.image(car[5], width=200)
                                except:
                                    st.write("No Image")

                        with col2:
                            st.subheader(car[1])
                            st.write(f"💰 Price: ₹{car[2]:,}")
                            st.write(f"📅 Year: {car[3]}")
                            st.write(f"⛽ Fuel: {car[4]}")

                        st.write("---")
            else:
                st.warning("No cars found.")

        # ==========================================
        # BOOK CAR
        # ==========================================

        elif menu == "Book Car":
            st.title("🚗 Book Car")

            # ==============================
            # CHECK LOGIN
            # ==============================

            try:
                if "username" not in st.session_state:
                    st.error("⚠ Please login first.")
                    st.stop()

                current_user = st.session_state["username"]

            except Exception as e:
                st.error(f"Session Error: {e}")
                st.stop()

            # ==============================
            # FETCH CARS
            # ==============================

            try:
                cursor.execute("SELECT name FROM cars")
                car_data = cursor.fetchall()

                if not car_data:
                    st.warning("No cars available.")
                    st.stop()

                car_list = [car[0] for car in car_data]

            except sqlite3.Error as db_error:
                st.error(f"Database Error while fetching cars: {db_error}")
                st.stop()

            except Exception as e:
                st.error(f"Unexpected Error: {e}")
                st.stop()

            # ==============================
            # SELECT CAR
            # ==============================

            car_name = st.selectbox("Select Car", car_list)

            # ==============================
            # FETCH CAR PRICE
            # ==============================

            try:
                cursor.execute("SELECT price FROM cars WHERE name = ?", (car_name,))
                result = cursor.fetchone()

                if result is None:
                    st.error("Car not found in database.")
                    st.stop()

                car_price = result[0]
                st.write("Car Price: ₹", car_price)

            except sqlite3.Error as db_error:
                st.error(f"Database Error while fetching price: {db_error}")
                st.stop()

            except Exception as e:
                st.error(f"Unexpected Error: {e}")
                st.stop()

            # ==============================
            # PAYMENT METHOD
            # ==============================

            payment_type = st.radio("Payment Method", ["Full Payment", "EMI"])

            # ==============================
            # FULL PAYMENT
            # ==============================

            if payment_type == "Full Payment":

                payment_status = st.radio("Payment Method", ["Credit Card", "Debit Card"])
                if st.button("Confirm Booking"):
                    try:
                        cursor.execute("""
                        INSERT INTO bookings 
                        (username, car_name, date, payment_status, payment_type, total_amount)
                        VALUES (?, ?, date('now'), ?, ?, ?)
                        """, (current_user, car_name, payment_status, "Full", car_price))

                        conn.commit()
                        st.success("✅ Booking Successful with Full Payment!")

                    except sqlite3.Error as db_error:
                        st.error(f"Database Insert Error: {db_error}")

                    except Exception as e:
                        st.error(f"Unexpected Error: {e}")

            # ==============================
            # EMI PAYMENT
            # ==============================

            else:
                try:
                    down_payment = st.number_input("Down Payment", 0, car_price)
                    interest_rate = 0.08
                    months = st.selectbox("Loan Duration (Months)", [12, 24, 36, 48, 60])
                    st.write("Interest Rate = 8%")

                    if down_payment >= car_price:
                        st.warning("Down payment must be less than car price.")
                        st.stop()

                    loan_amount = car_price - down_payment

                    if loan_amount <= 0:
                        st.warning("Invalid loan amount.")
                        st.stop()

                    # EMI Calculation
                    r = interest_rate / (12 * 100)   # Monthly interest rate

                    if r == 0:
                        emi = loan_amount / months
                        total_amount = loan_amount
                    else:
                        emi = (loan_amount * r * (1 + r)**months) / ((1 + r)**months - 1)
                        total_amount = emi * months   # Total paid over full duration

                    total_payment = down_payment + total_amount
                    st.write("Total Amount Paid (Including Down Payment): ₹", round(total_payment, 2))
                    st.write("Loan Amount: ₹", loan_amount)
                    st.write("Monthly EMI: ₹", round(emi, 2))
                    st.write("Total Loan Payment: ₹", round(total_amount, 2))
                    


                    payment_status = st.radio("Payment Method", ["Credit Card", "Debit Card"])


                except ZeroDivisionError:
                    st.error("EMI Calculation Error: Division by zero.")

                except Exception as emi_error:
                    st.error(f"EMI Calculation Error: {emi_error}")
                    st.stop()

                # ==============================
                # CONFIRM EMI BOOKING
                # ==============================

                if st.button("Confirm EMI Booking"):
                    try:
                        cursor.execute("""
                        INSERT INTO bookings
                        (username, car_name, date, payment_status, payment_type,
                        down_payment, loan_amount, total_amount, emi_months, emi_amount)
                        VALUES (?, ?, date('now'), ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            current_user,
                            car_name,
                            payment_status,
                            "EMI",
                            down_payment,
                            loan_amount,
                            total_amount,
                            months,
                            round(emi, 2)
                        ))

                        conn.commit()
                        st.success("✅ Booking Successful with EMI Option!")

                    except sqlite3.Error as db_error:
                        st.error(f"Database Insert Error: {db_error}")

                    except Exception as e:
                        st.error(f"Unexpected Error: {e}")

        # ==========================================
        # BOOKING HISTORY
        # ==========================================

        elif menu == "Booking History":
            st.title("📜 Your Booking History")

            cursor.execute("""
            SELECT car_name,date,payment_status,payment_type
            FROM bookings WHERE username=?
            """, (st.session_state.username,))
            history = cursor.fetchall()

            if history:
                for h in history:
                    st.write(f"🚗 {h[0]} | 🕒 {h[1]} | 💳 {h[2]} | {h[3]}")
                    if booking_stack:
                        if st.button("Undo Last Booking"):
                            last = booking_stack.pop()
                            st.warning(f"Last booking removed from stack: {last}")

            else:
                st.info("No bookings found")
        
        # ==========================================
        # REVIEW CAR
        # ==========================================

        elif menu == "Review Car":

            st.title("⭐ Rate & Review Car")

            cursor.execute("SELECT name FROM cars")
            cars = [c[0] for c in cursor.fetchall()]

            if cars:
                selected = st.selectbox("Select Car", cars)
                rating = st.slider("Rating", 1, 5)
                review = st.text_area("Write Review")

                if st.button("Submit Review"):
                    cursor.execute("""
                    INSERT INTO reviews VALUES(?,?,?,?)
                    """, (st.session_state.username,
                        selected, rating, review))
                    conn.commit()
                    write_log("Review Added")
                    st.success("Review Submitted ✅")

        # ==========================================
        # LOGOUT
        # ==========================================

        elif menu == "Logout":
            write_log(f"{st.session_state.username} Logged Out")
            st.session_state.login = False
            st.session_state.username = ""
            st.session_state.role = ""
            st.success("Logged out 👋")

    # ==========================================
    # ADMIN PANEL
    # ==========================================
    else:

        menu = st.sidebar.radio("Admin Panel",
                                ["Dashboard", "Add Car",
                                 "View Cars", "View Users",
                                 "View Bookings", "Logout"])
        
        # ==========================================
        # DASHBORD
        # ==========================================
        if menu == "Dashboard":
            st.title("📊 Sales Dashboard")

            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM bookings")
            total_bookings = cursor.fetchone()[0]

            st.metric("Total Users", total_users)
            st.metric("Total Bookings", total_bookings)
            sale_chart=st.button("show sales")
            cartyp=st.button("show fulle")

            # ==========================================
            # SALES CHART
            # ==========================================

            cursor.execute("""
            SELECT car_name, COUNT(*) as total
            FROM bookings
            GROUP BY car_name
            """)
            data = cursor.fetchall()

            if sale_chart:
                if data:
                    # Write to text file
                    write_sales_report(data)
                    st.success("Sales report saved as sales_report.txt ✅")

                    car_names = [row[0] for row in data]
                    sales = [row[1] for row in data]

                    fig = plt.figure()
                    plt.bar(car_names, sales)
                    plt.xlabel("Car Name")
                    plt.ylabel("Number of Sales")
                    plt.title("Car Sales Chart")
                    plt.xticks(rotation=45)
                    st.pyplot(fig)

                else:
                    st.info("No sales data available for chart")

            if cartyp:
                cursor.execute("""
                SELECT fuel, COUNT(*)
                FROM cars
                GROUP BY fuel
                """)
                fuel_data = cursor.fetchall()

                if fuel_data:
                    labels = [f[0] for f in fuel_data]
                    values = [f[1] for f in fuel_data]

                    fig2 = plt.figure()
                    plt.pie(values, labels=labels, autopct="%1.1f%%")
                    plt.title("Fuel Distribution")
                    st.pyplot(fig2)

        # ==========================================
        # ADD CAR
        # ==========================================
        elif menu == "Add Car":

            st.title("➕ Add Car")

            name = st.text_input("Car Name")
            price = st.number_input("Price", 100000, 10000000)
            year = st.number_input("Year", 2000, 2030)
            fuel = st.selectbox("Fuel", ["Petrol", "Diesel", "Electric", "CNG"])
            image_url = st.text_input("Car Image URL")

            if st.button("Add Car"):

                cursor.execute("SELECT name FROM cars")
                existing_cars = cursor.fetchall()
                car_name_set = {c[0] for c in existing_cars}

                if name in car_name_set:
                    st.error("Car already exists ❌")

                elif name.strip() == "":
                    st.error("Car name required ❌")

                elif not is_valid_car_name(name):
                    st.error("Car name must contain only letters and spaces ❌")

                elif not is_valid_url(image_url):
                    st.error("Image URL must start with http or https ❌")

                else:
                    try:
                        cursor.execute("""
                        INSERT INTO cars(name,price,year,fuel,image)
                        VALUES(?,?,?,?,?)
                        """, (name, price, year, fuel, image_url))
                        conn.commit()
                        write_log(f"Car Added: {name}")
                        st.success("Car Added Successfully 🚗")
                    except Exception as e:
                        write_log(f"Add Car Error: {e}")
                        st.error("Error Adding Car ❌")
        # ==========================================
        # VIEW CARS
        # ==========================================

        elif menu == "View Cars":
            st.title("All Cars")

            cursor.execute("SELECT * FROM cars")
            cars = cursor.fetchall()

            if cars:
                # Get column names automatically
                column_names = [desc[0] for desc in cursor.description]

                # Convert to list of dictionaries
                car_data = []
                for car in cars:
                    car_dict = {}
                    for i in range(len(column_names)):
                        car_dict[column_names[i]] = car[i]
                    car_data.append(car_dict)

                st.dataframe(car_data)   # Interactive table
                # st.table(car_data)     # Use this for simple static table

            else:
                st.warning("No cars available!")

        # ==========================================
        # VIEW USERS
        # ==========================================

        elif menu == "View Users":
            st.title("All Users")

            cursor.execute("SELECT username, role FROM users")
            users = cursor.fetchall()

            if users:
                # Convert to list of dictionaries
                user_data = []
                for user in users:
                    user_data.append({
                        "Username": user[0],
                        "Role": user[1]
                    })

                st.table(user_data)   # Static table
                # OR use st.dataframe(user_data)  # Scrollable & interactive table
            else:
                st.warning("No users found!")

        # ==========================================
        # VIEW BOOKINGS
        # ==========================================
        elif menu == "View Bookings":
            st.title("All Bookings")

            cursor.execute("SELECT * FROM bookings")
            bookings = cursor.fetchall()

            if bookings:
                # Get column names automatically
                column_names = [desc[0] for desc in cursor.description]

                # Convert to list of dictionaries
                booking_data = []
                for booking in bookings:
                    booking_dict = {}
                    for i in range(len(column_names)):
                        booking_dict[column_names[i]] = booking[i]
                    booking_data.append(booking_dict)

                st.dataframe(booking_data)   # Interactive table
                # st.table(booking_data)     # Use this if you want simple table

            else:
                st.warning("No bookings found!")


        # ==========================================
        # LOGOUT
        # ==========================================

        elif menu == "Logout":
            write_log("Admin Logged Out")
            st.session_state.login = False
            st.session_state.username = ""
            st.session_state.role = ""
            st.success("Logged out 👋")
