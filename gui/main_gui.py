import os
import sys
import random
import json
import shutil
import platform
import subprocess


def generate_otp():
    """Return a 6-digit OTP code as string."""
    return str(random.randint(100000, 999999))

from tkinter import (
    Tk, Frame, Canvas, Label, Entry, Button, StringVar, messagebox,
    filedialog, Toplevel, Text, END, LEFT, RIGHT, BOTH, X, Y, DISABLED, NORMAL
)
from tkinter import ttk
from admin_panel import AdminManager, ConfigManager, AdminPanel
from core_modules.authentication.auth_module import create_user_table
#create_user_table()

# Backend imports
from core_modules.authentication.auth_module import (
    register_user,
    login_user,
    get_user_files,
    add_file_record,
    create_user_table,
)
from core_modules.encryption_decryption.encrypt_module import (
    generate_rsa_keys,
    get_user_public_key,
    get_user_private_key,
    encrypt_file,
    decrypt_file,
    verify_file_integrity,
)

from core_modules.integrity_verification.integrity_module import (
    calculate_hash,
    verify_integrity,
)

# Ensure directories exist
os.makedirs("files", exist_ok=True)
os.makedirs("packages", exist_ok=True)
os.makedirs("keys", exist_ok=True)
os.makedirs("database", exist_ok=True)


# ---------- Theme / Colors ----------
class Palette:
    def __init__(self, name, bg, panel, text, accent, accent_dark, header_from, header_to, 
                 panel_shadow, secondary, success, warning, danger, sidebar_bg, input_bg, input_border):
        self.name = name
        self.bg = bg
        self.panel = panel
        self.text = text
        self.accent = accent
        self.accent_dark = accent_dark
        self.header_from = header_from
        self.header_to = header_to
        self.panel_shadow = panel_shadow
        self.secondary = secondary
        self.success = success
        self.warning = warning
        self.danger = danger
        self.sidebar_bg = sidebar_bg
        self.input_bg = input_bg
        self.input_border = input_border


LIGHT = Palette(
    "light",
    bg="#f0f4f8",
    panel="#ffffff",
    text="#1a202c",
    accent="#3182ce",
    accent_dark="#2c5aa0",
    header_from="#4299e1",
    header_to="#3182ce",
    panel_shadow="#cbd5e0",
    secondary="#718096",
    success="#38a169",
    warning="#dd6b20",
    danger="#e53e3e",
    sidebar_bg="#2d3748",
    input_bg="#ffffff",
    input_border="#cbd5e0"
)

DARK = Palette(
    "dark",
    bg="#0f172a",
    panel="#1e293b",
    text="#f1f5f9",
    accent="#38bdf8",
    accent_dark="#0ea5e9",
    header_from="#0c4a6e",
    header_to="#082f49",
    panel_shadow="#020617",
    secondary="#94a3b8",
    success="#34d399",
    warning="#fbbf24",
    danger="#f87171",
    sidebar_bg="#0f172a",
    input_bg="#1e293b",
    input_border="#334155"
)


# ---------- Utility drawing helpers ----------
def round_rect(canvas, x1, y1, x2, y2, r=16, **kwargs):
    """Draw rounded rectangle on a canvas"""
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2 - r,
        x1, y1 + r,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


def draw_gradient(canvas, x0, y0, x1, y1, start_color, end_color, steps=40):
    """Smooth gradient from start_color to end_color"""
    def hex_to_rgb(h):
        return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    
    r1, g1, b1 = hex_to_rgb(start_color)
    r2, g2, b2 = hex_to_rgb(end_color)
    width = max(2, x1 - x0)
    
    for i in range(steps):
        t = i / (steps - 1)
        ri = int(r1 + (r2 - r1) * t)
        gi = int(g1 + (g2 - g1) * t)
        bi = int(b1 + (b2 - b1) * t)
        color = f"#{ri:02x}{gi:02x}{bi:02x}"
        xi0 = x0 + int(i * width / steps)
        xi1 = x0 + int((i + 1) * width / steps)
        canvas.create_rectangle(xi0, y0, xi1, y1, outline="", fill=color)


# ---------- Custom styled widgets ----------
class ModernButton(Button):
    """Enhanced button with hover effects"""
    def __init__(self, parent, text, command, bg_color, hover_color, **kwargs):
        super().__init__(parent, text=text, command=command, bg=bg_color, 
                        fg="white", bd=0, relief="flat", font=("Segoe UI Semibold", 11),
                        padx=20, pady=12, cursor="hand2", **kwargs)
        self.default_bg = bg_color
        self.hover_bg = hover_color
        self.bind("<Enter>", lambda e: self.config(bg=self.hover_bg))
        self.bind("<Leave>", lambda e: self.config(bg=self.default_bg))


class ModernEntry(Entry):
    """Styled entry field"""
    def __init__(self, parent, theme, **kwargs):
        super().__init__(parent, font=("Segoe UI", 11), bd=0, relief="solid",
                        bg=theme.input_bg, fg=theme.text, 
                        highlightthickness=2, highlightcolor=theme.accent,
                        highlightbackground=theme.input_border, **kwargs)
        self.config(insertbackground=theme.text)


def open_file_location(filepath):
    """Open file location in system file explorer"""
    try:
        folder = os.path.dirname(os.path.abspath(filepath))
        if platform.system() == "Windows":
            os.startfile(folder)
        elif platform.system() == "Darwin":  # macOS
            subprocess.call(["open", folder])
        else:  # Linux
            subprocess.call(["xdg-open", folder])
        return True
    except Exception as e:
        return False


def share_files_system(file_paths):
    """Open system share dialog or file location"""
    try:
        # For Windows, open the folder
        if file_paths:
            folder = os.path.dirname(os.path.abspath(file_paths[0]))
            if platform.system() == "Windows":
                os.startfile(folder)
                return True, f"Opened folder: {folder}"
            else:
                return False, "System sharing not available on this platform"
        return False, "No files to share"
    except Exception as e:
        return False, str(e)



