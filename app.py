import mysql.connector
from mysql.connector import Error
from datetime import datetime

# ==========================================
# MYSQL CONFIGURATION
# Update these details with your MySQL setup
# ==========================================
DB_CONFIG = {
    "host": "localhost",
    "user": "root",       # Your MySQL username
    "password": "Its9934!", # Your MySQL password
    "database": "expense_tracker_db"
}

def get_connection():
    """Establishes and returns a connection to the MySQL database."""
    return mysql.connector.connect(**DB_CONFIG)

# ==========================================
# DATABASE SETUP & INITIALIZATION
# ==========================================
def init_db():
    """Creates the database and table if they don't exist."""
    try:
        # Connect to MySQL server without specifying the database first
        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )
        cursor = conn.cursor()
        
        # Create Database if it doesn't exist
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        cursor.execute(f"USE {DB_CONFIG['database']}")
        
        # Create Table (Requirement 1)
        # Note: AUTO_INCREMENT is used instead of SQLite's AUTOINCREMENT
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INT AUTO_INCREMENT PRIMARY KEY,
                date DATE NOT NULL,
                category VARCHAR(50) NOT NULL,
                amount DECIMAL(10, 2) NOT NULL,
                description VARCHAR(255)
            )
        """)
        conn.commit()
    except Error as e:
        print(f" Database Initialization Error: {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# ==========================================
# CORE CRUD FUNCTIONS
# ==========================================

def add_expense(category, amount, description):
    """Adds a new expense to the MySQL database (Requirement 3)."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        today = datetime.today().strftime('%Y-%m-%d')
        
        # MySQL uses %s as placeholders instead of ?
        query = """
            INSERT INTO expenses (date, category, amount, description)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (today, category, amount, description))
        
        conn.commit()
        print("\n Expense added successfully!")
    except Error as e:
        print(f"❌ Error adding expense: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def view_expenses():
    """Queries and displays all expenses and a summary (Requirement 2)."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Query all data
        cursor.execute("SELECT id, date, category, amount, description FROM expenses ORDER BY date DESC")
        rows = cursor.fetchall()
        
        if not rows:
            print("\n📭 No expenses recorded yet.")
            return False

        print("\n" + "="*60)
        print(f"{'ID':<5} | {'Date':<12} | {'Category':<15} | {'Amount':<10} | {'Description'}")
        print("="*60)
        for row in rows:
            # Formatting date because MySQL returns datetime.date objects
            date_str = row[1].strftime('%Y-%m-%d')
            print(f"{row[0]:<5} | {date_str:<12} | {row[2]:<15} | ${row[3]:<9.2f} | {row[4]}")
        print("="*60)
        
        # Query for Total Summary
        cursor.execute("SELECT SUM(amount) FROM expenses")
        total = cursor.fetchone()[0]
        # Handle case where table is empty or sums to None
        total_val = total if total is not None else 0.0
        print(f"💰 TOTAL SPENT: ${total_val:.2f}")
        print("="*60)
        
        return True
    except Error as e:
        print(f" Error fetching expenses: {e}")
        return False
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

def update_expense(expense_id, new_category, new_amount, new_description):
    """Updates an existing expense by ID (Requirement 4)."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if ID exists
        cursor.execute("SELECT id FROM expenses WHERE id = %s", (expense_id,))
        if not cursor.fetchone():
            print(f"\n Error: Expense ID {expense_id} not found.")
            return

        query = """
            UPDATE expenses
            SET category = %s, amount = %s, description = %s
            WHERE id = %s
        """
        cursor.execute(query, (new_category, new_amount, new_description, expense_id))
        
        conn.commit()
        print(f"\n Expense ID {expense_id} updated successfully!")
    except Error as e:
        print(f" Error updating expense: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

def delete_expense(expense_id):
    """Deletes an expense by ID (Requirement 5)."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if ID exists
        cursor.execute("SELECT id FROM expenses WHERE id = %s", (expense_id,))
        if not cursor.fetchone():
            print(f"\n Error: Expense ID {expense_id} not found.")
            return

        cursor.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
        
        conn.commit()
        print(f"\n Expense ID {expense_id} deleted successfully!")
    except Error as e:
        print(f" Error deleting expense: {e}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()

# ==========================================
# USER INTERFACE (CLI)
# ==========================================
def main():
    init_db()
    
    while True:
        print("\n=== MYSQL EXPENSE TRACKER MENU ===")
        print("1. Add New Expense")
        print("2. View Expenses & Summary")
        print("3. Update an Expense")
        print("4. Delete an Expense")
        print("5. Exit")
        
        choice = input("Choose an option (1-5): ").strip()
        
        if choice == '1':
            print("\n--- Add Expense ---")
            category = input("Enter category (e.g., Food, Transport, Bills): ")
            try:
                amount = float(input("Enter amount ($): "))
                description = input("Enter brief description: ")
                add_expense(category, amount, description)
            except ValueError:
                print(" Invalid amount. Please enter a number.")
                
        elif choice == '2':
            print("\n--- All Expenses ---")
            view_expenses()
            
        elif choice == '3':
            print("\n--- Update Expense ---")
            if view_expenses():
                try:
                    exp_id = int(input("\nEnter the ID of the expense to update: "))
                    new_cat = input("Enter new category: ")
                    new_amt = float(input("Enter new amount ($): "))
                    new_desc = input("Enter new description: ")
                    update_expense(exp_id, new_cat, new_amt, new_desc)
                except ValueError:
                    print(" Invalid input types. Update canceled.")
                    
        elif choice == '4':
            print("\n--- Delete Expense ---")
            if view_expenses():
                try:
                    exp_id = int(input("\nEnter the ID of the expense to delete: "))
                    confirm = input(f"Are you sure you want to delete ID {exp_id}? (y/n): ")
                    if confirm.lower() == 'y':
                        delete_expense(exp_id)
                    else:
                        print("Deletion canceled.")
                except ValueError:
                    print(" Invalid ID.")
                    
        elif choice == '5':
            print("\nGoodbye! Stay on budget! ")
            break
        else:
            print(" Invalid choice. Please pick a number from 1 to 5.")

if __name__ == "__main__":
    main()