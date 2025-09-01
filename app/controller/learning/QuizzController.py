from app import db
from random import sample
from app.model.scores  import Score
import locale
from app.model.class_users  import UserClasses
from flask import Blueprint, jsonify, url_for
from flask_login import current_user
from datetime import datetime, timedelta

def get_latest_kkm_for_user(user_id):
    # Ambil data UserClasses terbaru untuk user tertentu
    user_class = (
        UserClasses.query
        .filter_by(user_id=user_id)
        .order_by(UserClasses.created_at.desc())
        .first()
    )

    if user_class and user_class.class_obj:
        # Ambil nilai kkm dari kelas yang terkait
        return user_class.class_obj.kkm
    return None

def can_retry_quiz(user_id, chapter, cooldown_minutes=5):
    last_score = (
        Score.query
        .filter_by(user_id=user_id, score_type='quiz', chapter=chapter)
        .order_by(Score.created_at.desc())
        .first()
    )
    
    user_kkm = get_latest_kkm_for_user(user_id)

    if last_score:
        time_diff = datetime.utcnow() - last_score.created_at
        if last_score.value < user_kkm and time_diff < timedelta(minutes=cooldown_minutes):
            remaining = cooldown_minutes - int(time_diff.total_seconds() // 60)
            return False, remaining  # Tidak bisa mengulang, kembalikan sisa waktu
    return True, None  # Bisa mengulang

def can_retry_evaluation(user_id, chapter, cooldown_minutes=60):
    last_score = (
        Score.query
        .filter_by(user_id=user_id, score_type='evaluation', chapter=chapter)
        .order_by(Score.created_at.desc())
        .first()
    )
    
    user_kkm = get_latest_kkm_for_user(user_id)

    if last_score:
        time_diff = datetime.utcnow() - last_score.created_at
        if last_score.value < user_kkm and time_diff < timedelta(minutes=cooldown_minutes):
            remaining = cooldown_minutes - int(time_diff.total_seconds() // 60)
            return False, remaining  # Tidak bisa mengulang, kembalikan sisa waktu
    return True, None  # Bisa mengulang

def set_locale_id():
    # List locale yang mungkin tersedia di Linux dan Windows
    locales = [
        'id_ID.UTF-8',           # Linux umum
        'id_ID',                 # alternatif Linux
        'Indonesian_Indonesia',  # Windows
        'Indonesian',            # Windows alternatif
        'C.UTF-8',               # fallback Linux
        'C'                      # fallback paling dasar
    ]

    for loc in locales:
        try:
            locale.setlocale(locale.LC_TIME, loc)
            print(f"Locale set to {loc}")
            return
        except locale.Error:
            continue

    # Jika semua gagal, biarkan default (biasanya 'C')
    print("Failed to set any locale, continuing without locale setting.")

def get_quiz_summary(user_id, chapter, limit=5):
    query = Score.query.filter_by(user_id=user_id, score_type='quiz')

    if chapter is not None:
        query = query.filter_by(chapter=chapter)

    # Urutkan berdasarkan skor tertinggi
    results = query.order_by(Score.value.desc()).limit(limit).all()

    set_locale_id()  # <-- pakai ini untuk set locale dengan aman
    
    user_kkm = get_latest_kkm_for_user(user_id)

    return [{
        "value": r.value,
        "incorrect": r.incorrect,
        "correct": r.correct,
        "passed": r.value >= user_kkm,
        "chapter": r.chapter,
        "created_at": r.created_at.strftime('%d %B %Y %H:%M')
    } for r in results]

def get_evaluation_summary(user_id, chapter, limit=5):
    max_progress = 100

    query = Score.query.filter_by(user_id=user_id, score_type='evaluasi')
    if chapter is not None:
        query = query.filter_by(chapter=chapter)

    # Urutkan berdasarkan skor tertinggi
    results = query.order_by(Score.value.desc()).limit(limit).all()

    set_locale_id()  # <-- pakai ini juga di sini

    user_kkm = get_latest_kkm_for_user(user_id)
    progress_updated = False

    summary = []
    for r in results:
        passed = r.value >= user_kkm
        summary.append({
            "value": r.value,
            "incorrect": r.incorrect,
            "correct": r.correct,
            "passed": passed,
            "chapter": r.chapter,
            "created_at": r.created_at.strftime('%d %B %Y %H:%M')
        })

        if passed and not progress_updated and current_user.progres >= 96 and current_user.progres < max_progress:
            current_user.progres += 4
            progress_updated = True

    if progress_updated:
        db.session.commit()

    return summary


def validate_quiz01(id_user, chapter, score_type, total_benar, total_salah, score):
    if current_user.id != id_user:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    # Ambil semua skor yang sesuai user, chapter, dan tipe skor
    existing_scores = Score.query.filter_by(
        user_id=id_user,
        chapter=chapter,
        score_type=score_type
    ).order_by(Score.value.asc()).all()  # Urutkan dari nilai terendah ke tertinggi

    if len(existing_scores) < 4:
        # Jika kurang dari 4, tambahkan skor baru
        score_entry = Score(
            user_id=id_user,
            score_type=score_type,
            chapter=chapter,
            correct=total_benar,
            incorrect=total_salah,
            value=score,
            created_at=datetime.utcnow()
        )
        db.session.add(score_entry)
        db.session.commit()
    else:
        # Sudah ada 4 skor, cek apakah skor baru lebih tinggi dari yang terendah
        lowest_score = existing_scores[0]  # skor terendah
        if score > lowest_score.value:
            # Ganti skor terendah dengan skor baru
            lowest_score.correct = total_benar
            lowest_score.incorrect = total_salah
            lowest_score.value = score
            lowest_score.created_at = datetime.utcnow()
            db.session.commit()
        # Jika tidak lebih tinggi, tidak lakukan perubahan

    return jsonify({
        "status": "info",
        "message": "Skor berhasil diproses.",
        "next_url": url_for("quiz", user_id=id_user)
    }), 200

def validate_quiz02(id_user, chapter, score_type, total_benar, total_salah, score):
    if current_user.id != id_user:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    # Ambil semua skor yang sesuai user, chapter, dan tipe skor
    existing_scores = Score.query.filter_by(
        user_id=id_user,
        chapter=chapter,
        score_type=score_type
    ).order_by(Score.value.asc()).all()  # Urutkan dari nilai terendah ke tertinggi

    if len(existing_scores) < 4:
        # Jika kurang dari 4, tambahkan skor baru
        score_entry = Score(
            user_id=id_user,
            score_type=score_type,
            chapter=chapter,
            correct=total_benar,
            incorrect=total_salah,
            value=score,
            created_at=datetime.utcnow()
        )
        db.session.add(score_entry)
        db.session.commit()
    else:
        # Sudah ada 4 skor, cek apakah skor baru lebih tinggi dari yang terendah
        lowest_score = existing_scores[0]  # skor terendah
        if score > lowest_score.value:
            # Ganti skor terendah dengan skor baru
            lowest_score.correct = total_benar
            lowest_score.incorrect = total_salah
            lowest_score.value = score
            lowest_score.created_at = datetime.utcnow()
            db.session.commit()
        # Jika tidak lebih tinggi, tidak lakukan perubahan

    return jsonify({
        "status": "info",
        "message": "Skor berhasil diproses.",
        "next_url": url_for("quiz_02", user_id=id_user)
    }), 200

def validate_quiz03(id_user, chapter, score_type, total_benar, total_salah, score):
    if current_user.id != id_user:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    # Ambil semua skor yang sesuai user, chapter, dan tipe skor
    existing_scores = Score.query.filter_by(
        user_id=id_user,
        chapter=chapter,
        score_type=score_type
    ).order_by(Score.value.asc()).all()  # Urutkan dari nilai terendah ke tertinggi

    if len(existing_scores) < 4:
        # Jika kurang dari 4, tambahkan skor baru
        score_entry = Score(
            user_id=id_user,
            score_type=score_type,
            chapter=chapter,
            correct=total_benar,
            incorrect=total_salah,
            value=score,
            created_at=datetime.utcnow()
        )
        db.session.add(score_entry)
        db.session.commit()
    else:
        # Sudah ada 4 skor, cek apakah skor baru lebih tinggi dari yang terendah
        lowest_score = existing_scores[0]  # skor terendah
        if score > lowest_score.value:
            # Ganti skor terendah dengan skor baru
            lowest_score.correct = total_benar
            lowest_score.incorrect = total_salah
            lowest_score.value = score
            lowest_score.created_at = datetime.utcnow()
            db.session.commit()
        # Jika tidak lebih tinggi, tidak lakukan perubahan

    return jsonify({
        "status": "info",
        "message": "Skor berhasil diproses.",
        "next_url": url_for("quiz_03", user_id=id_user)
    }), 200
    
def validate_quiz04(id_user, chapter, score_type, total_benar, total_salah, score):
    if current_user.id != id_user:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    # Ambil semua skor yang sesuai user, chapter, dan tipe skor
    existing_scores = Score.query.filter_by(
        user_id=id_user,
        chapter=chapter,
        score_type=score_type
    ).order_by(Score.value.asc()).all()  # Urutkan dari nilai terendah ke tertinggi

    if len(existing_scores) < 4:
        # Jika kurang dari 4, tambahkan skor baru
        score_entry = Score(
            user_id=id_user,
            score_type=score_type,
            chapter=chapter,
            correct=total_benar,
            incorrect=total_salah,
            value=score,
            created_at=datetime.utcnow()
        )
        db.session.add(score_entry)
        db.session.commit()
    else:
        # Sudah ada 4 skor, cek apakah skor baru lebih tinggi dari yang terendah
        lowest_score = existing_scores[0]  # skor terendah
        if score > lowest_score.value:
            # Ganti skor terendah dengan skor baru
            lowest_score.correct = total_benar
            lowest_score.incorrect = total_salah
            lowest_score.value = score
            lowest_score.created_at = datetime.utcnow()
            db.session.commit()
        # Jika tidak lebih tinggi, tidak lakukan perubahan

    return jsonify({
        "status": "info",
        "message": "Skor berhasil diproses.",
        "next_url": url_for("quiz_04", user_id=id_user)
    }), 200

def validate_quiz05(id_user, chapter, score_type, total_benar, total_salah, score):
    if current_user.id != id_user:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    # Ambil semua skor yang sesuai user, chapter, dan tipe skor
    existing_scores = Score.query.filter_by(
        user_id=id_user,
        chapter=chapter,
        score_type=score_type
    ).order_by(Score.value.asc()).all()  # Urutkan dari nilai terendah ke tertinggi

    if len(existing_scores) < 4:
        # Jika kurang dari 4, tambahkan skor baru
        score_entry = Score(
            user_id=id_user,
            score_type=score_type,
            chapter=chapter,
            correct=total_benar,
            incorrect=total_salah,
            value=score,
            created_at=datetime.utcnow()
        )
        db.session.add(score_entry)
        db.session.commit()
    else:
        # Sudah ada 4 skor, cek apakah skor baru lebih tinggi dari yang terendah
        lowest_score = existing_scores[0]  # skor terendah
        if score > lowest_score.value:
            # Ganti skor terendah dengan skor baru
            lowest_score.correct = total_benar
            lowest_score.incorrect = total_salah
            lowest_score.value = score
            lowest_score.created_at = datetime.utcnow()
            db.session.commit()
        # Jika tidak lebih tinggi, tidak lakukan perubahan

    return jsonify({
        "status": "info",
        "message": "Skor berhasil diproses.",
        "next_url": url_for("quiz_05", user_id=id_user)
    }), 200

def validate_quiz06(id_user, chapter, score_type, total_benar, total_salah, score):
    if current_user.id != id_user:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    # Ambil semua skor yang sesuai user, chapter, dan tipe skor
    existing_scores = Score.query.filter_by(
        user_id=id_user,
        chapter=chapter,
        score_type=score_type
    ).order_by(Score.value.asc()).all()  # Urutkan dari nilai terendah ke tertinggi

    if len(existing_scores) < 4:
        # Jika kurang dari 4, tambahkan skor baru
        score_entry = Score(
            user_id=id_user,
            score_type=score_type,
            chapter=chapter,
            correct=total_benar,
            incorrect=total_salah,
            value=score,
            created_at=datetime.utcnow()
        )
        db.session.add(score_entry)
        db.session.commit()
    else:
        # Sudah ada 4 skor, cek apakah skor baru lebih tinggi dari yang terendah
        lowest_score = existing_scores[0]  # skor terendah
        if score > lowest_score.value:
            # Ganti skor terendah dengan skor baru
            lowest_score.correct = total_benar
            lowest_score.incorrect = total_salah
            lowest_score.value = score
            lowest_score.created_at = datetime.utcnow()
            db.session.commit()
        # Jika tidak lebih tinggi, tidak lakukan perubahan

    return jsonify({
        "status": "info",
        "message": "Skor berhasil diproses.",
        "next_url": url_for("quiz_06", user_id=id_user)
    }), 200
    
def validate_quiz_final(id_user, chapter, score_type, total_benar, total_salah, score):
    if current_user.id != id_user:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    # Ambil semua skor yang sesuai user, chapter, dan tipe skor
    existing_scores = Score.query.filter_by(
        user_id=id_user,
        chapter=chapter,
        score_type=score_type
    ).order_by(Score.value.asc()).all()  # Urutkan dari nilai terendah ke tertinggi

    if len(existing_scores) < 4:
        # Jika kurang dari 4, tambahkan skor baru
        score_entry = Score(
            user_id=id_user,
            score_type=score_type,
            chapter=chapter,
            correct=total_benar,
            incorrect=total_salah,
            value=score,
            created_at=datetime.utcnow()
        )
        db.session.add(score_entry)
        db.session.commit()
    else:
        # Sudah ada 4 skor, cek apakah skor baru lebih tinggi dari yang terendah
        lowest_score = existing_scores[0]  # skor terendah
        if score > lowest_score.value:
            # Ganti skor terendah dengan skor baru
            lowest_score.correct = total_benar
            lowest_score.incorrect = total_salah
            lowest_score.value = score
            lowest_score.created_at = datetime.utcnow()
            db.session.commit()
        # Jika tidak lebih tinggi, tidak lakukan perubahan

    return jsonify({
        "status": "info",
        "message": "Skor berhasil diproses.",
        "next_url": url_for("quiz_final", user_id=id_user)
    }), 200
