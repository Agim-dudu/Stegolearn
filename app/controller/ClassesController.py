from flask import request, jsonify
from app import db
from app.model.classes import Classes  # Pastikan model Classes diimpor

def CreateSampleClass():
    try:
        # Mengambil data dari form request
        class_name = request.form.get('class_name')
        
        if not class_name:
            return jsonify({'status': 'error', 'message': 'Nama kelas tidak boleh kosong.'})
        
        # Membuat objek Classes
        new_class = Classes(classes=class_name)

        # Menambahkan kelas ke database
        db.session.add(new_class)
        db.session.commit()

        return jsonify({'status': 'success', 'message': 'Sukses Menambahkan Data Kelas!'})
    except Exception as e:
        print(e)
        return jsonify({'status': 'error', 'message': 'Terjadi kesalahan saat menambahkan data kelas.'})
