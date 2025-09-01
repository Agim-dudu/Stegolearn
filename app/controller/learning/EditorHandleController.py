import os
import io
import re
import contextlib
import glob
import numpy as np
import cv2
from stegano import lsb
import matplotlib

matplotlib.use("Agg")  # Gunakan backend tanpa GUI
import matplotlib.pyplot as plt
from PIL import Image
from flask import session, request, url_for, render_template, current_app, redirect
from flask_login import current_user
from werkzeug.utils import secure_filename  # Pastikan ini diimpor

BASE_OUTPUT_FOLDER = "resources/static/output"
BASE_CODE_FOLDER = "resources/static/code"
BASE_UPLOAD_FOLDER = "resources/static/users"


def upload_image():
    user_id = str(current_user.id)
    user_upload_folder = os.path.join(BASE_UPLOAD_FOLDER, user_id)

    # Log folder untuk memastikan path benar
    print(f"User upload folder: {user_upload_folder}")

    # Pastikan folder user ada, jika tidak, buat folder baru
    os.makedirs(user_upload_folder, exist_ok=True)

    # Menghapus semua file dalam folder pengguna sebelum menyimpan yang baru
    for file in os.listdir(user_upload_folder):
        file_path = os.path.join(user_upload_folder, file)
        if os.path.isfile(file_path):
            os.remove(file_path)

    if "image" not in request.files:
        return {"error": "Tidak ada file yang diunggah"}, 400

    file = request.files["image"]
    if file.filename == "":
        return {"error": "Nama file kosong"}, 400

    # Menggunakan secure_filename untuk mencegah eksploitasi nama file
    filename = secure_filename(file.filename)
    file_path = os.path.join(user_upload_folder, filename)  # Simpan ke folder user
    file.save(file_path)

    session["saved_input_image_path"] = file_path.replace(os.sep, "/")

    return {"path": session["saved_input_image_path"]}


