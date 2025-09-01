from app.model.user import User
from app.model.class_users import UserClasses  # atau model Class jika ada
from app.model.classes import Classes  # atau model Class jika ada
from app.model.scores import Score  # atau model Class jika ada
from app.model.tokens import Token  # atau model Class jika ada
from flask import request, render_template, flash, redirect, url_for
from flask_login import current_user
import logging
from datetime import datetime
from sqlalchemy import func, case, and_
from sqlalchemy.sql import over
from sqlalchemy.orm import aliased
from app import db


def get_dashboard_stats():
    jumlah_guru = User.query.filter_by(role=1).count()
    jumlah_siswa = User.query.filter_by(role=0).count()
    jumlah_kelas = Classes.query.count()

    return {
        "jumlah_guru": jumlah_guru,
        "jumlah_siswa": jumlah_siswa,
        "jumlah_kelas": jumlah_kelas,
    }


def get_guru_data():
    guru_list = User.query.filter_by(role=1).all()  # role 1 = guru
    data = []

    for idx, guru in enumerate(guru_list, start=1):
        # Ambil semua class_id yang diikuti oleh guru ini
        kelas_ids = (
            db.session.query(UserClasses.class_id)
            .filter_by(user_id=guru.id)
            .distinct()
            .all()
        )
        kelas_ids = [k[0] for k in kelas_ids]

        # Hitung jumlah kelas
        jumlah_kelas = len(kelas_ids)

        # Hitung jumlah siswa di semua kelas guru ini
        jumlah_siswa = (
            db.session.query(UserClasses)
            .filter(
                UserClasses.class_id.in_(kelas_ids),
                UserClasses.user.has(role=0),  # pastikan role siswa
            )
            .count()
        )

        data.append(
            {
                "no": idx,
                "nama": guru.full_name,
                "nip": guru.nim_nip,
                "jumlah_kelas": jumlah_kelas,
                "jumlah_siswa": jumlah_siswa,
                "id": guru.id,  # untuk tombol action, misal detail/hapus/edit
            }
        )

    return data


def get_teacher_and_classes(teacher_id):
    # Ambil data guru
    teacher = User.query.filter_by(id=teacher_id, role=1).first()
    if not teacher:
        return None, None

    # Ambil kelas yang diajarkan oleh guru
    kelas_diajar = UserClasses.query.filter_by(user_id=teacher_id).all()
    return teacher, kelas_diajar


def update_teacher_data(teacher, form):
    # Update nama guru
    teacher.full_name = form.get("full_name")

    # Update email guru
    teacher.email = form.get("email")

    # Update email guru
    teacher.nim_nip = form.get("nim_nip")

    # Update password jika ada
    if form.get("password"):
        teacher.set_password(form.get("password"))

    # Commit perubahan ke database
    db.session.commit()


def get_token():
    return Token.query.filter(Token.expires_at > datetime.utcnow()).all()


def get_class():
    return Classes.query.all()


