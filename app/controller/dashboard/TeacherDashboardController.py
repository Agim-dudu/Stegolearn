from app import db
from sqlalchemy import func, and_, desc, case
from sqlalchemy.sql import over
from sqlalchemy.orm import aliased
from app.model.user import User
from app.model.scores import Score
from app.model.classes import Classes
from datetime import datetime, timedelta
from app.model.class_users import UserClasses


def get_siswa_satu_kelas_dengan_guru(user_id):
    # Ambil objek User dulu berdasarkan ID
    guru = User.query.get(user_id)
    if not guru:
        return []  # atau bisa lempar error/empty list

    # Ambil semua class_id dari user tersebut
    kelas_ids = [rel.class_id for rel in guru.class_relation]

    # Ambil semua siswa yang berada di kelas-kelas tersebut
    siswa = (
        User.query
        .join(UserClasses)
        .filter(
            User.role == 0,
            UserClasses.class_id.in_(kelas_ids)
        )
        .all()
    )

    siswa = sorted(siswa, key=lambda x: x.progres or 0, reverse=True)
    return siswa

def get_rata_rata_progres_by_guru(user_id):
    # Ambil objek guru berdasarkan user_id
    guru = User.query.get(user_id)
    if not guru:
        return 0

    # Ambil semua class_id dari guru tersebut
    kelas_ids = [rel.class_id for rel in guru.class_relation]

    # Ambil semua user_id siswa dalam kelas-kelas tersebut
    siswa_ids = (
        db.session.query(User.id)
        .join(UserClasses)
        .filter(
            User.role == 0,
            UserClasses.class_id.in_(kelas_ids)
        )
        .subquery()
    )

    # Hitung rata-rata progres dari siswa-siswa tersebut
    rata_rata = (
        db.session.query(func.avg(User.progres))
        .filter(User.id.in_(siswa_ids))
        .scalar()
    )

    return round(rata_rata or 0, 2)  # dibulatkan ke 2 angka desimal

def get_jumlah_kelas_by_guru(user_id):
    # Ambil objek guru berdasarkan user_id
    guru = User.query.get(user_id)
    if not guru:
        return 0

    # Hitung jumlah kelas yang diampu
    jumlah_kelas = len(guru.class_relation)
    return jumlah_kelas

def get_jumlah_siswa_by_guru(user_id):
    # Ambil objek guru berdasarkan user_id
    guru = User.query.get(user_id)
    if not guru:
        return 0

    # Ambil semua class_id dari guru tersebut
    kelas_ids = [rel.class_id for rel in guru.class_relation]

    # Hitung jumlah siswa di kelas-kelas tersebut
    jumlah_siswa = (
        User.query
        .join(UserClasses)
        .filter(
            User.role == 0,
            UserClasses.class_id.in_(kelas_ids)
        )
        .distinct()
        .count()
    )

    return jumlah_siswa

def get_nama_kelas_by_guru(user_id):
    # Ambil objek guru berdasarkan user_id
    guru = User.query.get(user_id)
    if not guru:
        return []

    # Ambil nama-nama kelas dari relasi
    nama_kelas = [uc.class_obj.classes for uc in guru.class_relation if uc.class_obj]
    return nama_kelas

def get_all_top_scores_by_guru(user_id):
    guru = User.query.get(user_id)
    if not guru:
        return []

    kelas_ids = [rel.class_id for rel in guru.class_relation]

    score_alias = aliased(Score)
    row_number_query = (
        db.session.query(
            score_alias,
            func.row_number().over(
                partition_by=[score_alias.user_id, score_alias.chapter],
                order_by=[score_alias.value.desc(), score_alias.created_at.desc()]
            ).label("rnum")
        )
        .join(UserClasses, UserClasses.user_id == score_alias.user_id)
        .filter(
            UserClasses.class_id.in_(kelas_ids),
            score_alias.chapter.in_(["1", "2", "3", "4", "5", "6", "Evaluasi"]),
            case(
                (score_alias.chapter == "Evaluasi", score_alias.score_type == "evaluasi"),
                else_=(score_alias.score_type == "quiz")
            )
        )
        .subquery()
    )

    result = (
        db.session.query(Score)
        .join(row_number_query, Score.id == row_number_query.c.id)
        .join(User, User.id == Score.user_id)
        .filter(row_number_query.c.rnum == 1)
        .filter(User.role == 0)
        .order_by(Score.user_id, Score.chapter)
        .all()
    )

    return result



def get_kelas_detail_by_guru(user_id):
    guru = User.query.get(user_id)
    if not guru:
        return []

    kelas_details = []

    for rel in guru.class_relation:
        kelas = rel.class_obj
        if not kelas:
            continue

        jumlah_siswa = (
            User.query
            .join(UserClasses)
            .filter(
                User.role == 0,
                UserClasses.class_id == kelas.id
            )
            .count()
        )

        kelas_details.append({
            'id': kelas.id,  # ✅ tambahkan id kelas
            'nama_kelas': kelas.classes,
            'kkm_kelas': kelas.kkm,
            'jumlah_siswa': jumlah_siswa,
            'tanggal_dibuat': kelas.created_at
        })

    return kelas_details

