import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "library.db")


def get_db_connection():
    """Return a SQLite connection with Row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they do not exist and seed initial data."""
    conn = get_db_connection()
    cur  = conn.cursor()

    # ── ADMIN ────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ADMIN (
            admin_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT    NOT NULL UNIQUE,
            password   TEXT    NOT NULL,
            created_at TEXT    NOT NULL DEFAULT (date('now'))
        )
    """)

    # ── CATEGORY ─────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS CATEGORY (
            category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT    NOT NULL UNIQUE,
            description   TEXT
        )
    """)

    # ── USERS ────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS USERS (
            user_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT    NOT NULL,
            email      TEXT    NOT NULL UNIQUE,
            phone      TEXT,
            user_type  TEXT    NOT NULL DEFAULT 'Student'
                       CHECK(user_type IN ('Student', 'Faculty')),
            joined_on  TEXT    NOT NULL DEFAULT (date('now'))
        )
    """)

    # ── BOOKS ────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS BOOKS (
            book_id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title            TEXT    NOT NULL,
            author           TEXT    NOT NULL,
            isbn             TEXT    NOT NULL UNIQUE,
            category_id      INTEGER NOT NULL,
            total_copies     INTEGER NOT NULL DEFAULT 1 CHECK(total_copies     >= 1),
            available_copies INTEGER NOT NULL DEFAULT 1 CHECK(available_copies >= 0),
            added_on         TEXT    NOT NULL DEFAULT (date('now')),
            FOREIGN KEY (category_id) REFERENCES CATEGORY(category_id)
                ON DELETE RESTRICT ON UPDATE CASCADE
        )
    """)

    # ── ISSUE ────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ISSUE (
            issue_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            book_id     INTEGER NOT NULL,
            issue_date  TEXT    NOT NULL DEFAULT (date('now')),
            due_date    TEXT    NOT NULL,
            return_date TEXT,
            status      TEXT    NOT NULL DEFAULT 'Issued'
                        CHECK(status IN ('Issued', 'Returned')),
            FOREIGN KEY (user_id) REFERENCES USERS(user_id)
                ON DELETE RESTRICT ON UPDATE CASCADE,
            FOREIGN KEY (book_id) REFERENCES BOOKS(book_id)
                ON DELETE RESTRICT ON UPDATE CASCADE
        )
    """)

    # ── FINE ─────────────────────────────────────────────────
    cur.execute("""
        CREATE TABLE IF NOT EXISTS FINE (
            fine_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_id    INTEGER NOT NULL UNIQUE,
            fine_amount REAL    NOT NULL CHECK(fine_amount > 0),
            paid_status TEXT    NOT NULL DEFAULT 'Unpaid'
                        CHECK(paid_status IN ('Paid', 'Unpaid')),
            FOREIGN KEY (issue_id) REFERENCES ISSUE(issue_id)
                ON DELETE CASCADE ON UPDATE CASCADE
        )
    """)

    conn.commit()

    # ── Seed Data ────────────────────────────────────────────
    # Categories
    categories = [
        ("Computer Science",   "Programming, algorithms, databases"),
        ("Mathematics",        "Calculus, algebra, statistics"),
        ("Physics",            "Classical and modern physics"),
        ("Literature",         "Fiction, poetry, drama"),
        ("History",            "World and regional history"),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO CATEGORY (category_name, description) VALUES (?, ?)",
        categories
    )

    # Admin
    cur.execute(
        "INSERT OR IGNORE INTO ADMIN (username, password) VALUES (?, ?)",
        ("admin", "admin123")
    )

    # Sample users
    users = [
        ("Alice Johnson",  "alice@college.edu",   "9876543210", "Student"),
        ("Bob Smith",      "bob@college.edu",     "9876543211", "Faculty"),
        ("Carol Williams", "carol@college.edu",   "9876543212", "Student"),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO USERS (name, email, phone, user_type) VALUES (?,?,?,?)",
        users
    )

    # Sample books
    cur.execute("SELECT category_id FROM CATEGORY WHERE category_name='Computer Science'")
    row = cur.fetchone()
    if row:
        cs_id = row[0]
        books = [
            ("Introduction to Algorithms", "Cormen et al.",  "978-0262033848", cs_id, 3, 3),
            ("Clean Code",                 "Robert Martin",  "978-0132350884", cs_id, 2, 2),
            ("Database System Concepts",   "Silberschatz",   "978-0078022159", cs_id, 4, 4),
        ]
        cur.executemany(
            """INSERT OR IGNORE INTO BOOKS
               (title, author, isbn, category_id, total_copies, available_copies)
               VALUES (?,?,?,?,?,?)""",
            books
        )

    conn.commit()
    conn.close()
    print("✅  Database initialised at:", DB_PATH)