def create_teacher_controller(request):
    full_name = request.form.get("full_name")
    email = request.form.get("email")
    nim_nip = request.form.get("nim_nip")
    password = request.form.get("password")
    token_value = request.form.get("token")
    class_id = request.form.get("class_id")

    tokens = get_token()  # kirim lagi ke template kalau gagal
    classes = Classes.query.all()  # ambil semua kelas

    # Validasi
    if not all([full_name, email, nim_nip, password, token_value, class_id]):
        flash("Semua field wajib diisi, termasuk kelas.", "danger")
        return render_template(
            "dashboard/admin/create_teacher.html",
            tokens=tokens,
            user_id=current_user.id,
        )

    if (
        User.query.filter_by(email=email).first()
        or User.query.filter_by(nim_nip=nim_nip).first()
    ):
        flash("Email atau NIM/NIP sudah terdaftar.", "danger")
        return render_template(
            "dashboard/admin/create_teacher.html",
            tokens=tokens,
            user_id=current_user.id,
        )

    token_obj = Token.query.filter_by(token=token_value).first()
    if not token_obj:
        flash("Token tidak valid.", "danger")
        return render_template(
            "dashboard/admin/create_teacher.html",
            tokens=tokens,
            user_id=current_user.id,
        )

    # Cek apakah token sudah expired
    if token_obj.expires_at and token_obj.expires_at < datetime.utcnow():
        flash("Token sudah kadaluarsa.", "danger")
        return render_template(
            "dashboard/admin/create_teacher.html",
            tokens=tokens,
            user_id=current_user.id,
        )

    # Buat user baru
    new_user = User(
        full_name=full_name,
        email=email,
        nim_nip=nim_nip,
        role=1,  # Guru
        token=token_value,
        progres=100,
    )

    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()

    # Tambahkan user ke kelas
    user_class = UserClasses(user_id=new_user.id, class_id=int(class_id))
    db.session.add(user_class)
    db.session.commit()

    # Tambahkan nilai otomatis untuk guru
    for chapter in range(1, 6):  # Loop untuk chapter 1-5
        score_type = "quiz" if chapter != 5 else "final_exam"  # Final Exam hanya di chapter 5
        new_score = Score(
            user_id=new_user.id,
            score_type=score_type,
            chapter=chapter,
            value=100,  # Nilai 100 untuk setiap chapter
            created_at=datetime.utcnow(),
        )
        db.session.add(new_score)
    
    # Commit untuk semua skor
    db.session.commit()

    flash("Guru berhasil ditambahkan.", "success")
    return redirect(url_for("dashboard_admin", user_id=current_user.id))

def delete_teacher_controller(user_id, teacher_id):
    # Cek apakah teacher_id valid dan memang role-nya guru (1)
    teacher = User.query.filter_by(id=teacher_id, role=1).first()

    if not teacher:
        flash("Guru tidak ditemukan atau bukan akun guru.", "danger")
        return redirect(url_for("dashboard_admin", user_id=user_id))

    # Hapus guru
    db.session.delete(teacher)
    db.session.commit()

    flash("Guru berhasil dihapus.", "success")
    return redirect(url_for("dashboard_admin", user_id=user_id))


def get_all_siswa():
    siswa = User.query.filter_by(role=0).all()
    return siswa


def create_student_controller(request):
    full_name = request.form.get("full_name")
    email = request.form.get("email")
    nim_nip = request.form.get("nim_nip")
    password = request.form.get("password")
    token_value = request.form.get("token")
    class_id = request.form.get("class_id")

    tokens = get_token()
    classes = Classes.query.all()  # ambil semua kelas

    # Validasi
    if not all([full_name, email, nim_nip, password, token_value, class_id]):
        flash("Semua field wajib diisi, termasuk kelas.", "danger")
        return render_template(
            "dashboard/admin/create_student.html",
            tokens=tokens,
            classes=classes,
            user_id=current_user.id,
        )

    if (
        User.query.filter_by(email=email).first()
        or User.query.filter_by(nim_nip=nim_nip).first()
    ):
        flash("Email atau NIM/NIP sudah terdaftar.", "danger")
        return render_template(
            "dashboard/admin/create_student.html",
            tokens=tokens,
            classes=classes,
            user_id=current_user.id,
        )

    token_obj = Token.query.filter_by(token=token_value).first()
    if not token_obj:
        flash("Token tidak valid.", "danger")
        return render_template(
            "dashboard/admin/create_student.html",
            tokens=tokens,
            classes=classes,
            user_id=current_user.id,
        )

    if token_obj.expires_at and token_obj.expires_at < datetime.utcnow():
        flash("Token sudah kadaluarsa.", "danger")
        return render_template(
            "dashboard/admin/create_student.html",
            tokens=tokens,
            classes=classes,
            user_id=current_user.id,
        )

    # Buat user baru
    new_user = User(
        full_name=full_name,
        email=email,
        nim_nip=nim_nip,
        role=0,  # Siswa
        token=token_value,
    )
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()

    # Tambahkan user ke kelas
    user_class = UserClasses(user_id=new_user.id, class_id=int(class_id))
    db.session.add(user_class)
    db.session.commit()

    flash("Siswa berhasil ditambahkan dan dimasukkan ke dalam kelas.", "success")
    return redirect(url_for("dashboard_admin_student", user_id=current_user.id))


