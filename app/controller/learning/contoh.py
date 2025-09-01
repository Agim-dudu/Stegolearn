import os
import io
import re
import contextlib
import glob
import numpy as np
import cv2
import matplotlib
matplotlib.use('Agg')  # Gunakan backend tanpa GUI
import matplotlib.pyplot as plt
from stegano import lsb
from PIL import Image
from flask import session, request, url_for, render_template, current_app
from flask_login import current_user

BASE_OUTPUT_FOLDER = "resources/static/output"

def execute_code_contoh():
    user_id = str(current_user.id)
    user_output_folder = os.path.join(BASE_OUTPUT_FOLDER, user_id)

    os.makedirs(user_output_folder, exist_ok=True)

    # Hapus semua file gambar sebelumnya sebelum eksekusi baru
    for file in glob.glob(os.path.join(user_output_folder, "*.png")) + glob.glob(os.path.join(user_output_folder, "*.jpg")):
        os.remove(file)

    # Default nama file gambar
    default_filename = "output_plot.png"
    output_image_path = os.path.join(user_output_folder, default_filename)

    output = io.StringIO()
    code = request.form.get("code1")

    # Ambil nama file dari input pengguna, jika ada
    user_filename = request.form.get("filename", "").strip()
    if user_filename:
        # Pastikan ekstensi .png atau .jpg, jika tidak tambahkan .png
        if not user_filename.endswith(('.png', '.jpg')):
            user_filename += '.png'
        output_image_path = os.path.join(user_output_folder, user_filename)

    sandbox = {
        "Image": Image,
        "np": np,
        "cv2": cv2,
        "lsb": lsb,
        "os": os,
        "output_folder": user_output_folder,
        "plt": plt
    }

    try:
        with contextlib.redirect_stdout(output):
            # Periksa apakah kode mengandung plt.savefig() dengan nama file
            save_pattern = re.compile(r'plt\.savefig\("([^"]+)"\)')
            match = save_pattern.search(code)

            if match:
                # Ambil nama file yang diberikan dalam plt.savefig("nama.png")
                filename = match.group(1)
                modified_code = code.replace(
                    f'plt.savefig("{filename}")',
                    f'plt.savefig(os.path.join(output_folder, "{filename}"))\nplt.close()'
                )
            else:
                # Jika tidak ada nama file, gunakan default atau nama pengguna yang dimasukkan
                modified_code = code + f'\nplt.savefig(os.path.join(output_folder, "{os.path.basename(output_image_path)}"))\nplt.close()'

            # Jalankan kode dalam sandbox
            exec(modified_code, sandbox)

    except Exception as e:
        output.write(f"Error: {str(e)}")

    # Debugging: Periksa gambar yang disimpan
    print(f"Output folder: {user_output_folder}")
    print(f"Output image path: {output_image_path}")

    # Pencarian gambar dalam folder output
    processed_image_path = None
    for file in os.listdir(user_output_folder):
        if file.endswith(".png") or file.endswith(".jpg"):
            processed_image_path = os.path.join(user_output_folder, file)
            break  # Mengambil gambar pertama yang ditemukan

    # Konversi path ke URL agar bisa ditampilkan di HTML
    image_url = None
    if processed_image_path:
        # Debugging: Pastikan path gambar yang ditemukan benar
        print(f"Processed image path: {processed_image_path}")
        # Pastikan menggunakan '/' di path
        image_url = url_for('static', filename=f'static/output/{user_id}/{os.path.basename(processed_image_path)}')
        image_url_upload = url_for('static', filename=f'static/upload/{user_id}/{os.path.basename(processed_image_path)}')

    # Debugging: Cek apakah URL gambar ditemukan
    print(f"Image URL: {image_url}")

    return render_template(
        "learning/Bab2/03.html",
        output=output.getvalue(),
        code=code,
        image_path=image_url
    )
    
