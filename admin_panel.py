import os
import json
import sqlite3
from tkinter import (
    Toplevel, Frame, Label, Button, Entry, Text, StringVar, OptionMenu, messagebox,
    filedialog, LEFT, RIGHT, BOTH, X, Y, END, ttk
)
from core_modules.authentication.auth_module import generate_salt, hash_password


# ConfigManager handles reading/writing to config.json
def get_default_config():
    return {
        "paths": {
            "keys_folder": "keys/",
            "files_folder": "files/",
            "packages_folder": "packages/",
            "logs_folder": "logs/",
            "database_path": "database/sfs.db"
        },
        "security": {
            "mfa_enabled": True,
            "password_hash_type": "SHA-256",
            "max_file_size_mb": 10,
            "min_password_length": 8
        },
        "appearance": {
            "default_theme": "light",
            "window_width": 1200,
            "window_height": 900
        }
    }


class ConfigManager:
    def __init__(self, path="config.json"):
        self.path = path
        if not os.path.exists(self.path):
            self.config = get_default_config()
            self.save_config()
        else:
            with open(self.path, "r") as f:
                self.config = json.load(f)

    def get(self, section, key):
        return self.config.get(section, {}).get(key)

    def set(self, section, key, value):
        self.config[section][key] = value

    def save_config(self):
        with open(self.path, "w") as f:
            json.dump(self.config, f, indent=4)

    def reset_defaults(self):
        self.config = get_default_config()
        self.save_config()


class AdminManager:
    def __init__(self, db_path="database/sfs.db"):
        self.db_path = db_path
    
    def is_admin(self, username):
        return username.lower() == "admin"
    
    def get_all_users(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("SELECT username, email, created_at FROM users")
        users = c.fetchall()
        conn.close()
        return users
    
    def delete_user(self, username):
        if username.lower() == "admin":
            return False, "Cannot delete primary admin user!"
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("DELETE FROM users WHERE username=?", (username,))
        conn.commit()
        deleted = c.rowcount > 0
        conn.close()
        return (deleted, "User deleted." if deleted else "User not found.")
    
    def reset_password(self, username, new_pass_hash, new_salt):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("UPDATE users SET password_hash=?, salt=? WHERE username=?", 
                  (new_pass_hash, new_salt, username))
        conn.commit()
        updated = c.rowcount > 0
        conn.close()
        return (updated, "Password reset successfully!" if updated else "User not found.")


class AdminPanel:
    def __init__(self, root, theme, config_manager, admin_manager):
        self.root = root
        self.theme = theme
        self.config = config_manager
        self.admin = admin_manager
        self.window = None
    
    def show_admin_panel(self):
        if self.window is not None and self.window.winfo_exists():
            self.window.lift()
            return
        self.window = win = Toplevel(self.root)
        win.title("🛡️ Admin Panel - Management Interface")
        win.geometry("750x600")
        win.configure(bg=self.theme.bg)
        win.resizable(False, False)
        
        # Tabs
        notebook = ttk.Notebook(win)
        notebook.pack(fill=BOTH, expand=True, padx=15, pady=15)
        notebook.add(self.create_user_tab(notebook), text="👥 User Management")

    def create_user_tab(self, parent):
        f = Frame(parent, bg=self.theme.panel)
        users_tbl = Text(f, width=58, height=18)
        users_tbl.pack(pady=8)
        
        def refresh_users():
            users = self.admin.get_all_users()
            users_tbl.config(state="normal")
            users_tbl.delete(1.0, END)
            users_tbl.insert(END, f"{'Username':<20}{'Email':<24}{'Created':<24}\n")
            users_tbl.insert(END, "-"*65 + "\n")
            for u in users:
                max_len = 33
                email_show = u[1][:max_len] + ("..." if len(u[1]) > max_len else "")
                users_tbl.insert(END, f"{u[0]:<20}{u[1]:<24}{u[2]:<24}\n")
            users_tbl.config(state="disabled")
        
        refresh_users()
        Button(f, text="🔄 Refresh Users", command=refresh_users).pack(pady=5)
        
        # Delete / Reset
        del_var = StringVar()
        Entry(f, textvariable=del_var, width=18).pack(side=LEFT, padx=6, pady=4)
        Button(f, text="🗑️ Delete User", command=lambda: self.try_del_user(del_var.get(), refresh_users)).pack(side=LEFT, padx=6)
        Button(f, text="🔑 Reset Pass", command=lambda: self.try_reset_pass(del_var.get())).pack(side=LEFT, padx=6)
        return f
    
    def try_del_user(self, user, refresh_cb):
        if not user:
            messagebox.showwarning("No User", "Enter username to delete.")
            return
        ok, msg = self.admin.delete_user(user)
        if ok:
            refresh_cb()
            messagebox.showinfo("User Deleted", msg)
        else:
            messagebox.showerror("Failed", msg)
    
    def try_reset_pass(self, user):
        if not user:
            messagebox.showwarning("No User", "Enter username to reset.")
            return
        np = simple_input("New Password:")
        if not np:
            return
        
        # Generate salt and hash (proper indentation!)
        salt = generate_salt()
        phash = hash_password(np, salt)
        
        ok, msg = self.admin.reset_password(user, phash, salt)
        messagebox.showinfo("Result", msg)


def simple_input(prompt):
    from tkinter.simpledialog import askstring
    return askstring("Input", prompt)
