from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)

DATABASE = "library.db"


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create table
def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT,
            status TEXT DEFAULT 'Available'
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# GET - Get all books
@app.route("/api/books", methods=["GET"])
def get_books():

    conn = get_db()

    books = conn.execute(
        "SELECT * FROM books"
    ).fetchall()

    conn.close()

    return jsonify([dict(book) for book in books])


# POST - Add a new book
@app.route("/api/books", methods=["POST"])
def add_book():

    data = request.json

    title = data.get("title")
    author = data.get("author")
    category = data.get("category")

    if not title or not author:
        return jsonify({
            "message": "Title and author are required"
        }), 400

    conn = get_db()

    conn.execute("""
        INSERT INTO books (title, author, category)
        VALUES (?, ?, ?)
    """, (title, author, category))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Book added successfully"
    }), 201


# GET - Search books
@app.route("/api/books/search", methods=["GET"])
def search_books():

    keyword = request.args.get("keyword", "")

    conn = get_db()

    books = conn.execute("""
        SELECT * FROM books
        WHERE title LIKE ?
        OR author LIKE ?
        OR category LIKE ?
    """, (
        "%" + keyword + "%",
        "%" + keyword + "%",
        "%" + keyword + "%"
    )).fetchall()

    conn.close()

    return jsonify([dict(book) for book in books])


# PUT - Issue a book
@app.route("/api/books/<int:book_id>/issue", methods=["PUT"])
def issue_book(book_id):

    conn = get_db()

    book = conn.execute(
        "SELECT * FROM books WHERE id = ?",
        (book_id,)
    ).fetchone()

    if not book:
        conn.close()

        return jsonify({
            "message": "Book not found"
        }), 404

    if book["status"] == "Issued":
        conn.close()

        return jsonify({
            "message": "Book is already issued"
        }), 400

    conn.execute("""
        UPDATE books
        SET status = 'Issued'
        WHERE id = ?
    """, (book_id,))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Book issued successfully"
    })


# PUT - Return a book
@app.route("/api/books/<int:book_id>/return", methods=["PUT"])
def return_book(book_id):

    conn = get_db()

    book = conn.execute(
        "SELECT * FROM books WHERE id = ?",
        (book_id,)
    ).fetchone()

    if not book:
        conn.close()

        return jsonify({
            "message": "Book not found"
        }), 404

    if book["status"] == "Available":
        conn.close()

        return jsonify({
            "message": "Book is already available"
        }), 400

    conn.execute("""
        UPDATE books
        SET status = 'Available'
        WHERE id = ?
    """, (book_id,))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Book returned successfully"
    })


# DELETE - Delete a book
@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):

    conn = get_db()

    conn.execute(
        "DELETE FROM books WHERE id = ?",
        (book_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Book deleted successfully"
    })


if __name__ == "__main__":
    create_table()
    app.run(debug=True)