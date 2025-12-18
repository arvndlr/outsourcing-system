from auth import AuthWindow
from gui import OutsourcingApp
from db import DatabaseManager


def main():
    # Initialize database
    db = DatabaseManager()

    # Show authentication window
    auth_window = AuthWindow(db)
    user = auth_window.run()

    # Destroy the auth window after login attempt
    auth_window.root.destroy()

    if user:
        user_id, username, role = user
        # Launch main app with user info
        app = OutsourcingApp(db, user_id, username, role)
        app.protocol("WM_DELETE_WINDOW", app.on_closing)
        app.mainloop()
    else:
        # Authentication was cancelled or failed
        db.close()


if __name__ == "__main__":
    main()