def execute_code_learning_07():
    user_id = str(current_user.id)
    user_output_folder = os.path.join(BASE_OUTPUT_FOLDER, user_id)
    user_output_code = os.path.join(BASE_CODE_FOLDER, user_id)

    os.makedirs(user_output_folder, exist_ok=True)
    os.makedirs(user_output_code, exist_ok=True)

    # Hapus semua file gambar sebelumnya sebelum eksekusi baru
    for file in glob.glob(os.path.join(user_output_folder, "*.png")) + glob.glob(
        os.path.join(user_output_folder, "*.jpg")
    ):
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
        if not user_filename.endswith((".png", ".jpg")):
            user_filename += ".png"
        output_image_path = os.path.join(user_output_folder, user_filename)

    sandbox = {
        "Image": Image,
        "np": np,
        "cv2": cv2,
        "lsb": lsb,
        "os": os,
        "plt": plt,
        "output_folder": user_output_folder,
    }

    try:
        with contextlib.redirect_stdout(output):
            # Periksa apakah kode mengandung plt.savefig(), image.save(), atau cv2.imwrite()
            save_patterns = [
                (re.compile(r'plt\.savefig\("([^"]+)"\)'), "plt.savefig"),
                (re.compile(r'(\w+)\.save\("([^"]+)"\)'), "image.save"),
                (re.compile(r'cv2\.imwrite\("([^"]+)"\s*,\s*\w+\)'), "cv2.imwrite"),
            ]

            modified_code = code
            filename = None

            # Menangani plt.savefig(), image.save(), dan cv2.imwrite() dengan atau tanpa nama file
            for pattern, command in save_patterns:
                matches = pattern.finditer(code)
                for match in matches:
                    if command == "cv2.imwrite":
                        filename = match.group(1)  # Ekstrak nama file dari cv2.imwrite
                        modified_code = modified_code.replace(
                            f'cv2.imwrite("{filename}",',
                            f'cv2.imwrite(os.path.join(output_folder, "{filename}"),'
                        )
                    elif command == "image.save":
                        filename = match.group(2)  # Ekstrak nama file dari image.save
                        modified_code = modified_code.replace(
                            f'{match.group(1)}.save("{filename}")',
                            f'{match.group(1)}.save(os.path.join(output_folder, "{filename}"))',
                        )
                    elif command == "plt.savefig":
                        filename = match.group(1)  # Ekstrak nama file dari plt.savefig
                        modified_code = modified_code.replace(
                            f'plt.savefig("{filename}")',
                            f'plt.savefig(os.path.join(output_folder, "{filename}"))',
                        )

            # Jika tidak ada nama file untuk plt.savefig(), image.save(), atau cv2.imwrite(), gunakan fallback
            if filename is None:
                if "cv2" in code:
                    modified_code += f'\ncv2.imwrite(os.path.join(output_folder, "{os.path.basename(output_image_path)}"), image)\n'
                elif "plt" in code:
                    modified_code += f'\nplt.savefig(os.path.join(output_folder, "{os.path.basename(output_image_path)}"))\nplt.close()'

            # Eksekusi kode yang telah dimodifikasi di sandbox
            exec(modified_code, sandbox)

            # Simpan kode yang telah dimodifikasi ke dalam file .py
            code_filename = os.path.join(user_output_code, f"user_{user_id}_code.py")
            with open(code_filename, "w", encoding="utf-8") as code_file:
                code_file.write(modified_code)

    except Exception as e:
        output.write(f"Error: {str(e)}")


    # Pencarian gambar dalam folder output
    processed_image_path = None
    for file in os.listdir(user_output_folder):
        if file.endswith(".png") or file.endswith(".jpg"):
            processed_image_path = os.path.join(user_output_folder, file)
            break  # Mengambil gambar pertama yang ditemukan

    # Konversi path ke URL agar bisa ditampilkan di HTML
    image_url = None
    code_url = url_for(
        "static", filename=f"static/code/{user_id}/user_{user_id}_code.py"
    )
    image_url_upload = None

    if processed_image_path:
        # Debugging: Pastikan path gambar yang ditemukan benar
        print(f"Processed image path: {processed_image_path}")
        # Pastikan menggunakan '/' di path
        image_url = url_for(
            "static",
            filename=f"static/output/{user_id}/{os.path.basename(processed_image_path)}",
        )
        code_url = url_for(
            "static", filename=f"static/code/{user_id}/user_{user_id}_code.py"
        )
        image_url_upload = url_for(
            "static", filename=f"static/uploads/{user_id}/uploaded_image.png"
        )

    return render_template(
        "learning/Bab2/03.html",
        output=output.getvalue(),
        code=code,
        image_path=image_url,
        code_path=code_url,
        image_upload=image_url_upload,
        scroll_to_editor=True,
    )


