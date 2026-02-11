# 📚 Library Management System
> **DBMS Mini Project** · Flask + SQLite + HTML/CSS

---

## Project Folder Structure

```
library_management/
│
├── app.py               ← Flask application (all routes & logic)
├── database.py          ← DB connection helper + table creation + seed data
├── schema.sql           ← Standalone SQL schema (for viva / submission)
├── requirements.txt     ← Python dependencies
├── library.db           ← SQLite database (auto-created on first run)
│
├── static/
│   └── style.css        ← Stylesheet (classic library theme)
│
└── templates/
    ├── base.html        ← Base layout (header, nav, flash messages)
    ├── index.html       ← View all books + stats
    ├── add_book.html    ← Add new book form
    ├── edit_book.html   ← Edit/update book form
    ├── issue_book.html  ← Issue a book to a user
    ├── return_book.html ← Return a book + fine preview
    ├── issues.html      ← All issue/return records
    ├── users.html       ← List all registered users
    └── add_user.html    ← Add new user form
```

---

## How to Run the Project

### Step 1 — Install Python
Make sure Python 3.9+ is installed. Download from https://www.python.org

### Step 2 — Open in VS Code
1. Open VS Code
2. File → Open Folder → select `library_management/`
3. Open the integrated terminal: **Ctrl + `**

### Step 3 — Install Flask
```bash
pip install flask
```
Or using the requirements file:
```bash
pip install -r requirements.txt
```

### Step 4 — Run the Application
```bash
python app.py
```

Expected output:
```
✅  Database initialised at: C:\...\library_management\library.db
 * Running on http://127.0.0.1:5000
```

### Step 5 — Open in Browser
Navigate to: **http://127.0.0.1:5000**

> The database (`library.db`) is created automatically with sample data on first run.
> No manual SQL execution is required.

---

## Features Summary

| Feature              | Route                    | Method     |
|---------------------|--------------------------|------------|
| View all books       | `/`                      | GET        |
| Add a book           | `/add_book`              | GET / POST |
| Edit a book          | `/edit_book/<id>`        | GET / POST |
| Delete a book        | `/delete_book/<id>`      | POST       |
| View all issues      | `/issues`                | GET        |
| Issue a book         | `/issue_book`            | GET / POST |
| Return a book        | `/return_book/<id>`      | GET / POST |
| Pay a fine           | `/pay_fine/<id>`         | POST       |
| View all users       | `/users`                 | GET        |
| Add a user           | `/add_user`              | GET / POST |

---

## Database Schema (6 Tables)

### ADMIN
Stores librarian login credentials.

| Column     | Type    | Constraints              |
|------------|---------|--------------------------|
| admin_id   | INTEGER | PK, AUTOINCREMENT        |
| username   | TEXT    | NOT NULL, UNIQUE         |
| password   | TEXT    | NOT NULL                 |
| created_at | TEXT    | NOT NULL, DEFAULT today  |

### CATEGORY
Book categories/genres.

| Column        | Type    | Constraints              |
|---------------|---------|--------------------------|
| category_id   | INTEGER | PK, AUTOINCREMENT        |
| category_name | TEXT    | NOT NULL, UNIQUE         |
| description   | TEXT    |                          |

### USERS
Registered library members (Student or Faculty).

| Column    | Type    | Constraints                          |
|-----------|---------|--------------------------------------|
| user_id   | INTEGER | PK, AUTOINCREMENT                    |
| name      | TEXT    | NOT NULL                             |
| email     | TEXT    | NOT NULL, UNIQUE                     |
| phone     | TEXT    |                                      |
| user_type | TEXT    | NOT NULL, CHECK IN ('Student','Faculty') |
| joined_on | TEXT    | NOT NULL, DEFAULT today              |

### BOOKS
Book inventory with copy tracking.

| Column           | Type    | Constraints                     |
|------------------|---------|---------------------------------|
| book_id          | INTEGER | PK, AUTOINCREMENT               |
| title            | TEXT    | NOT NULL                        |
| author           | TEXT    | NOT NULL                        |
| isbn             | TEXT    | NOT NULL, UNIQUE                |
| category_id      | INTEGER | NOT NULL, FK → CATEGORY         |
| total_copies     | INTEGER | NOT NULL, CHECK >= 1            |
| available_copies | INTEGER | NOT NULL, CHECK >= 0            |
| added_on         | TEXT    | NOT NULL, DEFAULT today         |

### ISSUE
Lending transaction record.

| Column      | Type    | Constraints                         |
|-------------|---------|-------------------------------------|
| issue_id    | INTEGER | PK, AUTOINCREMENT                   |
| user_id     | INTEGER | NOT NULL, FK → USERS                |
| book_id     | INTEGER | NOT NULL, FK → BOOKS                |
| issue_date  | TEXT    | NOT NULL, DEFAULT today             |
| due_date    | TEXT    | NOT NULL                            |
| return_date | TEXT    | (NULL until returned)               |
| status      | TEXT    | NOT NULL, CHECK IN ('Issued','Returned') |

### FINE
Auto-generated when a book is returned late.

| Column      | Type    | Constraints                         |
|-------------|---------|-------------------------------------|
| fine_id     | INTEGER | PK, AUTOINCREMENT                   |
| issue_id    | INTEGER | NOT NULL, UNIQUE, FK → ISSUE        |
| fine_amount | REAL    | NOT NULL, CHECK > 0                 |
| paid_status | TEXT    | NOT NULL, CHECK IN ('Paid','Unpaid') |

---

## ER Diagram (Text Description)

```
ADMIN ──manages──► BOOKS (conceptual, admin handles CRUD)

