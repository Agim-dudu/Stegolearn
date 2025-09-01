import io
import re
import os
import sys
import base64
import uuid
import glob
import traceback
import contextlib
import numpy as np
from PIL import Image
from app import app, response, csrf 
from flask import send_from_directory
from contextlib import redirect_stdout
from app.controller import UserController
from app.decorator.utils import role_required
from app.controller.learning.PageController import *
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
from app.controller.learning.QuizzController import *
from app.controller.learning.BitplaneController import *
from app.controller.learning.ExcerciseController import *
from app.controller.learning.EkstractController import *
from flask import request, jsonify, render_template, flash
from app.controller.TokenController import CreateSampleToken
from flask_jwt_extended import jwt_required, get_jwt_identity # type: ignore
from app.controller.ClassesController import CreateSampleClass
from flask_login import current_user, login_required, logout_user # type: ignore
from app.controller.dashboard.StudentDashboardController import *
from app.controller.dashboard.TeacherDashboardController import *
from app.controller.dashboard.AdminDashboardController import *
from app.controller.StegolabsController import *
from flask import Flask, request, render_template, jsonify, send_file

# Path folder penyimpanan file
UPLOAD_FOLDER = 'resources/static/media/users'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# # Load model h5
# model = load_model('Models/fokus_model.h5',compile=False)


@app.route("/contoh")
def contoh():
    return render_template("contoh.html")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/about", endpoint="at", methods=["GET"])
def about():
    return render_template("about.html")


@app.route("/list_bab", methods=["GET"])
def list_bab():
    return render_template("list_bab.html")