def execute_code_learning_13():
    user_id = str(current_user.id)
    user_output_folder = os.path.join(BASE_OUTPUT_FOLDER, user_id)
    user_output_code = os.path.join(BASE_CODE_FOLDER, user_id)

    os.makedirs(user_output_folder, exist_ok=True)
    os.makedirs(user_output_code, exist_ok=True)

    # Hapus semua file gambar sebelumnya sebelum eksekusi baru
    for file in glob.glob(os.path.join(user_output_folder, "*.png")) + glob.glob(
        os.path.join(user_output_folder, "*.jpg")
    ):
        os.remove(file)

    # Default nama file gambar
    default_filename = "output_plot.png"
    output_image_path = os.path.join(user_output_folder, default_filename)

    output = io.StringIO()
    code = request.form.get("code4")

    # Ambil nama file dari input pengguna, jika ada
    user_filename = request.form.get("filename", "").strip()
    if user_filename:
        # Pastikan ekstensi .png atau .jpg, jika tidak tambahkan .png
        if not user_filename.endswith((".png", ".jpg")):
            user_filename += ".png"
        output_image_path = os.path.join(user_output_folder, user_filename)

    sandbox = {
        "Image": Image,
        "np": np,
        "cv2": cv2,
        "lsb": lsb,
        "os": os,
        "plt": plt,
        "output_folder": user_output_folder,
    }

    try:
        with contextlib.redirect_stdout(output):
            # Periksa apakah kode mengandung plt.savefig(), image.save(), atau cv2.imwrite()
            save_patterns = [
                (re.compile(r'plt\.savefig\("([^"]+)"\)'), "plt.savefig"),
                (re.compile(r'(\w+)\.save\("([^"]+)"\)'), "image.save"),
                (re.compile(r'cv2\.imwrite\("([^"]+)"\s*,\s*\w+\)'), "cv2.imwrite"),
            ]

            modified_code = code
            filename = None

            # Menangani plt.savefig(), image.save(), dan cv2.imwrite() dengan atau tanpa nama file
            for pattern, command in save_patterns:
                matches = pattern.finditer(code)
                for match in matches:
                    if command == "cv2.imwrite":
                        filename = match.group(1)  # Ekstrak nama file dari cv2.imwrite
                        modified_code = modified_code.replace(
                            f'cv2.imwrite("{filename}",',
                            f'cv2.imwrite(os.path.join(output_folder, "{filename}"),'
                        )
                    elif command == "image.save":
                        filename = match.group(2)  # Ekstrak nama file dari image.save
                        modified_code = modified_code.replace(
                            f'{match.group(1)}.save("{filename}")',
                            f'{match.group(1)}.save(os.path.join(output_folder, "{filename}"))',
                        )
                    elif command == "plt.savefig":
                        filename = match.group(1)  # Ekstrak nama file dari plt.savefig
                        modified_code = modified_code.replace(
                            f'plt.savefig("{filename}")',
                            f'plt.savefig(os.path.join(output_folder, "{filename}"))',
                        )

            # Jika tidak ada nama file untuk plt.savefig(), image.save(), atau cv2.imwrite(), gunakan fallback
            if filename is None:
                if "cv2" in code:
                    modified_code += f'\ncv2.imwrite(os.path.join(output_folder, "{os.path.basename(output_image_path)}"), image)\n'
                elif "plt" in code:
                    modified_code += f'\nplt.savefig(os.path.join(output_folder, "{os.path.basename(output_image_path)}"))\nplt.close()'

            # Eksekusi kode yang telah dimodifikasi di sandbox
            exec(modified_code, sandbox)

            # Simpan kode yang telah dimodifikasi ke dalam file .py
            code_filename = os.path.join(user_output_code, f"user_{user_id}_code.py")
            with open(code_filename, "w", encoding="utf-8") as code_file:
                code_file.write(modified_code)

    except Exception as e:
        output.write(f"Error: {str(e)}")


    # Pencarian gambar dalam folder output
    processed_image_path = None
    for file in os.listdir(user_output_folder):
        if file.endswith(".png") or file.endswith(".jpg"):
            processed_image_path = os.path.join(user_output_folder, file)
            break  # Mengambil gambar pertama yang ditemukan

    # Konversi path ke URL agar bisa ditampilkan di HTML
    image_url = None
    code_url = url_for(
        "static", filename=f"static/code/{user_id}/user_{user_id}_code.py"
    )
    image_url_upload = None

    if processed_image_path:
        # Debugging: Pastikan path gambar yang ditemukan benar
        print(f"Processed image path: {processed_image_path}")
        # Pastikan menggunakan '/' di path
        image_url = url_for(
            "static",
            filename=f"static/output/{user_id}/{os.path.basename(processed_image_path)}",
        )
        code_url = url_for(
            "static", filename=f"static/code/{user_id}/user_{user_id}_code.py"
        )
        image_url_upload = url_for(
            "static", filename=f"static/uploads/{user_id}/uploaded_image.png"
        )

    return render_template(
        "learning/Bab3/04.html",
        output=output.getvalue(),
        code=code,
        image_path=image_url,
        code_path=code_url,
        image_upload=image_url_upload,
        scroll_to_editor=True,
    )


