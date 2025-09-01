import re
from flask import flash, redirect, url_for, render_template, jsonify
from datetime import datetime, timedelta
from flask_login import current_user
from app import db
from app.model.user import User


def validate_exercise01(id_user, progres):
    user = User.query.get(id_user)
    
    max_progress = progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    if user.progres < 4:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter1_2", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter1_2", user_id=user.id)
    }), 200
    
def validate_exercise02(id_user, progres):

    user = User.query.get(id_user)

    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    if user.progres < max_progress:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter1_3", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter1_3", user_id=user.id)
    }), 200



def validate_exercise03(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 16:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter2_2", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter2_2", user_id=user.id)
    }), 200

def validate_exercise04(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 20:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter2_3", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter2_3", user_id=user.id)
    }), 200

def validate_exercise05(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403

    if user.progres < 24:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter2_4", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter2_4", user_id=user.id)
    }), 200



def validate_exercise06(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 32:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter3_2", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter3_2", user_id=user.id)
    }), 200

def validate_exercise07(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 36:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter3_3", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter3_3", user_id=user.id)
    }), 200

def validate_exercise08(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 40:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter3_4", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter3_4", user_id=user.id)
    }), 200



def validate_exercise09(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 48:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter4_2", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter4_2", user_id=user.id)
    }), 200

def validate_exercise10(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 52:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter4_3", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter4_3", user_id=user.id)
    }), 200

def validate_exercise11(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 56:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter4_4", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter4_4", user_id=user.id)
    }), 200



def validate_exercise12(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 64:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter5_2", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter5_2", user_id=user.id)
    }), 200

def validate_exercise13(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 68:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter5_3", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter5_3", user_id=user.id)
    }), 200



def validate_exercise14(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 76:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter6_2", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter6_2", user_id=user.id)
    }), 200
    
def validate_exercise15(id_user, progres):

    user = User.query.get(id_user)
    
    max_progress = user.progres + progres

    if not user:
        return jsonify({"status": "error", "message": "User tidak ditemukan"}), 404

    if current_user.id != user.id:
        return jsonify({"status": "error", "message": "Akses ditolak"}), 403


    if user.progres < 80:
        user.progres = max_progress
        user.last_submission = datetime.now()
        db.session.commit()
        return jsonify({
            "status": "success",
            "message": "Progres diperbarui.",
            "next_url": url_for("learning_chapter6_3", user_id=user.id)
        }), 200

    return jsonify({
        "status": "info",
        "message": "Progres tidak berubah.",
        "next_url": url_for("learning_chapter6_3", user_id=user.id)
    }), 200
