# App.py - SIMPLIFIED VERSION
from main_window import main
from database import test_database_connection

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("🚀 Starting Library Management System...")
    print("=" * 50 + "\n")

    try:
        # First test the database connection
        print("🔍 Testing database connection...")
        if not test_database_connection():
            print("\n⚠️  Database issues detected. Trying to continue anyway...\n")

        # Start the application
        print("\n" + "=" * 50)
        print("🎯 Starting application...")
        print("=" * 50 + "\n")

        main()

    except Exception as e:
        print(f"❌ Application error: {e}")
        import traceback

        traceback.print_exc()
        input("\nPress Enter to exit...")