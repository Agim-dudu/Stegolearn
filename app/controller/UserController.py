from app.model.user import User
from app.model.tokens import Token
from app.model.classes import Classes
from app.model.class_users import UserClasses
from app.controller.StegolabsController import user_sandboxes, UPLOAD_FOLDER
from flask import request, redirect, url_for, flash, jsonify, session
import os
import shutil
from flask_login import current_user
from flask_login import login_user, logout_user
from app import response, app, db
import uuid
from datetime import datetime, timedelta
from flask_jwt_extended import create_access_token, create_refresh_token

def register():
    try:
        full_name = request.form.get('full_name')
        nim_nip = request.form.get('nim_nip')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        token = request.form.get('token')
        classes = request.form.getlist('classes')  # Mengambil nama kelas yang dipilih (sebagai list)

        # Validasi input
        if not (full_name and nim_nip and email and password and confirm_password and token and classes):
            flash('Semua field harus diisi.', 'danger')
            return redirect(url_for('register'))

        if password != confirm_password:
            flash('Kata sandi dan konfirmasi kata sandi tidak cocok.', 'danger')
            return redirect(url_for('register'))

        # Memeriksa apakah NIM/NIP atau email sudah terdaftar
        if User.query.filter_by(nim_nip=nim_nip).first():
            flash('Mahasiswa terindikasi sudah terdaftar.', 'danger')
            return redirect(url_for('register'))
        
        if User.query.filter_by(email=email).first():
            flash('Mahasiswa terindikasi sudah terdaftar.', 'danger')
            return redirect(url_for('register'))

        # Pengecekan apakah token valid dan belum kadaluarsa
        token_record = Token.query.filter_by(token=token).first()  # Misal Token adalah model untuk tabel token
        if not token_record:
            flash('Token tidak valid.', 'danger')
            return redirect(url_for('register'))

        if token_record.expires_at < datetime.utcnow():
            flash('Token sudah kedaluwarsa.', 'danger')
            return redirect(url_for('register'))

        # Pengecekan apakah kelas yang dipilih valid
        invalid_classes = []
        for class_name in classes:
            class_obj = Classes.query.filter_by(classes=class_name).first()  # Mencari berdasarkan nama kelas
            if not class_obj:
                invalid_classes.append(class_name)

        if invalid_classes:
            flash(f'Kelas {", ".join(invalid_classes)} tidak ditemukan.', 'danger')
            return redirect(url_for('register'))

        # Membuat objek User
        user = User(
            full_name=full_name,
            nim_nip=nim_nip,
            email=email,
            password=password,
            token=token,
            role=0  # Menetapkan role sebagai user (0)
        )
        user.set_password(password)  # Enkripsi password

        # Menambahkan user ke database
        db.session.add(user)
        db.session.commit()

        # Menambahkan relasi User dengan kelas yang dipilih
        for class_name in classes:
            class_obj = Classes.query.filter_by(classes=class_name).first()
            user_class = UserClasses(user_id=user.id, class_id=class_obj.id)
            db.session.add(user_class)

        db.session.commit()

        flash('Pendaftaran berhasil! Silakan login.', 'success')
        return redirect(url_for('login'))

    except Exception as e:
        print(e)
        flash('Terjadi kesalahan saat pendaftaran.', 'danger')
        return redirect(url_for('register'))

def login_mahasiswa():
    try:
        nim_nip = request.form.get('nim_nip')
        password = request.form.get('password')

        if not nim_nip or not password:
            flash('NIM dan Password harus diisi.', 'danger')
            return redirect(url_for('login'))

        user = User.query.filter_by(nim_nip=nim_nip).first()

        if not user or not user.check_password(password):
            flash('NIM atau Password salah.', 'danger')
            return redirect(url_for('login'))

        # Tambahan: cek apakah role user adalah 0 (mahasiswa)
        if user.role != 0:
            flash('Akun Anda bukan mahasiswa.', 'danger')
            return redirect(url_for('login'))

        # Atur lifetime sesi menjadi 7 hari
        print(app.permanent_session_lifetime)  # Akan tampil timedelta(2 days, 0:00:00)

        # Simpan data user ke session
        session['id'] = user.id

        # Login Flask-Login
        login_user(user)  # Menggunakan remember=True untuk login

        flash('Login berhasil!', 'success')
        return redirect(url_for('index'))

    except Exception as e:
        print(e)
        flash('Terjadi kesalahan saat login.', 'danger')
        return redirect(url_for('login'))
    
