# main_window.py - UPDATED WITH BLACK TEXT, BIGGER BUTTONS, AND LOAN SCREEN
import sys
import os
from datetime import datetime, timedelta

# Set environment variable for Windows
os.environ['QT_QPA_PLATFORM'] = 'windows'

# Import PyQt6 modules
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *

# Import database functions
from database import (
    authenticate_user, get_dashboard_stats, get_all_books, get_available_books,
    add_book, update_book, delete_book,
    get_all_members, get_member_by_id, add_member, update_member, delete_member,
    process_loan, get_all_loans, return_book
)


# ============ SIMPLE PROFESSIONAL STYLES ============
class SimpleStyles:
    """Simple professional styling system"""
    PRIMARY = "#2c3e50"
    PRIMARY_LIGHT = "#3498db"
    PRIMARY_DARK = "#1a252f"
    SECONDARY = "#95a5a6"
    SECONDARY_LIGHT = "#ecf0f1"
    SECONDARY_DARK = "#7f8c8d"
    ACCENT = "#e74c3c"
    ACCENT_LIGHT = "#e67e22"
    SUCCESS = "#27ae60"
    WARNING = "#f39c12"
    DARK = "#2c3e50"
    GRAY = "#7f8c8d"
    GRAY_LIGHT = "#bdc3c7"
    GRAY_DARK = "#95a5a6"
    GRAY_LIGHTER = "#ecf0f1"
    WHITE = "#ffffff"
    BLACK = "#000000"  # Changed to black for all text

    WINDOW_WIDTH = 1400
    WINDOW_HEIGHT = 850
    HEADER_HEIGHT = 70
    SIDEBAR_WIDTH = 250
    CARD_HEIGHT = 150
    BUTTON_HEIGHT = 45  # Increased button height
    INPUT_HEIGHT = 45
    TABLE_ROW_HEIGHT = 70  # Increased row height for better button visibility
    TABLE_FONT_SIZE = 14  # Increased table font size

    @staticmethod
    def get_button_style(color, hover_color, text_color=BLACK, font_size="14px"):
        return f"""
            QPushButton {{
                background-color: {color};
                color: {text_color};
                border: none;
                border-radius: 6px;
                font-size: {font_size};
                font-weight: bold;
                padding: 10px 20px;
                min-height: 40px;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
                color: {SimpleStyles.WHITE};
            }}
            QPushButton:disabled {{
                background-color: {SimpleStyles.GRAY_LIGHT};
                color: {SimpleStyles.GRAY};
            }}
        """