def tambah_kelas(nama_kelas, kkm_kelas, user_id):
    guru = User.query.get(user_id)
    if not guru:
        return {'status': 'error', 'message': 'Guru tidak ditemukan'}

    # Cek apakah kelas dengan nama yang sama sudah ada untuk guru ini
    kelas_yang_sama = (
        db.session.query(Classes)
        .join(UserClasses, Classes.id == UserClasses.class_id)
        .filter(UserClasses.user_id == user_id, Classes.classes == nama_kelas)
        .first()
    )

    if kelas_yang_sama:
        return {'status': 'error', 'message': 'Kelas dengan nama tersebut sudah pernah dibuat'}

    # Buat objek kelas baru
    kelas_baru = Classes(classes=nama_kelas, kkm=kkm_kelas, created_at=datetime.utcnow())

    try:
        db.session.add(kelas_baru)
        db.session.commit()

        # Hubungkan dengan guru
        relasi = UserClasses(user_id=user_id, class_id=kelas_baru.id)
        db.session.add(relasi)
        db.session.commit()

        return {'status': 'success', 'message': 'Kelas berhasil ditambahkan', 'kelas_id': kelas_baru.id}

    except Exception:
        db.session.rollback()
        return {'status': 'error', 'message': 'Terjadi kesalahan saat menyimpan kelas. Silakan coba lagi.'}

def update_kelas(class_id, nama_kelas_baru, kkm_kelas_baru):
    kelas = Classes.query.get(class_id)
    if not kelas:
        return {'status': 'danger', 'message': 'Kelas tidak ditemukan.'}

    if not nama_kelas_baru:
        return {'status': 'danger', 'message': 'Nama kelas tidak boleh kosong.'}

    # Cek nama kelas apakah sudah digunakan kelas lain
    kelas_duplikat = Classes.query.filter(Classes.classes == nama_kelas_baru, Classes.id != class_id).first()
    if kelas_duplikat:
        return {'status': 'warning', 'message': 'Nama kelas sudah digunakan oleh kelas lain.'}

    try:
        kelas.classes = nama_kelas_baru
        kelas.kkm = kkm_kelas_baru  # Tambahkan ini untuk update KKM
        db.session.commit()
        return {'status': 'success', 'message': 'Kelas berhasil diperbarui.'}
    except Exception:
        db.session.rollback()
        return {'status': 'danger', 'message': 'Terjadi kesalahan saat menyimpan perubahan.'}


def delete_kelas(class_id, user_id):
    # Ambil objek guru berdasarkan user_id
    guru = User.query.get(user_id)
    if not guru:
        return {'status': 'error', 'message': 'Guru tidak ditemukan'}

    # Ambil objek kelas berdasarkan class_id
    kelas = Classes.query.get(class_id)
    if not kelas:
        return {'status': 'error', 'message': 'Kelas tidak ditemukan'}

    try:
        # Hapus relasi antara guru dan kelas
        relasi = UserClasses.query.filter_by(user_id=user_id, class_id=class_id).first()
        if relasi:
            db.session.delete(relasi)

        # Hapus kelas
        db.session.delete(kelas)
        db.session.commit()

        return {'status': 'success', 'message': 'Kelas berhasil dihapus'}

    except Exception as e:
        db.session.rollback()
        return {'status': 'error', 'message': f'Gagal menghapus kelas: {str(e)}'}


def is_student_in_teacher_class(teacher_id, student_id):
    kelas_ids = [rel.class_id for rel in User.query.get(teacher_id).class_relation]
    return UserClasses.query.filter_by(user_id=student_id).filter(UserClasses.class_id.in_(kelas_ids)).first() is not None

def get_all_classes():
    return Classes.query.all()

def update_student_class(student_id, kelas_baru_id):
    try:
        UserClasses.query.filter_by(user_id=student_id).delete()
        if kelas_baru_id:
            relasi = UserClasses(user_id=student_id, class_id=int(kelas_baru_id))
            db.session.add(relasi)
        db.session.commit()
        return {'status': 'success', 'message': 'Kelas siswa berhasil diperbarui!'}
    except Exception as e:
        db.session.rollback()
        return {'status': 'danger', 'message': f'Terjadi kesalahan: {str(e)}'}

def update_student_class(user_id, student_id, new_class_id):
    student = User.query.get_or_404(student_id)

    # Ambil semua kelas yang diajar oleh guru
    teacher_classes = db.session.query(UserClasses.class_id).filter_by(user_id=user_id).all()
    teacher_class_ids = [tc.class_id for tc in teacher_classes]

    # Ambil semua kelas siswa
    student_classes = db.session.query(UserClasses.class_id).filter_by(user_id=student_id).all()
    student_class_ids = [sc.class_id for sc in student_classes]

    # Validasi bahwa siswa ada di kelas guru
    if not any(cls in teacher_class_ids for cls in student_class_ids):
        return {"status": "error", "message": "Siswa tidak terdaftar di kelas yang Anda ajar."}

    # Validasi kelas baru
    if not new_class_id or int(new_class_id) not in teacher_class_ids:
        return {"status": "error", "message": "Kelas baru tidak valid atau bukan kelas Anda."}

    # Update relasi siswa
    UserClasses.query.filter_by(user_id=student_id).delete()
    db.session.add(UserClasses(user_id=student_id, class_id=new_class_id))
    db.session.commit()

    return {"status": "success", "message": "Kelas siswa berhasil diperbarui!"}

def get_all_classes_by_teacher():
    return Classes.query.all()