def execute_code_learning_26():
    user_id = str(current_user.id)
    user_output_folder = os.path.join(BASE_OUTPUT_FOLDER, user_id)

    os.makedirs(user_output_folder, exist_ok=True)

    # Hapus semua file gambar sebelumnya
    for file in glob.glob(os.path.join(user_output_folder, "*.png")) + glob.glob(os.path.join(user_output_folder, "*.jpg")):
        os.remove(file)

    output = io.StringIO()
    code = request.form.get("code2")

    sandbox = {
        "Image": Image,
        "np": np,
        "cv2": cv2,
        "lsb": lsb,  # Modul stegano.lsb untuk steganografi
        "os": os,  # Untuk manajemen file
        "output_folder": user_output_folder,  # Folder penyimpanan gambar
    }

    try:
        with contextlib.redirect_stdout(output):
            # Periksa apakah kode mengandung secret.save()
            save_pattern = re.compile(r'secret\.save\("([^"]+)"\)')
            match = save_pattern.search(code)

            if match:
                filename = match.group(1)  
                modified_code = code.replace(
                    f'secret.save("{filename}")',
                    f'secret.save(os.path.join(output_folder, "{filename}"))'
                )
            else:
                filename = None  # Tidak ada file gambar yang disimpan
                modified_code = code  

            # Jalankan kode dalam sandbox
            exec(modified_code, sandbox)

    except Exception as e:
        output.write(f"Error: {str(e)}")

    # Cari gambar yang dihasilkan
    processed_image_path = None
    if filename:
        for file in os.listdir(user_output_folder):
            if file.endswith(".png") or file.endswith(".jpg"):
                processed_image_path = os.path.join(user_output_folder, file)
                break  

    # Konversi path ke URL agar bisa ditampilkan di HTML
    image_url = None
    image_upload = None  # Hanya diatur jika ada gambar

    if processed_image_path:
        image_url = url_for('static', filename=f'static/output/{user_id}/{os.path.basename(processed_image_path)}')
        image_upload = url_for('static', filename=f'static/uploads/{user_id}/uploaded_image.png')

    return render_template(
        "learning/Bab5/06.html",
        output=output.getvalue(),  # Tampilkan teks output dari kode pengguna
        code=code,  # Tampilkan kode pengguna
        image_upload=image_upload if processed_image_path else None,  # Tampilkan jika ada gambar
        image_path=image_url  # Tampilkan gambar jika ada
    )
    
    
def execute_code_learning_13():
    user_id = str(current_user.id)  # Ambil ID user dari current_user
    user_output_folder = os.path.join(BASE_OUTPUT_FOLDER, user_id)

    # Membuat folder untuk output jika belum ada
    os.makedirs(user_output_folder, exist_ok=True)

    output = io.StringIO()

    # Ambil kode dari form
    code = request.form.get("code4")  # Ambil kode yang dikirim pengguna

    # Sandbox variabel dan modul
    sandbox = {
        "Image": Image,  # Modul dari Pillow
        "np": np,  # NumPy untuk array
        "cv2": cv2,  # OpenCV untuk pengolahan gambar
        "processed_image": None,  # Gambar hasil pemrosesan
    }

    try:
        # Redirect stdout untuk menangkap output
        with contextlib.redirect_stdout(output):
            exec(code, sandbox)  # Eksekusi kode pengguna di sandbox
    except Exception as e:
        # Tangkap error dan tambahkan ke output
        output.write(f"Error: {str(e)}")

    # Jika gambar berhasil diproses, simpan dan kirimkan path-nya
    if sandbox.get('processed_image') is not None:
        processed_image = sandbox['processed_image']
        
        # Debugging output
        output.write(f"Processed image type: {type(processed_image)}\n")

        # Pastikan processed_image adalah objek yang benar
        if isinstance(processed_image, Image.Image):
            # Jika hasilnya adalah objek Image dari PIL, simpan langsung
            output_image_path = os.path.join(user_output_folder, "processed_image.png")
            processed_image.save(output_image_path)
        elif isinstance(processed_image, np.ndarray):
            # Jika hasilnya adalah array NumPy (seperti gambar dari OpenCV)
            processed_image = Image.fromarray(processed_image)  # Convert ke format PIL Image
            output_image_path = os.path.join(user_output_folder, "processed_image.png")
            processed_image.save(output_image_path)
        elif isinstance(processed_image, tuple):
            # Jika hasilnya adalah tuple (seperti dari cv2.threshold), ambil nilai pertama
            processed_image = processed_image[1]  # Nilai pertama adalah gambar yang sudah diproses
            processed_image = Image.fromarray(processed_image)  # Convert ke format PIL Image
            output_image_path = os.path.join(user_output_folder, "processed_image.png")
            processed_image.save(output_image_path)
        else:
            output.write("Error: processed_image tidak valid, tidak dapat disimpan.")
            output_image_path = None
    else:
        output.write("Error: processed_image tidak ditemukan atau tidak diproses dengan benar.")
        output_image_path = None

    # Ganti backslash dengan slash untuk path URL
    if output_image_path:
        image_url = url_for('static', filename=f'static/output/{user_id}/processed_image.png')
        image_url_upload = url_for('static', filename=f'static/uploads/{user_id}/uploaded_image.png')
        image_path = output_image_path.replace(os.sep, '/')
    else:
        image_url = None
        image_path = None
        image_url_upload = None

    return render_template(
        "learning/Bab3/04.html",
        output=output.getvalue(),  # Kirimkan output ke template
        code=code,  # Kirimkan kode yang diinputkan kembali ke template
        image_path_upload = image_url_upload,
        image_path=image_url,  # Kirimkan URL gambar untuk ditampilkan
        image_full_path=image_path  # Kirimkan path lengkap gambar
    )