CATEGORY ──(1:N)──► BOOKS
  One category can contain many books.
  BOOKS.category_id FK → CATEGORY.category_id

USERS ──(1:N)──► ISSUE
  One user can have many issue records.
  ISSUE.user_id FK → USERS.user_id

BOOKS ──(1:N)──► ISSUE
  One book can be issued many times (at different dates).
  ISSUE.book_id FK → BOOKS.book_id

ISSUE ──(1:1)──► FINE
  One issue can produce at most one fine (only if overdue).
  FINE.issue_id FK → ISSUE.issue_id  (UNIQUE constraint)
```

**Entities:** ADMIN, CATEGORY, USERS, BOOKS, ISSUE, FINE
**Relationships:** manages, belongs_to, borrows, generates
**Cardinalities:** 1:N (Category→Books), 1:N (User→Issue), 1:N (Book→Issue), 1:1 (Issue→Fine)

---

## Fine Calculation Logic

```python
overdue_days = (return_date - due_date).days
if overdue_days > 0:
    fine_amount = overdue_days * 5   # ₹5 per day
```

When a book is returned:
1. `ISSUE.return_date` is set and `status` updated to `'Returned'`
2. `BOOKS.available_copies` is incremented by 1
3. If overdue, a row is inserted into `FINE`

---

## Viva Explanation (5–6 Lines)

> This is a Library Management System built using Flask (Python) as the backend and SQLite as the local database. The database has six tables — ADMIN, CATEGORY, USERS, BOOKS, ISSUE, and FINE — connected through foreign key relationships. When a book is issued, its available copy count decreases; when returned, it increases. If the return date exceeds the due date, a fine of ₹5 per overdue day is automatically calculated and recorded in the FINE table. The frontend uses plain HTML forms styled with CSS and communicates with the Flask backend through GET and POST requests. All tables are auto-created on first run using SQLite's `CREATE TABLE IF NOT EXISTS` syntax.

---

## Tech Stack

- **Language:** Python 3.9+
- **Framework:** Flask 2.x
- **Database:** SQLite (file: `library.db`)
- **Frontend:** HTML5 + CSS3 (no external JS frameworks)
- **IDE:** VS Code
- **OS:** Windows / Linux / macOS