@app.route("/petunjuk", methods=["GET"])
def Instruction():
    return render_template("instruction_page.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    # if session['_fresh'] == False:
    #     return logout()
    if request.method == "GET":
        return render_template("login.html")
    else:
        return UserController.login_mahasiswa()

@app.route("/login_dosen", methods=["GET", "POST"])
def login_teacher():
    if request.method == "GET":
        return render_template("login_teacher.html")
    else:
        return UserController.login_teacher()

@app.route("/login_admin", methods=["GET", "POST"])
def login_admin():
    if request.method == "GET":
        return render_template("login_admin.html")
    else:
        return UserController.login_admin()

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")
    else:
        return UserController.register()


# ==========================================================

# Halaman Khusus All login


@app.route("/logout")
@login_required
def logout():
    return UserController.logout()

@app.route("/start_learning")
@login_required
def start_learning():
    return render_template("login.html")

@app.route("/start_learning/<int:user_id>")
@login_required
def start_learning_user(user_id):
    return ProgresCheck(user_id)


# Routing Bab 1 =============================================

@app.route("/learning/chapter/1/1/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter1_1(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    # Jika request.method == 'GET', maka render halaman latihan
    return can_access_chapter1_01(user_id)

@app.route('/api/progress/learning/1/activity/1/<int:user_id>', methods=['POST'])
def update_progres_01(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    return validate_exercise01(id_user, progres)

@app.route("/learning/chapter/1/2/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter1_2(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    # Jika request.method == 'GET', maka render halaman latihan
    return can_access_chapter1_02(user_id)

@app.route('/api/progress/learning/1/activity/2/<int:user_id>', methods=['POST'])
def update_progres_02(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)


    return validate_exercise02(id_user, progres)

@app.route("/learning/chapter/1/3/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter1_3(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    # Jika request.method == 'GET', maka render halaman latihan
    return can_access_chapter1_03(user_id)

# Routing Kuis Chapter 1 =======================================================

@app.route("/quiz/start/1/<int:user_id>", methods=["GET"])
@login_required
def quiz(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    quiz_history = get_quiz_summary(user_id, chapter=1)
    user_kkm = get_latest_kkm_for_user(user_id)
    
    return can_access_quiz_chapter1(user_id, quiz_history, user_kkm)

@app.route("/quiz/chapter/1/<int:user_id>", methods=["GET"])
@login_required
def quiz_start_01(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    allowed, remaining = can_retry_quiz(user_id, chapter=1)
    user_kkm = get_latest_kkm_for_user(user_id)

    if not allowed:
        flash(f"Anda harus menunggu {remaining} menit lagi sebelum mengerjakan ulang kuis.", "warning")
        return redirect(url_for('quiz', user_id=user_id, user_kkm=user_kkm))

    return render_template("learning/Bab1/quiz_start.html", user_id=user_id, user_kkm=user_kkm)

@app.route('/api/learning/1/quiz/1/<int:user_id>', methods=['POST'])
def submit_quiz_01(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
       
    id_user = int(data.get('userID'))
    chapter = data.get('chapter')
    score_type = data.get('score_type')
    total_benar = int(data.get('total_benar'))
    total_salah = int(data.get('total_salah'))
    score = int(data.get('score'))
    
    print("userID:", id_user)
    print("total benar:", total_benar)
    print("total salah:", total_salah)
    print("score:", score)


    return validate_quiz01(id_user, chapter, score_type, total_benar, total_salah, score)

# End Routing Kuis Chapter 1 =======================================================

# End Routing Bab 1 ================================================================


# Routing Bab 2 ====================================================================

@app.route("/learning/chapter/2/1/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter2_1(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    result = can_access_chapter2_01(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab2/01.html", user_id=current_user.id)

@app.route('/api/progress/learning/2/activity/3/<int:user_id>', methods=['POST'])
def update_progres_03(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)


    return validate_exercise03(id_user, progres)

@app.route("/learning/chapter/2/upload/1/<int:user_id>", methods=["POST"])
@csrf.exempt
@login_required
def learning_chapter2_rgb_1(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    # Pastikan ada file dengan nama 'image' yang diunggah
    if 'image' not in request.files or request.files['image'].filename == '':
        return jsonify({'error': 'Tidak ada file yang diunggah.'}), 400

    # Proses gambar dan ekstrak channel RGB
    output_dir = upload_image_rgb_to_ekstract(user_id)

    if output_dir:
        # Pastikan path file ke static sudah benar, tanpa double `/static`
        result_files = [
            url_for('static', filename=f'static/RGBEkstract/output/{user_id}/Red.png'),
            url_for('static', filename=f'static/RGBEkstract/output/{user_id}/Green.png'),
            url_for('static', filename=f'static/RGBEkstract/output/{user_id}/Blue.png'),
        ]
        return jsonify({'images': result_files})
    else:
        # Ambil pesan error dari session jika ada
        error_message = session.get('error', 'Gagal memproses gambar.')
        return jsonify({'error': error_message}), 400

@app.route("/learning/chapter/2/2/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter2_2(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter2_02(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab2/02.html", user_id=current_user.id)

@app.route('/api/progress/learning/2/activity/4/<int:user_id>', methods=['POST'])
def update_progres_04(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)


    return validate_exercise04(id_user, progres)

@app.route("/learning/chapter/2/3/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter2_3(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter2_03(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab2/03.html", user_id=current_user.id)

@app.route('/api/progress/learning/2/activity/5/<int:user_id>', methods=['POST'])
def update_progres_05(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)


    return validate_exercise05(id_user, progres)

@app.route("/learning/chapter/2/4/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter2_4(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    # Jika request.method == 'GET', maka render halaman latihan
    result = can_access_chapter2_04(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab2/summary.html", user_id=current_user.id)

# Routing Kuis Chapter 2 =======================================================

@app.route("/quiz/start/2/<int:user_id>", methods=["GET"])
@login_required
def quiz_02(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    quiz_history = get_quiz_summary(user_id, chapter=2)
    user_kkm = get_latest_kkm_for_user(user_id)
    
    # Jika request.method == 'GET', maka render halaman latihan
    result = can_access_quiz_chapter2(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab2/quiz.html", user_id=user_id, quiz_history=quiz_history, user_kkm=user_kkm)

@app.route("/quiz/chapter/2/<int:user_id>", methods=["GET"])
@login_required
def quiz_start_02(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    allowed, remaining = can_retry_quiz(user_id, chapter=2)
    user_kkm = get_latest_kkm_for_user(user_id)

    if not allowed:
        flash(f"Anda harus menunggu {remaining} menit lagi sebelum mengerjakan ulang kuis.", "warning")
        return redirect(url_for('quiz_02', user_id=user_id, user_kkm=user_kkm))  # redirect ke quiz_02 bukan quiz_01

    return render_template("learning/Bab2/quiz_start.html", user_id=user_id, user_kkm=user_kkm)

@app.route('/api/learning/2/quiz/2/<int:user_id>', methods=['POST'])
def submit_quiz_02(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
       
    id_user = int(data.get('userID'))
    chapter = data.get('chapter')
    score_type = data.get('score_type')
    total_benar = int(data.get('total_benar'))
    total_salah = int(data.get('total_salah'))
    score = int(data.get('score'))

    return validate_quiz02(id_user, chapter, score_type, total_benar, total_salah, score)

# End Routing Kuis Chapter 2 =======================================================

# End Routing Bab 2 ================================================================


# Routing Bab 3 ====================================================================

@app.route("/learning/chapter/3/1/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter3_1(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    result = can_access_chapter3_01(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab3/01.html", user_id=current_user.id)

@app.route('/api/progress/learning/3/activity/6/<int:user_id>', methods=['POST'])
def update_progres_06(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)

    return validate_exercise06(id_user, progres)

@app.route("/learning/chapter/3/upload/2/<int:user_id>", methods=["POST"])
@csrf.exempt
@login_required
def learning_chapter2_bit_pane_1(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    if request.method == "POST":
        # Cek apakah ini upload gambar grayscale untuk bitplane
        if 'image' in request.files:
            output_dir = upload_image_grayscale_to_bitplane(user_id)

            if output_dir:
                # Buat list URL hasil bitplane 0-7
                result_files = [
                    url_for('static', filename=f'static/BitPlane/output/{user_id}/bitplane_{i}.png') for i in range(8)
                ]
                return jsonify({'images': result_files})
            else:
                return jsonify({'error': session.get('error', 'Gagal memproses gambar.')}), 400

@app.route("/learning/chapter/3/2/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter3_2(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    result = can_access_chapter3_02(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab3/02.html", user_id=current_user.id)

@app.route('/api/progress/learning/3/activity/7/<int:user_id>', methods=['POST'])
def update_progres_07(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)

    return validate_exercise07(id_user, progres)

@app.route("/learning/chapter/3/3/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter3_3(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter3_03(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab3/03.html", user_id=current_user.id)

@app.route('/api/progress/learning/3/activity/8/<int:user_id>', methods=['POST'])
def update_progres_08(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)

    return validate_exercise08(id_user, progres)

@app.route("/learning/chapter/3/4/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter3_4(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter3_04(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab3/summary.html", user_id=current_user.id)

# Routing Kuis Chapter 3 =======================================================

@app.route("/quiz/start/3/<int:user_id>", methods=["GET"])
@login_required
def quiz_03(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    quiz_history = get_quiz_summary(user_id, chapter=3)
    user_kkm = get_latest_kkm_for_user(user_id)
    
    # Jika request.method == 'GET', maka render halaman latihan
    result = can_access_quiz_chapter3(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab3/quiz.html", user_id=user_id, quiz_history=quiz_history, user_kkm=user_kkm)

@app.route("/quiz/chapter/3/<int:user_id>", methods=["GET"])
@login_required
def quiz_start_03(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    allowed, remaining = can_retry_quiz(user_id, chapter=3)
    user_kkm = get_latest_kkm_for_user(user_id)

    if not allowed:
        flash(f"Anda harus menunggu {remaining} menit lagi sebelum mengerjakan ulang kuis.", "warning")
        return redirect(url_for('quiz_03', user_id=user_id, user_kkm=user_kkm))  # redirect ke quiz_02 bukan quiz_01

    return render_template("learning/Bab3/quiz_start.html", user_id=user_id, user_kkm=user_kkm)

@app.route('/api/learning/3/quiz/3/<int:user_id>', methods=['POST'])
def submit_quiz_03(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
       
    id_user = int(data.get('userID'))
    chapter = data.get('chapter')
    score_type = data.get('score_type')
    total_benar = int(data.get('total_benar'))
    total_salah = int(data.get('total_salah'))
    score = int(data.get('score'))
    
    return validate_quiz03(id_user, chapter, score_type, total_benar, total_salah, score)

# End Routing Kuis Chapter 3 =======================================================

# End Routing Bab 3 ================================================================


# Routing Bab 4 ====================================================================

@app.route("/learning/chapter/4/1/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter4_1(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter4_01(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab4/01.html", user_id=current_user.id)

@app.route('/api/progress/learning/4/activity/9/<int:user_id>', methods=['POST'])
def update_progres_09(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)

    return validate_exercise09(id_user, progres)

@app.route("/learning/chapter/4/2/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter4_2(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter4_02(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab4/02.html", user_id=current_user.id)

@app.route('/api/progress/learning/4/activity/10/<int:user_id>', methods=['POST'])
def update_progres_10(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)

    return validate_exercise10(id_user, progres)

@app.route("/learning/chapter/4/3/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter4_3(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter4_03(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab4/03.html", user_id=current_user.id)

@app.route('/api/progress/learning/4/activity/11/<int:user_id>', methods=['POST'])
def update_progres_11(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)

    return validate_exercise11(id_user, progres)

@app.route("/learning/chapter/4/4/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter4_4(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter4_04(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab4/summary.html", user_id=current_user.id)

# Routing Kuis Chapter 4 =======================================================

@app.route("/quiz/start/4/<int:user_id>", methods=["GET"])
@login_required
def quiz_04(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    quiz_history = get_quiz_summary(user_id, chapter=4)
    user_kkm = get_latest_kkm_for_user(user_id)
    
    # Jika request.method == 'GET', maka render halaman latihan
    result = can_access_quiz_chapter4(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab4/quiz.html", user_id=user_id, quiz_history=quiz_history, user_kkm=user_kkm)

@app.route("/quiz/chapter/4/<int:user_id>", methods=["GET"])
@login_required
def quiz_start_04(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    allowed, remaining = can_retry_quiz(user_id, chapter=4)
    user_kkm = get_latest_kkm_for_user(user_id)

    if not allowed:
        flash(f"Anda harus menunggu {remaining} menit lagi sebelum mengerjakan ulang kuis.", "warning")
        return redirect(url_for('quiz_04', user_id=user_id, user_kkm=user_kkm))  # redirect ke quiz_02 bukan quiz_01

    return render_template("learning/Bab4/quiz_start.html", user_id=user_id, user_kkm=user_kkm)

@app.route('/api/learning/4/quiz/4/<int:user_id>', methods=['POST'])
def submit_quiz_04(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
       
    id_user = int(data.get('userID'))
    chapter = data.get('chapter')
    score_type = data.get('score_type')
    total_benar = int(data.get('total_benar'))
    total_salah = int(data.get('total_salah'))
    score = int(data.get('score'))
    
    print("userID:", id_user)
    print("total benar:", total_benar)
    print("total salah:", total_salah)
    print("score:", score)


    return validate_quiz04(id_user, chapter, score_type, total_benar, total_salah, score)

# End Routing Bab 4 ================================================================

# End Routing Kuis Chapter 4 =======================================================


# Routing Bab 5 ====================================================================

@app.route("/learning/chapter/5/1/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter5_1(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    result = can_access_chapter5_01(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab5/01.html", user_id=current_user.id)

@app.route('/api/progress/learning/5/activity/12/<int:user_id>', methods=['POST'])
def update_progres_12(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)

    return validate_exercise12(id_user, progres)

@app.route("/learning/chapter/5/2/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter5_2(user_id):

    if user_id != current_user.id:
        return render_template("403.html")
    
    result = can_access_chapter5_02(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab5/02.html", user_id=current_user.id)

@app.route('/api/progress/learning/5/activity/13/<int:user_id>', methods=['POST'])
def update_progres_13(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))
    
    print("userID:", id_user)
    print("aktivitas:", aktivitas)
    print("progres:", progres)

    return validate_exercise13(id_user, progres)

@app.route("/learning/chapter/5/3/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter5_3(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter5_03(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab5/summary.html", user_id=current_user.id)

# Routing Kuis Chapter 5 =======================================================

@app.route("/quiz/start/5/<int:user_id>", methods=["GET"])
@login_required
def quiz_05(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    quiz_history = get_quiz_summary(user_id, chapter=5)
    user_kkm = get_latest_kkm_for_user(user_id)
    
    # Jika request.method == 'GET', maka render halaman latihan
    result = can_access_quiz_chapter5(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab5/quiz.html", user_id=user_id, quiz_history=quiz_history, user_kkm=user_kkm)

@app.route("/quiz/chapter/5/<int:user_id>", methods=["GET"])
@login_required
def quiz_start_05(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    allowed, remaining = can_retry_quiz(user_id, chapter=5)
    user_kkm = get_latest_kkm_for_user(user_id)

    if not allowed:
        flash(f"Anda harus menunggu {remaining} menit lagi sebelum mengerjakan ulang kuis.", "warning")
        return redirect(url_for('quiz_05', user_id=user_id, user_kkm=user_kkm))

    return render_template("learning/Bab5/quiz_start.html", user_id=user_id, user_kkm=user_kkm)

@app.route('/api/learning/5/quiz/5/<int:user_id>', methods=['POST'])
def submit_quiz_05(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    data = request.get_json()

    id_user = int(data.get('userID'))
    chapter = data.get('chapter')
    score_type = data.get('score_type')
    total_benar = int(data.get('total_benar'))
    total_salah = int(data.get('total_salah'))
    score = int(data.get('score'))
    
    return validate_quiz05(id_user, chapter, score_type, total_benar, total_salah, score)

# End Routing Bab 5 ================================================================

# End Routing Kuis Chapter 5 =======================================================


# Routing Bab 6 ====================================================================

@app.route("/learning/chapter/6/1/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter6_1(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter6_01(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab6/01.html", user_id=current_user.id)

@app.route('/api/progress/learning/6/activity/14/<int:user_id>', methods=['POST'])
def update_progres_14(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))

    return validate_exercise14(id_user, progres)

@app.route("/learning/chapter/6/2/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter6_2(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    result = can_access_chapter6_02(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab6/02.html", user_id=current_user.id)

@app.route('/api/progress/learning/6/activity/15/<int:user_id>', methods=['POST'])
def update_progres_15(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    data = request.get_json()
    
    id_user = int(data.get('userID'))
    aktivitas = data.get('activity')
    progres = int(data.get('progres'))

    return validate_exercise15(id_user, progres)

@app.route("/learning/chapter/6/3/<int:user_id>", methods=["GET"])
@login_required
def learning_chapter6_3(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_chapter6_03(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab6/summary.html", user_id=current_user.id)

# Routing Kuis Chapter 6 =======================================================

@app.route("/quiz/start/6/<int:user_id>", methods=["GET"])
@login_required
def quiz_06(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    quiz_history = get_quiz_summary(user_id, chapter=6)
    user_kkm = get_latest_kkm_for_user(user_id)
    # Jika request.method == 'GET', maka render halaman latihan
    result = can_access_quiz_chapter6(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/Bab6/quiz.html", user_id=user_id, quiz_history=quiz_history, user_kkm=user_kkm)

@app.route("/quiz/chapter/6/<int:user_id>", methods=["GET"])
@login_required
def quiz_start_06(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    allowed, remaining = can_retry_quiz(user_id, chapter=6)
    user_kkm = get_latest_kkm_for_user(user_id)

    if not allowed:
        flash(f"Anda harus menunggu {remaining} menit lagi sebelum mengerjakan ulang kuis.", "warning")
        return redirect(url_for('quiz_06', user_id=user_id, user_kkm=user_kkm))

    return render_template("learning/Bab6/quiz_start.html", user_id=user_id, user_kkm=user_kkm)

@app.route('/api/learning/6/quiz/6/<int:user_id>', methods=['POST'])
def submit_quiz_06(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    data = request.get_json()

    id_user = int(data.get('userID'))
    chapter = data.get('chapter')
    score_type = data.get('score_type')
    total_benar = int(data.get('total_benar'))
    total_salah = int(data.get('total_salah'))
    score = int(data.get('score'))

    return validate_quiz06(id_user, chapter, score_type, total_benar, total_salah, score)

# End Routing Bab 6 ================================================================

# End Routing Kuis Chapter 6 =======================================================



# Routing Final Chapter ====================================================================
@app.route("/learning/summary/final/<int:user_id>", methods=["GET"])
@login_required
def learning_summary_final(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_summary_final(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/closing/summary.html", user_id=current_user.id)

# Routing Kuis Chapter final =======================================================

@app.route("/quiz/start/final/<int:user_id>", methods=["GET"])
@login_required
def quiz_final(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    quiz_history = get_evaluation_summary(user_id, chapter='Evaluasi')
    user_kkm = get_latest_kkm_for_user(user_id)
    
    # Jika request.method == 'GET', maka render halaman latihan
    result = can_access_final_chapter(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/closing/evaluation.html", user_id=user_id, quiz_history=quiz_history, user_kkm=user_kkm)

@app.route("/quiz/chapter/final/<int:user_id>", methods=["GET"])
@login_required
def quiz_start_final(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    allowed, remaining = can_retry_evaluation(user_id, chapter='Evaluasi')
    user_kkm = get_latest_kkm_for_user(user_id)

    if not allowed:
        flash(f"Anda harus menunggu {remaining} menit lagi sebelum mengerjakan ulang kuis.", "warning")
        return redirect(url_for('quiz_final', user_id=user_id, user_kkm=user_kkm))  # redirect ke quiz_02 bukan quiz_01

    return render_template("learning/closing/quiz_start.html", user_id=user_id)

@app.route('/api/learning/final/quiz/final/<int:user_id>', methods=['POST'])
def submit_quiz_final(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    data = request.get_json()

    id_user = int(data.get('userID'))
    chapter = data.get('chapter')
    score_type = data.get('score_type')
    total_benar = int(data.get('total_benar'))
    total_salah = int(data.get('total_salah'))
    score = int(data.get('score'))

    return validate_quiz_final(id_user, chapter, score_type, total_benar, total_salah, score)

@app.route("/learning/finish/<int:user_id>", methods=["GET"])
@login_required
def learning_finish(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    result = can_access_learning_finish(current_user.id)
    if result:
        return result  # Jika akses ditolak, redirect ke halaman sesuai progres

    # Jika akses diizinkan, render halaman ini
    return render_template("learning/closing/done.html", user_id=current_user.id)

# End Routing final ================================================================

# End Routing Kuis Chapter 6 =======================================================

@app.route("/editor", methods=["GET"])
@login_required
def CodeEditor():
    return render_template("login.html")

@app.route("/editor/<int:user_id>", methods=["GET"])
@login_required
def CodeEditor_user(user_id):
    if user_id != current_user.id:
        return "Unauthorized", 403  # Cegah akses user lain

    return render_template("editor_code_page.html", user_id=user_id)

@app.route("/api/files/<int:user_id>", methods=["GET"])
@login_required
def get_files(user_id):
    if user_id != current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    user_path = os.path.join(UPLOAD_FOLDER, str(current_user.id))

    if not os.path.exists(user_path):
        os.makedirs(user_path)  # Pastikan folder user ada

    files = os.listdir(user_path)  # Ambil daftar file terbaru
    print(files)
    return jsonify({"files": files})  # Kirim sebagai JSON

@app.route('/api/upload-file/<user_id>', methods=['POST'])
@csrf.exempt
def upload_file(user_id):
    if 'file' not in request.files:
        return jsonify({"message": "Tidak ada file yang diunggah"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"message": "Nama file kosong"}), 400

    user_folder = os.path.join(UPLOAD_FOLDER, user_id)
    os.makedirs(user_folder, exist_ok=True)

    save_path = os.path.join(user_folder, secure_filename(file.filename))
    file.save(save_path)
    return jsonify({"message": "File berhasil diunggah"})

@app.route('/api/download-file/<user_id>/<filename>', methods=['GET'])
@csrf.exempt
def download_file(user_id, filename):
    # Pastikan UPLOAD_FOLDER adalah path absolut
    upload_folder = os.path.abspath(UPLOAD_FOLDER)
    folder_path = os.path.join(upload_folder, user_id)
    
    # Normalisasi path (mengubah \ menjadi / jika diperlukan)
    folder_path = os.path.normpath(folder_path)
    
    # # Debugging info
    # print(f"Attempting to download from: {folder_path}")
    # print(f"Filename: {filename}")
    # print(f"Folder exists: {os.path.isdir(folder_path)}")
    
    if not os.path.isdir(folder_path):
        return abort(404, description="User folder not found")
    
    file_path = os.path.join(folder_path, filename)
    if not os.path.exists(file_path):
        return abort(404, description="File not found")
    
    # Gunakan send_from_directory dengan path yang sudah dinormalisasi
    return send_from_directory(folder_path, filename, as_attachment=True)

@app.route("/api/rename-file/<user_id>", methods=["POST"])
@csrf.exempt
def rename_file(user_id):
    data = request.json
    old_name = data.get("old_name")
    new_name = data.get("new_name")
    
    old_path = os.path.join(UPLOAD_FOLDER, user_id, old_name)
    new_path = os.path.join(UPLOAD_FOLDER, user_id, new_name)

    if os.path.exists(old_path):
        os.rename(old_path, new_path)
        return jsonify({"message": f"File {old_name} berhasil diubah menjadi {new_name}"}), 200
    else:
        return jsonify({"error": "File tidak ditemukan"}), 404

@app.route("/api/delete-file/<user_id>/<filename>", methods=["DELETE"])
@csrf.exempt
def delete_file(user_id, filename):
    file_path = os.path.join(UPLOAD_FOLDER, user_id, filename)

    if os.path.exists(file_path):
        os.remove(file_path)
        return jsonify({"message": f"File {filename} berhasil dihapus"}), 200
    else:
        return jsonify({"error": "File tidak ditemukan"}), 404

@app.route('/evaluate', methods=['POST'])
@csrf.exempt
def evaluate():
    data = request.json
    code = data['command']
    eval_result = evaluate_code(code)
    return jsonify(eval_result)

# Routing Bab 5   ======================================================

# Halaman Khusus Dashboard Students ==========================================================


@app.route("/dashboard_student/<int:user_id>", methods=["GET"])
@login_required
@role_required(0)
def dashboard_student(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    user = get_user_by_id(user_id)
    top_scores = get_top_quiz_scores_per_chapter(user_id)
    
    if user:
        return render_template('dashboard/student/dashboard.html', user=user, scores=top_scores)
    else:
        return "User tidak ditemukan", 404
    
@app.route("/dashboard_student/setting/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required(0)
def dashboard_student_setting(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    user = get_user_by_id(user_id)

    if request.method == "POST":
        full_name = request.form.get("full_name")
        nim = request.form.get("nim")
        email = request.form.get("email")
        new_password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if new_password != confirm_password:
            flash("Password dan Konfirmasi Password tidak cocok!", "danger")
            return render_template('dashboard/student/setting.html', user=user, user_id=user_id)

        # Update data profil
        user.full_name = full_name
        user.nim_nip = nim
        user.email = email

        # Update password jika tidak kosong
        if new_password.strip():
            user.password = generate_password_hash(new_password)

        try:
            db.session.commit()
            flash("Profil berhasil diperbarui", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Gagal memperbarui profil: {str(e)}", "danger")

        return redirect(url_for('dashboard_student_setting', user_id=user.id))

    return render_template('dashboard/student/setting.html', user=user, user_id=user_id)

@app.route('/dashboard_student/upload_profile_picture/<int:user_id>', methods=['POST'])
@login_required
def upload_profile_picture_student(user_id):
    file = request.files.get('profile_picture')
    user = User.query.get_or_404(user_id)

    if not file or file.filename == '':
        flash('Tidak ada file yang dipilih.', 'warning')
        return redirect(request.referrer)

    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
    filename = secure_filename(file.filename)
    ext = filename.rsplit('.', 1)[-1].lower()

    if ext not in allowed_extensions:
        flash('Format file tidak didukung. Gunakan PNG, JPG, JPEG, atau GIF.', 'danger')
        return redirect(request.referrer)

    try:
        image = Image.open(file)
        if image.width > 512 or image.height > 512:
            flash('Dimensi gambar maksimal 500x500 piksel.', 'danger')
            return redirect(request.referrer)

        # Simpan ke folder static/profile/img/
        upload_folder = os.path.join('resources', 'static', 'profile', 'img')
        os.makedirs(upload_folder, exist_ok=True)

        save_filename = f"user_{user.id}.{ext}"
        save_path = os.path.join(upload_folder, save_filename)
        image.save(save_path)

        # Update nama file di database
        user.img = save_filename
        db.session.commit()

        flash('Foto profil berhasil diperbarui.', 'success')
        return redirect(request.referrer)

    except Exception as e:
        flash(f'Gagal memproses gambar: {str(e)}', 'danger')
        return redirect(request.referrer)

    
@app.route("/dashboard_student/guide/<int:user_id>", methods=["GET"])
@login_required
@role_required(0)
def dashboard_student_guide(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    return render_template('dashboard/student/guide.html')


# Halaman Khusus Dashboard Students ==========================================================

# Halaman Khusus Dashboard Dosen =============================================================

@app.route("/dashboard_teacher/<int:user_id>", methods=["GET"])
@login_required
@role_required(1)
def dashboard_teacher(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    siswa = get_siswa_satu_kelas_dengan_guru(user_id)
    jumlah_kelas = get_jumlah_kelas_by_guru(user_id)
    jumlah_siswa = get_jumlah_siswa_by_guru(user_id)
    rata_rata_progres = get_rata_rata_progres_by_guru(user_id)

    if siswa is not None:
        return render_template(
            'dashboard/teacher/dashboard.html',
            siswa=siswa,
            jumlah_kelas=jumlah_kelas,
            jumlah_siswa=jumlah_siswa,
            rata_rata_progres=rata_rata_progres
        )
    else:
        return "User tidak ditemukan", 404

@app.route("/dashboard_teacher/score/<int:user_id>", methods=["GET"])
@login_required
@role_required(1)
def dashboard_teacher_score(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    user_class_names = get_nama_kelas_by_guru(user_id)
    top_scores = get_all_top_scores_by_guru(user_id)

    return render_template(
        'dashboard/teacher/list_score.html', 
        classes=user_class_names,
        top_scores=top_scores
    )

@app.route("/dashboard_teacher/class/<int:user_id>", methods=["GET"])
@login_required
@role_required(1)
def dashboard_teacher_class(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    kelas_info = get_kelas_detail_by_guru(user_id)

    return render_template(
        'dashboard/teacher/list_classes.html', kelas_info=kelas_info, user_id=user_id 
    )

@app.route("/dashboard_teacher/create_classes/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required(1)
def dashboard_teacher_create_classes(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    if request.method == "POST":
        nama_kelas = request.form.get("nama_kelas")
        kkm_kelas = request.form.get("kkm_kelas")

        if not nama_kelas:
            flash("Nama kelas tidak boleh kosong.", "danger")
            return redirect(url_for("dashboard_teacher_create_classes", user_id=user_id))

        hasil = tambah_kelas(nama_kelas, kkm_kelas, user_id)

        if hasil['status'] == 'success':
            flash("✅ Kelas berhasil ditambahkan!", "success")
        else:
            flash(f"⚠️ {hasil['message']}", "danger")

        return redirect(url_for("dashboard_teacher_create_classes", user_id=user_id))

    return render_template('dashboard/teacher/create_classes.html')

@app.route("/dashboard_teacher/edit_classes/<int:user_id>/<int:class_id>", methods=["GET", "POST"])
@login_required
@role_required(1)
def dashboard_teacher_edit_classes(user_id, class_id):
    # Pastikan guru hanya bisa mengedit kelas yang dia ajar
    if user_id != current_user.id:
        return render_template("403.html")

    # Ambil data kelas berdasarkan ID
    kelas = Classes.query.get_or_404(class_id)
    
    # Cek apakah kelas milik guru saat ini
    relasi = UserClasses.query.filter_by(user_id=user_id, class_id=class_id).first()
    if not relasi:
        return render_template("403.html")

    if request.method == "POST":
        nama_kelas_baru = request.form.get("nama_kelas")
        kkm_kelas_baru = request.form.get("kkm_kelas")

        # Update kelas dengan nama baru
        hasil = update_kelas(class_id, nama_kelas_baru, kkm_kelas_baru)

        flash(hasil['message'], hasil['status'])
        return redirect(url_for("dashboard_teacher_edit_classes", user_id=user_id, class_id=class_id))

    return render_template(
        'dashboard/teacher/edit_classes.html', 
        kelas=kelas,  # Kirim data kelas untuk ditampilkan di form
        kkm_kelas=kelas.kkm  # Ini ambil langsung dari field 'kkm'
    )

@app.route("/dashboard_teacher/delete_classes/<int:user_id>/<int:class_id>", methods=["POST"])
@login_required
@role_required(1)
def dashboard_teacher_delete_classes(user_id, class_id):
    if user_id != current_user.id:
        return render_template("403.html")

    # Panggil fungsi untuk menghapus kelas
    hasil = delete_kelas(class_id, user_id)

    if hasil['status'] == 'success':
        flash("Kelas berhasil dihapus!", "success")
    else:
        flash(f"Gagal menghapus kelas: {hasil['message']}", "danger")

    return redirect(url_for("dashboard_teacher_class", user_id=user_id))

@app.route("/dashboard_teacher/list_student/<int:user_id>", methods=["GET"])
@login_required
@role_required(1)
def dashboard_teacher_student(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    siswa = get_siswa_satu_kelas_dengan_guru(user_id)

    return render_template(
        'dashboard/teacher/list_student.html', siswa=siswa, user_id=user_id
    )
    
@app.route("/dashboard_teacher/edit_student/<int:student_id>", methods=["GET", "POST"])
@login_required
@role_required(1)
def dashboard_teacher_edit_student(student_id):
    student = User.query.get_or_404(student_id)

    # Ambil relasi kelas siswa saat ini
    relasi = UserClasses.query.filter_by(user_id=student.id).first()
    class_id = relasi.class_id if relasi else None

    # Ambil daftar kelas milik guru ini
    kelas_list = get_kelas_detail_by_guru(current_user.id)

    if request.method == "POST":
        new_class_id = request.form.get("class_id")
        new_email = request.form.get("email")
        new_nim = request.form.get("nim_nip")
        new_full_name = request.form.get("full_name")
        new_password = request.form.get("password")  # Ambil password dari form (opsional)

        # Update relasi kelas siswa
        UserClasses.query.filter_by(user_id=student.id).delete()
        if new_class_id:
            db.session.add(UserClasses(user_id=student.id, class_id=int(new_class_id)))

        # Update email, NIM, dan full_name
        student.email = new_email
        student.nim_nip = new_nim
        student.full_name = new_full_name

        # Update password jika diisi
        if new_password:
            student.password = generate_password_hash(new_password)

        db.session.commit()

        flash("Data siswa berhasil diperbarui", "success")
        return redirect(url_for("dashboard_teacher_student", user_id=current_user.id))

    return render_template(
        "dashboard/teacher/edit_student.html",
        student=student,
        kelas_list=kelas_list,
    )

@app.route("/dashboard_teacher/setting/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required(1)
def dashboard_teacher_setting(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    user = get_user_by_id(user_id)

    if request.method == "POST":
        new_password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if new_password != confirm_password:
            flash("Password dan Konfirmasi Password tidak cocok!", "danger")
            return render_template('dashboard/teacher/setting.html', user=user, user_id=user_id)

        # Hash password before saving it
        user.password = generate_password_hash(new_password)
        db.session.commit()

        flash("Password berhasil diperbarui", "success")
        return redirect(url_for('dashboard_teacher_setting', user_id=user.id))

    return render_template('dashboard/teacher/setting.html', user=user, user_id=user_id)

@app.route("/delete_akun/<int:user_id>", methods=["POST"])
@login_required
def delete_account(user_id):
    # Pastikan hanya user yang sesuai dengan user_id yang bisa menghapus akunnya
    if user_id != current_user.id:
        flash("Anda tidak memiliki izin untuk menghapus akun ini.", "danger")
        return redirect(url_for("dashboard_teacher_setting", user_id=current_user.id))

    # Hapus akun pengguna berdasarkan user_id
    user = User.query.get_or_404(user_id)  # Mencari user berdasarkan user_id
    db.session.delete(user)  # Menghapus akun pengguna dari database
    db.session.commit()

    flash("Akun Anda telah berhasil dihapus.", "success")
    logout_user()  # Logout setelah akun dihapus
    return redirect(url_for("index"))  # Redirect ke halaman utama setelah penghapusan

@app.route("/dashboard_teacher/guide/<int:user_id>", methods=["GET"])
@login_required
@role_required(1)
def dashboard_teacher_guide(user_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    return render_template('dashboard/teacher/guide.html')

# Halaman Khusus Dashboard Admin =============================================================

@app.route("/dashboard_admin/<int:user_id>", methods=["GET"])
@login_required
@role_required(2)
def dashboard_admin(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    stats = get_dashboard_stats()
    guru_data = get_guru_data()

    return render_template(
            'dashboard/admin/dashboard.html', **stats, guru_data=guru_data, user_id=user_id
        )
    
@app.route("/dashboard_admin/create_teacher/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_create_teacher(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    if request.method == "POST":
        return create_teacher_controller(request)

    tokens = get_token()
    classes = get_class()
    return render_template("dashboard/admin/create_teacher.html", tokens=tokens, classes=classes, user_id=user_id)

@app.route("/dashboard_admin/edit_teacher/<int:user_id>/<int:teacher_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_edit_teacher(user_id, teacher_id):
    if user_id != current_user.id:
        return render_template("403.html")

    teacher, kelas_diajar = get_teacher_and_classes(teacher_id)
    if not teacher:
        flash("Guru tidak ditemukan", "danger")
        return redirect(url_for("dashboard_admin", user_id=user_id))

    if request.method == "POST":
        update_teacher_data(teacher, request.form)
        flash("Data guru berhasil diperbarui", "success")
        return redirect(url_for("dashboard_admin", user_id=user_id))

    return render_template(
        "dashboard/admin/edit_teacher.html",
        teacher=teacher,
        kelas_diajar=kelas_diajar
    )

@app.route("/dashboard_admin/delete_teacher/<int:user_id>/<int:teacher_id>", methods=["POST"])
@login_required
@role_required(2)
def dashboard_admin_delete_teacher(user_id, teacher_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    return delete_teacher_controller(user_id, teacher_id)

@app.route("/dashboard_admin/list_student/<int:user_id>", methods=["GET"])
@login_required
@role_required(2)
def dashboard_admin_student(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    siswa = get_all_siswa()

    return render_template(
        'dashboard/admin/list_student.html', siswa=siswa, user_id=user_id
    )

@app.route("/dashboard_admin/create_student/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_create_student(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    if request.method == "POST":
        return create_student_controller(request)

    tokens = get_token()
    classes = get_class()
    return render_template("dashboard/admin/create_student.html", tokens=tokens, classes=classes, user_id=user_id)

@app.route("/dashboard_admin/edit_student/<int:user_id>/<int:student_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_edit_student(user_id, student_id):
    if user_id != current_user.id:
        return render_template("403.html")

    student, kelas_dimasuk = get_student_and_classes(student_id)
    if not student:
        flash("Guru tidak ditemukan", "danger")
        return redirect(url_for("dashboard_admin_student", user_id=user_id))

    if request.method == "POST":
        update_student_data(student, request.form)
        flash("Data guru berhasil diperbarui", "success")
        return redirect(url_for("dashboard_admin_student", user_id=user_id))

    return render_template(
        "dashboard/admin/edit_student.html",
        student=student,
        kelas_dimasuk=kelas_dimasuk
    )

@app.route("/dashboard_admin/delete_student/<int:user_id>/<int:student_id>", methods=["POST"])
@login_required
@role_required(2)
def dashboard_admin_delete_student(user_id, student_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    return delete_student_controller(user_id, student_id)

@app.route("/dashboard_admin/score/<int:user_id>", methods=["GET"])
@login_required
@role_required(2)
def dashboard_admin_score(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    top_scores = get_all_top_scores()
    classes = get_class()

    return render_template(
        'dashboard/admin/list_score.html', 
        top_scores=top_scores,
        classes=classes,
        user_id=user_id
    )

@app.route("/dashboard_admin/create_score/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_create_score(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    if request.method == "POST":
        return create_score_controller(request)

    return render_template("dashboard/admin/create_score.html", user_id=user_id)

@app.route("/dashboard_admin/edit_score/<int:user_id>/<int:score_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_edit_score(user_id, score_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    # Ambil data score berdasarkan score_id
    score = Score.query.get_or_404(score_id)

    # Kalau ada request POST, update data
    if request.method == "POST":
        update_score_data(score, request.form)
        flash("Data nilai berhasil diperbarui.", "success")
        return redirect(url_for("dashboard_admin_score", user_id=user_id))

    # Data bab
    chapters = {
        '1': 'Pendahuluan',
        '2': 'Jenis Citra',
        '3': 'Bit-Plane Slicing',
        '4': 'Steganografi',
        '5': 'Penutup'
    }

    return render_template("dashboard/admin/edit_score.html", score=score, user_id=user_id, chapters=chapters)

@app.route("/dashboard_admin/delete_score/<int:user_id>/<int:score_id>", methods=["POST"])
@login_required
@role_required(2)
def dashboard_admin_delete_score(user_id, score_id):
    if user_id != current_user.id:
        return render_template("403.html")

    return delete_score_controller(user_id, score_id)

@app.route("/dashboard_admin/classes/<int:user_id>", methods=["GET"])
@login_required
@role_required(2)
def dashboard_admin_classes(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    classes = get_class()

    return render_template(
        'dashboard/admin/list_classes.html',
        classes=classes,
        user_id=user_id
    )

@app.route("/dashboard_admin/create_classes/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_create_classes(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    if request.method == "POST":
        return create_classes_controller(request)

    return render_template("dashboard/admin/create_classes.html", user_id=user_id)

@app.route("/dashboard_admin/edit_classes/<int:user_id>/<int:classes_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_edit_classes(user_id, classes_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    # Ambil data classes berdasarkan classes_id
    classes = Classes.query.get_or_404(classes_id)

    # Kalau ada request POST, update data
    if request.method == "POST":
        update_classes_data(classes, request.form)
        flash("Data kelas berhasil diperbarui.", "success")
        return redirect(url_for("dashboard_admin_classes", user_id=user_id))

    return render_template("dashboard/admin/edit_classes.html", classes=classes, user_id=user_id)

@app.route("/dashboard_admin/delete_classes/<int:user_id>/<int:classes_id>", methods=["POST"])
@login_required
@role_required(2)
def dashboard_admin_delete_classes(user_id, classes_id):
    if user_id != current_user.id:
        return render_template("403.html")

    return delete_classes_controller(user_id, classes_id)

@app.route("/dashboard_admin/token/<int:user_id>", methods=["GET"])
@login_required
@role_required(2)
def dashboard_admin_token(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    tokens = get_all_token()

    return render_template(
        'dashboard/admin/list_token.html',
        tokens=tokens,
        user_id=user_id,
        current_time=datetime.utcnow()
    )

@app.route("/dashboard_admin/create_token/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_create_token(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    if request.method == "POST":
        return create_token_controller(request)

    return render_template("dashboard/admin/create_token.html", user_id=user_id)

@app.route("/dashboard_admin/edit_token/<int:user_id>/<int:token_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_edit_token(user_id, token_id):
    if user_id != current_user.id:
        return render_template("403.html")
    
    token = Token.query.get_or_404(token_id)

    if request.method == "POST":
        update_token_data(token, request.form)
        flash("Token berhasil diperbarui.", "success")
        return redirect(url_for("dashboard_admin_token", user_id=user_id))

    return render_template("dashboard/admin/edit_token.html", token=token, user_id=user_id)

@app.route("/dashboard_admin/setting/<int:user_id>", methods=["GET", "POST"])
@login_required
@role_required(2)
def dashboard_admin_setting(user_id):
    if user_id != current_user.id:
        return render_template("403.html")

    user = get_user_by_id(user_id)

    if request.method == "POST":
        full_name = request.form.get("full_name")
        nim = request.form.get("nim")
        email = request.form.get("email")
        new_password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if new_password != confirm_password:
            flash("Password dan Konfirmasi Password tidak cocok!", "danger")
            return render_template('dashboard/admin/setting.html', user=user, user_id=user_id)

        # Update data profil
        user.full_name = full_name
        user.nim_nip = nim
        user.email = email

        # Update password jika tidak kosong
        if new_password.strip():
            user.password = generate_password_hash(new_password)

        try:
            db.session.commit()
            flash("Profil berhasil diperbarui", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Gagal memperbarui profil: {str(e)}", "danger")

        return redirect(url_for('dashboard_admin_setting', user_id=user.id))

    return render_template('dashboard/admin/setting.html', user=user, user_id=user_id)

@app.route('/dashboard_admin/upload_profile_picture/<int:user_id>', methods=['POST'])
@login_required
def upload_profile_picture(user_id):
    file = request.files.get('profile_picture')
    user = User.query.get_or_404(user_id)

    if not file or file.filename == '':
        flash('Tidak ada file yang dipilih.', 'warning')
        return redirect(request.referrer)

    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
    filename = secure_filename(file.filename)
    ext = filename.rsplit('.', 1)[-1].lower()

    if ext not in allowed_extensions:
        flash('Format file tidak didukung. Gunakan PNG, JPG, JPEG, atau GIF.', 'danger')
        return redirect(request.referrer)

    try:
        image = Image.open(file)
        if image.width > 500 or image.height > 500:
            flash('Dimensi gambar maksimal 500x500 piksel.', 'danger')
            return redirect(request.referrer)

        # Simpan ke folder static/profile/img/
        upload_folder = os.path.join('resources', 'static', 'profile', 'img')
        os.makedirs(upload_folder, exist_ok=True)

        save_filename = f"user_{user.id}.{ext}"
        save_path = os.path.join(upload_folder, save_filename)
        image.save(save_path)

        # Update nama file di database
        user.img = save_filename
        db.session.commit()

        flash('Foto profil berhasil diperbarui.', 'success')
        return redirect(request.referrer)

    except Exception as e:
        flash(f'Gagal memproses gambar: {str(e)}', 'danger')
        return redirect(request.referrer)
