import os
import io
import contextlib
import numpy as np
import cv2
from PIL import Image
from flask import session, request, url_for, render_template

# Konfigurasi folder upload dan output
UPLOAD_FOLDER_RGB = "resources/static/RGBEkstract/uploads"
OUTPUT_FOLDER_RGB = "resources/static/RGBEkstract/output"

# Pastikan folder upload dan output ada
os.makedirs(UPLOAD_FOLDER_RGB, exist_ok=True)
os.makedirs(OUTPUT_FOLDER_RGB, exist_ok=True)

def upload_image_rgb_to_ekstract(user_id):
    if 'image' not in request.files:
        session['error'] = 'Tidak ada file yang diunggah.'
        return None

    file = request.files['image']
    if file.filename == '':
        session['error'] = 'Nama file kosong.'
        return None

    allowed_extensions = {'png', 'jpg', 'jpeg'}
    ext = file.filename.rsplit('.', 1)[-1].lower()
    if ext not in allowed_extensions:
        session['error'] = 'Format file tidak didukung. Hanya PNG, JPG, dan JPEG yang diperbolehkan.'
        return None

    # Simpan file upload
    filename = f"{user_id}_rgb.{ext}"
    user_upload_dir = os.path.join(UPLOAD_FOLDER_RGB, str(user_id))
    os.makedirs(user_upload_dir, exist_ok=True)
    upload_path = os.path.join(user_upload_dir, filename)
    file.save(upload_path)

    # Baca gambar RGB
    img = cv2.imread(upload_path)
    if img is None:
        session['error'] = 'Gagal membaca gambar.'
        return None

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    max_size = 512
    if img_rgb.shape[0] > max_size or img_rgb.shape[1] > max_size:
        session['error'] = f'Ukuran gambar terlalu besar ({img_rgb.shape[1]}x{img_rgb.shape[0]} px). Maksimum 500x500 px.'
        return None

    # Buat folder output
    user_output_dir = os.path.join(OUTPUT_FOLDER_RGB, str(user_id))
    os.makedirs(user_output_dir, exist_ok=True)

    # Bersihkan folder output sebelumnya
    for f in os.listdir(user_output_dir):
        os.remove(os.path.join(user_output_dir, f))

    # Pisah channel R, G, B
    R, G, B = cv2.split(img_rgb)

    # Buat gambar dengan hanya satu channel dan dua lainnya di-set 0
    zeros = np.zeros_like(R)
    red_img = cv2.merge([R, zeros, zeros])
    green_img = cv2.merge([zeros, G, zeros])
    blue_img = cv2.merge([zeros, zeros, B])

    # Simpan masing-masing channel sebagai gambar
    cv2.imwrite(os.path.join(user_output_dir, 'Red.png'), cv2.cvtColor(red_img, cv2.COLOR_RGB2BGR))
    cv2.imwrite(os.path.join(user_output_dir, 'Green.png'), cv2.cvtColor(green_img, cv2.COLOR_RGB2BGR))
    cv2.imwrite(os.path.join(user_output_dir, 'Blue.png'), cv2.cvtColor(blue_img, cv2.COLOR_RGB2BGR))

    print(user_output_dir)
    return user_output_dir