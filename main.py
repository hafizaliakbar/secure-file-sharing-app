# main.py — Launch Secure File Sharing Application

import os
import sys
from tkinter import Tk

# Ensure imports work from project root
sys.path.append(os.path.dirname(__file__))

# Import GUI
from gui.main_gui import SFSAppGUI

# Import DB setup
from core_modules.authentication.auth_module import create_user_table


def main():
    """Initialize and launch the Secure File Sharing application"""

    # Ensure all required directories exist
    required_folders = ["packages", "files", "keys", "database"]
    project_root = os.path.dirname(__file__)

    for folder in required_folders:
        folder_path = os.path.join(project_root, folder)
        os.makedirs(folder_path, exist_ok=True)
        print(f"✓ Ensured folder exists: {folder}/")

    # Create database tables AFTER folders exist
    create_user_table()

    # Initialize Tkinter root window
    root = Tk()

    # Create application instance
    app = SFSAppGUI(root)

    # Start the GUI event loop
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")