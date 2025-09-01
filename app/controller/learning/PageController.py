from flask import flash, redirect, url_for, render_template, session, Response
from flask_login import current_user
from app.controller.learning.QuizzController import *
from app import db
from app.model.scores  import Score
from app.model.user import User


def ProgresCheck(user_id):
    user = User.query.get(user_id)

    if not user:
        flash("User tidak ditemukan. Silakan login kembali.", "danger")
        return redirect(url_for("login"))

    progres = user.progres

    # Mapping progres ke halaman
    if 0 <= progres < 4:
        return redirect(url_for("learning_chapter1_1", user_id=user_id))
    elif 4 <= progres < 8:
        return redirect(url_for("learning_chapter1_2", user_id=user_id))
    elif 8 <= progres < 10:
        return redirect(url_for("learning_chapter1_3", user_id=user_id))
    elif 10 <= progres < 12:
        return redirect(url_for("quiz", user_id=user_id))
    elif 12 <= progres < 16:
        quiz_score = Score.query.filter_by(user_id=user_id, chapter=1, score_type='quiz') \
                            .order_by(Score.value.desc()).first()

        user_kkm = get_latest_kkm_for_user(user_id)

        if current_user.progres < 12 or not quiz_score or quiz_score.value < user_kkm:
            return redirect(url_for("quiz", user_id=user_id, user_kkm=user_kkm))
        else:
            return redirect(url_for("learning_chapter2_1", user_id=user_id))
        
    elif 16 <= progres < 20:
        return redirect(url_for("learning_chapter2_2", user_id=user_id))
    elif 20 <= progres < 24:
        return redirect(url_for("learning_chapter2_3", user_id=user_id))
    elif 24 <= progres < 26:
        return redirect(url_for("learning_chapter2_4", user_id=user_id))
    elif 26 <= progres < 28:
        return redirect(url_for("quiz_02", user_id=user_id))
    elif 28 <= progres < 32:
        # Ambil skor tertinggi dari kuis Bab 1
        quiz_score = Score.query.filter_by(user_id=user_id, chapter=2, score_type='quiz') \
                            .order_by(Score.value.desc()).first()

        if current_user.progres < 28 or not quiz_score or quiz_score.value < user_kkm:
            return redirect(url_for("quiz_02", user_id=user_id))
        else:
            return redirect(url_for("learning_chapter3_1", user_id=user_id))
    elif 32 <= progres < 36:
        return redirect(url_for("learning_chapter3_2", user_id=user_id))
    elif 36 <= progres < 40:
        return redirect(url_for("learning_chapter3_3", user_id=user_id))
    elif 40 <= progres < 42:
        return redirect(url_for("learning_chapter3_4", user_id=user_id))
    elif 42 <= progres < 44:
        return redirect(url_for("quiz_03", user_id=user_id))
    elif 44 <= progres < 48:
        # Ambil skor tertinggi dari kuis Bab 1
        quiz_score = Score.query.filter_by(user_id=user_id, chapter=3, score_type='quiz') \
                            .order_by(Score.value.desc()).first()

        if current_user.progres < 44 or not quiz_score or quiz_score.value < 70:
            return redirect(url_for("quiz_03", user_id=user_id))
        else:
            return redirect(url_for("learning_chapter4_1", user_id=user_id))
    elif 48 <= progres < 52:
        return redirect(url_for("learning_chapter4_2", user_id=user_id))
    elif 52 <= progres < 56:
        return redirect(url_for("learning_chapter4_3", user_id=user_id))
    elif 56<= progres < 58:
        return redirect(url_for("learning_chapter4_4", user_id=user_id))
    elif 58 <= progres < 60:
        return redirect(url_for("quiz_04", user_id=user_id))
    elif 60 <= progres < 64:
        # Ambil skor tertinggi dari kuis Bab 1
        quiz_score = Score.query.filter_by(user_id=user_id, chapter=4, score_type='quiz') \
                            .order_by(Score.value.desc()).first()

        if current_user.progres < 60 or not quiz_score or quiz_score.value < 70:
            return redirect(url_for("quiz_04", user_id=user_id))
        else:
            return redirect(url_for("learning_chapter5_1", user_id=user_id))
    elif 64 <= progres < 68:
        return redirect(url_for("learning_chapter5_2", user_id=user_id))
    elif 68 <= progres < 70:
        return redirect(url_for("learning_chapter5_3", user_id=user_id))
    elif 70 <= progres < 72:
        return redirect(url_for("quiz_05", user_id=user_id))
    elif 72 <= progres < 76:
        # Ambil skor tertinggi dari kuis Bab 1
        quiz_score = Score.query.filter_by(user_id=user_id, chapter=5, score_type='quiz') \
                            .order_by(Score.value.desc()).first()

        if current_user.progres < 72 or not quiz_score or quiz_score.value < 70:
            return redirect(url_for("quiz_05", user_id=user_id))
        else:
            return redirect(url_for("learning_chapter6_1", user_id=user_id))
    elif 76 <= progres < 80:
        return redirect(url_for("learning_chapter6_2", user_id=user_id))
    elif 80 <= progres < 82:
        return redirect(url_for("learning_chapter6_3", user_id=user_id))
    elif 82 <= progres < 84:
        return redirect(url_for("quiz_06", user_id=user_id))
    elif 84 <= progres < 92:
        # Ambil skor tertinggi dari kuis Bab 1
        quiz_score = Score.query.filter_by(user_id=user_id, chapter=6, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
        user_kkm = get_latest_kkm_for_user(user_id)

        if current_user.progres < 92 or not quiz_score or quiz_score.value < user_kkm:
            return redirect(url_for("quiz_06", user_id=user_id, user_kkm=user_kkm))
        else:
            return redirect(url_for("learning_summary_final", user_id=user_id))
    elif 92 <= progres < 100:
        return redirect(url_for("quiz_final", user_id=user_id))
    else:
        return redirect(url_for("learning_finish", user_id=user_id))


# Bab 1 ====================================================================

def can_access_chapter1_01(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    return render_template("learning/Bab1/01.html", user_id=user_id)

def can_access_chapter1_02(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    if current_user.progres >= 4:
        return render_template("learning/Bab1/02.html", user_id=user_id)
    
    result = ProgresCheck(user_id)
    if isinstance(result, Response):
        flash("Silahkan selesaikan modul ini sebelum lanjut ke modul berikutnya.", "info")
        return result

    flash("Silahkan selesaikan modul ini sebelum lanjut ke modul berikutnya.", "info")
    return redirect(url_for("learning_chapter1_1", user_id=user_id))

def can_access_chapter1_03(user_id):
    max_progress = 10

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    if current_user.progres >= 8:
        if current_user.progres < max_progress:
            current_user.progres += 2
            db.session.commit()

            return render_template("learning/Bab1/summary.html", user_id=user_id)

        return render_template("learning/Bab1/summary.html", user_id=user_id)
    
    result = ProgresCheck(user_id)
    if isinstance(result, Response):
        flash("Silahkan selesaikan modul ini sebelum lanjut ke modul berikutnya.", "info")
        return result
    
    flash("Silahkan selesaikan modul ini sebelum lanjut ke modul berikutnya.", "info")
    return redirect(url_for("learning_chapter1_2", user_id=user_id))

def can_access_quiz_chapter1(user_id, quiz_history, user_kkm):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    max_progress = 12

    if current_user.progres >= 10:
        # Naikkan progres jika belum mencapai batas
        if current_user.progres < max_progress:
            current_user.progres += 2
            db.session.commit()

        # Tampilkan halaman kuis
        return render_template(
            "learning/Bab1/quiz.html",
            user_id=user_id,
            quiz_history=quiz_history,
            user_kkm=user_kkm
        )

    # Jika belum cukup progres, redirect ke halaman terakhir
    flash("Silahkan selesaikan modul ini sebelum lanjut ke modul berikutnya.", "info")
    return ProgresCheck(user_id)


# End Bab 1 ====================================================================

# Bab 2 ====================================================================

def can_access_chapter2_01(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=1, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres <= 12 and (not quiz_score or quiz_score.value < user_kkm):
        flash(f"Selesaikan modul ini dan kuis Bab 1 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter2_02(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))
    
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=1, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres < 16 :
        flash(f"Selesaikan modul ini dan kuis Bab 1 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter2_03(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=1, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres < 20 :
        flash(f"Selesaikan modul ini dan kuis Bab 1 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter2_04(user_id):
    max_progress = 26

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))
    
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=1, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)
    
    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 24 :
        flash(f"Selesaikan modul ini dan kuis Bab 1 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

def can_access_quiz_chapter2(user_id):

    max_progress = 28

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))
    
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=1, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)
    
    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 28 :
        flash(f"Selesaikan modul ini dan kuis Bab 1 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

# End Bab 2 ====================================================================


# Bab 3 ====================================================================

def can_access_chapter3_01(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 2
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=2, score_type='quiz') \
                            .order_by(Score.value.desc()).first()

    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres <= 28 and (not quiz_score or quiz_score.value < user_kkm):
        flash(f"Selesaikan modul ini dan kuis Bab 2 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter3_02(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=2, score_type='quiz') \
                            .order_by(Score.value.desc()).first()

    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres < 32 :
        flash(f"Selesaikan modul ini dan kuis Bab 2 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter3_03(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=2, score_type='quiz') \
                            .order_by(Score.value.desc()).first()

    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres < 36 :
        flash(f"Selesaikan modul ini dan kuis Bab 2 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter3_04(user_id):
    max_progress = 42

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))
    
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=2, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 40 :
        flash(f"Selesaikan modul ini dan kuis Bab 2 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

def can_access_quiz_chapter3(user_id):

    max_progress = 44

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=2, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 42 :
        flash(f"Selesaikan modul ini dan kuis Bab 2 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

# End Bab 3 ====================================================================


# Bab 4 ====================================================================

def can_access_chapter4_01(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=3, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres <= 44 and (not quiz_score or quiz_score.value < user_kkm):
        flash(f"Selesaikan modul ini dan kuis Bab 3 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter4_02(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=3, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres < 48 :
        flash(f"Selesaikan modul ini dan kuis Bab 3 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter4_03(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=3, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres < 52 :
        flash(f"Selesaikan modul ini dan kuis Bab 3 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter4_04(user_id):
    max_progress = 58

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=3, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 56 :
        flash(f"Selesaikan modul ini dan kuis Bab 3 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

def can_access_quiz_chapter4(user_id):

    max_progress = 60

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=3, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 58 :
        flash(f"Selesaikan modul ini dan kuis Bab 3 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

# End Bab 4 ====================================================================


# Bab 5 ====================================================================

def can_access_chapter5_01(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=4, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres <= 60 and (not quiz_score or quiz_score.value < user_kkm):
        flash(f"Selesaikan modul ini dan kuis Bab 4 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter5_02(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=4, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres < 64 :
        flash(f"Selesaikan modul ini dan kuis Bab 4 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter5_03(user_id):
    
    max_progress = 70

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=4, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 68 :
        flash(f"Selesaikan modul ini dan kuis Bab 4 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

def can_access_quiz_chapter5(user_id):
    
    max_progress = 72

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=2, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 70 :
        flash(f"Selesaikan modul ini dan kuis Bab 4 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

# Bab 6 ====================================================================

def can_access_chapter6_01(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=5, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres <= 72 and (not quiz_score or quiz_score.value < user_kkm):
        flash(f"Selesaikan modul ini dan kuis Bab 5 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter6_02(user_id):
    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter=5, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika semua syarat tidak terpenuhi
    if current_user.progres < 76 :
        flash(f"Selesaikan modul ini dan kuis Bab 5 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)  # Ini akan redirect ke halaman yang sesuai

    # Akses OK, tidak perlu return apa-apa (biarkan fungsi view lanjut)
    return None

def can_access_chapter6_03(user_id):
    
    max_progress = 82

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=5, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 80 :
        flash(f"Selesaikan modul ini dan kuis Bab 5 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

def can_access_quiz_chapter6(user_id):

    max_progress = 84

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=5, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 82 :
        flash(f"Selesaikan modul ini dan kuis Bab 5 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None


# Evaluasi ====================================================================

def can_access_summary_final(user_id):
    
    max_progress = 90

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=6, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres <= 84 and (not quiz_score or quiz_score.value < user_kkm):
        flash(f"Selesaikan modul ini dan kuis Bab 6 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None

def can_access_final_chapter(user_id):
    
    max_progress = 96

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))

    quiz_score = Score.query.filter_by(user_id=user_id, chapter=5, score_type='quiz') \
                            .order_by(Score.value.desc()).first()
    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres < 90 :
        flash(f"Selesaikan modul ini dan kuis Bab 6 dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None


def can_access_learning_finish(user_id):
    max_progress = 100

    if not current_user.is_authenticated:
        flash("Silahkan login terlebih dahulu.", "warning")
        return redirect(url_for("login"))
    
    # Ambil skor tertinggi dari kuis Bab 1
    quiz_score = Score.query.filter_by(user_id=user_id, chapter='Evaluasi', score_type='evaluasi') \
                            .order_by(Score.value.desc()).first()

    user_kkm = get_latest_kkm_for_user(user_id)

    # Jika syarat kuis belum terpenuhi, TOLAK akses, JANGAN tambah progres
    if current_user.progres <= 100 and (not quiz_score or quiz_score.value < user_kkm):
        flash(f"Selesaikan modul ini dan Evaluasi dengan skor minimal {user_kkm} untuk melanjutkan.", "warning")
        return ProgresCheck(user_id)

    # Jika lolos, baru tambah progres kalau belum maksimal
    if current_user.progres < max_progress:
        current_user.progres = max_progress
        db.session.commit()

    return None
