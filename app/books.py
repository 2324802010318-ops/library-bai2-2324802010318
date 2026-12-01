from flask import Blueprint, render_template, request, redirect, url_for, session
from .db import get_db

bp = Blueprint("books", __name__)

@bp.route("/", methods=["GET", "POST"])
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    conn = get_db()
    cur = conn.cursor()
    if request.method == "POST":
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        if title and author:
            cur.execute("INSERT INTO books (user_id, title, author) VALUES (%s, %s, %s)",
                        (session["user_id"], title, author))
            conn.commit()
    cur.execute("SELECT * FROM books WHERE user_id = %s ORDER BY id DESC", (session["user_id"],))
    rows = cur.fetchall()
    cur.close(); conn.close()
    return render_template("index.html", books=rows)

@bp.route("/edit/<int:book_id>", methods=["POST"])
def edit(book_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE books SET title = %s, author = %s, status = %s WHERE id = %s AND user_id = %s",
                (request.form["title"].strip(), request.form["author"].strip(),
                 request.form["status"], book_id, session["user_id"]))
    conn.commit()
    cur.close(); conn.close()
    return redirect(url_for("books.index"))

@bp.route("/delete/<int:book_id>", methods=["POST"])
def delete(book_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM books WHERE id = %s AND user_id = %s", (book_id, session["user_id"]))
    conn.commit()
    cur.close(); conn.close()
    return redirect(url_for("books.index"))