def delete_student_controller(user_id, student_id):
    # Cek apakah student_id valid dan memang role-nya siswa (0)
    student = User.query.filter_by(id=student_id, role=0).first()

    if not student:
        flash("Siswa tidak ditemukan atau bukan akun siswa.", "danger")
        return redirect(url_for("dashboard_admin_student", user_id=user_id))

    # Hapus siswa
    db.session.delete(student)
    db.session.commit()

    flash("Siswa berhasil dihapus.", "success")
    return redirect(url_for("dashboard_admin_student", user_id=user_id))


def get_student_and_classes(student_id):
    # Ambil data guru
    student = User.query.filter_by(id=student_id, role=0).first()
    if not student:
        return None, None

    # Ambil kelas yang diajarkan oleh guru
    kelas_dimasuki = UserClasses.query.filter_by(user_id=student_id).all()
    return student, kelas_dimasuki


def update_student_data(student, form):
    # Update nama siswa
    student.full_name = form.get("full_name")

    # Update email siswa
    student.email = form.get("email")

    # Update NIM/NIP siswa (misalnya NIM untuk mahasiswa)
    student.nim_nip = form.get("nim_nip")

    # Update password jika ada
    if form.get("password"):
        student.set_password(form.get("password"))

    # Commit perubahan ke database
    db.session.commit()


def get_all_top_scores():
    score_alias = aliased(Score)

    # Window function: row_number per (user, chapter), urutkan value DESC dan created_at DESC
    row_number_query = (
        db.session.query(
            score_alias,
            func.row_number().over(
                partition_by=[score_alias.user_id, score_alias.chapter],
                order_by=[score_alias.value.desc(), score_alias.created_at.desc()]
            ).label("rnum")
        )
        .join(User, User.id == score_alias.user_id)
        .filter(
            User.role == 0,
            score_alias.chapter.in_(["1", "2", "3", "4", "5", "6", "Evaluasi"]),
            case(
                (score_alias.chapter == "Evaluasi", score_alias.score_type == "evaluasi"),
                else_=(score_alias.score_type == "quiz")
            )
        )
        .subquery()
    )

    # Ambil hanya yang rnum = 1
    result = (
        db.session.query(Score)
        .join(row_number_query, Score.id == row_number_query.c.id)
        .filter(row_number_query.c.rnum == 1)
        .order_by(Score.user_id, Score.chapter)
        .all()
    )

    return result


def create_score_controller(request):
    # Ambil data dari form
    nim_nip = request.form.get("nim_nip")
    score_type = request.form.get("score_type")
    chapter = request.form.get("chapter")
    value = request.form.get("value")

    # Ambil data tambahan seperti daftar siswa dan bab
    students = User.query.filter_by(role=0).all()  # Ambil semua siswa (role=0)

    # Validasi input
    if not all([nim_nip, score_type, chapter, value]):
        flash("Semua field wajib diisi.", "danger")
        return render_template("dashboard/admin/create_score.html", students=students)

    # Validasi apakah siswa ada
    student = User.query.filter_by(nim_nip=nim_nip, role=0).first()
    if not student:
        flash("Siswa dengan NIM/NIP tersebut tidak ditemukan.", "danger")
        return render_template("dashboard/admin/create_score.html", students=students)

    # Proses simpan nilai
    try:
        new_score = Score(
            user_id=student.id,
            score_type=score_type,
            chapter=chapter,
            value=value,
            created_at=datetime.utcnow(),
        )
        db.session.add(new_score)
        db.session.commit()

        flash("Nilai berhasil ditambahkan.", "success")
        return redirect(
            url_for("dashboard_admin_score", user_id=current_user.id)
        )  # Ganti jika perlu
    except Exception as e:
        flash(f"Terjadi kesalahan saat menyimpan nilai", "danger")
        return render_template("dashboard/admin/create_score.html", students=students)


def update_score_data(score, form):
    # Update jenis skor (quiz atau final_exam)
    score.score_type = form.get("score_type")

    # Update chapter (boleh kosong tergantung jenis skor)
    score.chapter = form.get("chapter")

    # Update nilai skor
    score.value = form.get("value")

    # Commit perubahan ke database
    db.session.commit()


