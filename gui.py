import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from auth import setup_master_password, verify_master_password, is_first_run, wipe_all_data, update_master_password
from vault import add_entry, search_vault, change_vault_password

class VaultKeeperApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("VaultKeeper")
        self.root.geometry("550x450")

        # Apply modern theme
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background="#2b2b2b", foreground="#ffffff", fieldbackground="#3c3c3c")
        style.configure("TLabel", background="#2b2b2b", foreground="#ffffff")
        style.configure("TButton", background="#3c3c3c", foreground="#ffffff",
                        borderwidth=1, focusthickness=0, relief="flat")
        style.map("TButton", background=[("active", "#505050")])
        style.configure("TEntry", fieldbackground="#3c3c3c", foreground="#ffffff", insertcolor="#ffffff")
        style.configure("TFrame", background="#2b2b2b")
        style.configure("Treeview", background="#3c3c3c", foreground="white",
                        fieldbackground="#3c3c3c", rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#2b2b2b", foreground="white")
        style.map("Treeview", background=[("selected", "#0078d4")])

        # Make the menu bar prettier (only works with some themes)
        style.configure("TMenubutton", font=("Segoe UI", 10))

        self.password = None
        self.show_pw = tk.BooleanVar(value=False)
        self.status_text = tk.StringVar(value="Ready")

        # Permanent status bar and signature
        self.signature = ttk.Label(self.root, text="Coded by Moein Samadi",
                                   font=("Segoe UI", 8), foreground="gray")
        self.signature.pack(side=tk.BOTTOM, pady=5)

        self.status_bar = ttk.Label(self.root, textvariable=self.status_text,
                                    relief=tk.SUNKEN, anchor=tk.W, padding=(5, 2))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        self.show_login()

    def show_login(self):
        # Destroy only the content (not status bar and signature)
        for widget in self.root.winfo_children():
            if widget not in (self.status_bar, self.signature):
                widget.destroy()

        frame = ttk.Frame(self.root, padding=40)
        frame.pack(expand=True, fill=tk.BOTH)

        if is_first_run():
            ttk.Label(frame, text="First Run - Create Master Password",
                      font=("Segoe UI", 14)).pack(pady=(0, 20))
            self.pw_entry = ttk.Entry(frame, show="*", width=35)
            self.pw_entry.pack(pady=5)
            ttk.Checkbutton(frame, text="Show password", variable=self.show_pw,
                            command=lambda: self.pw_entry.config(
                                show="" if self.show_pw.get() else "*")).pack(pady=5)
            ttk.Button(frame, text="Set Master Password",
                       command=self.setup_password).pack(pady=15)
        else:
            ttk.Label(frame, text="Enter Master Password",
                      font=("Segoe UI", 14)).pack(pady=(0, 20))
            self.pw_entry = ttk.Entry(frame, show="*", width=35)
            self.pw_entry.pack(pady=5)
            ttk.Checkbutton(frame, text="Show password", variable=self.show_pw,
                            command=lambda: self.pw_entry.config(
                                show="" if self.show_pw.get() else "*")).pack(pady=5)
            ttk.Button(frame, text="Login", command=self.login).pack(pady=15)

    def setup_password(self):
        pw = self.pw_entry.get()
        if len(pw) < 4:
            messagebox.showerror("Error", "Password too short (min 4 characters)")
            return
        setup_master_password(pw)
        self.password = pw
        self.status_text.set("Master password set")
        self.show_dashboard()

    def login(self):
        pw = self.pw_entry.get()
        if verify_master_password(pw):
            self.password = pw
            self.status_text.set("Login successful")
            self.show_dashboard()
        else:
            messagebox.showerror("Error", "Wrong password")

    def show_dashboard(self):
        # Destroy only the content
        for widget in self.root.winfo_children():
            if widget not in (self.status_bar, self.signature):
                widget.destroy()

        # Menu bar
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Add Entry", command=self.add_entry_window)
        file_menu.add_command(label="Search", command=self.search_window)
        file_menu.add_separator()
        file_menu.add_command(label="Change Master Password", command=self.change_password)
        file_menu.add_command(label="Reset Vault", command=self.reset_vault)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Main content
        frame = ttk.Frame(self.root, padding=30)
        frame.pack(expand=True, fill=tk.BOTH)

        ttk.Label(frame, text="🔐 Welcome to VaultKeeper",
                  font=("Segoe UI", 16, "bold")).pack(pady=(0, 10))
        ttk.Label(frame, text="Use the File menu to manage your data.",
                  font=("Segoe UI", 10)).pack()

        self.status_text.set("Dashboard ready")

    def add_entry_window(self):
        top = tk.Toplevel(self.root)
        top.title("Add New Entry")
        top.geometry("400x300")

        frame = ttk.Frame(top, padding=20)
        frame.pack(expand=True, fill=tk.BOTH)

        ttk.Label(frame, text="Category").pack()
        cat_entry = ttk.Entry(frame, width=40)
        cat_entry.pack(pady=5)
        ttk.Label(frame, text="Key").pack()
        key_entry = ttk.Entry(frame, width=40)
        key_entry.pack(pady=5)
        ttk.Label(frame, text="Value").pack()
        val_entry = ttk.Entry(frame, width=40)
        val_entry.pack(pady=5)

        def save():
            cat = cat_entry.get()
            key = key_entry.get()
            val = val_entry.get()
            if cat and key and val:
                add_entry(self.password, cat, key, val)
                messagebox.showinfo("Success", "Entry added")
                self.status_text.set("Entry added successfully")
                top.destroy()
            else:
                messagebox.showerror("Error", "All fields required")

        ttk.Button(frame, text="Save", command=save).pack(pady=15)

    def search_window(self):
        query = simpledialog.askstring("Search Vault", "Enter search term:")
        if query:
            results = search_vault(self.password, query)
            self.show_results(query, results)
            self.status_text.set("Search completed")

    def show_results(self, query, results):
        top = tk.Toplevel(self.root)
        top.title(f"Search: {query}")
        top.geometry("650x400")

        frame = ttk.Frame(top, padding=10)
        frame.pack(expand=True, fill=tk.BOTH)

        if not results:
            ttk.Label(frame, text="No matches found.", font=("Segoe UI", 11)).pack(pady=20)
            return

        columns = ("Category", "Key", "Value")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        tree.heading("Category", text="Category")
        tree.heading("Key", text="Key")
        tree.heading("Value", text="Value")
        tree.column("Category", width=120)
        tree.column("Key", width=120)
        tree.column("Value", width=300)

        for cat, entries in results.items():
            for key, val in entries.items():
                tree.insert("", tk.END, values=(cat, key, str(val)))

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def change_password(self):
        old_pw = simpledialog.askstring("Verify Identity", "Enter current master password:", show="*")
        if not old_pw or not verify_master_password(old_pw):
            messagebox.showerror("Error", "Current password incorrect.")
            return
        new_pw = simpledialog.askstring("New Password", "Enter new master password:", show="*")
        if not new_pw:
            return
        confirm = simpledialog.askstring("Confirm", "Confirm new master password:", show="*")
        if new_pw != confirm:
            messagebox.showerror("Error", "Passwords do not match.")
            return
        if len(new_pw) < 4:
            messagebox.showerror("Error", "Password too short (min 4 characters).")
            return
        try:
            change_vault_password(old_pw, new_pw)
            update_master_password(new_pw)
            self.password = new_pw
            messagebox.showinfo("Success", "Master password changed.")
            self.status_text.set("Master password changed")
        except Exception as e:
            messagebox.showerror("Error", f"Password change failed: {e}")

    def reset_vault(self):
        if not messagebox.askyesno("⚠️ Confirm Reset",
                                   "Permanently delete all data?\nYou will need to create a new master password."):
            return
        if not messagebox.askyesno("Final Warning", "Data cannot be recovered. Proceed?"):
            return
        try:
            wipe_all_data()
            self.password = None
            self.status_text.set("Vault has been wiped clean")
            messagebox.showinfo("Reset", "Vault wiped. Starting fresh.")
            self.show_login()
        except Exception as e:
            messagebox.showerror("Error", f"Reset failed: {e}")

    def logout(self):
        self.password = None
        self.status_text.set("Logged out")
        self.show_login()

    def run(self):
        self.root.mainloop()