def login_teacher():
    try:
        nim_nip = request.form.get('nim_nip')
        password = request.form.get('password')

        if not nim_nip or not password:
            flash('NIDN dan Password harus diisi.', 'danger')
            return redirect(url_for('login_teacher'))

        user = User.query.filter_by(nim_nip=nim_nip).first()

        if not user or not user.check_password(password):
            flash('NIDN atau Password salah.', 'danger')
            return redirect(url_for('login_teacher'))

        # Tambahan: cek apakah role user adalah 1 (dosen)
        if user.role != 1:
            flash('Akun Anda bukan dosen.', 'danger')
            return redirect(url_for('login_teacher'))

        # Atur lifetime sesi menjadi 7 hari
        print(app.permanent_session_lifetime)  # Akan tampil timedelta(2 days, 0:00:00)

        # Simpan data user ke session
        session['id'] = user.id

        # Login Flask-Login
        login_user(user)  # Menggunakan remember=True untuk login

        flash('Login berhasil!', 'success')
        return redirect(url_for('index'))

    except Exception as e:
        print(e)
        flash('Terjadi kesalahan saat login.', 'danger')
        return redirect(url_for('login_teacher'))
    
    
def login_admin():
    try:
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            flash('Email dan Password harus diisi.', 'danger')
            return redirect(url_for('login_admin'))

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash('Email atau Password salah.', 'danger')
            return redirect(url_for('login_admin'))

        # Tambahan: cek apakah role user adalah 2 (admin)
        if user.role != 2:
            flash('Akun Anda bukan admin.', 'danger')
            return redirect(url_for('login_admin'))

        # Atur lifetime sesi menjadi 7 hari
        print(app.permanent_session_lifetime)  # Akan tampil timedelta(2 days, 0:00:00)

        # Simpan data user ke session
        session['id'] = user.id

        # Login Flask-Login
        login_user(user)  # Menggunakan remember=True untuk login_admin

        flash('Login berhasil!', 'success')
        return redirect(url_for('index'))

    except Exception as e:
        print(e)
        flash('Terjadi kesalahan saat login_admin.', 'danger')
        return redirect(url_for('login_admin'))
    

def delete_user_folder(user_id):
    user_output_folder = os.path.join(UPLOAD_FOLDER, str(user_id))
    if os.path.exists(user_output_folder):
        shutil.rmtree(user_output_folder, ignore_errors=True)
    
    # Juga hapus sandbox dari memori
    user_sandboxes.pop(str(user_id), None)

    # Tambahan: Hapus folder Bitplane dan RGBEkstract
    bitplane_upload = os.path.join('resources/static/Bitplane/uploads', str(user_id))
    bitplane_output = os.path.join('resources/static/Bitplane/output', str(user_id))
    rgb_upload = os.path.join('resources/static/RGBEkstract/uploads', str(user_id))
    rgb_output = os.path.join('resources/static/RGBEkstract/output', str(user_id))

    for folder in [bitplane_upload, bitplane_output, rgb_upload, rgb_output]:
        if os.path.exists(folder):
            shutil.rmtree(folder, ignore_errors=True)

def logout():
    user_id = str(current_user.id)
    # Hapus folder sandbox user
    delete_user_folder(user_id)
    logout_user()
    flash('Anda telah berhasil logout.', 'success')
    return redirect(url_for('index'))