# ---------- Main App ----------
class SFSAppGUI:
    def __init__(self, master):
        create_user_table()  # Ensure DB exists
        
        self.master = master
        self.master.title("CryptoVault")
        self.master.geometry("1200x1000")
        self.master.configure(bg=LIGHT.bg)
        self.master.minsize(1000, 640)
        
        
        # Theme state
        self.theme = LIGHT
        
        # User context
        self.current_user = None

        self.is_admin = False  # Track if current user is admin
        self.config_manager = ConfigManager()  # Initialize config manager
        self.admin_manager = AdminManager()  # Initialize admin manager


        self.otp_state = {}  # {username: otp}
        
        # Layout constants
        self.header_h = 70
        self.sidebar_w = 260
        
        # Main container
        self.root_container = Frame(master, bg=self.theme.bg)
        self.root_container.pack(fill=BOTH, expand=True)
        
        # Initialize with login screen (no sidebar)
        self.show_auth_screen()

    def show_otp_screen(self, username, otp):
        """Show OTP input window after password success."""
        otp_win = Toplevel(self.master)
        otp_win.title("Multi-Factor Authentication")
        otp_win.geometry("400x350")
        otp_win.resizable(False, False)
        otp_win.configure(bg=self.theme.bg)
        otp_win.transient(self.master)

        Label(otp_win, text="Enter One-Time Password (OTP)",
            font=("Segoe UI", 16, "bold"),
            bg=self.theme.bg, fg=self.theme.text).pack(pady=(30, 12))

        # Email notification (instead of showing OTP)
        Label(otp_win, text="📧 Check your registered email for the OTP code",
            font=("Segoe UI", 11),
            fg=self.theme.accent, bg=self.theme.bg).pack(pady=(0,15))

        Label(otp_win, text="The code will expire in 5 minutes",
            font=("Segoe UI", 9), fg="gray",
            bg=self.theme.bg).pack(pady=(0,10))

        otp_var = StringVar()
        Entry(otp_win, textvariable=otp_var, font=("Segoe UI", 14),
            justify="center", width=15).pack(pady=(0, 10))

        status_label = Label(otp_win, text="", fg=self.theme.danger, bg=self.theme.bg, font=("Segoe UI", 10))
        status_label.pack()

        def verify_otp():
            entered = otp_var.get().strip()
            real_otp = self.otp_state.get(username)
            if entered == real_otp:
                # Success: finish login process
                pub = get_user_public_key(username)
                priv = get_user_private_key(username)
                self.current_user = {
                    "username": username,
                    "public_key_path": pub,
                    "private_key_path": priv
                }

                # LOG: User login
                from core_modules.audit_logging.audit_logging_module import log_activity
                log_activity(username, "login", {"ip": "local", "session": "gui"}, "success")

                del self.otp_state[username]
                otp_win.destroy()
                self.show_dashboard()
                messagebox.showinfo("Success", "Multi-factor authentication complete!", parent=self.master)
            else:
                status_label.config(text="Invalid OTP! Please try again.")

        Button(otp_win, text="Verify OTP", command=verify_otp,
            font=("Segoe UI Semibold", 11), bg=self.theme.success, fg="white").pack(pady=12)

        Button(otp_win, text="Back to Login", command=otp_win.destroy,
            font=("Segoe UI", 10), bg=self.theme.danger, fg="white").pack()

        

    def open_audit_logs(self):
        """Display audit log history with visualization"""
        import json
        from core_modules.audit_logging.audit_logging_module import get_transfer_history, get_all_logs

        log_win = Toplevel(self.master)
        log_win.title("Audit Logs - Activity History")
        log_win.geometry("1100x700")
        log_win.configure(bg=self.theme.bg)

        # Title
        Label(log_win, text="📋 Activity History (File Transfers)",
              font=("Segoe UI", 14, "bold"), bg=self.theme.bg, fg=self.theme.text).pack(pady=10)

        # Create frame for text widget
        frame = Frame(log_win, bg=self.theme.bg)
        frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # Scrollbar
        scrollbar = ttk.Scrollbar(frame)
        scrollbar.pack(side=RIGHT, fill=Y)

        # Text widget with wrap="word" to prevent cut-off
        text = Text(frame, height=20, width=100, yscrollcommand=scrollbar.set,
                   bg=self.theme.input_bg, fg=self.theme.text, font=("Courier", 9),
                   wrap="word")  # ← KEY FIX: Enable word wrapping
        text.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.config(command=text.yview)

        # Get logs
        transfers = get_transfer_history()
        all_logs = get_all_logs()

        # Display summary
        text.insert(END, "="*100 + "\n")
        text.insert(END, f"AUDIT LOG SUMMARY\n")
        text.insert(END, f"Total Activities: {len(all_logs)}\n")
        text.insert(END, f"File Transfers: {len(transfers)}\n")
        text.insert(END, "="*100 + "\n\n")

        # Display transfer history
        text.insert(END, "FILE TRANSFER HISTORY:\n")
        text.insert(END, "-"*100 + "\n")
        text.insert(END, f"{'Timestamp':<25} {'User':<15} {'Action':<15}\n")
        text.insert(END, "-"*100 + "\n")

        DETAILS_WIDTH = 60  # You can adjust this value as desired

        for log in transfers:
            timestamp = log["timestamp"][:19]
            user = log["username"][:15]
            action = log["action"][:15]
            details = str(log.get("details", {}))
        
            # Truncate details and keep everything on one line
            if len(details) > DETAILS_WIDTH:
                details_display = details[:DETAILS_WIDTH-3] + "..."
            else:
                details_display = details
        
            text.insert(END, f"{timestamp:<25} {user:<15} {action:<15} {details_display}\n")


        text.insert(END, "\n" + "-"*100 + "\n")
        text.insert(END, "FULL ACTIVITY LOG:\n")
        text.insert(END, "-"*100 + "\n")

        # Display all activities
        for log in reversed(all_logs):
            text.insert(END, f"\n[{log['timestamp']}]\n")
            text.insert(END, f"  User: {log['username']}\n")
            text.insert(END, f"  Action: {log['action']}\n")
            text.insert(END, f"  Status: {log['status']}\n")
            text.insert(END, f"  Details: {json.dumps(log['details'], indent=2)}\n")

        text.config(state=DISABLED)

        # Close button
        Button(log_win, text="Close", command=log_win.destroy,
               font=("Segoe UI", 10), bg=self.theme.danger, fg="white").pack(pady=10)

    
    # ---------- Theme Management ----------
    def set_theme(self, palette: Palette):
        """Apply theme to all components"""
        self.theme = palette
        self.master.configure(bg=self.theme.bg)
        # Rebuild current screen
        if self.current_user:
            self.show_dashboard()
        else:
            self.show_auth_screen()
    
    
    def toggle_theme(self):
        """Toggle between light and dark theme"""
        self.set_theme(DARK if self.theme == LIGHT else LIGHT)
    
    
    # ---------- Authentication Screen ----------
    def show_auth_screen(self):
        """Display login/register screen (no sidebar)"""
        # Clear everything
        for widget in self.root_container.winfo_children():
            widget.destroy()
        
        # Create header
        self.create_header(show_theme_toggle=True)
        
        # Create centered auth container
        auth_container = Frame(self.root_container, bg=self.theme.bg)
        auth_container.pack(fill=BOTH, expand=True)
        
        # Login card
        self.create_login_card(auth_container)
    
    
    def create_header(self, show_theme_toggle=True):
        """Create top header with gradient"""
        header_canvas = Canvas(self.root_container, height=self.header_h, bd=0, 
                              highlightthickness=0, bg=self.theme.header_from)
        header_canvas.pack(fill=X, side="top")
        
        w = self.master.winfo_width() or 1200
        h = self.header_h
        
        # Gradient background
        draw_gradient(header_canvas, 0, 0, w, h, self.theme.header_from, 
                     self.theme.header_to, steps=40)
        
        # App title with icon
        header_canvas.create_text(30, h // 2 - 5, anchor="w", 
                                 text="🔒 CryptoVault",
                                 font=("Segoe UI", 22, "bold"), fill="white")
        
        # Subtitle
        header_canvas.create_text(30, h // 2 + 18, anchor="w",
                                 text="Encrypt • Share • Verify",
                                 font=("Segoe UI", 10), fill="#e0e7ff")
        
        # Theme toggle button
        if show_theme_toggle:
            btn_w, btn_h = 130, 36
            x = w - btn_w - 30
            y = (h - btn_h) // 2
            
            # Button background
            round_rect(header_canvas, x, y, x + btn_w, y + btn_h, r=18, 
                      fill="white", outline="")
            
            # Button text
            mode_text = "🌙 Dark" if self.theme == LIGHT else "☀️ Light"
            header_canvas.create_text(x + btn_w // 2, y + btn_h // 2, 
                                     text=mode_text, 
                                     font=("Segoe UI Semibold", 10),
                                     fill=self.theme.header_to)
            
            # Click handler
            btn_rect = header_canvas.create_rectangle(x, y, x + btn_w, y + btn_h,
                                                      outline="", fill="", 
                                                      tags=("theme_btn",))
            header_canvas.tag_bind("theme_btn", "<Button-1>", 
                                  lambda e: self.toggle_theme())
    
    
    def create_login_card(self, parent):
        """Create beautiful login card - FIXED SIZE TO SHOW REGISTER BUTTON"""
        # Center container
        center = Frame(parent, bg=self.theme.bg)
        center.place(relx=0.5, rely=0.5, anchor="center")
        
        # INCREASED card dimensions to show register button
        card_w, card_h = 480, 620  # Increased from 520 to 620
        
        # Canvas for card with shadow
        card_canvas = Canvas(center, width=card_w, height=card_h, 
                            bg=self.theme.bg, highlightthickness=0)
        card_canvas.pack()
        
        # Shadow layer
        round_rect(card_canvas, 8, 12, card_w - 8, card_h - 4, r=24, 
                  fill=self.theme.panel_shadow, outline="")
        
        # Main card
        round_rect(card_canvas, 0, 0, card_w - 16, card_h - 16, r=24, 
                  fill=self.theme.panel, outline="")
        
        # Content frame
        content = Frame(card_canvas, bg=self.theme.panel)
        content.place(relx=0.5, rely=0.5, anchor="center", 
                     width=card_w - 80, height=card_h - 100)
        
        # Welcome text
        Label(content, text="Welcome Back!", bg=self.theme.panel,
              fg=self.theme.text, font=("Segoe UI", 24, "bold")).pack(pady=(20, 5))
        
        Label(content, text="Sign in to access your secure files", 
              bg=self.theme.panel, fg=self.theme.secondary,
              font=("Segoe UI", 11)).pack(pady=(0, 25))
        
        # Username field
        Label(content, text="Username", bg=self.theme.panel, 
              fg=self.theme.text, font=("Segoe UI Semibold", 10), 
              anchor="w").pack(fill=X, pady=(0, 5))
        
        self.username_var = StringVar()
        username_entry = ModernEntry(content, self.theme, 
                                     textvariable=self.username_var)
        username_entry.pack(fill=X, ipady=8, pady=(0, 18))
        
        # Password field
        Label(content, text="Password", bg=self.theme.panel,
              fg=self.theme.text, font=("Segoe UI Semibold", 10),
              anchor="w").pack(fill=X, pady=(0, 5))
        
        self.password_var = StringVar()
        password_entry = ModernEntry(content, self.theme, show="●",
                                     textvariable=self.password_var)
        password_entry.pack(fill=X, ipady=8, pady=(0, 28))
        
        # Login button
        login_btn = ModernButton(content, "🚀 Sign In", self.handle_login,
                                bg_color=self.theme.accent, 
                                hover_color=self.theme.accent_dark)
        login_btn.pack(fill=X, ipady=4, pady=(0, 15))
        
        # Divider
        Frame(content, bg=self.theme.input_border, height=1).pack(fill=X, pady=12)
        
        # Register section - FIXED AND VISIBLE
        Label(content, text="Don't have an account?", 
              bg=self.theme.panel, fg=self.theme.secondary,
              font=("Segoe UI", 10)).pack(pady=(5, 10))
        
        # BIG GREEN REGISTER BUTTON
        reg_btn = ModernButton(content, "✨ Create Account Now",
                              self.show_register_card,
                              bg_color=self.theme.success,
                              hover_color="#059669")
        reg_btn.pack(fill=X, ipady=5)
        
        # Bind enter key to login
        username_entry.bind("<Return>", lambda e: self.handle_login())
        password_entry.bind("<Return>", lambda e: self.handle_login())
    
    def show_register_card(self):
        """Display registration card"""
        # Clear and recreate
        for widget in self.root_container.winfo_children():
            widget.destroy()
        
        self.create_header(show_theme_toggle=True)
        
        auth_container = Frame(self.root_container, bg=self.theme.bg)
        auth_container.pack(fill=BOTH, expand=True)
        
        # Center container
        center = Frame(auth_container, bg=self.theme.bg)
        center.place(relx=0.5, rely=0.5, anchor="center")
        
        card_w, card_h = 500, 750
        
        card_canvas = Canvas(center, width=card_w, height=card_h,
                            bg=self.theme.bg, highlightthickness=0)
        card_canvas.pack()
        
        # Shadow
        round_rect(card_canvas, 8, 12, card_w - 8, card_h - 4, r=24,
                  fill=self.theme.panel_shadow, outline="")
        
        # Card
        round_rect(card_canvas, 0, 0, card_w - 16, card_h - 16, r=24,
                  fill=self.theme.panel, outline="")
        
        content = Frame(card_canvas, bg=self.theme.panel)
        content.place(relx=0.5, rely=0.5, anchor="center",
                     width=card_w - 80, height=card_h - 100)
        
        # Title
        Label(content, text="Create Account", bg=self.theme.panel,
              fg=self.theme.text, font=("Segoe UI", 24, "bold")).pack(pady=(20, 5))
        
        Label(content, text="Join CryptoVault today",
              bg=self.theme.panel, fg=self.theme.secondary,
              font=("Segoe UI", 11)).pack(pady=(0, 30))
        
        # Username
        Label(content, text="Username", bg=self.theme.panel,
              fg=self.theme.text, font=("Segoe UI Semibold", 10),
              anchor="w").pack(fill=X, pady=(0, 5))
        
        self.reg_user_var = StringVar()
        reg_user = ModernEntry(content, self.theme, 
                              textvariable=self.reg_user_var)
        reg_user.pack(fill=X, ipady=8, pady=(0, 20))

        Label(content, text="Email Address", bg=self.theme.panel,
            fg=self.theme.text, font=("Segoe UI Semibold", 10),
            anchor="w").pack(fill=X, pady=(0, 5))
        self.reg_email_var = StringVar()
        reg_email = ModernEntry(content, self.theme,
                            textvariable=self.reg_email_var)
        reg_email.pack(fill=X, ipady=8, pady=(0, 20))
        
        # Password
        Label(content, text="Password", bg=self.theme.panel,
              fg=self.theme.text, font=("Segoe UI Semibold", 10),
              anchor="w").pack(fill=X, pady=(0, 5))
        
        self.reg_pass_var = StringVar()
        reg_pass = ModernEntry(content, self.theme, show="●",
                              textvariable=self.reg_pass_var)
        reg_pass.pack(fill=X, ipady=8, pady=(0, 10))
        
        # Info label
        Label(content, text="🔑 RSA keys will be generated automatically",
              bg=self.theme.panel, fg=self.theme.secondary,
              font=("Segoe UI", 9), wraplength=350).pack(pady=(0, 25))
        
        # Register button
        register_btn = ModernButton(content, "Create Account & Generate Keys",
                                   self.handle_register,
                                   bg_color=self.theme.success,
                                   hover_color="#2f855a")
        register_btn.pack(fill=X, ipady=4, pady=(0, 15))
        
        # Back button
        back_btn = ModernButton(content, "Back to Sign In",
                               self.show_auth_screen,
                               bg_color=self.theme.secondary,
                               hover_color="#4a5568")
        back_btn.pack(fill=X, ipady=4)
        
        # Bind enter
        reg_user.bind("<Return>", lambda e: self.handle_register())
        reg_pass.bind("<Return>", lambda e: self.handle_register())
    
    
    # ---------- Authentication Handlers ----------
    def handle_login(self):
        """Process login"""
        username = self.username_var.get().strip()
        password = self.password_var.get()
        
        if not username or not password:
            messagebox.showerror("Validation Error", 
                               "Please enter both username and password.")
            return
        
        ok, msg = login_user(username, password)
        if not ok:
            messagebox.showerror("Login Failed", msg)
            return
        
        # Check if user is admin
        if self.admin_manager.is_admin(username):
            self.is_admin = True
            print(f"Admin user logged in: {username}")  # Debug message
        else:
            self.is_admin = False

        from core_modules.authentication.email_otp import generate_otp, send_otp_email
        from core_modules.authentication.auth_module import get_user_email

        # After successful password verification
        user_email = get_user_email(username)
        if not user_email:
            messagebox.showerror("Error", "No email set for this user account.")
            return

        otp = generate_otp()
        ok, msg = send_otp_email(user_email, otp, username)
        if not ok:
            messagebox.showerror("Email Error", msg)
            return

        self.otp_state[username] = otp
        self.show_otp_screen(username, None)  # Pass None to not display OTP

    
    def handle_register(self):
        """Process registration"""
        username = self.reg_user_var.get().strip()
        email = self.reg_email_var.get().strip()  # ← ADD THIS
        password = self.reg_pass_var.get()

        if not username or not email or not password:  # ← UPDATE THIS
            messagebox.showerror("Validation Error",
                                "Username, email, and password are required.")
            return

        if len(password) < 6:
            messagebox.showwarning("Weak Password",
                                  "Password should be at least 6 characters.")
            return

        ok, msg = register_user(username, password, email)  # ← ADD email HERE

        if not ok:
            messagebox.showerror("Registration Failed", msg)
            return

        # Generate RSA keys
        ok2, msg2 = generate_rsa_keys(username)
        if not ok2:
            messagebox.showwarning("Partial Success",
                                  f"Account created but key generation failed:\n{msg2}")
        else:
            messagebox.showinfo("Success!",
                               f"Account created successfully!\n{msg2}")

        self.show_auth_screen()

    
    
    def handle_logout(self):
        """Logout user"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.current_user = None
            self.show_auth_screen()
    
    
    # ---------- Dashboard (After Login) ----------
    def show_dashboard(self):
        """Show main dashboard with sidebar"""
        # Clear everything
        for widget in self.root_container.winfo_children():
            widget.destroy()
        
        # Create header
        self.create_dashboard_header()
        
        # Main layout container
        main_layout = Frame(self.root_container, bg=self.theme.bg)
        main_layout.pack(fill=BOTH, expand=True)
        
        # Sidebar
        self.create_sidebar(main_layout)
        
        # Content area
        self.content_frame = Frame(main_layout, bg=self.theme.bg)
        self.content_frame.pack(side=RIGHT, fill=BOTH, expand=True)
        
        # Show welcome dashboard
        self.show_welcome_dashboard()
    
    
    def create_dashboard_header(self):
        """Create dashboard header"""
        header_canvas = Canvas(self.root_container, height=self.header_h,
                              bd=0, highlightthickness=0)
        header_canvas.pack(fill=X, side="top")
        
        w = self.master.winfo_width() or 1200
        h = self.header_h
        
        draw_gradient(header_canvas, 0, 0, w, h, self.theme.header_from,
                     self.theme.header_to, steps=40)
        
        # Title
        header_canvas.create_text(30, h // 2, anchor="w",
                                 text=f"🔒 Welcome, {self.current_user['username']}",
                                 font=("Segoe UI", 18, "bold"), fill="white")
        
        # Theme toggle
        btn_w, btn_h = 130, 36
        x = w - btn_w - 30
        y = (h - btn_h) // 2
        
        round_rect(header_canvas, x, y, x + btn_w, y + btn_h, r=18,
                  fill="white", outline="")
        
        mode_text = "🌙 Dark" if self.theme == LIGHT else "☀️ Light"
        header_canvas.create_text(x + btn_w // 2, y + btn_h // 2,
                                 text=mode_text,
                                 font=("Segoe UI Semibold", 10),
                                 fill=self.theme.header_to)
        
        header_canvas.create_rectangle(x, y, x + btn_w, y + btn_h,
                                       outline="", fill="",
                                       tags=("theme_btn",))
        header_canvas.tag_bind("theme_btn", "<Button-1>",
                              lambda e: self.toggle_theme())
    
    
    def create_sidebar(self, parent):
        """Create sidebar with navigation"""
        sidebar = Frame(parent, width=self.sidebar_w, bg=self.theme.sidebar_bg)
        sidebar.pack(side=LEFT, fill=Y)
        sidebar.pack_propagate(False)
        
        # User info section
        user_section = Frame(sidebar, bg=self.theme.sidebar_bg)
        user_section.pack(fill=X, pady=20, padx=15)
        
        Label(user_section, text="👤", bg=self.theme.sidebar_bg,
              font=("Segoe UI", 32)).pack()
        Label(user_section, text=self.current_user['username'],
              bg=self.theme.sidebar_bg, fg="white",
              font=("Segoe UI Semibold", 13)).pack(pady=(8, 2))
        Label(user_section, text="Logged In", bg=self.theme.sidebar_bg,
              fg="#94a3b8", font=("Segoe UI", 9)).pack()
        
        # Divider
        Frame(sidebar, bg="#475569", height=1).pack(fill=X, pady=15, padx=20)
        
        # Navigation buttons
        nav_items = [
            ("🏠", "Dashboard", self.show_welcome_dashboard, self.theme.accent),
            ("🔐", "Encrypt & Share", self.open_encrypt, "#10b981"),
            ("📥", "Import & Decrypt", self.open_import, "#8b5cf6"),
            ("📁", "My Files", self.open_files, "#f59e0b"),
            ("📊", "Audit Logs", self.open_audit_logs, "#6366f1"),
        ]

        # Add admin panel button ONLY if current user is admin
        if hasattr(self, 'is_admin') and self.is_admin:
            nav_items.append(("🛡️", "Admin Panel", self.open_admin_panel, "#dc2626"))

        # Add logout at the end
        nav_items.append(("🚪", "Logout", self.handle_logout, "#ef4444"))

        # Create buttons
        
        for icon, text, cmd, color in nav_items:
            self.create_sidebar_button(sidebar, icon, text, cmd, color)
    
    
    def create_sidebar_button(self, parent, icon, text, command, color):
        """Create styled sidebar button"""
        btn_frame = Frame(parent, bg=self.theme.sidebar_bg)
        btn_frame.pack(fill=X, padx=12, pady=4)
        
        btn = Button(btn_frame, text=f"{icon}  {text}", anchor="w",
                    command=command, bg=color, fg="white",
                    relief="flat", bd=0, padx=15, pady=12,
                    font=("Segoe UI Semibold", 11), cursor="hand2")
        btn.pack(fill=X)
        
        # Hover effect
        def darken_color(hex_color):
            """Make color slightly darker"""
            rgb = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
            darker = tuple(max(0, c - 30) for c in rgb)
            return f"#{darker[0]:02x}{darker[1]:02x}{darker[2]:02x}"
        
        darker = darken_color(color)
        btn.bind("<Enter>", lambda e: btn.config(bg=darker))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))
    
    
    def show_welcome_dashboard(self):
        """Show welcome dashboard content"""
        self.clear_content()

        # Create main container with proper sizing
        container = Frame(self.content_frame, bg=self.theme.bg)
        container.pack(fill=BOTH, expand=True, padx=30, pady=20)

        # Welcome message
        Label(container, text=f"Welcome back, {self.current_user['username']}!",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI", 28, "bold")).pack(anchor="w", pady=(0, 10))

        Label(container, text="Your CryptoVault dashboard",
              bg=self.theme.bg, fg=self.theme.secondary,
              font=("Segoe UI", 13)).pack(anchor="w", pady=(0, 30))

        # Quick stats cards
        stats_frame = Frame(container, bg=self.theme.bg)
        stats_frame.pack(fill=X, pady=(0, 10))

        # Get user stats
        try:
            files = get_user_files(self.current_user['username'])
            file_count = len(files) if files else 0
        except:
            file_count = 0

        # Stat cards
        self.create_stat_card(stats_frame, "📁", "My Files", file_count, "#3182ce")
        self.create_stat_card(stats_frame, "🔐", "Encrypted", file_count, "#10b981")

        # Quick actions section
        Label(container, text="Quick Actions",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI Semibold", 16)).pack(anchor="w", pady=(10, 10))

        # Actions frame without excessive padding
        actions_frame = Frame(container, bg=self.theme.bg)
        actions_frame.pack(fill=X, expand=False, padx=0, pady=0)

        action_items = [
            ("🔐 Encrypt File", "Secure your files with encryption", 
             self.open_encrypt, self.theme.success),
            ("📥 Import Package", "Decrypt received files",
             self.open_import, "#8b5cf6"),
            ("📁 View Files", "Browse your encrypted files",
             self.open_files, self.theme.warning),
            ("📋 View Audit Logs", "Activity history & file transfers",
             self.open_audit_logs, self.theme.accent),
        ]

        # Create rows for action cards (2 per row)
        row1 = Frame(actions_frame, bg=self.theme.bg)
        row1.pack(fill=X, padx=0, pady=(0, 6))

        row2 = Frame(actions_frame, bg=self.theme.bg)
        row2.pack(fill=X, padx=0, pady=(0, 0))

        # Place first 2 cards in row1, next 2 in row2
        for idx, (title, desc, cmd, color) in enumerate(action_items):
            target_row = row1 if idx < 2 else row2
            self.create_action_card(target_row, title, desc, cmd, color)

    
    
    def create_stat_card(self, parent, icon, title, value, color):
        """Create statistics card"""
        card_frame = Frame(parent, bg=self.theme.bg)
        card_frame.pack(side=LEFT, padx=6, fill=BOTH, expand=True)  # ← padx: 10→6

        card_canvas = Canvas(card_frame, width=140, height=90,  # ← size: 200x120→140x90
                            bg=self.theme.bg, highlightthickness=0)
        card_canvas.pack()

        # Card background
        round_rect(card_canvas, 0, 0, 140, 90, r=16,  # ← coordinates: 140x90
                  fill=self.theme.panel, outline="")


        
        # Content
        card_canvas.create_text(15, 18, anchor="w", text=icon,
                               font=("Segoe UI", 18))  
        card_canvas.create_text(15, 40, anchor="w", text=title,
                               font=("Segoe UI", 9), fill=self.theme.secondary)  
        card_canvas.create_text(15, 65, anchor="w", text=str(value),
                               font=("Segoe UI", 16, "bold"), fill=color)  

    
    
    def create_action_card(self, parent, title, desc, command, color):
        """Create action card button"""
        card_frame = Frame(parent, bg=self.theme.bg)
        card_frame.pack(side=LEFT, padx=5, fill=BOTH, expand=True)  # ← padx: 10→5

        card_canvas = Canvas(card_frame, width=200, height=85,  # ← size: 280x120→200x85
                            bg=self.theme.bg, highlightthickness=0,
                            cursor="hand2")
        card_canvas.pack()

        # Card
        rect_id = round_rect(card_canvas, 0, 0, 200, 85, r=16,  # ← coordinates: 200x85
                            fill=self.theme.panel, outline="")

        
        # Content
        title_id = card_canvas.create_text(15, 22, anchor="w", text=title,
                                          font=("Segoe UI Semibold", 11),  # ← 14→11
                                          fill=color)
        desc_id = card_canvas.create_text(15, 48, anchor="w", text=desc,
                                         font=("Segoe UI", 8),  # ← 10→8
                                         fill=self.theme.secondary,
                                         width=170)  # ← 240→170

        
        # Click handler
        card_canvas.bind("<Button-1>", lambda e: command())
        
        # Hover effect
        def on_enter(e):
            card_canvas.itemconfig(rect_id, fill=self.theme.input_border)
        
        def on_leave(e):
            card_canvas.itemconfig(rect_id, fill=self.theme.panel)
        
        card_canvas.bind("<Enter>", on_enter)
        card_canvas.bind("<Leave>", on_leave)
    
    
    def clear_content(self):
        """Clear content area"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    
    # ---------- Feature Dialogs ----------
    def open_encrypt(self):
        """Open encrypt & share dialog"""
        dlg = Toplevel(self.master)
        dlg.title("Encrypt & Share File")
        dlg.geometry("700x550")
        dlg.transient(self.master)
        dlg.configure(bg=self.theme.bg)

        Label(dlg, text="🔐 Encrypt & Share File",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI", 20, "bold")).pack(pady=20)

        file_frame = Frame(dlg, bg=self.theme.bg)
        file_frame.pack(fill=X, padx=40, pady=10)

        Label(file_frame, text="Select file to encrypt:",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=5)

        file_var = StringVar()
        file_entry = ModernEntry(file_frame, self.theme, textvariable=file_var)
        file_entry.pack(fill=X, ipady=6, pady=(0, 10))

        def browse():
            path = filedialog.askopenfilename(title="Select file to encrypt")
            if path:
                file_var.set(path)

        # Recipients
        rec_frame = Frame(dlg, bg=self.theme.bg)
        rec_frame.pack(fill=X, padx=40, pady=10)

        Label(rec_frame, text="Recipients (comma-separated):",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=5)

        rec_var = StringVar()
        rec_entry = ModernEntry(rec_frame, self.theme, textvariable=rec_var)
        rec_entry.pack(fill=X, ipady=6, pady=(0, 8))

        Label(rec_frame, text="Example: user1, user2, user3",
              bg=self.theme.bg, fg=self.theme.secondary,
              font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 20))


        ModernButton(file_frame, "📂 Browse Files", browse,
                     bg_color=self.theme.accent,
                     hover_color=self.theme.accent_dark).pack(anchor="w", pady=(0, 20))


        def run_encrypt():
            path = file_var.get().strip()
            recs_str = rec_var.get().strip()
        
            if not path or not os.path.exists(path):
                messagebox.showerror("Error", "Please select a valid file!", parent=dlg)
                return
        
            sender = self.current_user["username"]
            
            # If no recipient specified, encrypt for self
            if not recs_str:
                rec = sender
                print(f"No recipient specified. Encrypting for self: {sender}")
            else:
                # Take first recipient
                recs = [r.strip() for r in recs_str.split(",") if r.strip()]
                rec = recs[0] if recs else sender
        
            try:
                # Encrypt file
                print(f"\n>>> STEP 1: Encrypting file for {rec}...")
        
                ok, res = encrypt_file(path, rec, sender)

                if not ok:
                    messagebox.showerror("Encryption Failed", res, parent=dlg)
                    return

                # Get the paths (no key file anymore)
                enc_path = res["encrypted_path"]
                enc_filename = res["encrypted_filename"]
                file_hash = res["file_hash"]

        
                print(f"✅ Encrypted: {enc_path}")
                print(f"✅ File exists: {os.path.exists(enc_path)}")
        
                # Add file record to database
                print(f"\n>>> STEP 2: Adding file record to database...")
                try:
                    ok_db, msg_db = add_file_record(
                        sender,
                        os.path.basename(path),
                        file_hash,
                        enc_filename,
                        shared_with=rec 
                    )
        
                    if ok_db:
                        print(f"    ✅ {msg_db}")
                    else:
                        print(f"    ⚠️ Warning: {msg_db}")
        
                except Exception as db_err:
                    print(f"    ⚠️ Database error: {db_err}")
                    import traceback
                    traceback.print_exc()
        
                # Audit log
                try:
                    from core_modules.audit_logging.audit_logging_module import log_activity
                    log_activity(sender, "encrypt", {
                        "file": os.path.basename(path),
                        "encrypted_file": enc_filename,
                        "recipient": rec
                    }, "success")

                except Exception as log_err:
                    print(f"    ⚠️ Audit log error: {log_err}")
        
                # Close dialog
                dlg.destroy()
        
                # Show success dialog
                print(f"\n>>> Opening success dialog...")
                self.show_encryption_success_dialog(enc_path, enc_filename, rec)
        
            except Exception as e:
                print(f"ERROR: {e}")
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", str(e), parent=dlg)



        ModernButton(dlg, "🔐 Encrypt & Share", run_encrypt,
                    bg_color=self.theme.success, hover_color="#059669").pack(pady=30, padx=40, fill=X, ipady=10)


    def show_encryption_success_dialog(self, enc_path, enc_filename, recipient):
        """Show success dialog with Download button"""
        print(f"SUCCESS DIALOG CALLED")

        success_dlg = Toplevel(self.master)
        success_dlg.title("✅ Encryption Successful!")
        success_dlg.geometry("650x500")
        success_dlg.configure(bg=self.theme.bg)
        success_dlg.transient(self.master)

        Label(success_dlg, text="✅ File Encrypted Successfully!",
              bg=self.theme.bg, fg=self.theme.success,
              font=("Segoe UI", 24, "bold")).pack(pady=30)

        info_frame = Frame(success_dlg, bg=self.theme.panel)
        info_frame.pack(fill=X, padx=40, pady=20)

        Label(info_frame, text="📦 Encrypted File:",
              bg=self.theme.panel, fg=self.theme.text,
              font=("Segoe UI Semibold", 14)).pack(pady=10)

        Label(info_frame, text=f"🔐 {enc_filename}",
              bg=self.theme.panel, fg=self.theme.text,
              font=("Segoe UI", 11)).pack(pady=5)

        Label(info_frame, text=f"👤 Assigned to: {recipient}",
              bg=self.theme.panel, fg=self.theme.text,
              font=("Segoe UI", 11)).pack(pady=5)

        Label(info_frame, text="💡 Only this user can decrypt it using their private key.",
              bg=self.theme.panel, fg=self.theme.warning,
              font=("Segoe UI", 10)).pack(pady=15)

        btn_frame = Frame(success_dlg, bg=self.theme.bg)
        btn_frame.pack(fill=X, padx=40, pady=20)

        # Download button
        def download_files():
            dest = filedialog.askdirectory(title="Save Location")
            if dest:
                try:
                    shutil.copy2(enc_path, os.path.join(dest, enc_filename))
                    messagebox.showinfo("Done", f"Encrypted file saved to:\n{dest}", parent=success_dlg)
                except Exception as e:
                    messagebox.showerror("Error", str(e), parent=success_dlg)

        ModernButton(btn_frame, "📥 Download File", download_files,
                     bg_color="#10b981", hover_color="#059669").pack(fill=X, ipady=10, pady=5)

        # Done button
        ModernButton(btn_frame, "✅ Done", success_dlg.destroy,
                     bg_color=self.theme.secondary, hover_color="#4a5568").pack(fill=X, ipady=10, pady=5)


    
    def open_import(self):
        """Import & decrypt encrypted file (no key file, uses RSA private key)"""
        dlg = Toplevel(self.master)
        dlg.title("Import & Decrypt Files")
        dlg.geometry("700x700")
        dlg.transient(self.master)
        dlg.configure(bg=self.theme.bg)

        Label(dlg, text="📥 Import & Decrypt Files",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI", 20, "bold")).pack(pady=20)

        Label(dlg, text="Select the encrypted file (.enc) assigned to you.",
              bg=self.theme.bg, fg=self.theme.secondary,
              font=("Segoe UI", 11)).pack(pady=10)

        # Encrypted file selection
        enc_frame = Frame(dlg, bg=self.theme.bg)
        enc_frame.pack(fill=X, padx=40, pady=10)

        Label(enc_frame, text="1️ Select Encrypted File (.enc):",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=5)

        enc_var = StringVar()
        ModernEntry(enc_frame, self.theme, textvariable=enc_var).pack(fill=X, ipady=6, pady=(0, 10))

        def browse_enc():
            # Optional: start from this user's inbox folder
            inbox_folder = os.path.join("inbox", self.current_user["username"])
            initialdir = inbox_folder if os.path.exists(inbox_folder) else "."
            path = filedialog.askopenfilename(
                title="Select Encrypted File",
                initialdir=initialdir,
                filetypes=[("Encrypted files", "*.enc"), ("All files", "*.*")]
            )
            if path:
                enc_var.set(path)

        ModernButton(enc_frame, "📂 Browse Encrypted File", browse_enc,
                     bg_color=self.theme.accent, hover_color=self.theme.accent_dark).pack(anchor="w")

        # Output filename
        output_frame = Frame(dlg, bg=self.theme.bg)
        output_frame.pack(fill=X, padx=40, pady=10)

        Label(output_frame, text="2️ Output Filename (optional):",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI Semibold", 11)).pack(anchor="w", pady=5)

        output_var = StringVar()
        ModernEntry(output_frame, self.theme, textvariable=output_var).pack(fill=X, ipady=6)

        Label(output_frame, text="Leave empty to use original filename",
              bg=self.theme.bg, fg=self.theme.secondary,
              font=("Segoe UI", 9)).pack(anchor="w", pady=5)

        # Decrypt button
        def run_decrypt():
            enc_path = enc_var.get().strip()
            output_name = output_var.get().strip() or None

            # Validation
            if not enc_path or not os.path.exists(enc_path):
                messagebox.showerror("Error", "Please select a valid encrypted file!", parent=dlg)
                return

            try:
                print(f"\n>>> Starting decryption...")
                print(f"    Encrypted file: {enc_path}")

                ok, result = decrypt_file(
                    enc_path,
                    self.current_user["username"],
                    output_filename=output_name
                )

                if not ok:
                    messagebox.showerror("Decryption Failed", result, parent=dlg)
                    return

                # Get decrypted file info
                output_path = result.get("output_path")
                decrypted_hash = result.get("file_hash")
                metadata = result.get("metadata")

                print(f"    ✅ Decryption successful!")
                print(f"    Output: {output_path}")

                print(f"\n>>> Adding to audit log...")
                try:
                    from core_modules.audit_logging.audit_logging_module import log_activity
                    log_activity(
                        self.current_user["username"],
                        "decrypt",
                        {
                            "file": os.path.basename(enc_path),
                            "output": os.path.basename(output_path),
                            "hash": decrypted_hash[:32] if decrypted_hash else "N/A"
                        },
                        "success"
                    )
                    print(f"    ✅ Audit log created!")
                except Exception as log_err:
                    print(f"    ⚠️ Audit log error: {log_err}")

                # Close dialog
                dlg.destroy()

                # Show success message
                messagebox.showinfo(
                    "Decryption Successful!",
                    f"✅ File decrypted successfully!\n\n"
                    f"📄 Saved to: {output_path}\n\n"
                    f"🔐 Hash: {decrypted_hash[:32]}...\n\n"
                    f"Sender: {metadata.get('sender', 'Unknown')}"
                )

                # Open folder with decrypted file
                if messagebox.askyesno("Open Folder?", "Do you want to open the folder with your decrypted file?"):
                    folder = os.path.dirname(os.path.abspath(output_path))
                    if platform.system() == "Windows":
                        os.startfile(folder)
                    elif platform.system() == "Darwin":
                        subprocess.call(["open", folder])
                    else:
                        subprocess.call(["xdg-open", folder])

            except Exception as e:
                print(f"❌ Decryption error: {e}")
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", f"Decryption failed:\n{str(e)}", parent=dlg)

        ModernButton(dlg, "🔓 Decrypt File", run_decrypt,
                     bg_color=self.theme.success, hover_color="#059669").pack(pady=20, padx=40, fill=X, ipady=10)

    
    def open_files(self):
        """Show user files"""
        files = get_user_files(self.current_user["username"])
        
        dlg = Toplevel(self.master)
        dlg.title("My Files")
        dlg.geometry("900x500")
        dlg.transient(self.master)
        dlg.configure(bg=self.theme.bg)
        
        Label(dlg, text="📁 My Files",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI", 20, "bold")).pack(pady=20)
        
        # Text widget with scrollbar
        text_frame = Frame(dlg, bg=self.theme.bg)
        text_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(text_frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        txt = Text(text_frame, wrap="none", font=("Consolas", 10),
                  bg=self.theme.panel, fg=self.theme.text,
                  yscrollcommand=scrollbar.set)
        txt.pack(fill=BOTH, expand=True)
        scrollbar.config(command=txt.yview)
        
        if not files:
            txt.insert(END, "No files recorded yet.\n")
        else:
            # Updated to work without timestamp (only 4 columns now)
            txt.insert(END, f"{'File Name':<35} {'Hash':<20} {'Encrypted':<35} {'Shared With':<15}\n")
            txt.insert(END, "="*105 + "\n")
            for row in files:
                txt.insert(END, f"{row[0]:<35} {row[1][:16]+'...':<20} {row[2]:<35} {row[3] or 'N/A':<15}\n")
        
        txt.config(state=DISABLED)

    
    
    def open_logs(self):
        """Show audit logs"""
        dlg = Toplevel(self.master)
        dlg.title("Audit Logs")
        dlg.geometry("900x500")
        dlg.transient(self.master)
        dlg.configure(bg=self.theme.bg)
        
        Label(dlg, text="📊 Audit Logs",
              bg=self.theme.bg, fg=self.theme.text,
              font=("Segoe UI", 20, "bold")).pack(pady=20)
        
        text_frame = Frame(dlg, bg=self.theme.bg)
        text_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        txt = Text(text_frame, wrap="word", font=("Segoe UI", 10),
                  bg=self.theme.panel, fg=self.theme.text)
        txt.pack(fill=BOTH, expand=True)
        
        txt.insert(END, "📝 Audit logging feature\n\n")
        txt.insert(END, "This feature would log:\n")
        txt.insert(END, "• File encryption events\n")
        txt.insert(END, "• File decryption events\n")
        txt.insert(END, "• Login/logout activities\n")
        txt.insert(END, "• File sharing events\n\n")
        txt.insert(END, "Implementation: Add logging calls in your core modules.\n")
        
        txt.config(state=DISABLED)

    def open_admin_panel(self):
        """Open admin management panel (admin only)"""
        # Double-check admin status
        if not self.is_admin:
            messagebox.showerror("Access Denied", 
                            "⛔ This feature is only available to administrators!")
            return

         # Create and show admin panel
        admin_panel = AdminPanel(self.master, self.theme, 
                                self.config_manager, self.admin_manager)
        admin_panel.show_admin_panel()



# ---------- Launch Application ----------
def main():
    root = Tk()
    app = SFSAppGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()