def delete_score_controller(user_id, score_id):
    # Cek apakah score_id valid
    score = Score.query.filter_by(id=score_id).first()

    if not score:
        flash("Nilai tidak ditemukan.", "danger")
        return redirect(
            url_for("dashboard_admin_score", user_id=user_id)
        )  # Adjust to your dashboard route for scores

    # Hapus score
    db.session.delete(score)
    db.session.commit()

    flash("Nilai berhasil dihapus.", "success")
    return redirect(url_for("dashboard_admin_score", user_id=user_id))


def create_classes_controller(request):
    # Ambil data dari form
    nama_kelas = request.form.get("nama_kelas")

    # Validasi input
    if not nama_kelas:
        flash("Nama kelas wajib diisi.", "danger")
        return render_template("dashboard/admin/create_classes.html")

    # Cek duplikat
    existing_class = Classes.query.filter_by(classes=nama_kelas).first()
    if existing_class:
        flash("Kelas dengan nama tersebut sudah ada.", "warning")
        return render_template("dashboard/admin/create_classes.html")

    # Simpan data kelas baru
    try:
        new_class = Classes(
            classes=nama_kelas,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.session.add(new_class)
        db.session.commit()

        flash("Kelas berhasil ditambahkan.", "success")
        return redirect(url_for("dashboard_admin_classes", user_id=current_user.id))
    except Exception as e:
        flash(f"Terjadi kesalahan saat menyimpan kelas: {str(e)}", "danger")
        return render_template("dashboard/admin/create_classes.html")


def update_classes_data(classes_obj, form):
    new_class_name = form.get("classes")
    if new_class_name:
        classes_obj.classes = new_class_name
    db.session.commit()


def delete_classes_controller(user_id, classes_id):
    # Cek apakah classes_id valid
    kelas = Classes.query.filter_by(id=classes_id).first()

    if not kelas:
        flash("Kelas tidak ditemukan.", "danger")
        return redirect(
            url_for("dashboard_admin_classes", user_id=user_id)
        )  # Adjust to your dashboard route for classess

    # Hapus classes
    db.session.delete(kelas)
    db.session.commit()

    flash("Kelas berhasil dihapus.", "success")
    return redirect(url_for("dashboard_admin_classes", user_id=user_id))


def get_all_token():
    return Token.query.all()


def create_token_controller(request):
    # Ambil data dari form
    nama_token = request.form.get("nama_token")
    expires_token = request.form.get("expires_token")

    # Validasi input
    if not nama_token:
        flash("Nama token wajib diisi.", "danger")
        return render_template("dashboard/admin/create_token.html")

    # Cek duplikat
    existing_token = Token.query.filter_by(token=nama_token).first()
    if existing_token:
        flash("Token dengan nama tersebut sudah ada.", "warning")
        return render_template("dashboard/admin/create_token.html")

    # Simpan data token baru
    try:
        new_token = Token(
            token=nama_token,
            expires_at=expires_token,
        )
        db.session.add(new_token)
        db.session.commit()

        flash("Token berhasil ditambahkan.", "success")
        return redirect(url_for("dashboard_admin_token", user_id=current_user.id))
    except Exception as e:
        flash(f"Terjadi kesalahan saat menyimpan Token: {str(e)}", "danger")
        return render_template("dashboard/admin/create_token.html")


def update_token_data(token_obj, form_data):
    try:
        nama_token = form_data.get("nama_token")
        expires_token = form_data.get("expires_token")

        if not nama_token or not expires_token:
            flash("Nama token dan tanggal berakhir wajib diisi.", "danger")
            return

        # Cek duplikat nama token selain dirinya sendiri
        existing_token = Token.query.filter(
            Token.token == nama_token, Token.id != token_obj.id
        ).first()
        if existing_token:
            flash("Nama token sudah digunakan.", "warning")
            return

        token_obj.token = nama_token
        token_obj.expires_at = expires_token
        db.session.commit()

    except Exception as e:
        db.session.rollback()
        flash(f"Gagal memperbarui token: {str(e)}", "danger")
