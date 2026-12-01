from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from .db import get_db

bp = Blueprint("books", __name__)

SAMPLE_BOOKS = [
    ("IT-001", "Điện toán đám mây căn bản", "Nguyễn Văn A", "Công nghệ thông tin", 2024, "Còn trong kho"),
    ("IT-002", "Ảo hóa và VMware ESXi 8", "Lê Bá Anh Tuấn", "Công nghệ thông tin", 2025, "Còn trong kho"),
    ("IT-003", "Quản trị mạng Linux Ubuntu Server", "Trần Minh B", "Hệ điều hành & Mạng", 2024, "Đang mượn"),
    ("IT-004", "Lập trình Web với Python Flask", "Phạm Hoàng C", "Lập trình", 2023, "Còn trong kho"),
    ("IT-005", "Cơ sở dữ liệu PostgreSQL thực chiến", "Đỗ Thị D", "Cơ sở dữ liệu", 2024, "Còn trong kho"),
    ("IT-006", "Bảo mật hệ thống và Tường lửa", "Vũ Quốc E", "An toàn thông tin", 2025, "Đang mượn"),
    ("IT-007", "Cấu trúc dữ liệu và Giải thuật", "Trịnh Văn F", "Khoa học máy tính", 2022, "Còn trong kho"),
    ("IT-008", "Mạng máy tính nâng cao", "Hoàng Thị G", "Hệ điều hành & Mạng", 2023, "Còn trong kho"),
    ("IT-009", "Docker và Kubernetes cho người mới", "Bùi Văn H", "Công nghệ thông tin", 2025, "Còn trong kho"),
    ("IT-010", "Kiến trúc Microservices", "Ngô Thanh I", "Công nghệ thông tin", 2024, "Đang mượn"),
    ("KT-011", "Kinh tế vi mô hiện đại", "Phan Văn K", "Kinh tế", 2021, "Còn trong kho"),
    ("KT-012", "Quản trị dự án phần mềm Agile", "Đặng Thị L", "Quản trị", 2024, "Còn trong kho"),
    ("VH-013", "Nhà giả kim", "Paulo Coelho", "Văn học", 2020, "Còn trong kho"),
    ("VH-014", "Đắc nhân tâm", "Dale Carnegie", "Kỹ năng sống", 2019, "Đang mượn"),
    ("VH-015", "Tuổi trẻ đáng giá bao nhiêu", "Rosie Nguyễn", "Kỹ năng sống", 2021, "Còn trong kho"),
    ("KH-016", "Lược sử thời gian", "Stephen Hawking", "Khoa học tự nhiên", 2018, "Còn trong kho"),
    ("KH-017", "Sapiens: Lược sử loài người", "Yuval Noah Harari", "Lịch sử - Xã hội", 2022, "Đang mượn"),
    ("NN-018", "English Grammar in Use", "Raymond Murphy", "Ngoại ngữ", 2021, "Còn trong kho"),
    ("AI-019", "Trí tuệ nhân tạo và Học sâu", "Lý Minh M", "Trí tuệ nhân tạo", 2025, "Còn trong kho"),
    ("AI-020", "Xử lý ngôn ngữ tự nhiên với Python", "Tô Văn N", "Trí tuệ nhân tạo", 2025, "Còn trong kho"),
]

@bp.route("/", methods=["GET", "POST"])
def index():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    conn = get_db()
    cur = conn.cursor()
    if request.method == "POST":
        code = request.form.get("code", "").strip()
        title = request.form["title"].strip()
        author = request.form["author"].strip()
        category = request.form.get("category", "Công nghệ thông tin").strip()
        pub_year = int(request.form.get("pub_year") or 2024)
        if title and author:
            cur.execute("""
                INSERT INTO books (user_id, code, title, author, category, pub_year)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (session["user_id"], code, title, author, category, pub_year))
            conn.commit()
            flash("Đã thêm đầu sách mới vào thư viện!")

    q = request.args.get("q", "").strip()
    if q:
        like_q = f"%{q}%"
        cur.execute("""
            SELECT * FROM books
            WHERE user_id = %s AND (title ILIKE %s OR author ILIKE %s OR code ILIKE %s OR category ILIKE %s)
            ORDER BY id DESC
        """, (session["user_id"], like_q, like_q, like_q, like_q))
    else:
        cur.execute("SELECT * FROM books WHERE user_id = %s ORDER BY id DESC", (session["user_id"],))
    rows = cur.fetchall()
    cur.close(); conn.close()
    total = len(rows)
    available = sum(1 for r in rows if r["status"] == "Còn trong kho")
    borrowed = total - available
    return render_template("index.html", books=rows, q=q, total=total, available=available, borrowed=borrowed)

@bp.route("/seed", methods=["POST"])
def seed():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    conn = get_db()
    cur = conn.cursor()
    for b in SAMPLE_BOOKS:
        cur.execute("""
            INSERT INTO books (user_id, code, title, author, category, pub_year, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (session["user_id"], b[0], b[1], b[2], b[3], b[4], b[5]))
    conn.commit()
    cur.close(); conn.close()
    flash("Đã nạp thành công 20 đầu sách mẫu vào thư viện!")
    return redirect(url_for("books.index"))

@bp.route("/edit/<int:book_id>", methods=["POST"])
def edit(book_id):
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE books SET code = %s, title = %s, author = %s, category = %s, pub_year = %s, status = %s
        WHERE id = %s AND user_id = %s
    """, (request.form.get("code", "").strip(), request.form["title"].strip(),
          request.form["author"].strip(), request.form.get("category", "").strip(),
          int(request.form.get("pub_year") or 2024), request.form["status"],
          book_id, session["user_id"]))
    conn.commit()
    cur.close(); conn.close()
    flash("Đã cập nhật thông tin sách!")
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
    flash("Đã xóa đầu sách khỏi danh mục.")
    return redirect(url_for("books.index"))