# ============ LOAN BOOK DIALOG ============
# main_window.py - FIXED LOAN BOOK DIALOG (Lines around the LoanBookDialog class)
class LoanBookDialog(QDialog):
    def __init__(self, parent=None, book=None, user_data=None):
        super().__init__(parent)
        self.book = book
        self.user_data = user_data
        self.setWindowTitle("Loan Book")
        self.setModal(True)
        self.setFixedSize(600, 550)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        # Title
        title_label = QLabel("Loan Book Information")
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {SimpleStyles.PRIMARY}; margin-bottom: 10px;")
        layout.addWidget(title_label)

        # Book Info - Now at the top
        if self.book:
            book_info = QLabel(f"📚 Book: {self.book['title']}\n✍️ Author: {self.book['author']}\n📋 ISBN: {self.book['isbn']}")
            book_info.setFont(QFont("Arial", 12))
            book_info.setStyleSheet(
                f"color: {SimpleStyles.BLACK}; padding: 15px; background-color: {SimpleStyles.GRAY_LIGHTER}; border-radius: 8px;")
            layout.addWidget(book_info)

        # Scroll area for form
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                border: none;
                background: {SimpleStyles.GRAY_LIGHTER};
                width: 10px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {SimpleStyles.GRAY};
                border-radius: 5px;
                min-height: 20px;
            }}
        """)

        # Form container
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(5, 5, 15, 5)
        form_layout.setSpacing(15)

        # Member Selection
        member_label = QLabel("Select Member *")
        member_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        member_label.setStyleSheet(f"color: {SimpleStyles.BLACK}; margin-top: 5px;")

        self.member_combo = QComboBox()
        self.member_combo.setFixedHeight(SimpleStyles.INPUT_HEIGHT)
        self.member_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {SimpleStyles.WHITE};
                border: 2px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                color: {SimpleStyles.BLACK};
                min-height: {SimpleStyles.INPUT_HEIGHT}px;
            }}
            QComboBox::drop-down {{
                border: none;
                width: 30px;
            }}
        """)
        self.load_members()
        form_layout.addWidget(member_label)
        form_layout.addWidget(self.member_combo)

        # Date grid for better arrangement
        date_grid = QWidget()
        date_layout = QGridLayout(date_grid)
        date_layout.setSpacing(15)

        # Loan Date
        loan_date_label = QLabel("Loan Date *")
        loan_date_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        loan_date_label.setStyleSheet(f"color: {SimpleStyles.BLACK}; margin-top: 5px;")

        self.loan_date_input = QDateEdit()
        self.loan_date_input.setCalendarPopup(True)
        self.loan_date_input.setDate(QDate.currentDate())
        self.loan_date_input.setFixedHeight(SimpleStyles.INPUT_HEIGHT)
        self.loan_date_input.setStyleSheet(f"""
            QDateEdit {{
                background-color: {SimpleStyles.WHITE};
                border: 2px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                color: {SimpleStyles.BLACK};
                min-height: {SimpleStyles.INPUT_HEIGHT}px;
            }}
        """)

        # Due Date
        due_date_label = QLabel("Due Date *")
        due_date_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        due_date_label.setStyleSheet(f"color: {SimpleStyles.BLACK}; margin-top: 5px;")

        self.due_date_input = QDateEdit()
        self.due_date_input.setCalendarPopup(True)
        self.due_date_input.setDate(QDate.currentDate().addDays(14))  # Default 2 weeks
        self.due_date_input.setFixedHeight(SimpleStyles.INPUT_HEIGHT)
        self.due_date_input.setStyleSheet(f"""
            QDateEdit {{
                background-color: {SimpleStyles.WHITE};
                border: 2px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                color: {SimpleStyles.BLACK};
                min-height: {SimpleStyles.INPUT_HEIGHT}px;
            }}
        """)

        date_layout.addWidget(loan_date_label, 0, 0)
        date_layout.addWidget(self.loan_date_input, 0, 1)
        date_layout.addWidget(due_date_label, 1, 0)
        date_layout.addWidget(self.due_date_input, 1, 1)

        form_layout.addWidget(date_grid)

        # Processed By (Current User)
        processed_label = QLabel("Processed By *")
        processed_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        processed_label.setStyleSheet(f"color: {SimpleStyles.BLACK}; margin-top: 5px;")

        self.processed_input = QLineEdit()
        self.processed_input.setText(self.user_data.get('full_name', self.user_data['username']))
        self.processed_input.setReadOnly(True)
        self.processed_input.setFixedHeight(SimpleStyles.INPUT_HEIGHT)
        self.processed_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {SimpleStyles.GRAY_LIGHTER};
                border: 2px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                color: {SimpleStyles.BLACK};
                font-weight: bold;
                min-height: {SimpleStyles.INPUT_HEIGHT}px;
            }}
        """)
        form_layout.addWidget(processed_label)
        form_layout.addWidget(self.processed_input)

        # Notes
        notes_label = QLabel("Notes")
        notes_label.setFont(QFont("Arial", 13, QFont.Weight.Bold))
        notes_label.setStyleSheet(f"color: {SimpleStyles.BLACK}; margin-top: 5px;")

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Any additional notes...")
        self.notes_input.setMaximumHeight(100)
        self.notes_input.setStyleSheet(f"""
            QTextEdit {{
                background-color: {SimpleStyles.WHITE};
                border: 2px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                color: {SimpleStyles.BLACK};
            }}
        """)
        form_layout.addWidget(notes_label)
        form_layout.addWidget(self.notes_input)

        form_layout.addStretch()
        scroll_area.setWidget(form_container)
        layout.addWidget(scroll_area)

        # Buttons
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(15)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        cancel_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.GRAY, SimpleStyles.GRAY_DARK, SimpleStyles.BLACK, "14px"
        ))
        cancel_btn.clicked.connect(self.reject)

        self.loan_btn = QPushButton("Process Loan")
        self.loan_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        self.loan_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.SUCCESS, "#229954", SimpleStyles.BLACK, "14px"
        ))
        self.loan_btn.clicked.connect(self.process_loan)

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(self.loan_btn)

        layout.addWidget(button_container)

    def load_members(self):
        """Load members into combo box"""
        members = get_all_members()
        self.member_combo.clear()  # Clear existing items first
        for member in members:
            self.member_combo.addItem(f"{member['full_name']} ({member['member_code']})", member['id'])

    def process_loan(self):
        """Process the loan - FIXED VERSION"""
        try:
            member_data = self.member_combo.currentData()
            if not member_data:
                QMessageBox.warning(self, "Error", "Please select a member")
                return

            loan_date = self.loan_date_input.date().toString("yyyy-MM-dd")
            due_date = self.due_date_input.date().toString("yyyy-MM-dd")
            processed_by = self.processed_input.text().strip()
            notes = self.notes_input.toPlainText().strip()

            if not processed_by:
                QMessageBox.warning(self, "Error", "Please enter who is processing this loan")
                return

            print(f"\n📝 Processing Loan:")
            print(f"   Book ID: {self.book['id']}")
            print(f"   Book Title: {self.book['title']}")
            print(f"   Member ID: {member_data}")
            print(f"   Loan Date: {loan_date}")
            print(f"   Due Date: {due_date}")
            print(f"   Processed By: {processed_by}")
            print(f"   Notes: {notes[:50]}...")  # First 50 chars

            # Process loan
            success = process_loan(
                self.book['id'],
                member_data,
                loan_date,
                due_date,
                processed_by,
                notes
            )

            if success:
                print("✅ Loan processed successfully")
                QMessageBox.information(self, "Success",
                                      f"Book '{self.book['title']}' loaned successfully!\n"
                                      f"Loan Date: {loan_date}\n"
                                      f"Due Date: {due_date}\n"
                                      f"Please remind the member to return on time.")
                self.accept()  # Only close the dialog on success
            else:
                print("❌ Loan processing failed")
                QMessageBox.critical(self, "Error",
                                   "Failed to process loan. Please check:\n"
                                   "1. Book is available\n"
                                   "2. Member is active\n"
                                   "3. Member has not reached loan limit\n"
                                   "4. Database connection")
                # Don't close the dialog - let user fix issues

        except Exception as e:
            print(f"❌ Error in loan processing: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error",
                               f"An error occurred while processing the loan:\n{str(e)}")

# ============ ADD/EDIT BOOK DIALOG ============
class AddEditBookDialog(QDialog):
    def __init__(self, parent=None, book=None):
        super().__init__(parent)
        self.book = book
        self.is_edit = book is not None
        self.setWindowTitle("Edit Book" if self.is_edit else "Add New Book")
        self.setModal(True)
        self.setFixedSize(600, 700)  # Increased size
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)  # Increased margins
        layout.setSpacing(15)

        # Title
        title_label = QLabel("Book Information")
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {SimpleStyles.PRIMARY}; margin-bottom: 10px;")
        layout.addWidget(title_label)

        # Scroll area for form
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                border: none;
                background: {SimpleStyles.GRAY_LIGHTER};
                width: 10px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {SimpleStyles.GRAY};
                border-radius: 5px;
                min-height: 20px;
            }}
        """)

        # Form container
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(5, 5, 15, 5)
        form_layout.setSpacing(15)  # Increased spacing

        # All labels with black text and bold
        labels = [
            ("Title *", "title_input", QLineEdit, "Enter book title"),
            ("Author *", "author_input", QLineEdit, "Enter author name"),
            ("ISBN *", "isbn_input", QLineEdit, "Enter 13-digit ISBN"),
            ("Genre *", "genre_combo", QComboBox, None),
            ("Publication Year *", "year_input", QSpinBox, None),
            ("Publisher *", "publisher_input", QLineEdit, "Enter publisher name"),
            ("Total Copies *", "copies_input", QSpinBox, None),
            ("Description", "desc_input", QTextEdit, "Enter book description...")
        ]

        for label_text, attr_name, widget_type, placeholder in labels:
            label = QLabel(label_text)
            label.setFont(QFont("Arial", 13, QFont.Weight.Bold))  # Larger font
            label.setStyleSheet(f"color: {SimpleStyles.BLACK}; margin-top: 5px;")

            if widget_type == QLineEdit:
                widget = QLineEdit()
                if placeholder:
                    widget.setPlaceholderText(placeholder)
                widget.setFixedHeight(SimpleStyles.INPUT_HEIGHT)
                widget.setStyleSheet(f"""
                    QLineEdit {{
                        background-color: {SimpleStyles.WHITE};
                        border: 2px solid {SimpleStyles.GRAY_LIGHT};
                        border-radius: 6px;
                        padding: 12px;
                        font-size: 14px;
                        color: {SimpleStyles.BLACK};
                        min-height: {SimpleStyles.INPUT_HEIGHT}px;
                    }}
                """)
            elif widget_type == QComboBox:
                widget = QComboBox()
                widget.addItems([
                    "Fiction", "Non-Fiction", "Science", "Technology", "History",
                    "Biography", "Fantasy", "Mystery", "Romance", "Classic",
                    "Children", "Poetry", "Drama", "Adventure", "Self-Help"
                ])
                widget.setFixedHeight(SimpleStyles.INPUT_HEIGHT)
                widget.setStyleSheet(f"""
                    QComboBox {{
                        background-color: {SimpleStyles.WHITE};
                        border: 2px solid {SimpleStyles.GRAY_LIGHT};
                        border-radius: 6px;
                        padding: 12px;
                        font-size: 14px;
                        color: {SimpleStyles.BLACK};
                        min-height: {SimpleStyles.INPUT_HEIGHT}px;
                    }}
                    QComboBox::drop-down {{
                        border: none;
                        width: 30px;
                    }}
                """)
            elif widget_type == QSpinBox:
                widget = QSpinBox()
                if attr_name == "year_input":
                    widget.setRange(1000, datetime.now().year)
                    widget.setValue(2024)
                else:
                    widget.setRange(1, 1000)
                    widget.setValue(5)
                widget.setFixedHeight(SimpleStyles.INPUT_HEIGHT)
                widget.setStyleSheet(f"""
                    QSpinBox {{
                        background-color: {SimpleStyles.WHITE};
                        border: 2px solid {SimpleStyles.GRAY_LIGHT};
                        border-radius: 6px;
                        padding: 12px;
                        font-size: 14px;
                        color: {SimpleStyles.BLACK};
                        min-height: {SimpleStyles.INPUT_HEIGHT}px;
                    }}
                    QSpinBox::up-button, QSpinBox::down-button {{
                        width: 25px;
                    }}
                """)
            else:  # QTextEdit
                widget = QTextEdit()
                widget.setPlaceholderText(placeholder)
                widget.setMaximumHeight(120)  # Increased height
                widget.setStyleSheet(f"""
                    QTextEdit {{
                        background-color: {SimpleStyles.WHITE};
                        border: 2px solid {SimpleStyles.GRAY_LIGHT};
                        border-radius: 6px;
                        padding: 12px;
                        font-size: 14px;
                        color: {SimpleStyles.BLACK};
                    }}
                """)

            setattr(self, attr_name, widget)
            form_layout.addWidget(label)
            form_layout.addWidget(widget)

        form_layout.addStretch()
        scroll_area.setWidget(form_container)
        layout.addWidget(scroll_area)

        # Buttons
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(15)  # Increased spacing

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        cancel_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.GRAY, SimpleStyles.GRAY_DARK, SimpleStyles.BLACK, "14px"
        ))
        cancel_btn.clicked.connect(self.reject)

        save_text = "Update Book" if self.is_edit else "Add Book"
        self.save_btn = QPushButton(save_text)
        self.save_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        self.save_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.SUCCESS, "#229954", SimpleStyles.BLACK, "14px"
        ))
        self.save_btn.clicked.connect(self.save_book)

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(self.save_btn)

        layout.addWidget(button_container)

        # Load data if editing
        if self.is_edit:
            self.load_book_data()

    def load_book_data(self):
        if self.book:
            self.title_input.setText(self.book['title'])
            self.author_input.setText(self.book['author'])
            self.isbn_input.setText(self.book['isbn'])
            self.genre_combo.setCurrentText(self.book['genre'])
            self.year_input.setValue(self.book['publication_year'])
            self.publisher_input.setText(self.book.get('publisher', ''))
            self.copies_input.setValue(self.book['total_copies'])
            self.desc_input.setText(self.book.get('description', ''))

    def save_book(self):
        title = self.title_input.text().strip()
        author = self.author_input.text().strip()
        isbn = self.isbn_input.text().strip()
        genre = self.genre_combo.currentText()
        year = self.year_input.value()
        publisher = self.publisher_input.text().strip()
        copies = self.copies_input.value()
        description = self.desc_input.toPlainText().strip()

        if not title or not author or not isbn or not publisher:
            QMessageBox.warning(self, "Validation Error",
                                "Please fill in all required fields (marked with *)")
            return

        if self.is_edit and self.book:
            success = update_book(
                self.book['id'], title, author, isbn, genre,
                year, publisher, copies, description
            )
            if success:
                QMessageBox.information(self, "Success",
                                        f"Book '{title}' updated successfully!")
                self.accept()
            else:
                QMessageBox.critical(self, "Error",
                                     "Failed to update book. Please try again.")
        else:
            success = add_book(
                title, author, isbn, genre, year,
                publisher, copies, description
            )
            if success:
                QMessageBox.information(self, "Success",
                                        f"Book '{title}' added successfully!")
                self.accept()
            else:
                QMessageBox.critical(self, "Error",
                                     "Failed to add book. Please check if ISBN already exists.")


