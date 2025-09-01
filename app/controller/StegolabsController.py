import io
import re
import os
import sys
import base64
import uuid
import glob
import traceback
import contextlib
import numpy
from PIL import Image
from flask_login import current_user
from contextlib import redirect_stdout
from flask import Flask, request, render_template, jsonify, send_from_directory, url_for

# Path folder penyimpanan file
UPLOAD_FOLDER = 'resources/static/media/users'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

user_sandboxes = {}

def evaluate_code(code):
    user_id = str(current_user.id)
    user_output_folder = os.path.join(UPLOAD_FOLDER, user_id)
    stdout = io.StringIO()
    sys.stdout = stdout
    image_filename = None

    # Ambil atau buat sandbox untuk user ini
    if user_id not in user_sandboxes:
        user_sandboxes[user_id] = {
            "Image": Image,
            "numpy": numpy,
            "os": os,
            "output_folder": user_output_folder,
        }

    sandbox = user_sandboxes[user_id]

    os.makedirs(user_output_folder, exist_ok=True)

    clean_old_files(user_output_folder, max_files=15)

    try:
        # Modifikasi path penyimpanan gambar jika ada
        save_patterns = [
            (re.compile(r'(\w+)\.save\(["\']([^"\']+)["\']\)'), "image.save"),
            (re.compile(r'(\w+)\.save\((f?)(["\'])(.+?)\3\)'), "image.save_fstring"),
        ]

        modified_code = code
        filename = None

        for pattern, command in save_patterns:
            matches = pattern.finditer(code)
            for match in matches:
                var_name = match.group(1)
                if command == "image.save":
                    filename = match.group(2)
                    modified_code = modified_code.replace(
                        match.group(0),
                        f'{var_name}.save(os.path.join(output_folder, "{filename}"))'
                    )
                elif command == "image.save_fstring":
                    is_fstring = match.group(2)
                    quote = match.group(3)
                    content = match.group(4)

                    replacement = f'{var_name}.save(os.path.join(output_folder, {is_fstring}{quote}{content}{quote}))'
                    modified_code = modified_code.replace(match.group(0), replacement)

        # Eksekusi kode dalam konteks user
        exec(modified_code, sandbox)

    except Exception as e:
        return {"error": str(e)}
    finally:
        sys.stdout = sys.__stdout__

    result = stdout.getvalue()
    print("Hasil eksekusi: ", result)

    image_url = url_for("static", filename=f"static/media/users/{user_id}/{filename}") if filename else None
    return {"result": result, "image": image_url}



def clean_old_files(folder, max_files=15):
    files = sorted(
        (os.path.join(folder, f) for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))),
        key=os.path.getctime
    )
    
    while len(files) > max_files:
        os.remove(files.pop(0))
        

