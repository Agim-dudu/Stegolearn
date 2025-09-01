import os
import io
import contextlib
import numpy as np
import cv2
from PIL import Image
from flask import session, request, url_for, render_template

# Konfigurasi folder upload dan output
UPLOAD_FOLDER_BITPLANE = 'resources/static/Bitplane/uploads'
OUTPUT_FOLDER_BITPLANE = 'resources/static/Bitplane/output'

# Pastikan folder upload dan output ada
os.makedirs(UPLOAD_FOLDER_BITPLANE, exist_ok=True)
os.makedirs(OUTPUT_FOLDER_BITPLANE, exist_ok=True)

def upload_image_grayscale_to_bitplane(user_id):
    if 'image' not in request.files:
        session['error'] = 'Tidak ada file yang diunggah.'
        return None

    file = request.files['image']
    if file.filename == '':
        session['error'] = 'Nama file kosong.'
        return None

    # Validasi ekstensi file
    allowed_extensions = {'png', 'jpg', 'jpeg'}
    ext = file.filename.rsplit('.', 1)[-1].lower()
    if ext not in allowed_extensions:
        session['error'] = 'Format file tidak didukung. Hanya PNG, JPG, dan JPEG yang diperbolehkan.'
        return None

    # Simpan file upload
    filename = f"{user_id}_grayscale.{ext}"
    user_upload_dir = os.path.join(UPLOAD_FOLDER_BITPLANE, str(user_id))
    os.makedirs(user_upload_dir, exist_ok=True)
    upload_path = os.path.join(user_upload_dir, filename)
    file.save(upload_path)

    # Baca gambar dengan OpenCV
    img = cv2.imread(upload_path, cv2.IMREAD_GRAYSCALE)

    # Cek ukuran gambar
    max_size = 512
    if img.shape[0] > max_size or img.shape[1] > max_size:
        session['error'] = f'Ukuran gambar terlalu besar ({img.shape[1]}x{img.shape[0]} px). Maksimum 500x500 px.'
        return None

    # Buat folder output untuk bitplane user
    user_output_dir = os.path.join(OUTPUT_FOLDER_BITPLANE, str(user_id))
    os.makedirs(user_output_dir, exist_ok=True)

    # Bersihkan output folder user sebelumnya
    for f in os.listdir(user_output_dir):
        os.remove(os.path.join(user_output_dir, f))

    # Proses bit-plane slicing
    for i in range(8):
        bit_mask = 1 << i
        bit_plane = (img & bit_mask) >> i
        bit_image = (bit_plane * 255).astype(np.uint8)

        # Simpan hasil ke file
        output_filename = f'bitplane_{i}.png'
        output_path = os.path.join(user_output_dir, output_filename)
        cv2.imwrite(output_path, bit_image)
        
    print(user_output_dir)

    return user_output_dir