# ============ ADD/EDIT MEMBER DIALOG ============
class AddEditMemberDialog(QDialog):
    def __init__(self, parent=None, member=None):
        super().__init__(parent)
        self.member = member
        self.is_edit = member is not None
        self.setWindowTitle("Edit Member" if self.is_edit else "Add New Member")
        self.setModal(True)
        self.setFixedSize(600, 600)  # Increased size
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)  # Increased margins
        layout.setSpacing(15)

        # Title
        title_label = QLabel("Member Information")
        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {SimpleStyles.PRIMARY}; margin-bottom: 10px;")
        layout.addWidget(title_label)

        # Scroll area for form
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                border: none;
                background: {SimpleStyles.GRAY_LIGHTER};
                width: 10px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {SimpleStyles.GRAY};
                border-radius: 5px;
                min-height: 20px;
            }}
        """)

        # Form container
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(5, 5, 15, 5)
        form_layout.setSpacing(15)  # Increased spacing

        # All labels with black text and bold
        labels = [
            ("Full Name *", "name_input", QLineEdit, "Enter full name"),
            ("Email *", "email_input", QLineEdit, "Enter email address"),
            ("Phone *", "phone_input", QLineEdit, "Enter phone number"),
            ("Member Code *", "code_input", QLineEdit, "Enter member code"),
            ("Address", "address_input", QTextEdit, "Enter address..."),
            ("Join Date", "date_input", QDateEdit, None)
        ]

        for label_text, attr_name, widget_type, placeholder in labels:
            label = QLabel(label_text)
            label.setFont(QFont("Arial", 13, QFont.Weight.Bold))  # Larger font
            label.setStyleSheet(f"color: {SimpleStyles.BLACK}; margin-top: 5px;")

            if widget_type == QLineEdit:
                widget = QLineEdit()
                if placeholder:
                    widget.setPlaceholderText(placeholder)
                widget.setFixedHeight(SimpleStyles.INPUT_HEIGHT)
                widget.setStyleSheet(f"""
                    QLineEdit {{
                        background-color: {SimpleStyles.WHITE};
                        border: 2px solid {SimpleStyles.GRAY_LIGHT};
                        border-radius: 6px;
                        padding: 12px;
                        font-size: 14px;
                        color: {SimpleStyles.BLACK};
                        min-height: {SimpleStyles.INPUT_HEIGHT}px;
                    }}
                """)
            elif widget_type == QTextEdit:
                widget = QTextEdit()
                widget.setPlaceholderText(placeholder)
                widget.setMaximumHeight(120)  # Increased height
                widget.setStyleSheet(f"""
                    QTextEdit {{
                        background-color: {SimpleStyles.WHITE};
                        border: 2px solid {SimpleStyles.GRAY_LIGHT};
                        border-radius: 6px;
                        padding: 12px;
                        font-size: 14px;
                        color: {SimpleStyles.BLACK};
                    }}
                """)
            elif widget_type == QDateEdit:
                widget = QDateEdit()
                widget.setCalendarPopup(True)
                widget.setDate(QDate.currentDate())
                widget.setFixedHeight(SimpleStyles.INPUT_HEIGHT)
                widget.setStyleSheet(f"""
                    QDateEdit {{
                        background-color: {SimpleStyles.WHITE};
                        border: 2px solid {SimpleStyles.GRAY_LIGHT};
                        border-radius: 6px;
                        padding: 12px;
                        font-size: 14px;
                        color: {SimpleStyles.BLACK};
                        min-height: {SimpleStyles.INPUT_HEIGHT}px;
                    }}
                """)

            setattr(self, attr_name, widget)
            form_layout.addWidget(label)
            form_layout.addWidget(widget)

        form_layout.addStretch()
        scroll_area.setWidget(form_container)
        layout.addWidget(scroll_area)

        # Buttons
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(15)  # Increased spacing

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        cancel_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.GRAY, SimpleStyles.GRAY_DARK, SimpleStyles.BLACK, "14px"
        ))
        cancel_btn.clicked.connect(self.reject)

        save_text = "Update Member" if self.is_edit else "Add Member"
        self.save_btn = QPushButton(save_text)
        self.save_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        self.save_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.SUCCESS, "#229954", SimpleStyles.BLACK, "14px"
        ))
        self.save_btn.clicked.connect(self.save_member)

        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(self.save_btn)

        layout.addWidget(button_container)

        # Load data if editing
        if self.is_edit:
            self.load_member_data()

    def load_member_data(self):
        if self.member:
            self.name_input.setText(self.member['full_name'])
            self.email_input.setText(self.member['email'])
            self.phone_input.setText(self.member['phone'])
            self.code_input.setText(self.member['member_code'])
            self.address_input.setText(self.member.get('address', ''))
            join_date = self.member['join_date']
            if isinstance(join_date, str):
                date_parts = join_date.split('-')
                if len(date_parts) == 3:
                    year, month, day = map(int, date_parts)
                    self.date_input.setDate(QDate(year, month, day))

    def save_member(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        code = self.code_input.text().strip()
        address = self.address_input.toPlainText().strip()
        join_date = self.date_input.date().toString("yyyy-MM-dd")

        if not name or not email or not phone or not code:
            QMessageBox.warning(self, "Validation Error",
                                "Please fill in all required fields (marked with *)")
            return

        if self.is_edit and self.member:
            success = update_member(
                self.member['id'], name, email, phone, address, code, join_date
            )
            if success:
                QMessageBox.information(self, "Success",
                                        f"Member '{name}' updated successfully!")
                self.accept()
            else:
                QMessageBox.critical(self, "Error",
                                     "Failed to update member. Please try again.")
        else:
            success = add_member(name, email, phone, address, code, join_date)
            if success:
                QMessageBox.information(self, "Success",
                                        f"Member '{name}' added successfully!")
                self.accept()
            else:
                QMessageBox.critical(self, "Error",
                                     "Failed to add member. Email or member code might already exist.")


# ============ LOANS SCREEN ============
class LoansScreen(QWidget):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.setup_ui()
        self.load_loans()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setContentsMargins(0, 0, 0, 0)

        title_label = QLabel("Book Loans")
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {SimpleStyles.PRIMARY};")

        # Action buttons
        action_container = QWidget()
        action_layout = QHBoxLayout(action_container)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(10)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        refresh_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.PRIMARY_LIGHT, SimpleStyles.PRIMARY_DARK, SimpleStyles.BLACK, "14px"
        ))
        refresh_btn.clicked.connect(self.load_loans)

        action_layout.addWidget(refresh_btn)
        action_layout.addStretch()

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(action_container)

        # Table
        self.loans_table = QTableWidget()
        self.loans_table.setColumnCount(10)
        self.loans_table.setHorizontalHeaderLabels([
            "ID", "Book", "Member", "Member Code", "Loan Date", "Due Date",
            "Return Date", "Status", "Processed By", "Actions"
        ])

        # Set column widths
        widths = [50, 200, 150, 100, 100, 100, 100, 80, 120, 180]
        for i, width in enumerate(widths):
            self.loans_table.setColumnWidth(i, width)

        self.loans_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.loans_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.loans_table.verticalHeader().setDefaultSectionSize(SimpleStyles.TABLE_ROW_HEIGHT)  # Increased row height

        # Style the table
        self.loans_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {SimpleStyles.WHITE};
                border: 1px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 8px;
                gridline-color: {SimpleStyles.GRAY_LIGHTER};
                font-size: {SimpleStyles.TABLE_FONT_SIZE}px;  /* Increased font size */
            }}
            QHeaderView::section {{
                background-color: {SimpleStyles.PRIMARY};
                color: {SimpleStyles.WHITE};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: {SimpleStyles.TABLE_FONT_SIZE}px;  /* Increased font size */
            }}
            QTableWidget::item {{
                padding: 12px;
                border-bottom: 1px solid {SimpleStyles.GRAY_LIGHTER};
                color: {SimpleStyles.BLACK};
                font-size: {SimpleStyles.TABLE_FONT_SIZE}px;  /* Increased font size */
            }}
        """)

        layout.addWidget(header_container)
        layout.addWidget(self.loans_table)

    def load_loans(self):
        """Load loans from database"""
        loans = get_all_loans()
        self.loans_table.setRowCount(len(loans))

        for i, loan in enumerate(loans):
            # Store loan data
            loan_data = loan.copy()

            # ID
            id_item = QTableWidgetItem(str(loan['id']))
            id_item.setData(Qt.ItemDataRole.UserRole, loan_data)
            id_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE, QFont.Weight.Bold))
            id_item.setForeground(QColor(SimpleStyles.BLACK))
            self.loans_table.setItem(i, 0, id_item)

            # Book
            book_item = QTableWidgetItem(loan['book_title'])
            book_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            book_item.setForeground(QColor(SimpleStyles.BLACK))
            self.loans_table.setItem(i, 1, book_item)

            # Member
            member_item = QTableWidgetItem(loan['member_name'])
            member_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            member_item.setForeground(QColor(SimpleStyles.BLACK))
            self.loans_table.setItem(i, 2, member_item)

            # Member Code
            code_item = QTableWidgetItem(loan['member_code'])
            code_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            code_item.setForeground(QColor(SimpleStyles.BLACK))
            self.loans_table.setItem(i, 3, code_item)

            # Loan Date
            loan_date_item = QTableWidgetItem(str(loan['loan_date']))
            loan_date_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            loan_date_item.setForeground(QColor(SimpleStyles.BLACK))
            self.loans_table.setItem(i, 4, loan_date_item)

            # Due Date
            due_date_item = QTableWidgetItem(str(loan['due_date']))
            due_date_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            due_date_item.setForeground(QColor(SimpleStyles.BLACK))
            self.loans_table.setItem(i, 5, due_date_item)

            # Return Date
            return_date = loan.get('return_date', 'Not Returned')
            return_item = QTableWidgetItem(str(return_date))
            return_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            return_item.setForeground(QColor(SimpleStyles.BLACK))
            self.loans_table.setItem(i, 6, return_item)

            # Status
            status_item = QTableWidgetItem(loan['status'])
            status_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE, QFont.Weight.Bold))
            if loan['status'] == 'active':
                status_item.setForeground(QColor(SimpleStyles.SUCCESS))
            elif loan['status'] == 'returned':
                status_item.setForeground(QColor(SimpleStyles.PRIMARY_LIGHT))
            else:
                status_item.setForeground(QColor(SimpleStyles.ACCENT))
            self.loans_table.setItem(i, 7, status_item)

            # Processed By
            processed_item = QTableWidgetItem(loan.get('processed_by', 'N/A'))
            processed_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            processed_item.setForeground(QColor(SimpleStyles.BLACK))
            self.loans_table.setItem(i, 8, processed_item)

            # Actions
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(10, 5, 10, 5)  # Increased margins
            action_layout.setSpacing(10)  # Increased spacing

            # Only show return button for active loans
            if loan['status'] == 'active':
                return_btn = QPushButton("Return")
                return_btn.setFixedSize(100, 40)  # Bigger button
                return_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                return_btn.setStyleSheet(SimpleStyles.get_button_style(
                    SimpleStyles.SUCCESS, "#229954", SimpleStyles.BLACK, "14px"
                ))
                return_btn.clicked.connect(lambda checked, row=i: self.return_loan_at_row(row))
                action_layout.addWidget(return_btn)
            else:
                # Show returned label
                returned_label = QLabel("✓ Returned")
                returned_label.setStyleSheet(f"""
                    color: {SimpleStyles.SUCCESS};
                    font-weight: bold;
                    font-size: {SimpleStyles.TABLE_FONT_SIZE}px;
                    padding: 8px;
                """)
                action_layout.addWidget(returned_label)

            action_layout.addStretch()
            self.loans_table.setCellWidget(i, 9, action_widget)

    def get_loan_from_row(self, row):
        """Get loan data from table row"""
        id_item = self.loans_table.item(row, 0)
        if id_item:
            return id_item.data(Qt.ItemDataRole.UserRole)
        return None

    def return_loan_at_row(self, row):
        """Return loan at specific row"""
        loan = self.get_loan_from_row(row)
        if loan:
            self.return_loan(loan)

    def return_loan(self, loan):
        """Return a borrowed book"""
        reply = QMessageBox.question(
            self, "Return Book",
            f"Are you sure you want to mark '{loan['book_title']}' as returned?\n"
            f"Borrowed by: {loan['member_name']}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = return_book(loan['id'])
            if success:
                QMessageBox.information(self, "Success", "Book returned successfully!")
                self.load_loans()
                # Refresh book catalog if open
                main_window = self.window()
                if hasattr(main_window, 'catalog'):
                    main_window.catalog.load_books()
            else:
                QMessageBox.critical(self, "Error", "Failed to return book.")


# ============ BOOK CATALOG SCREEN ============
class BookCatalogScreen(QWidget):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.setup_ui()
        self.load_books()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setContentsMargins(0, 0, 0, 0)

        title_label = QLabel("Book Catalog")
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {SimpleStyles.PRIMARY};")

        # Search
        search_container = QWidget()
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(0, 0, 0, 0)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search books...")
        self.search_input.setFixedWidth(300)
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {SimpleStyles.WHITE};
                border: 2px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                min-height: {SimpleStyles.INPUT_HEIGHT}px;
                color: {SimpleStyles.BLACK};
            }}
        """)
        self.search_input.textChanged.connect(self.search_books)

        # Action buttons
        action_container = QWidget()
        action_layout = QHBoxLayout(action_container)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(10)

        add_btn = QPushButton("Add Book")
        add_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        add_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.SUCCESS, "#229954", SimpleStyles.BLACK, "14px"
        ))
        add_btn.clicked.connect(self.add_book)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        refresh_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.PRIMARY_LIGHT, SimpleStyles.PRIMARY_DARK, SimpleStyles.BLACK, "14px"
        ))
        refresh_btn.clicked.connect(self.load_books)

        action_layout.addWidget(add_btn)
        action_layout.addWidget(refresh_btn)

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.search_input)
        header_layout.addSpacing(10)
        header_layout.addWidget(action_container)

        # Table
        self.books_table = QTableWidget()
        self.books_table.setColumnCount(10)  # Added Loan button column
        self.books_table.setHorizontalHeaderLabels([
            "ID", "Title", "Author", "ISBN", "Genre", "Year", "Copies", "Available", "Actions", "Loan"
        ])

        # Set column widths
        widths = [50, 250, 150, 120, 100, 80, 80, 100, 220, 120]  # Wider action columns
        for i, width in enumerate(widths):
            self.books_table.setColumnWidth(i, width)

        self.books_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.books_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.books_table.verticalHeader().setDefaultSectionSize(SimpleStyles.TABLE_ROW_HEIGHT)  # Increased row height

        # Style the table
        self.books_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {SimpleStyles.WHITE};
                border: 1px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 8px;
                gridline-color: {SimpleStyles.GRAY_LIGHTER};
                font-size: {SimpleStyles.TABLE_FONT_SIZE}px;  /* Increased font size */
            }}
            QHeaderView::section {{
                background-color: {SimpleStyles.PRIMARY};
                color: {SimpleStyles.WHITE};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: {SimpleStyles.TABLE_FONT_SIZE}px;  /* Increased font size */
            }}
            QTableWidget::item {{
                padding: 12px;
                border-bottom: 1px solid {SimpleStyles.GRAY_LIGHTER};
                color: {SimpleStyles.BLACK};
                font-size: {SimpleStyles.TABLE_FONT_SIZE}px;  /* Increased font size */
            }}
        """)

        layout.addWidget(header_container)
        layout.addWidget(self.books_table)

    def load_books(self, search_term=""):
        """Load books from database"""
        books = get_all_books(search_term)
        self.books_table.setRowCount(len(books))

        for i, book in enumerate(books):
            # Store book data
            book_data = book.copy()

            # ID
            id_item = QTableWidgetItem(str(book['id']))
            id_item.setData(Qt.ItemDataRole.UserRole, book_data)
            id_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE, QFont.Weight.Bold))
            id_item.setForeground(QColor(SimpleStyles.BLACK))
            self.books_table.setItem(i, 0, id_item)

            # Title
            title_item = QTableWidgetItem(book['title'])
            title_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            title_item.setForeground(QColor(SimpleStyles.BLACK))
            self.books_table.setItem(i, 1, title_item)

            # Author
            author_item = QTableWidgetItem(book['author'])
            author_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            author_item.setForeground(QColor(SimpleStyles.BLACK))
            self.books_table.setItem(i, 2, author_item)

            # ISBN
            isbn_item = QTableWidgetItem(book['isbn'])
            isbn_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            isbn_item.setForeground(QColor(SimpleStyles.BLACK))
            self.books_table.setItem(i, 3, isbn_item)

            # Genre
            genre_item = QTableWidgetItem(book['genre'])
            genre_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            genre_item.setForeground(QColor(SimpleStyles.BLACK))
            self.books_table.setItem(i, 4, genre_item)

            # Year
            year_item = QTableWidgetItem(str(book['publication_year']))
            year_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            year_item.setForeground(QColor(SimpleStyles.BLACK))
            year_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.books_table.setItem(i, 5, year_item)

            # Copies
            copies_item = QTableWidgetItem(str(book['total_copies']))
            copies_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            copies_item.setForeground(QColor(SimpleStyles.BLACK))
            copies_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.books_table.setItem(i, 6, copies_item)

            # Available
            available_item = QTableWidgetItem(str(book['available_copies']))
            available_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE, QFont.Weight.Bold))
            available_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if book['available_copies'] > 0:
                available_item.setForeground(QColor(SimpleStyles.SUCCESS))
            else:
                available_item.setForeground(QColor(SimpleStyles.ACCENT))
            self.books_table.setItem(i, 7, available_item)

            # Actions - Edit/Delete
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(10, 5, 10, 5)  # Increased margins
            action_layout.setSpacing(10)  # Increased spacing

            # Edit button
            edit_btn = QPushButton("Edit")
            edit_btn.setFixedSize(100, 40)  # Bigger button
            edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            edit_btn.setStyleSheet(SimpleStyles.get_button_style(
                SimpleStyles.PRIMARY_LIGHT, SimpleStyles.PRIMARY_DARK, SimpleStyles.BLACK, "14px"
            ))
            edit_btn.clicked.connect(lambda checked, row=i: self.edit_book_at_row(row))

            # Delete button
            delete_btn = QPushButton("Delete")
            delete_btn.setFixedSize(100, 40)  # Bigger button
            delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            delete_btn.setStyleSheet(SimpleStyles.get_button_style(
                SimpleStyles.ACCENT, "#c0392b", SimpleStyles.BLACK, "14px"
            ))
            delete_btn.clicked.connect(lambda checked, row=i: self.delete_book_at_row(row))

            action_layout.addWidget(edit_btn)
            action_layout.addWidget(delete_btn)
            action_layout.addStretch()

            self.books_table.setCellWidget(i, 8, action_widget)

            # Loan button (only if book is available)
            loan_widget = QWidget()
            loan_layout = QHBoxLayout(loan_widget)
            loan_layout.setContentsMargins(10, 5, 10, 5)  # Increased margins

            if book['available_copies'] > 0:
                loan_btn = QPushButton("Loan")
                loan_btn.setFixedSize(100, 40)  # Bigger button
                loan_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                loan_btn.setStyleSheet(SimpleStyles.get_button_style(
                    SimpleStyles.SUCCESS, "#229954", SimpleStyles.BLACK, "14px"
                ))
                loan_btn.clicked.connect(lambda checked, row=i: self.loan_book_at_row(row))
                loan_layout.addWidget(loan_btn)
            else:
                # Show unavailable label
                unavailable_label = QLabel("Unavailable")
                unavailable_label.setStyleSheet(f"""
                    color: {SimpleStyles.ACCENT};
                    font-weight: bold;
                    font-size: {SimpleStyles.TABLE_FONT_SIZE}px;
                    padding: 8px;
                """)
                loan_layout.addWidget(unavailable_label)

            loan_layout.addStretch()
            self.books_table.setCellWidget(i, 9, loan_widget)

    def get_book_from_row(self, row):
        """Get book data from table row"""
        id_item = self.books_table.item(row, 0)
        if id_item:
            return id_item.data(Qt.ItemDataRole.UserRole)
        return None

    def edit_book_at_row(self, row):
        book = self.get_book_from_row(row)
        if book:
            self.edit_book(book)

    def delete_book_at_row(self, row):
        book = self.get_book_from_row(row)
        if book:
            self.delete_book(book)

    def loan_book_at_row(self, row):
        book = self.get_book_from_row(row)
        if book:
            self.loan_book(book)

    def search_books(self):
        search_term = self.search_input.text().strip()
        self.load_books(search_term)

    def add_book(self):
        main_window = self.window()
        dialog = AddEditBookDialog(main_window)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_books()

    def edit_book(self, book):
        main_window = self.window()
        dialog = AddEditBookDialog(main_window, book)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_books()

    def delete_book(self, book):
        reply = QMessageBox.question(
            self, "Delete Book",
            f"Are you sure you want to delete '{book['title']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = delete_book(book['id'])
            if success:
                QMessageBox.information(self, "Success", "Book deleted successfully!")
                self.load_books()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete book.")

    def loan_book(self, book):
        main_window = self.window()
        dialog = LoanBookDialog(main_window, book, main_window.user_data)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_books()
            # Refresh loans screen if open
            if hasattr(main_window, 'loans'):
                main_window.loans.load_loans()


# ============ MEMBERS SCREEN ============
class MembersScreen(QWidget):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.setup_ui()
        self.load_members()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header
        header_container = QWidget()
        header_layout = QHBoxLayout(header_container)
        header_layout.setContentsMargins(0, 0, 0, 0)

        title_label = QLabel("Members")
        title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {SimpleStyles.PRIMARY};")

        # Search
        search_container = QWidget()
        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(0, 0, 0, 0)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search members...")
        self.search_input.setFixedWidth(300)
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {SimpleStyles.WHITE};
                border: 2px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                min-height: {SimpleStyles.INPUT_HEIGHT}px;
                color: {SimpleStyles.BLACK};
            }}
        """)
        self.search_input.textChanged.connect(self.search_members)

        # Action buttons
        action_container = QWidget()
        action_layout = QHBoxLayout(action_container)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(10)

        add_btn = QPushButton("Add Member")
        add_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        add_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.SUCCESS, "#229954", SimpleStyles.BLACK, "14px"
        ))
        add_btn.clicked.connect(self.add_member)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
        refresh_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.PRIMARY_LIGHT, SimpleStyles.PRIMARY_DARK, SimpleStyles.BLACK, "14px"
        ))
        refresh_btn.clicked.connect(self.load_members)

        action_layout.addWidget(add_btn)
        action_layout.addWidget(refresh_btn)

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.search_input)
        header_layout.addSpacing(10)
        header_layout.addWidget(action_container)

        # Table
        self.members_table = QTableWidget()
        self.members_table.setColumnCount(8)
        self.members_table.setHorizontalHeaderLabels([
            "ID", "Name", "Email", "Phone", "Member Code", "Join Date", "Address", "Actions"
        ])

        # Set column widths
        widths = [50, 180, 200, 120, 120, 100, 200, 220]  # Wider actions column
        for i, width in enumerate(widths):
            self.members_table.setColumnWidth(i, width)

        self.members_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.members_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.members_table.verticalHeader().setDefaultSectionSize(SimpleStyles.TABLE_ROW_HEIGHT)  # Increased row height

        # Style the table
        self.members_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {SimpleStyles.WHITE};
                border: 1px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 8px;
                gridline-color: {SimpleStyles.GRAY_LIGHTER};
                font-size: {SimpleStyles.TABLE_FONT_SIZE}px;  /* Increased font size */
            }}
            QHeaderView::section {{
                background-color: {SimpleStyles.PRIMARY};
                color: {SimpleStyles.WHITE};
                padding: 12px;
                border: none;
                font-weight: bold;
                font-size: {SimpleStyles.TABLE_FONT_SIZE}px;  /* Increased font size */
            }}
            QTableWidget::item {{
                padding: 12px;
                border-bottom: 1px solid {SimpleStyles.GRAY_LIGHTER};
                color: {SimpleStyles.BLACK};
                font-size: {SimpleStyles.TABLE_FONT_SIZE}px;  /* Increased font size */
            }}
        """)

        layout.addWidget(header_container)
        layout.addWidget(self.members_table)

    def load_members(self, search_term=""):
        members = get_all_members()

        if search_term:
            search_term = search_term.lower()
            members = [m for m in members if
                       search_term in m['full_name'].lower() or
                       search_term in m['email'].lower() or
                       search_term in m['member_code'].lower()]

        self.members_table.setRowCount(len(members))

        for i, member in enumerate(members):
            # Store member data
            member_data = member.copy()

            # ID
            id_item = QTableWidgetItem(str(member['id']))
            id_item.setData(Qt.ItemDataRole.UserRole, member_data)
            id_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE, QFont.Weight.Bold))
            id_item.setForeground(QColor(SimpleStyles.BLACK))
            self.members_table.setItem(i, 0, id_item)

            # Name
            name_item = QTableWidgetItem(member['full_name'])
            name_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            name_item.setForeground(QColor(SimpleStyles.BLACK))
            self.members_table.setItem(i, 1, name_item)

            # Email
            email_item = QTableWidgetItem(member['email'])
            email_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            email_item.setForeground(QColor(SimpleStyles.BLACK))
            self.members_table.setItem(i, 2, email_item)

            # Phone
            phone_item = QTableWidgetItem(member['phone'])
            phone_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            phone_item.setForeground(QColor(SimpleStyles.BLACK))
            self.members_table.setItem(i, 3, phone_item)

            # Member Code
            code_item = QTableWidgetItem(member['member_code'])
            code_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE, QFont.Weight.Bold))
            code_item.setForeground(QColor(SimpleStyles.PRIMARY))
            self.members_table.setItem(i, 4, code_item)

            # Join Date
            join_item = QTableWidgetItem(str(member['join_date']))
            join_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            join_item.setForeground(QColor(SimpleStyles.BLACK))
            self.members_table.setItem(i, 5, join_item)

            # Address
            address_item = QTableWidgetItem(member.get('address', ''))
            address_item.setFont(QFont("Arial", SimpleStyles.TABLE_FONT_SIZE))
            address_item.setForeground(QColor(SimpleStyles.BLACK))
            self.members_table.setItem(i, 6, address_item)

            # Actions
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(10, 5, 10, 5)  # Increased margins
            action_layout.setSpacing(10)  # Increased spacing

            # Edit button
            edit_btn = QPushButton("Edit")
            edit_btn.setFixedSize(100, 40)  # Bigger button
            edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            edit_btn.setStyleSheet(SimpleStyles.get_button_style(
                SimpleStyles.PRIMARY_LIGHT, SimpleStyles.PRIMARY_DARK, SimpleStyles.BLACK, "14px"
            ))
            edit_btn.clicked.connect(lambda checked, row=i: self.edit_member_at_row(row))

            # Delete button
            delete_btn = QPushButton("Delete")
            delete_btn.setFixedSize(100, 40)  # Bigger button
            delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            delete_btn.setStyleSheet(SimpleStyles.get_button_style(
                SimpleStyles.ACCENT, "#c0392b", SimpleStyles.BLACK, "14px"
            ))
            delete_btn.clicked.connect(lambda checked, row=i: self.delete_member_at_row(row))

            action_layout.addWidget(edit_btn)
            action_layout.addWidget(delete_btn)
            action_layout.addStretch()

            self.members_table.setCellWidget(i, 7, action_widget)

    def get_member_from_row(self, row):
        """Get member data from table row"""
        id_item = self.members_table.item(row, 0)
        if id_item:
            return id_item.data(Qt.ItemDataRole.UserRole)
        return None

    def edit_member_at_row(self, row):
        member = self.get_member_from_row(row)
        if member:
            self.edit_member(member)

    def delete_member_at_row(self, row):
        member = self.get_member_from_row(row)
        if member:
            self.delete_member(member)

    def search_members(self):
        search_term = self.search_input.text().strip()
        self.load_members(search_term)

    def add_member(self):
        main_window = self.window()
        dialog = AddEditMemberDialog(main_window)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_members()

    def edit_member(self, member):
        main_window = self.window()
        dialog = AddEditMemberDialog(main_window, member)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_members()

    def delete_member(self, member):
        reply = QMessageBox.question(
            self, "Delete Member",
            f"Are you sure you want to delete '{member['full_name']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            success = delete_member(member['id'])
            if success:
                QMessageBox.information(self, "Success", "Member deleted successfully!")
                self.load_members()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete member.")


# ============ DASHBOARD SCREEN ============
class DashboardScreen(QWidget):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.setup_ui()
        self.load_stats()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Header
        header_label = QLabel(f"Welcome, {self.user_data.get('full_name', self.user_data['username'])}")
        header_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        header_label.setStyleSheet(f"color: {SimpleStyles.PRIMARY};")

        date_label = QLabel(datetime.now().strftime("%A, %B %d, %Y"))
        date_label.setFont(QFont("Arial", 12))
        date_label.setStyleSheet(f"color: {SimpleStyles.BLACK};")

        # Stats Grid
        stats_grid = QGridLayout()
        stats_grid.setSpacing(15)

        self.stats_cards = [
            {"title": "Total Books", "key": "total_books", "icon": "📚", "color": SimpleStyles.PRIMARY},
            {"title": "Available", "key": "available_books", "icon": "✅", "color": SimpleStyles.SUCCESS},
            {"title": "Total Members", "key": "total_members", "icon": "👥", "color": SimpleStyles.ACCENT_LIGHT},
            {"title": "Active Loans", "key": "active_loans", "icon": "📖", "color": SimpleStyles.PRIMARY_LIGHT},
            {"title": "Total Copies", "key": "total_copies", "icon": "📊", "color": SimpleStyles.WARNING},
            {"title": "Overdue Loans", "key": "overdue_loans", "icon": "⏰", "color": SimpleStyles.ACCENT}
        ]

        self.stats_widgets = {}
        for i, stat in enumerate(self.stats_cards):
            row = i // 3
            col = i % 3
            card = self.create_stat_card(stat)
            stats_grid.addWidget(card, row, col)
            self.stats_widgets[stat["key"]] = card

        # Quick Actions
        actions_label = QLabel("Quick Actions")
        actions_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        actions_label.setStyleSheet(f"color: {SimpleStyles.PRIMARY}; margin-top: 20px;")

        actions_container = QWidget()
        actions_layout = QHBoxLayout(actions_container)
        actions_layout.setSpacing(10)

        actions = [
            ("Add Book", SimpleStyles.PRIMARY, self.add_book),
            ("Add Member", SimpleStyles.SUCCESS, self.add_member),
            ("View Loans", SimpleStyles.PRIMARY_LIGHT, self.view_loans),
            ("Refresh", SimpleStyles.ACCENT_LIGHT, self.refresh_stats)
        ]

        for text, color, callback in actions:
            btn = QPushButton(text)
            btn.setFixedHeight(SimpleStyles.BUTTON_HEIGHT)
            btn.setStyleSheet(SimpleStyles.get_button_style(color, SimpleStyles.DARK, SimpleStyles.BLACK, "14px"))
            btn.clicked.connect(callback)
            actions_layout.addWidget(btn)

        actions_layout.addStretch()

        layout.addWidget(header_label)
        layout.addWidget(date_label)
        layout.addLayout(stats_grid)
        layout.addWidget(actions_label)
        layout.addWidget(actions_container)
        layout.addStretch()

    def create_stat_card(self, stat):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {SimpleStyles.WHITE};
                border-radius: 10px;
                border: 1px solid {SimpleStyles.GRAY_LIGHT};
            }}
        """)
        card.setFixedHeight(SimpleStyles.CARD_HEIGHT)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        # Header
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)

        icon_label = QLabel(stat["icon"])
        icon_label.setFont(QFont("Arial", 20))

        title_label = QLabel(stat["title"])
        title_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {SimpleStyles.BLACK};")

        header_layout.addWidget(icon_label)
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        # Value
        self.value_label = QLabel("0")
        self.value_label.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        self.value_label.setStyleSheet(f"color: {stat['color']};")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(header_widget)
        layout.addWidget(self.value_label)

        card.value_label = self.value_label
        return card

    def load_stats(self):
        stats = get_dashboard_stats()

        for stat_key, card in self.stats_widgets.items():
            if stat_key in stats:
                value = stats[stat_key]
                card.value_label.setText(str(value))

    def add_book(self):
        main_window = self.window()
        dialog = AddEditBookDialog(main_window)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_stats()
            if hasattr(main_window, 'catalog'):
                main_window.catalog.load_books()

    def add_member(self):
        main_window = self.window()
        dialog = AddEditMemberDialog(main_window)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_stats()
            if hasattr(main_window, 'members'):
                main_window.members.load_members()

    def view_loans(self):
        main_window = self.window()
        main_window.show_screen('loans')

    def refresh_stats(self):
        self.load_stats()


# ============ LOGIN SCREEN ============
class LoginScreen(QDialog):
    login_success = pyqtSignal(dict)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Library System - Login")
        self.setGeometry(100, 100, 800, 500)
        self.setup_ui()

    def setup_ui(self):
        self.setStyleSheet(f"background-color: {SimpleStyles.GRAY_LIGHTER};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 50, 50, 50)
        layout.setSpacing(30)

        # Logo and Title
        title_container = QWidget()
        title_layout = QVBoxLayout(title_container)
        title_layout.setSpacing(10)

        logo_label = QLabel("📚")
        logo_label.setFont(QFont("Arial", 48))
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel("Library Management System")
        title_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {SimpleStyles.PRIMARY};")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle_label = QLabel("Please sign in to continue")
        subtitle_label.setFont(QFont("Arial", 14))
        subtitle_label.setStyleSheet(f"color: {SimpleStyles.BLACK};")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_layout.addWidget(logo_label)
        title_layout.addWidget(title_label)
        title_layout.addWidget(subtitle_label)

        # Login Form
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        form_layout.setSpacing(20)

        # Username
        username_label = QLabel("Username:")
        username_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        username_label.setStyleSheet(f"color: {SimpleStyles.BLACK};")

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        self.username_input.setText("admin")
        self.username_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {SimpleStyles.WHITE};
                border: 2px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                min-height: {SimpleStyles.INPUT_HEIGHT}px;
                color: {SimpleStyles.BLACK};
            }}
        """)

        # Password
        password_label = QLabel("Password:")
        password_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        password_label.setStyleSheet(f"color: {SimpleStyles.BLACK};")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setText("admin123")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {SimpleStyles.WHITE};
                border: 2px solid {SimpleStyles.GRAY_LIGHT};
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                min-height: {SimpleStyles.INPUT_HEIGHT}px;
                color: {SimpleStyles.BLACK};
            }}
        """)

        # Error Label - Changed text color to black
        self.error_label = QLabel()
        self.error_label.setStyleSheet(f"color: {SimpleStyles.BLACK}; font-weight: bold;")
        self.error_label.setWordWrap(True)
        self.error_label.hide()

        # Login Button
        self.login_btn = QPushButton("Login")
        self.login_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.PRIMARY, SimpleStyles.PRIMARY_DARK, SimpleStyles.BLACK, "14px"
        ))
        self.login_btn.clicked.connect(self.authenticate)

        # Demo Info
        demo_label = QLabel("Demo: admin / admin123")
        demo_label.setFont(QFont("Arial", 11))
        demo_label.setStyleSheet(f"color: {SimpleStyles.BLACK};")
        demo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        form_layout.addWidget(username_label)
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_input)
        form_layout.addWidget(self.error_label)
        form_layout.addWidget(self.login_btn)
        form_layout.addWidget(demo_label)

        layout.addWidget(title_container)
        layout.addWidget(form_container)
        layout.addStretch()

    def authenticate(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        self.error_label.hide()
        self.error_label.clear()

        if not username or not password:
            self.show_error("Please enter both username and password")
            return

        self.login_btn.setEnabled(False)
        self.login_btn.setText("Authenticating...")

        QTimer.singleShot(300, lambda: self.perform_auth(username, password))

    def perform_auth(self, username, password):
        user = authenticate_user(username, password)

        if user:
            self.login_btn.setText("Success!")
            self.login_btn.setStyleSheet(SimpleStyles.get_button_style(
                SimpleStyles.SUCCESS, "#229954", SimpleStyles.BLACK, "14px"
            ))
            QTimer.singleShot(500, lambda: self.on_login_success(user))
        else:
            self.show_error("Invalid username or password")
            self.login_btn.setEnabled(True)
            self.login_btn.setText("Login")
            self.login_btn.setStyleSheet(SimpleStyles.get_button_style(
                SimpleStyles.PRIMARY, SimpleStyles.PRIMARY_DARK, SimpleStyles.BLACK, "14px"
            ))

    def show_error(self, message):
        self.error_label.setText(message)
        self.error_label.show()

    def on_login_success(self, user_data):
        self.login_success.emit(user_data)


# ============ MAIN WINDOW ============
class MainWindow(QMainWindow):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.setup_ui()

    def setup_ui(self):
        self.setWindowTitle(f"Library System - {self.user_data.get('full_name', self.user_data['username'])}")
        self.setGeometry(100, 100, SimpleStyles.WINDOW_WIDTH, SimpleStyles.WINDOW_HEIGHT)
        self.setStyleSheet(f"background-color: {SimpleStyles.GRAY_LIGHTER};")

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header
        self.create_header(main_layout)

        # Content area
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Sidebar
        self.create_sidebar(content_layout)

        # Main content
        self.create_main_content(content_layout)

        main_layout.addWidget(content_widget)

        # Status bar
        self.create_status_bar()

        # Show dashboard
        self.show_dashboard()

    def create_header(self, layout):
        header = QFrame()
        header.setFixedHeight(SimpleStyles.HEADER_HEIGHT)
        header.setStyleSheet(f"""
            QFrame {{
                background-color: {SimpleStyles.PRIMARY};
            }}
        """)

        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 20, 0)

        # Logo and title
        logo_title = QWidget()
        logo_layout = QHBoxLayout(logo_title)
        logo_layout.setContentsMargins(0, 0, 0, 0)

        logo = QLabel("📚")
        logo.setFont(QFont("Arial", 24))
        logo.setStyleSheet("color: white;")

        title = QLabel("Library Management System")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")

        logo_layout.addWidget(logo)
        logo_layout.addWidget(title)
        logo_layout.addStretch()

        # User info
        user_info = QLabel(f"{self.user_data.get('full_name', self.user_data['username'])} ({self.user_data['role']})")
        user_info.setFont(QFont("Arial", 12))
        user_info.setStyleSheet("color: white;")

        # Logout button
        logout_btn = QPushButton("Logout")
        logout_btn.setFixedSize(100, 35)
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setStyleSheet(SimpleStyles.get_button_style(
            SimpleStyles.ACCENT, "#c0392b", SimpleStyles.BLACK, "14px"
        ))
        logout_btn.clicked.connect(self.logout)

        header_layout.addWidget(logo_title)
        header_layout.addStretch()
        header_layout.addWidget(user_info)
        header_layout.addWidget(logout_btn)

        layout.addWidget(header)

    def create_sidebar(self, layout):
        sidebar = QFrame()
        sidebar.setFixedWidth(SimpleStyles.SIDEBAR_WIDTH)
        sidebar.setStyleSheet(f"""
            QFrame {{
                background-color: {SimpleStyles.WHITE};
                border-right: 1px solid {SimpleStyles.GRAY_LIGHT};
            }}
        """)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        sidebar_layout.setSpacing(0)

        # Navigation title
        nav_title = QLabel("Navigation")
        nav_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        nav_title.setStyleSheet(f"""
            color: {SimpleStyles.PRIMARY};
            padding: 15px 20px;
            border-bottom: 1px solid {SimpleStyles.GRAY_LIGHT};
        """)

        # Navigation items
        nav_items = [
            ("🏠 Dashboard", "dashboard"),
            ("📚 Book Catalog", "catalog"),
            ("👥 Members", "members"),
            ("📖 Book Loans", "loans"),
        ]

        self.nav_buttons = {}

        for text, action in nav_items:
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.setFixedHeight(50)
            btn.setStyleSheet(f"""
                QPushButton {{
                    text-align: left;
                    padding-left: 20px;
                    color: {SimpleStyles.BLACK};
                    background-color: transparent;
                    border: none;
                    font-size: 14px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color: {SimpleStyles.GRAY_LIGHTER};
                }}
                QPushButton:checked {{
                    background-color: {SimpleStyles.PRIMARY_LIGHT};
                    color: white;
                    font-weight: bold;
                }}
            """)
            btn.clicked.connect(lambda checked, a=action: self.show_screen(a))
            sidebar_layout.addWidget(btn)
            self.nav_buttons[action] = btn

        sidebar_layout.addStretch()

        # System info
        system_info = QLabel(f"System: v3.0\nUser: {self.user_data['role'].upper()}")
        system_info.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        system_info.setStyleSheet(f"""
            color: {SimpleStyles.BLACK};
            padding: 20px;
            border-top: 1px solid {SimpleStyles.GRAY_LIGHT};
        """)
        system_info.setWordWrap(True)

        sidebar_layout.addWidget(nav_title)
        sidebar_layout.addStretch()
        sidebar_layout.addWidget(system_info)

        layout.addWidget(sidebar)

    def create_main_content(self, layout):
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet(f"""
            QStackedWidget {{
                background-color: {SimpleStyles.GRAY_LIGHTER};
            }}
        """)

        # Create screens
        self.dashboard = DashboardScreen(self.user_data)
        self.catalog = BookCatalogScreen(self.user_data)
        self.members = MembersScreen(self.user_data)
        self.loans = LoansScreen(self.user_data)

        self.content_stack.addWidget(self.dashboard)
        self.content_stack.addWidget(self.catalog)
        self.content_stack.addWidget(self.members)
        self.content_stack.addWidget(self.loans)

        layout.addWidget(self.content_stack)

    def create_status_bar(self):
        status_bar = QStatusBar()
        self.setStatusBar(status_bar)

        status_bar.setStyleSheet(f"""
            QStatusBar {{
                background-color: {SimpleStyles.WHITE};
                color: {SimpleStyles.BLACK};
                border-top: 1px solid {SimpleStyles.GRAY_LIGHT};
                font-weight: bold;
            }}
        """)

        # Status message
        self.status_label = QLabel("Ready")
        self.status_label.setFont(QFont("Arial", 11))
        status_bar.addWidget(self.status_label)

        # Time
        self.time_label = QLabel()
        self.time_label.setFont(QFont("Arial", 11))
        self.time_label.setStyleSheet(f"color: {SimpleStyles.BLACK};")
        status_bar.addPermanentWidget(self.time_label)

        # Update time
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        self.update_time()

    def show_screen(self, screen_name):
        screen_map = {
            'dashboard': 0,
            'catalog': 1,
            'members': 2,
            'loans': 3
        }

        if screen_name in screen_map:
            index = screen_map[screen_name]
            self.content_stack.setCurrentIndex(index)

            # Update button states
            for btn_name, btn in self.nav_buttons.items():
                btn.setChecked(btn_name == screen_name)

            # Update status
            status_messages = {
                'dashboard': 'Viewing dashboard',
                'catalog': 'Managing book catalog',
                'members': 'Managing members',
                'loans': 'Viewing book loans'
            }

            if screen_name in status_messages:
                self.status_label.setText(status_messages[screen_name])

    def show_dashboard(self):
        self.show_screen('dashboard')

    def update_time(self):
        current_time = datetime.now().strftime('%Y-%m-%d %I:%M:%S %p')
        self.time_label.setText(current_time)

    def logout(self):
        reply = QMessageBox.question(
            self, "Logout",
            "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.close()


# ============ APPLICATION ENTRY POINT ============
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Set application font
    font = QFont("Arial", 10)
    app.setFont(font)

    # Create and show login screen
    login_screen = LoginScreen()

    def on_login_success(user_data):
        login_screen.hide()
        main_window = MainWindow(user_data)
        main_window.show()
        main_window.destroyed.connect(app.quit)

    login_screen.login_success.connect(on_login_success)
    login_screen.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()