def execute_code_learning_18():
    user_id = str(current_user.id)  # Ambil ID user dari current_user
    user_output_folder = os.path.join(BASE_OUTPUT_FOLDER, user_id)

    # Membuat folder untuk output jika belum ada
    os.makedirs(user_output_folder, exist_ok=True)

    output = io.StringIO()

    # Ambil kode dari form
    code = request.form.get("code1")  # Ambil kode yang dikirim pengguna

    # Sandbox variabel dan modul
    sandbox = {
        "Image": Image,  # Modul dari Pillow
        "np": np,  # NumPy untuk array
        "cv2": cv2,  # OpenCV untuk pengolahan gambar
        "processed_image": None,  # Gambar hasil pemrosesan
    }

    try:
        # Redirect stdout untuk menangkap output
        with contextlib.redirect_stdout(output):
            exec(code, sandbox)  # Eksekusi kode pengguna di sandbox
    except Exception as e:
        # Tangkap error dan tambahkan ke output
        output.write(f"Error: {str(e)}")

    # Jika gambar berhasil diproses, simpan dan kirimkan path-nya
    if sandbox.get('processed_image') is not None:
        processed_image = sandbox['processed_image']
        
        # Debugging output
        output.write(f"Processed image type: {type(processed_image)}\n")

        # Pastikan processed_image adalah objek yang benar
        if isinstance(processed_image, Image.Image):
            # Jika hasilnya adalah objek Image dari PIL, simpan langsung
            output_image_path = os.path.join(user_output_folder, "processed_image.png")
            processed_image.save(output_image_path)
        elif isinstance(processed_image, np.ndarray):
            # Jika hasilnya adalah array NumPy (seperti gambar dari OpenCV)
            processed_image = Image.fromarray(processed_image)  # Convert ke format PIL Image
            output_image_path = os.path.join(user_output_folder, "processed_image.png")
            processed_image.save(output_image_path)
        elif isinstance(processed_image, tuple):
            # Jika hasilnya adalah tuple (seperti dari cv2.threshold), ambil nilai pertama
            processed_image = processed_image[1]  # Nilai pertama adalah gambar yang sudah diproses
            processed_image = Image.fromarray(processed_image)  # Convert ke format PIL Image
            output_image_path = os.path.join(user_output_folder, "processed_image.png")
            processed_image.save(output_image_path)
        else:
            output.write("Error: processed_image tidak valid, tidak dapat disimpan.")
            output_image_path = None
    else:
        output.write("Error: processed_image tidak ditemukan atau tidak diproses dengan benar.")
        output_image_path = None

    # Ganti backslash dengan slash untuk path URL
    if output_image_path:
        image_url = url_for('static', filename=f'static/output/{user_id}/processed_image.png')
        image_url_upload = url_for('static', filename=f'static/uploads/{user_id}/uploaded_image.png')
        image_path = output_image_path.replace(os.sep, '/')
    else:
        image_url = None
        image_path = None
        image_url_upload = None

    return render_template(
        "learning/Bab4/03.html",
        output=output.getvalue(),  # Kirimkan output ke template
        code=code,  # Kirimkan kode yang diinputkan kembali ke template
        image_path_upload = image_url_upload,
        image_path=image_url,  # Kirimkan URL gambar untuk ditampilkan
        image_full_path=image_path  # Kirimkan path lengkap gambar
    )





