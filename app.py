from flask import Flask, render_template, request, redirect, url_for, flash
from database import init_db, get_db_connection
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = "library_secret_key_2024"

# Initialize DB on startup
init_db()

# ─────────────────────────────────────────
#  HOME – View All Books
# ─────────────────────────────────────────
@app.route("/")
def index():
    conn = get_db_connection()
    books = conn.execute("""
        SELECT b.book_id, b.title, b.author, b.isbn,
               b.total_copies, b.available_copies,
               c.category_name
        FROM BOOKS b
        JOIN CATEGORY c ON b.category_id = c.category_id
        ORDER BY b.title
    """).fetchall()
    conn.close()
    return render_template("index.html", books=books)


# ─────────────────────────────────────────
#  ADD BOOK
# ─────────────────────────────────────────
@app.route("/add_book", methods=["GET", "POST"])
def add_book():
    conn = get_db_connection()
    categories = conn.execute("SELECT * FROM CATEGORY").fetchall()

    if request.method == "POST":
        title     = request.form["title"].strip()
        author    = request.form["author"].strip()
        isbn      = request.form["isbn"].strip()
        cat_id    = request.form["category_id"]
        copies    = int(request.form["total_copies"])

        if not title or not author or not isbn:
            flash("Title, Author, and ISBN are required.", "error")
        else:
            try:
                conn.execute("""
                    INSERT INTO BOOKS (title, author, isbn, category_id, total_copies, available_copies)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (title, author, isbn, cat_id, copies, copies))
                conn.commit()
                flash(f'Book "{title}" added successfully!', "success")
                conn.close()
                return redirect(url_for("index"))
            except Exception as e:
                flash(f"Error: {e}", "error")

    conn.close()
    return render_template("add_book.html", categories=categories)


# ─────────────────────────────────────────
#  EDIT BOOK
# ─────────────────────────────────────────
@app.route("/edit_book/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    conn = get_db_connection()
    book       = conn.execute("SELECT * FROM BOOKS WHERE book_id = ?", (book_id,)).fetchone()
    categories = conn.execute("SELECT * FROM CATEGORY").fetchall()

    if not book:
        flash("Book not found.", "error")
        conn.close()
        return redirect(url_for("index"))

    if request.method == "POST":
        title   = request.form["title"].strip()
        author  = request.form["author"].strip()
        isbn    = request.form["isbn"].strip()
        cat_id  = request.form["category_id"]
        copies  = int(request.form["total_copies"])
        avail   = int(request.form["available_copies"])

        if avail > copies:
            flash("Available copies cannot exceed total copies.", "error")
        else:
            conn.execute("""
                UPDATE BOOKS
                SET title=?, author=?, isbn=?, category_id=?,
                    total_copies=?, available_copies=?
                WHERE book_id=?
            """, (title, author, isbn, cat_id, copies, avail, book_id))
            conn.commit()
            flash(f'Book "{title}" updated successfully!', "success")
            conn.close()
            return redirect(url_for("index"))

    conn.close()
    return render_template("edit_book.html", book=book, categories=categories)


# ─────────────────────────────────────────
#  DELETE BOOK
# ─────────────────────────────────────────
@app.route("/delete_book/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    conn = get_db_connection()
    book = conn.execute("SELECT title FROM BOOKS WHERE book_id = ?", (book_id,)).fetchone()
    if book:
        conn.execute("DELETE FROM BOOKS WHERE book_id = ?", (book_id,))
        conn.commit()
        flash(f'Book "{book["title"]}" deleted.', "success")
    else:
        flash("Book not found.", "error")
    conn.close()
    return redirect(url_for("index"))


# ─────────────────────────────────────────
#  ISSUE BOOK
# ─────────────────────────────────────────
@app.route("/issue_book", methods=["GET", "POST"])
def issue_book():
    conn = get_db_connection()
    books = conn.execute(
        "SELECT book_id, title, author FROM BOOKS WHERE available_copies > 0 ORDER BY title"
    ).fetchall()
    users = conn.execute(
        "SELECT user_id, name, email FROM USERS ORDER BY name"
    ).fetchall()

    if request.method == "POST":
        user_id  = request.form["user_id"]
        book_id  = request.form["book_id"]
        due_date = request.form["due_date"]

        issue_date = date.today().isoformat()

        # Check availability
        book = conn.execute(
            "SELECT available_copies, title FROM BOOKS WHERE book_id = ?", (book_id,)
        ).fetchone()

        if not book or book["available_copies"] < 1:
            flash("This book is not available for issue.", "error")
        else:
            conn.execute("""
                INSERT INTO ISSUE (user_id, book_id, issue_date, due_date, status)
                VALUES (?, ?, ?, ?, 'Issued')
            """, (user_id, book_id, issue_date, due_date))
            conn.execute(
                "UPDATE BOOKS SET available_copies = available_copies - 1 WHERE book_id = ?",
                (book_id,)
            )
            conn.commit()
            flash(f'Book "{book["title"]}" issued successfully!', "success")
            conn.close()
            return redirect(url_for("view_issues"))

    conn.close()
    return render_template("issue_book.html", books=books, users=users, today=date.today().isoformat())


# ─────────────────────────────────────────
#  VIEW ISSUED BOOKS
# ─────────────────────────────────────────
@app.route("/issues")
def view_issues():
    conn = get_db_connection()
    issues = conn.execute("""
        SELECT i.issue_id, u.name AS user_name, b.title AS book_title,
               i.issue_date, i.due_date, i.return_date, i.status,
               f.fine_amount, f.paid_status
        FROM ISSUE i
        JOIN USERS u  ON i.user_id  = u.user_id
        JOIN BOOKS b  ON i.book_id  = b.book_id
        LEFT JOIN FINE f ON i.issue_id = f.issue_id
        ORDER BY i.issue_date DESC
    """).fetchall()
    conn.close()
    return render_template("issues.html", issues=issues, today=date.today().isoformat())


# ─────────────────────────────────────────
#  RETURN BOOK
# ─────────────────────────────────────────
@app.route("/return_book/<int:issue_id>", methods=["GET", "POST"])
def return_book(issue_id):
    conn = get_db_connection()
    issue = conn.execute("""
        SELECT i.*, u.name AS user_name, b.title AS book_title, b.book_id
        FROM ISSUE i
        JOIN USERS u ON i.user_id = u.user_id
        JOIN BOOKS b ON i.book_id = b.book_id
        WHERE i.issue_id = ?
    """, (issue_id,)).fetchone()

    if not issue:
        flash("Issue record not found.", "error")
        conn.close()
        return redirect(url_for("view_issues"))

    if request.method == "POST":
        return_date = request.form["return_date"]
        due_date    = issue["due_date"]
        fine_amount = 0.0

        # Fine calculation: ₹5 per day after due date
        due_dt    = datetime.strptime(due_date, "%Y-%m-%d").date()
        ret_dt    = datetime.strptime(return_date, "%Y-%m-%d").date()
        overdue_days = (ret_dt - due_dt).days
        if overdue_days > 0:
            fine_amount = overdue_days * 5.0

        conn.execute("""
            UPDATE ISSUE SET return_date=?, status='Returned'
            WHERE issue_id=?
        """, (return_date, issue_id))

        conn.execute("""
            UPDATE BOOKS SET available_copies = available_copies + 1
            WHERE book_id = ?
        """, (issue["book_id"],))

        if fine_amount > 0:
            conn.execute("""
                INSERT OR REPLACE INTO FINE (issue_id, fine_amount, paid_status)
                VALUES (?, ?, 'Unpaid')
            """, (issue_id, fine_amount))

        conn.commit()

        if fine_amount > 0:
            flash(
                f'Book returned. Fine of ₹{fine_amount:.2f} imposed for {overdue_days} overdue day(s).',
                "warning"
            )
        else:
            flash("Book returned successfully. No fine.", "success")

        conn.close()
        return redirect(url_for("view_issues"))

    conn.close()
    return render_template("return_book.html", issue=issue, today=date.today().isoformat())


# ─────────────────────────────────────────
#  PAY FINE
# ─────────────────────────────────────────
@app.route("/pay_fine/<int:issue_id>", methods=["POST"])
def pay_fine(issue_id):
    conn = get_db_connection()
    conn.execute("UPDATE FINE SET paid_status='Paid' WHERE issue_id=?", (issue_id,))
    conn.commit()
    conn.close()
    flash("Fine marked as paid.", "success")
    return redirect(url_for("view_issues"))


# ─────────────────────────────────────────
#  USERS
# ─────────────────────────────────────────
@app.route("/users")
def view_users():
    conn = get_db_connection()
    users = conn.execute("SELECT * FROM USERS ORDER BY name").fetchall()
    conn.close()
    return render_template("users.html", users=users)


@app.route("/add_user", methods=["GET", "POST"])
def add_user():
    if request.method == "POST":
        name      = request.form["name"].strip()
        email     = request.form["email"].strip()
        phone     = request.form["phone"].strip()
        user_type = request.form["user_type"]

        if not name or not email:
            flash("Name and Email are required.", "error")
        else:
            conn = get_db_connection()
            try:
                conn.execute("""
                    INSERT INTO USERS (name, email, phone, user_type)
                    VALUES (?, ?, ?, ?)
                """, (name, email, phone, user_type))
                conn.commit()
                flash(f"User '{name}' added successfully!", "success")
                conn.close()
                return redirect(url_for("view_users"))
            except Exception as e:
                flash(f"Error: {e}", "error")
                conn.close()

    return render_template("add_user.html")


if __name__ == "__main__":
    app.run(debug=True)
