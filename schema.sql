-- ============================================================
--  LIBRARY MANAGEMENT SYSTEM — SQL Schema
--  Database: SQLite    Engine: Flask (Python)
-- ============================================================

PRAGMA foreign_keys = ON;

-- ── 1. ADMIN ─────────────────────────────────────────────────
--    Stores librarian / administrator credentials.
CREATE TABLE IF NOT EXISTS ADMIN (
    admin_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    username   TEXT    NOT NULL UNIQUE,
    password   TEXT    NOT NULL,
    created_at TEXT    NOT NULL DEFAULT (date('now'))
);

-- ── 2. CATEGORY ──────────────────────────────────────────────
--    Book categories / genres (Computer Science, Maths, etc.)
CREATE TABLE IF NOT EXISTS CATEGORY (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT    NOT NULL UNIQUE,
    description   TEXT
);

-- ── 3. USERS ─────────────────────────────────────────────────
--    Library members — students or faculty.
CREATE TABLE IF NOT EXISTS USERS (
    user_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL,
    email      TEXT    NOT NULL UNIQUE,
    phone      TEXT,
    user_type  TEXT    NOT NULL DEFAULT 'Student'
               CHECK(user_type IN ('Student', 'Faculty')),
    joined_on  TEXT    NOT NULL DEFAULT (date('now'))
);

-- ── 4. BOOKS ─────────────────────────────────────────────────
--    Physical book inventory managed by the Admin.
--    FK: category_id → CATEGORY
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
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- ── 5. ISSUE ─────────────────────────────────────────────────
--    Records each lending transaction.
--    FK: user_id → USERS, book_id → BOOKS
CREATE TABLE IF NOT EXISTS ISSUE (
    issue_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    book_id     INTEGER NOT NULL,
    issue_date  TEXT    NOT NULL DEFAULT (date('now')),
    due_date    TEXT    NOT NULL,
    return_date TEXT,                          -- NULL until returned
    status      TEXT    NOT NULL DEFAULT 'Issued'
                CHECK(status IN ('Issued', 'Returned')),
    FOREIGN KEY (user_id) REFERENCES USERS(user_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (book_id) REFERENCES BOOKS(book_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- ── 6. FINE ──────────────────────────────────────────────────
--    One fine per late-return issue (1:1 with ISSUE).
--    Fine = ₹5 × overdue_days.
CREATE TABLE IF NOT EXISTS FINE (
    fine_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    issue_id    INTEGER NOT NULL UNIQUE,       -- 1:1 with ISSUE
    fine_amount REAL    NOT NULL CHECK(fine_amount > 0),
    paid_status TEXT    NOT NULL DEFAULT 'Unpaid'
                CHECK(paid_status IN ('Paid', 'Unpaid')),
    FOREIGN KEY (issue_id) REFERENCES ISSUE(issue_id)
        ON DELETE CASCADE ON UPDATE CASCADE
);


-- ============================================================
-- END OF SCHEMA
-- ============================================================
