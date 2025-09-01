from flask import request, jsonify
from app import db
from datetime import datetime
from app.model.tokens import Token  # Pastikan model Token diimpor

def CreateSampleToken():
    try:
        # Mengambil data dari form request
        token_str = request.form.get('nama_token')
        expires_at_str = request.form.get('expired')
        
        # Parsing tanggal kedaluwarsa dari string jika perlu
        # Misalnya, jika formatnya adalah 'YYYY-MM-DD HH:MM:SS'
        if expires_at_str:
            expires_at = datetime.strptime(expires_at_str, '%Y-%m-%d %H:%M:%S')
        else:
            expires_at = None

        # Membuat objek Token
        token = Token(token=token_str, expires_at=expires_at)

        # Menambahkan token ke database
        db.session.add(token)
        db.session.commit()

        return jsonify({'status': 'success', 'message': 'Sukses Menambahkan Data Token!'})
    except Exception as e:
        print(e)
        return jsonify({'status': 'error', 'message': 'Terjadi kesalahan saat menambahkan data token.'})