def execute_code_learning_26():
    user_id = str(current_user.id)
    user_output_folder = os.path.join(BASE_OUTPUT_FOLDER, user_id)
    user_output_code = os.path.join(BASE_CODE_FOLDER, user_id)

    os.makedirs(user_output_folder, exist_ok=True)
    os.makedirs(user_output_code, exist_ok=True)

    # Hapus semua file gambar sebelumnya sebelum eksekusi baru
    for file in glob.glob(os.path.join(user_output_folder, "*.png")) + glob.glob(
        os.path.join(user_output_folder, "*.jpg")
    ):
        os.remove(file)

    # Default nama file gambar
    default_filename = "output_plot.png"
    output_image_path = os.path.join(user_output_folder, default_filename)

    output = io.StringIO()
    code = request.form.get("code2")

    # Ambil nama file dari input pengguna, jika ada
    user_filename = request.form.get("filename", "").strip()
    if user_filename:
        # Pastikan ekstensi .png atau .jpg, jika tidak tambahkan .png
        if not user_filename.endswith((".png", ".jpg")):
            user_filename += ".png"
        output_image_path = os.path.join(user_output_folder, user_filename)

    sandbox = {
        "Image": Image,
        "np": np,
        "cv2": cv2,
        "lsb": lsb,
        "os": os,
        "plt": plt,
        "output_folder": user_output_folder,
    }

    try:
        with contextlib.redirect_stdout(output):
            # Periksa apakah kode mengandung plt.savefig(), image.save(), atau cv2.imwrite()
            save_patterns = [
                (re.compile(r'plt\.savefig\("([^"]+)"\)'), "plt.savefig"),
                (re.compile(r'(\w+)\.save\("([^"]+)"\)'), "image.save"),
                (re.compile(r'cv2\.imwrite\("([^"]+)"\s*,\s*\w+\)'), "cv2.imwrite"),
            ]

            modified_code = code
            filename = None

            # Menangani plt.savefig(), image.save(), dan cv2.imwrite() dengan atau tanpa nama file
            for pattern, command in save_patterns:
                matches = pattern.finditer(code)
                for match in matches:
                    if command == "cv2.imwrite":
                        filename = match.group(1)  # Ekstrak nama file dari cv2.imwrite
                        modified_code = modified_code.replace(
                            f'cv2.imwrite("{filename}",',
                            f'cv2.imwrite(os.path.join(output_folder, "{filename}"),'
                        )
                    elif command == "image.save":
                        filename = match.group(2)  # Ekstrak nama file dari image.save
                        modified_code = modified_code.replace(
                            f'{match.group(1)}.save("{filename}")',
                            f'{match.group(1)}.save(os.path.join(output_folder, "{filename}"))',
                        )
                    elif command == "plt.savefig":
                        filename = match.group(1)  # Ekstrak nama file dari plt.savefig
                        modified_code = modified_code.replace(
                            f'plt.savefig("{filename}")',
                            f'plt.savefig(os.path.join(output_folder, "{filename}"))',
                        )

            # Jika tidak ada nama file untuk plt.savefig(), image.save(), atau cv2.imwrite(), gunakan fallback
            if filename is None:
                if "cv2" in code:
                    modified_code += f'\ncv2.imwrite(os.path.join(output_folder, "{os.path.basename(output_image_path)}"), image)\n'
                elif "plt" in code:
                    modified_code += f'\nplt.savefig(os.path.join(output_folder, "{os.path.basename(output_image_path)}"))\nplt.close()'

            # Eksekusi kode yang telah dimodifikasi di sandbox
            exec(modified_code, sandbox)

            # Simpan kode yang telah dimodifikasi ke dalam file .py
            code_filename = os.path.join(user_output_code, f"user_{user_id}_code.py")
            with open(code_filename, "w", encoding="utf-8") as code_file:
                code_file.write(modified_code)

    except Exception as e:
        output.write(f"Error: {str(e)}")


    # Pencarian gambar dalam folder output
    processed_image_path = None
    for file in os.listdir(user_output_folder):
        if file.endswith(".png") or file.endswith(".jpg"):
            processed_image_path = os.path.join(user_output_folder, file)
            break  # Mengambil gambar pertama yang ditemukan

    # Konversi path ke URL agar bisa ditampilkan di HTML
    image_url = None
    code_url = url_for(
        "static", filename=f"static/code/{user_id}/user_{user_id}_code.py"
    )
    image_url_upload = None

    if processed_image_path:
        # Debugging: Pastikan path gambar yang ditemukan benar
        print(f"Processed image path: {processed_image_path}")
        # Pastikan menggunakan '/' di path
        image_url = url_for(
            "static",
            filename=f"static/output/{user_id}/{os.path.basename(processed_image_path)}",
        )
        code_url = url_for(
            "static", filename=f"static/code/{user_id}/user_{user_id}_code.py"
        )
        image_url_upload = url_for(
            "static", filename=f"static/uploads/{user_id}/uploaded_image.png"
        )

    return render_template(
        "learning/Bab5/06.html",
        output=output.getvalue(),
        code=code,
        image_path=image_url,
        code_path=code_url,
        image_upload=image_url_upload,
        scroll_to_editor=True,
    )






































