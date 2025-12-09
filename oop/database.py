# database.py - COMPLETE WITH ALL FUNCTIONS
from database_config import get_db_connection, hash_password
from datetime import datetime, timedelta
import random
import string


# ============ USER FUNCTIONS ============
def authenticate_user(username, password):
    """Authenticate user with hashed password"""
    print(f"\n🔐 LOGIN ATTEMPT:")
    print(f"   Username: {username}")

    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database")
        return None

    cursor = conn.cursor(dictionary=True)
    hashed_password = hash_password(password)

    try:
        # Authenticate user
        query = "SELECT * FROM users WHERE username = %s AND password = %s"
        cursor.execute(query, (username, hashed_password))
        user = cursor.fetchone()

        if user:
            print("✅ AUTHENTICATION SUCCESSFUL!")

            # Update last_login
            try:
                update_query = "UPDATE users SET last_login = NOW() WHERE id = %s"
                cursor.execute(update_query, (user['id'],))
                conn.commit()
            except Exception as update_error:
                print(f"⚠️ Note: Could not update last_login: {update_error}")

            return user
        else:
            print("❌ AUTHENTICATION FAILED - Invalid credentials")
            return None

    except Exception as e:
        print(f"❌ Authentication error: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


# ============ DASHBOARD STATISTICS ============
def get_dashboard_stats():
    """Get simplified dashboard statistics"""
    conn = get_db_connection()
    if not conn:
        return {}

    cursor = conn.cursor(dictionary=True)
    stats = {}

    try:
        # Total books
        cursor.execute("SELECT COUNT(*) as total FROM books")
        stats['total_books'] = cursor.fetchone()['total'] or 0

        # Total copies
        cursor.execute("SELECT SUM(total_copies) as total FROM books")
        result = cursor.fetchone()
        stats['total_copies'] = result['total'] or 0

        # Available books
        cursor.execute("SELECT SUM(available_copies) as available FROM books")
        result = cursor.fetchone()
        stats['available_books'] = result['available'] or 0

        # Borrowed books
        borrowed = stats['total_copies'] - stats['available_books']
        stats['borrowed_books'] = borrowed if borrowed > 0 else 0

        # Total members
        cursor.execute("SELECT COUNT(*) as total FROM members WHERE status = 'active'")
        stats['total_members'] = cursor.fetchone()['total'] or 0

        # Active loans
        cursor.execute("SELECT COUNT(*) as active FROM loans WHERE status = 'active'")
        stats['active_loans'] = cursor.fetchone()['active'] or 0

        # Overdue loans
        cursor.execute("""
            SELECT COUNT(*) as total 
            FROM loans 
            WHERE status = 'active' 
            AND due_date < CURDATE()
        """)
        stats['overdue_loans'] = cursor.fetchone()['total'] or 0

    except Exception as e:
        print(f"Error getting stats: {e}")
    finally:
        cursor.close()
        conn.close()

    return stats


# ============ BOOK CRUD OPERATIONS ============
def get_all_books(search_term=""):
    """Get all books with optional search"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database for books")
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        if search_term:
            query = """
                SELECT * FROM books 
                WHERE title LIKE %s OR author LIKE %s OR isbn LIKE %s OR genre LIKE %s
                ORDER BY title
            """
            search_pattern = f"%{search_term}%"
            cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern))
        else:
            cursor.execute("SELECT * FROM books ORDER BY title")

        books = cursor.fetchall()
        return books
    except Exception as e:
        print(f"❌ Error getting books: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_available_books():
    """Get books that are available for loan"""
    conn = get_db_connection()
    if not conn:
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM books WHERE available_copies > 0 ORDER BY title")
        books = cursor.fetchall()
        return books
    except Exception as e:
        print(f"❌ Error getting available books: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_book_by_id(book_id):
    """Get a single book by ID"""
    conn = get_db_connection()
    if not conn:
        return None

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
        book = cursor.fetchone()
        return book
    except Exception as e:
        print(f"❌ Error getting book: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


def add_book(title, author, isbn, genre, publication_year, publisher, total_copies, description):
    """Add a new book to database"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to add book")
        return False

    cursor = conn.cursor()

    try:
        # Check if ISBN already exists
        cursor.execute("SELECT id FROM books WHERE isbn = %s", (isbn,))
        if cursor.fetchone():
            print(f"❌ Book with ISBN {isbn} already exists")
            return False

        cursor.execute("""
            INSERT INTO books (title, author, isbn, genre, publication_year, publisher, total_copies, available_copies, description)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (title, author, isbn, genre, publication_year, publisher, total_copies, total_copies, description))

        conn.commit()
        print(f"✅ Book '{title}' added successfully")
        return True
    except Exception as e:
        print(f"❌ Error adding book: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def update_book(book_id, title, author, isbn, genre, publication_year, publisher, total_copies, description):
    """Update an existing book"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to update book")
        return False

    cursor = conn.cursor()

    try:
        # Get current book info
        cursor.execute("SELECT total_copies, available_copies FROM books WHERE id = %s", (book_id,))
        result = cursor.fetchone()

        if not result:
            print(f"❌ Book with ID {book_id} not found")
            return False

        old_total, old_available = result
        new_available = old_available + (total_copies - old_total)

        # Ensure available copies doesn't go negative
        if new_available < 0:
            new_available = 0

        cursor.execute("""
            UPDATE books SET title = %s, author = %s, isbn = %s, genre = %s, 
            publication_year = %s, publisher = %s, total_copies = %s, 
            available_copies = %s, description = %s
            WHERE id = %s
        """, (
            title, author, isbn, genre, publication_year, publisher, total_copies, new_available, description, book_id))

        conn.commit()
        print(f"✅ Book '{title}' updated successfully")
        return True
    except Exception as e:
        print(f"❌ Error updating book: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def delete_book(book_id):
    """Delete a book from database"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to delete book")
        return False

    cursor = conn.cursor()

    try:
        # Get book title for logging
        cursor.execute("SELECT title FROM books WHERE id = %s", (book_id,))
        book = cursor.fetchone()

        if not book:
            print(f"❌ Book with ID {book_id} not found")
            return False

        book_title = book[0]

        cursor.execute("DELETE FROM books WHERE id = %s", (book_id,))
        conn.commit()
        print(f"✅ Book '{book_title}' deleted successfully")
        return True
    except Exception as e:
        print(f"❌ Error deleting book: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


# ============ MEMBER FUNCTIONS ============
def get_all_members():
    """Get all active members"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database for members")
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM members WHERE status = 'active' ORDER BY full_name")
        members = cursor.fetchall()
        return members
    except Exception as e:
        print(f"❌ Error getting members: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_member_by_id(member_id):
    """Get member by ID"""
    conn = get_db_connection()
    if not conn:
        return None

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM members WHERE id = %s", (member_id,))
        member = cursor.fetchone()
        return member
    except Exception as e:
        print(f"❌ Error getting member: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


def add_member(full_name, email, phone, address, member_code, join_date):
    """Add a new member to the database"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to add member")
        return False

    cursor = conn.cursor()

    try:
        # Check if email already exists
        cursor.execute("SELECT id FROM members WHERE email = %s", (email,))
        if cursor.fetchone():
            print(f"❌ Member with email {email} already exists")
            return False

        # Check if member code already exists
        cursor.execute("SELECT id FROM members WHERE member_code = %s", (member_code,))
        if cursor.fetchone():
            print(f"❌ Member with code {member_code} already exists")
            return False

        cursor.execute("""
            INSERT INTO members (full_name, email, phone, address, member_code, join_date, status)
            VALUES (%s, %s, %s, %s, %s, %s, 'active')
        """, (full_name, email, phone, address, member_code, join_date))

        conn.commit()
        print(f"✅ Member '{full_name}' added successfully")
        return True
    except Exception as e:
        print(f"❌ Error adding member: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def update_member(member_id, full_name, email, phone, address, member_code, join_date):
    """Update an existing member"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to update member")
        return False

    cursor = conn.cursor()

    try:
        # Check if member exists
        cursor.execute("SELECT id FROM members WHERE id = %s", (member_id,))
        if not cursor.fetchone():
            print(f"❌ Member with ID {member_id} not found")
            return False

        # Check if new email conflicts with other members
        cursor.execute("SELECT id FROM members WHERE email = %s AND id != %s", (email, member_id))
        if cursor.fetchone():
            print(f"❌ Email {email} already exists for another member")
            return False

        # Check if new member code conflicts with other members
        cursor.execute("SELECT id FROM members WHERE member_code = %s AND id != %s", (member_code, member_id))
        if cursor.fetchone():
            print(f"❌ Member code {member_code} already exists for another member")
            return False

        cursor.execute("""
            UPDATE members 
            SET full_name = %s, email = %s, phone = %s, address = %s, 
                member_code = %s, join_date = %s
            WHERE id = %s
        """, (full_name, email, phone, address, member_code, join_date, member_id))

        conn.commit()
        print(f"✅ Member '{full_name}' updated successfully")
        return True
    except Exception as e:
        print(f"❌ Error updating member: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def delete_member(member_id):
    """Delete a member from database"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to delete member")
        return False

    cursor = conn.cursor()

    try:
        # Get member name for logging
        cursor.execute("SELECT full_name FROM members WHERE id = %s", (member_id,))
        member = cursor.fetchone()

        if not member:
            print(f"❌ Member with ID {member_id} not found")
            return False

        member_name = member[0]

        # Check if member has active loans
        cursor.execute("""
            SELECT COUNT(*) as active_loans 
            FROM loans 
            WHERE member_id = %s AND status = 'active'
        """, (member_id,))

        active_loans = cursor.fetchone()[0]
        if active_loans > 0:
            print(f"⚠️ Member '{member_name}' has {active_loans} active loans")
            # Ask user if they still want to proceed
            return False

        # Soft delete by setting status to inactive
        cursor.execute("""
            UPDATE members 
            SET status = 'inactive'
            WHERE id = %s
        """, (member_id,))

        conn.commit()
        print(f"✅ Member '{member_name}' marked as inactive")
        return True
    except Exception as e:
        print(f"❌ Error deleting member: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


# ============ LOAN FUNCTIONS ============
def get_all_loans():
    """Get all loans"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database for loans")
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT l.*, b.title as book_title, b.isbn, m.full_name as member_name, m.member_code
            FROM loans l
            JOIN books b ON l.book_id = b.id
            JOIN members m ON l.member_id = m.id
            ORDER BY l.loan_date DESC
        """)

        loans = cursor.fetchall()
        return loans
    except Exception as e:
        print(f"❌ Error getting loans: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_active_loans():
    """Get all active loans"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database for active loans")
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT l.*, b.title as book_title, m.full_name as member_name
            FROM loans l
            JOIN books b ON l.book_id = b.id
            JOIN members m ON l.member_id = m.id
            WHERE l.status = 'active'
            ORDER BY l.due_date
        """)

        loans = cursor.fetchall()
        return loans
    except Exception as e:
        print(f"❌ Error getting active loans: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def process_loan(book_id, member_id, loan_date, due_date, processed_by, notes=""):
    """Process a book loan"""
    print(f"\n🔧 PROCESS_LOAN FUNCTION CALLED:")
    print(f"   Book ID: {book_id}")
    print(f"   Member ID: {member_id}")
    print(f"   Loan Date: {loan_date}")
    print(f"   Due Date: {due_date}")
    print(f"   Processed By: {processed_by}")
    print(f"   Notes: {notes[:50]}...")

    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to process loan")
        return False

    cursor = conn.cursor()

    try:
        # Check if book exists and is available
        cursor.execute("SELECT available_copies, title, total_copies FROM books WHERE id = %s", (book_id,))
        result = cursor.fetchone()

        if not result:
            print(f"❌ Book with ID {book_id} not found")
            return False

        available_copies, book_title, total_copies = result
        print(f"   Book: {book_title}")
        print(f"   Available copies: {available_copies}/{total_copies}")

        if available_copies <= 0:
            print(f"❌ Book '{book_title}' is not available (0 copies left)")
            return False

        # Check if member exists and is active
        cursor.execute("SELECT status, full_name FROM members WHERE id = %s", (member_id,))
        member = cursor.fetchone()

        if not member:
            print(f"❌ Member with ID {member_id} not found")
            return False

        member_status, member_name = member
        print(f"   Member: {member_name}")
        print(f"   Member Status: {member_status}")

        if member_status != 'active':
            print(f"❌ Member '{member_name}' is not active (status: {member_status})")
            return False

        # Check member's current active loans (limit to 5)
        cursor.execute("""
            SELECT COUNT(*) as active_loans 
            FROM loans 
            WHERE member_id = %s AND status = 'active'
        """, (member_id,))

        active_loans = cursor.fetchone()[0]
        print(f"   Member's active loans: {active_loans}/5")

        if active_loans >= 5:
            print(f"❌ Member '{member_name}' has reached loan limit (5 books)")
            return False

        # Create loan record
        print("   Creating loan record...")
        cursor.execute("""
            INSERT INTO loans (book_id, member_id, loan_date, due_date, status, processed_by, notes) 
            VALUES (%s, %s, %s, %s, 'active', %s, %s)
        """, (book_id, member_id, loan_date, due_date, processed_by, notes))

        loan_id = cursor.lastrowid
        print(f"   Loan record created with ID: {loan_id}")

        # Update book available copies
        print("   Updating book availability...")
        cursor.execute("""
            UPDATE books SET available_copies = available_copies - 1 
            WHERE id = %s
        """, (book_id,))

        rows_affected = cursor.rowcount
        print(f"   Books updated: {rows_affected} row(s)")

        conn.commit()
        print(f"✅ Transaction committed successfully")
        print(f"✅ Loan #{loan_id} processed for book '{book_title}' to member '{member_name}'")
        return True

    except Exception as e:
        print(f"❌ Error processing loan: {e}")
        import traceback
        traceback.print_exc()

        # Try to get more details about the error
        try:
            cursor.execute("SHOW COLUMNS FROM loans")
            columns = cursor.fetchall()
            print(f"📋 Loans table columns: {[col[0] for col in columns]}")
        except:
            pass

        conn.rollback()
        print("🔄 Transaction rolled back due to error")
        return False
    finally:
        cursor.close()
        conn.close()


def return_book(loan_id):
    """Return a borrowed book"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to return book")
        return False

    cursor = conn.cursor()

    try:
        # Get loan details
        cursor.execute("SELECT book_id, due_date FROM loans WHERE id = %s", (loan_id,))
        loan = cursor.fetchone()

        if not loan:
            print(f"❌ Loan {loan_id} not found")
            return False

        book_id, due_date = loan

        # Calculate fine if overdue
        today = datetime.now().date()

        if isinstance(due_date, str):
            due_date = datetime.strptime(due_date, "%Y-%m-%d").date()

        fine_amount = 0.0
        if today > due_date:
            days_overdue = (today - due_date).days
            fine_amount = days_overdue * 10.0  # ₹10 per day
            print(f"📅 Loan overdue by {days_overdue} days - Fine: ₹{fine_amount:.2f}")

        # Update loan status to returned with fine
        cursor.execute("""
            UPDATE loans 
            SET status = 'returned', return_date = CURDATE(), fine_amount = %s
            WHERE id = %s
        """, (fine_amount, loan_id))

        # Update book available copies
        cursor.execute("""
            UPDATE books SET available_copies = available_copies + 1 
            WHERE id = %s
        """, (book_id,))

        conn.commit()
        print(f"✅ Book {book_id} returned successfully")
        return True

    except Exception as e:
        print(f"❌ Error returning book: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def get_overdue_loans():
    """Get all overdue loans"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database for overdue loans")
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT l.*, b.title as book_title, m.full_name as member_name,
                   DATEDIFF(CURDATE(), l.due_date) as days_overdue
            FROM loans l
            JOIN books b ON l.book_id = b.id
            JOIN members m ON l.member_id = m.id
            WHERE l.status = 'active' 
            AND l.due_date < CURDATE()
            ORDER BY l.due_date
        """)

        loans = cursor.fetchall()
        return loans
    except Exception as e:
        print(f"❌ Error getting overdue loans: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def calculate_fine(loan_id):
    """Calculate fine for overdue loan"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to calculate fine")
        return 0.0

    cursor = conn.cursor()

    try:
        # Get loan details
        cursor.execute("""
            SELECT due_date, return_date, fine_amount 
            FROM loans WHERE id = %s
        """, (loan_id,))
        loan = cursor.fetchone()

        if not loan:
            return 0.0

        due_date, return_date, existing_fine = loan

        # If fine already calculated, return it
        if existing_fine and existing_fine > 0:
            return float(existing_fine)

        # Calculate fine if overdue and not returned
        if not return_date:
            today = datetime.now().date()

            if isinstance(due_date, str):
                due_date = datetime.strptime(due_date, "%Y-%m-%d").date()

            if today > due_date:
                days_overdue = (today - due_date).days
                fine = days_overdue * 10.0  # ₹10 per day fine

                # Update loan with calculated fine
                cursor.execute("""
                    UPDATE loans SET fine_amount = %s WHERE id = %s
                """, (fine, loan_id))
                conn.commit()

                return fine

        return 0.0

    except Exception as e:
        print(f"❌ Error calculating fine: {e}")
        return 0.0
    finally:
        cursor.close()
        conn.close()


# ============ ADDITIONAL HELPER FUNCTIONS ============
def get_active_members():
    """Get active members who can borrow books"""
    conn = get_db_connection()
    if not conn:
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM members WHERE status = 'active' ORDER BY full_name")
        members = cursor.fetchall()
        return members
    except Exception as e:
        print(f"❌ Error getting active members: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def generate_member_code():
    """Generate a unique member code"""
    # Format: MEM + 3 random letters + 4 random numbers
    letters = ''.join(random.choices(string.ascii_uppercase, k=3))
    numbers = ''.join(random.choices(string.digits, k=4))
    return f"MEM{letters}{numbers}"


def get_loan_stats():
    """Get loan statistics"""
    conn = get_db_connection()
    if not conn:
        return {}

    cursor = conn.cursor(dictionary=True)
    stats = {}

    try:
        # Total loans
        cursor.execute("SELECT COUNT(*) as total FROM loans")
        stats['total_loans'] = cursor.fetchone()['total'] or 0

        # Active loans
        cursor.execute("SELECT COUNT(*) as active FROM loans WHERE status = 'active'")
        stats['active_loans'] = cursor.fetchone()['active'] or 0

        # Overdue loans
        cursor.execute("""
            SELECT COUNT(*) as overdue 
            FROM loans 
            WHERE status = 'active' AND due_date < CURDATE()
        """)
        stats['overdue_loans'] = cursor.fetchone()['overdue'] or 0

        # Returned loans
        cursor.execute("SELECT COUNT(*) as returned FROM loans WHERE status = 'returned'")
        stats['returned_loans'] = cursor.fetchone()['returned'] or 0

        # Total fines
        cursor.execute("SELECT SUM(fine_amount) as total_fines FROM loans")
        result = cursor.fetchone()
        stats['total_fines'] = float(result['total_fines']) if result['total_fines'] else 0.0

        # Average loan duration
        cursor.execute("""
            SELECT AVG(DATEDIFF(return_date, loan_date)) as avg_duration 
            FROM loans 
            WHERE status = 'returned' AND return_date IS NOT NULL
        """)
        result = cursor.fetchone()
        stats['avg_loan_duration'] = float(result['avg_duration']) if result['avg_duration'] else 0.0

    except Exception as e:
        print(f"Error getting loan stats: {e}")
    finally:
        cursor.close()
        conn.close()

    return stats


def search_members(search_term):
    """Search members by name, email, phone, or member code"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database for member search")
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        query = """
            SELECT * FROM members 
            WHERE (full_name LIKE %s OR email LIKE %s OR phone LIKE %s OR member_code LIKE %s)
            AND status = 'active'
            ORDER BY full_name
        """
        search_pattern = f"%{search_term}%"
        cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern))

        members = cursor.fetchall()
        return members
    except Exception as e:
        print(f"❌ Error searching members: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_popular_books(limit=10):
    """Get most frequently borrowed books"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database for popular books")
        return []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT b.*, COUNT(l.id) as loan_count
            FROM books b
            LEFT JOIN loans l ON b.id = l.book_id
            GROUP BY b.id
            ORDER BY loan_count DESC
            LIMIT %s
        """, (limit,))

        books = cursor.fetchall()
        return books
    except Exception as e:
        print(f"❌ Error getting popular books: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


# ============ DATABASE INITIALIZATION HELPER ============
def check_tables_exist():
    """Check if required tables exist"""
    conn = get_db_connection()
    if not conn:
        return False

    cursor = conn.cursor()
    tables_exist = True

    try:
        # Check for each required table
        required_tables = ['users', 'books', 'members', 'loans']

        for table in required_tables:
            cursor.execute(f"SHOW TABLES LIKE '{table}'")
            if not cursor.fetchone():
                print(f"❌ Table '{table}' does not exist")
                tables_exist = False

        if tables_exist:
            print("✅ All required tables exist")

        return tables_exist

    except Exception as e:
        print(f"❌ Error checking tables: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


def create_sample_data():
    """Create sample data for testing"""
    conn = get_db_connection()
    if not conn:
        print("❌ Could not connect to database to create sample data")
        return False

    cursor = conn.cursor()

    try:
        # Check if sample data already exists
        cursor.execute("SELECT COUNT(*) FROM books")
        book_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM members")
        member_count = cursor.fetchone()[0]

        if book_count > 0 and member_count > 0:
            print("📊 Sample data already exists")
            return True

        print("📝 Creating sample data...")

        # Sample books
        sample_books = [
            ("To Kill a Mockingbird", "Harper Lee", "9780446310789", "Fiction", 1960, "J.B. Lippincott & Co.", 5,
             "Classic American novel"),
            ("1984", "George Orwell", "9780451524935", "Dystopian", 1949, "Secker & Warburg", 4,
             "Dystopian social science fiction"),
            ("Pride and Prejudice", "Jane Austen", "9780141439518", "Romance", 1813, "T. Egerton", 3,
             "Romantic novel of manners"),
            ("The Great Gatsby", "F. Scott Fitzgerald", "9780743273565", "Classic", 1925, "Charles Scribner's Sons", 5,
             "Tragic story of Jay Gatsby"),
            ("Moby Dick", "Herman Melville", "9781503280786", "Adventure", 1851, "Harper & Brothers", 2,
             "Sea adventure novel"),
            ("War and Peace", "Leo Tolstoy", "9781400079988", "Historical", 1869, "The Russian Messenger", 1,
             "Historical novel"),
            ("The Hobbit", "J.R.R. Tolkien", "9780547928227", "Fantasy", 1937, "George Allen & Unwin", 6,
             "Fantasy novel"),
            ("Harry Potter and the Philosopher's Stone", "J.K. Rowling", "9780747532743", "Fantasy", 1997, "Bloomsbury",
             8, "First Harry Potter book"),
            ("The Da Vinci Code", "Dan Brown", "9780307474278", "Mystery", 2003, "Doubleday", 7,
             "Mystery thriller novel"),
            ("The Alchemist", "Paulo Coelho", "9780061122415", "Fiction", 1988, "HarperTorch", 4, "Philosophical novel")
        ]

        for book in sample_books:
            cursor.execute("""
                INSERT INTO books (title, author, isbn, genre, publication_year, publisher, total_copies, available_copies, description)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, book)

        # Sample members
        sample_members = [
            ("John Smith", "john.smith@email.com", "555-0101", "123 Main St, New York", "MEM001", "2023-01-15"),
            ("Emma Johnson", "emma.j@email.com", "555-0102", "456 Oak Ave, Chicago", "MEM002", "2023-02-20"),
            ("Michael Brown", "m.brown@email.com", "555-0103", "789 Pine Rd, Los Angeles", "MEM003", "2023-03-10"),
            ("Sarah Davis", "sarah.d@email.com", "555-0104", "321 Elm St, Houston", "MEM004", "2023-04-05"),
            ("David Wilson", "dwilson@email.com", "555-0105", "654 Maple Dr, Phoenix", "MEM005", "2023-05-12")
        ]

        for member in sample_members:
            cursor.execute("""
                INSERT INTO members (full_name, email, phone, address, member_code, join_date, status)
                VALUES (%s, %s, %s, %s, %s, %s, 'active')
            """, member)

        conn.commit()
        print("✅ Sample data created successfully")
        return True

    except Exception as e:
        print(f"❌ Error creating sample data: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


# ============ TEST FUNCTIONS ============
def test_database_connection():
    """Test database connection and basic queries"""
    print("\n" + "=" * 50)
    print("🧪 DATABASE CONNECTION TEST")
    print("=" * 50)

    # Test connection
    conn = get_db_connection()
    if not conn:
        print("❌ Failed to connect to database")
        return False

    print("✅ Database connection successful")

    cursor = conn.cursor(dictionary=True)

    try:
        # Test books table
        cursor.execute("SELECT COUNT(*) as count FROM books")
        books = cursor.fetchone()['count']
        print(f"📚 Books in database: {books}")

        # Test members table
        cursor.execute("SELECT COUNT(*) as count FROM members WHERE status = 'active'")
        members = cursor.fetchone()['count']
        print(f"👥 Active members: {members}")

        # Test loans table structure
        cursor.execute("SHOW COLUMNS FROM loans")
        columns = [col[0] for col in cursor.fetchall()]
        print(f"📋 Loans table columns: {len(columns)} columns")
        print(f"   Key columns: {', '.join(columns[:8])}...")

        # Check for processed_by column
        if 'processed_by' in columns:
            print("✅ 'processed_by' column exists in loans table")
        else:
            print("❌ 'processed_by' column missing from loans table")
            print("   Run: ALTER TABLE loans ADD COLUMN processed_by VARCHAR(255) NOT NULL DEFAULT 'System';")

        # Test loans data
        cursor.execute("SELECT COUNT(*) as count FROM loans")
        loans = cursor.fetchone()['count']
        print(f"📖 Loans in database: {loans}")

        print("\n" + "=" * 50)
        print("✅ DATABASE TEST COMPLETE")
        print("=" * 50)

        return True

    except Exception as e:
        print(f"❌ Database test error: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


