import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib

# Database setup and helper functions
def init_db():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT CHECK(role IN ('admin', 'user')) NOT NULL
        )
    ''')

    # Create books table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            genre TEXT,
            year INTEGER
        )
    ''')

    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(stored_password, provided_password):
    return stored_password == hash_password(provided_password)

class LibraryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Library Management System")
        self.geometry("600x400")
        self.resizable(True, True)

        # Green border
        self.configure(highlightbackground="green", highlightthickness=5, bg="lightgray")

        # Initialize database
        init_db()


        #canvas colour
        container = ttk.Frame(self, style="Custom.TFrame")
        for F in (LoginFrame, RegisterFrame, AdminDashboard, UserDashboard, AddBookFrame, ViewBooksFrame, UpdateBookFrame):
            frame = F(parent=container, controller=self)
        canvas = tk.Canvas(print, bg="lightblue")


        # Apply button styles
        style = ttk.Style()
        style.configure("TButton", font=("Arial", 12), padding=5)
        style.map("TButton", background=[("active", "#bde0b8")])

        # Apply frame background style
        style.configure("Custom.TFrame", background="lightblue")

        # Container for frames
        container = ttk.Frame(self, style="Custom.TFrame")
        container.pack(side="top", fill="both", expand=True, padx=10, pady=10)

        # Dictionary to hold different frames
        self.frames = {}
        for F in (LoginFrame, RegisterFrame, AdminDashboard, UserDashboard, AddBookFrame, ViewBooksFrame, UpdateBookFrame):
            frame = F(parent=container, controller=self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(LoginFrame)

    def show_frame(self, cont):
        frame = self.frames[cont]
        frame.tkraise()

    def get_frame(self, cont):
        return self.frames[cont]

class LoginFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        ttk.Label(self, text="Login", font=("Arial", 20)).pack(pady=20)

        # Username
        ttk.Label(self, text="Username:").pack(pady=5)
        self.username_entry = ttk.Entry(self)
        self.username_entry.pack(pady=5)

        # Password
        ttk.Label(self, text="Password:").pack(pady=5)
        self.password_entry = ttk.Entry(self, show="*")
        self.password_entry.pack(pady=5)

        # Login Button
        ttk.Button(self, text="Login", command=self.login).pack(pady=10)

        # Register Redirect
        ttk.Button(self, text="Register", command=lambda: controller.show_frame(RegisterFrame)).pack(pady=5)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password.")
            return

        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute("SELECT password, role FROM users WHERE username = ?", (username,))
        result = cursor.fetchone()
        conn.close()

        if result and verify_password(result[0], password):
            role = result[1]
            if role == "admin":
                self.controller.show_frame(AdminDashboard)
                self.controller.get_frame(AdminDashboard).refresh_books()
            else:
                self.controller.show_frame(UserDashboard)
                self.controller.get_frame(UserDashboard).refresh_books()
        else:
            messagebox.showerror("Error", "Invalid username or password.")

class RegisterFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        ttk.Label(self, text="Register", font=("Arial", 20)).pack(pady=20)

        # Username
        ttk.Label(self, text="Username:").pack(pady=5)
        self.username_entry = ttk.Entry(self)
        self.username_entry.pack(pady=5)

        # Password
        ttk.Label(self, text="Password:").pack(pady=5)
        self.password_entry = ttk.Entry(self, show="*")
        self.password_entry.pack(pady=5)

        # Role
        ttk.Label(self, text="Role:").pack(pady=5)
        self.role_var = tk.StringVar()
        self.role_combobox = ttk.Combobox(self, textvariable=self.role_var, state="readonly")
        self.role_combobox['values'] = ("admin", "user")
        self.role_combobox.current(1)  # Default to 'user'
        self.role_combobox.pack(pady=5)

        # Register Button
        ttk.Button(self, text="Register", command=self.register).pack(pady=10)

        # Login Redirect
        ttk.Button(self, text="Back to Login", command=lambda: controller.show_frame(LoginFrame)).pack(pady=5)

    def register(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        role = self.role_var.get()

        if not username or not password or not role:
            messagebox.showerror("Error", "All fields are required.")
            return

        hashed_password = hash_password(password)

        try:
            conn = sqlite3.connect("library.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", 
                           (username, hashed_password, role))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Registration successful.")
            self.controller.show_frame(LoginFrame)
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists.")

class AdminDashboard(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        ttk.Label(self, text="Admin Dashboard", font=("Arial", 20)).pack(pady=20)

        # CRUD Buttons
        ttk.Button(self, text="Add Book", command=lambda: controller.show_frame(AddBookFrame)).pack(pady=10)
        ttk.Button(self, text="View Books", command=lambda: controller.show_frame(ViewBooksFrame)).pack(pady=10)

        # Logout Button
        ttk.Button(self, text="Logout", command=self.logout).pack(pady=20)

    def logout(self):
        self.controller.show_frame(LoginFrame)

    def refresh_books(self):
        view_frame = self.controller.get_frame(ViewBooksFrame)
        view_frame.populate_treeview()

class UserDashboard(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        ttk.Label(self, text="User Dashboard", font=("Arial", 20)).pack(pady=20)

        # View Books Button
        ttk.Button(self, text="View Books", command=lambda: controller.show_frame(ViewBooksFrame)).pack(pady=10)

        # Logout Button
        ttk.Button(self, text="Logout", command=self.logout).pack(pady=20)

    def logout(self):
        self.controller.show_frame(LoginFrame)

    def refresh_books(self):
        view_frame = self.controller.get_frame(ViewBooksFrame)
        view_frame.populate_treeview()
class AddBookFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        ttk.Label(self, text="Add Book", font=("Arial", 20)).pack(pady=20)
        ttk.Label(self, text="Title:").pack(pady=5)
        self.title_entry = ttk.Entry(self)
        self.title_entry.pack(pady=5)
        ttk.Label(self, text="Author:").pack(pady=5)
        self.author_entry = ttk.Entry(self)
        self.author_entry.pack(pady=5)
        ttk.Label(self, text="Genre:").pack(pady=5)
        self.genre_entry = ttk.Entry(self)
        self.genre_entry.pack(pady=5)
        ttk.Label(self, text="Year:").pack(pady=5)
        self.year_entry = ttk.Entry(self)
        self.year_entry.pack(pady=5)
        ttk.Button(self, text="Add", command=self.add_book).pack(pady=10)
        ttk.Button(self, text="Back", command=lambda: controller.show_frame(AdminDashboard)).pack(pady=10)

    def add_book(self):
        title = self.title_entry.get()
        author = self.author_entry.get()
        genre = self.genre_entry.get()
        year = self.year_entry.get()

        if not title or not author:
            messagebox.showerror("Error", "Title and Author are required.")
            return

        try:
            conn = sqlite3.connect("library.db")
            cursor = conn.cursor()
            cursor.execute("INSERT INTO books (title, author, genre, year) VALUES (?, ?, ?, ?)",
                           (title, author, genre, year))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Book added successfully.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

class ViewBooksFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        ttk.Label(self, text="View Books", font=("Arial", 20)).pack(pady=20)

        self.tree = ttk.Treeview(self, columns=("ID", "Title", "Author", "Genre", "Year"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Title", text="Title")
        self.tree.heading("Author", text="Author")
        self.tree.heading("Genre", text="Genre")
        self.tree.heading("Year", text="Year")
        self.tree.pack(fill="both", expand=True, pady=20)

        ttk.Button(self, text="Back", command=lambda: controller.show_frame(AdminDashboard)).pack(pady=10)
    def populate_treeview(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books")
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)
class UpdateBookFrame(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.selected_book_id = None

        ttk.Label(self, text="Update Book", font=("Arial", 20)).pack(pady=20)

        # Treeview to select a book
        self.tree = ttk.Treeview(self, columns=("ID", "Title", "Author", "Genre", "Year"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Title", text="Title")
        self.tree.heading("Author", text="Author")
        self.tree.heading("Genre", text="Genre")
        self.tree.heading("Year", text="Year")
        self.tree.pack(fill="both", expand=True, pady=10)

        self.tree.bind("<Double-1>", self.select_book)

        # Form to update book details
        ttk.Label(self, text="Title:").pack(pady=5)
        self.title_entry = ttk.Entry(self)
        self.title_entry.pack(pady=5)

        ttk.Label(self, text="Author:").pack(pady=5)
        self.author_entry = ttk.Entry(self)
        self.author_entry.pack(pady=5)

        ttk.Label(self, text="Genre:").pack(pady=5)
        self.genre_entry = ttk.Entry(self)
        self.genre_entry.pack(pady=5)

        ttk.Label(self, text="Year:").pack(pady=5)
        self.year_entry = ttk.Entry(self)
        self.year_entry.pack(pady=5)

        ttk.Button(self, text="Update", command=self.update_book).pack(pady=10)
        ttk.Button(self, text="Back", command=lambda: controller.show_frame(AdminDashboard)).pack(pady=10)

    def populate_treeview(self):
        # Populate treeview with books
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books")
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)

    def select_book(self, event):
        # Select a book to update
        item = self.tree.selection()[0]
        values = self.tree.item(item, "values")
        self.selected_book_id = values[0]

        # Pre-fill form with selected book's details
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, values[1])

        self.author_entry.delete(0, tk.END)
        self.author_entry.insert(0, values[2])

        self.genre_entry.delete(0, tk.END)
        self.genre_entry.insert(0, values[3])

        self.year_entry.delete(0, tk.END)
        self.year_entry.insert(0, values[4])

    def update_book(self):
        # Update selected book details
        if not self.selected_book_id:
            messagebox.showerror("Error", "No book selected for updating.")
            return

        title = self.title_entry.get()
        author = self.author_entry.get()
        genre = self.genre_entry.get()
        year = self.year_entry.get()

        if not title or not author:
            messagebox.showerror("Error", "Title and Author are required.")
            return

        try:
            conn = sqlite3.connect("library.db")
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE books SET title = ?, author = ?, genre = ?, year = ? WHERE id = ?",
                (title, author, genre, year, self.selected_book_id)
            )
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Book updated successfully.")
            self.populate_treeview()
            self.selected_book_id = None
        except Exception as e:
            messagebox.showerror("Error", str(e))



# Add the remaining frames (AddBookFrame, ViewBooksFrame, UpdateBookFrame) based on earlier sections to complete the application.

if __name__ == "__main__":
    app = LibraryApp()
    app.mainloop()