# def execute_code_learning_07():
#     user_id = str(current_user.id)
#     user_output_folder = os.path.join(BASE_OUTPUT_FOLDER, user_id)
#     user_output_code = os.path.join(BASE_CODE_FOLDER, user_id)

#     os.makedirs(user_output_folder, exist_ok=True)
#     os.makedirs(user_output_code, exist_ok=True)

#     # Hapus semua file gambar sebelumnya sebelum eksekusi baru
#     for file in glob.glob(os.path.join(user_output_folder, "*.png")) + glob.glob(os.path.join(user_output_folder, "*.jpg")):
#         os.remove(file)

#     # Default nama file gambar
#     default_filename = "output_plot.png"
#     output_image_path = os.path.join(user_output_folder, default_filename)

#     output = io.StringIO()
#     code = request.form.get("code1")

#     # Ambil nama file dari input pengguna, jika ada
#     user_filename = request.form.get("filename", "").strip()
#     if user_filename:
#         # Pastikan ekstensi .png atau .jpg, jika tidak tambahkan .png
#         if not user_filename.endswith(('.png', '.jpg')):
#             user_filename += '.png'
#         output_image_path = os.path.join(user_output_folder, user_filename)

#     sandbox = {
#         "Image": Image,
#         "np": np,
#         "cv2": cv2,
#         "lsb": lsb,
#         "os": os,
#         "output_folder": user_output_folder,
#         "plt": plt
#     }

#     try:
#         with contextlib.redirect_stdout(output):
#             # Periksa apakah kode mengandung plt.savefig() atau secret.save()
#             save_patterns = [
#                 (re.compile(r'plt\.savefig\("([^"]+)"\)'), 'plt.savefig'),
#                 (re.compile(r'secret\.save\("([^"]+)"\)'), 'secret.save')
#             ]

#             modified_code = code
#             filename = None

#             for pattern, command in save_patterns:
#                 match = pattern.search(code)
#                 if match:
#                     filename = match.group(1)
#                     modified_code = code.replace(
#                         f'{command}("{filename}")',
#                         f'{command}(os.path.join(output_folder, "{filename}"))'
#                     )

#             if filename is None and 'plt' in code:
#                 # Jika plt.savefig() tidak memiliki nama file, gunakan default
#                 modified_code += f'\nplt.savefig(os.path.join(output_folder, "{os.path.basename(output_image_path)}"))\nplt.close()'

#             # Jalankan kode dalam sandbox
#             exec(modified_code, sandbox)

#             # Simpan kode ke dalam file .py
#             code_filename = os.path.join(user_output_code, f"user_{user_id}_code.py")
#             with open(code_filename, 'w', encoding="utf-8") as code_file:
#                 code_file.write(code)

#     except Exception as e:
#         output.write(f"Error: {str(e)}")

#     # Pencarian gambar dalam folder output
#     processed_image_path = None
#     for file in os.listdir(user_output_folder):
#         if file.endswith(".png") or file.endswith(".jpg"):
#             processed_image_path = os.path.join(user_output_folder, file)
#             break  # Mengambil gambar pertama yang ditemukan

#     # Konversi path ke URL agar bisa ditampilkan di HTML
#     image_url = None
#     code_url = url_for('static', filename=f'static/code/{user_id}/user_{user_id}_code.py')
#     image_url_upload = None

#     if processed_image_path:
#         # Debugging: Pastikan path gambar yang ditemukan benar
#         print(f"Processed image path: {processed_image_path}")
#         # Pastikan menggunakan '/' di path
#         image_url = url_for('static', filename=f'static/output/{user_id}/{os.path.basename(processed_image_path)}')
#         code_url = url_for('static', filename=f'static/code/{user_id}/user_{user_id}_code.py')
#         image_url_upload = url_for('static', filename=f'static/uploads/{user_id}/uploaded_image.png')

#     return render_template(
#         "learning/Bab2/03.html",
#         output=output.getvalue(),
#         code=code,
#         image_path=image_url,
#         code_path=code_url,
#         image_upload=image_url_upload,
#         scroll_to_editor=True
#     )
