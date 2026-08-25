import sqlite3

def connect_db():
    return sqlite3.connect("car_showroom.db")

def setup_and_insert_data():
    try:
        conn = connect_db()
        cursor = conn.cursor()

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
        INSERT INTO bookings 
        (username, car_name, date, payment_status, payment_type, down_payment, loan_amount, total_amount, emi_months, emi_amount)
        VALUES
        ('sanjay', 'Maruti Swift', '2026-02-10', 'Credit Card', 'Full Payment', 700000, 0, 700000, 0, 0),

        ('aniket', 'Hyundai Creta', '2026-02-11', 'Debit Card', 'EMI', 300000, 900000, 1200000, 36, 30000),

        ('kiran', 'Tata Nexon', '2026-02-12', 'Credit Card', 'EMI', 200000, 800000, 1000000, 24, 33333),

        ('anita', 'Mahindra Thar', '2026-02-13', 'Debit Card', 'Full Payment', 1500000, 0, 1500000, 0, 0),

        ('rohit', 'Toyota Fortuner', '2026-02-14', 'Credit Card', 'EMI', 500000, 2500000, 3000000, 60, 41666),

        ('neha', 'Honda City', '2026-02-15', 'Debit Card', 'EMI', 250000, 750000, 1000000, 48, 15625),

        ('vikas', 'Kia Seltos', '2026-02-16', 'Credit Card', 'Full Payment', 1400000, 0, 1400000, 0, 0);
        """)

        conn.commit()

        print("✅ Database setup and data inserted successfully!")

    except Exception as e:
        print("❌ Error:", e)

    finally:
        conn.close()

# Run function
setup_and_insert_data()
