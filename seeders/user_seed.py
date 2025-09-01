from app import app, db
from app.model.user import User
from app.model.tokens import Token
from app.model.classes import Classes
from app.model.class_users import UserClasses  # tambahkan ini untuk relasi many-to-many
from werkzeug.security import generate_password_hash
from datetime import datetime

with app.app_context():
    # Kosongkan tabel users dan user_classes (jika perlu)
    db.session.query(UserClasses).delete()
    db.session.query(User).delete()

    # Ambil token dan kelas
    token = Token.query.filter_by(token="#FreeToken1").first()
    kelas = Classes.query.filter_by(classes="Pilkom21").first()

    if not token or not kelas:
        print(
            "❌ Token atau kelas tidak ditemukan. Jalankan seeder untuk 'tokens' dan 'classes' terlebih dahulu."
        )
    else:
        users = [
            {
                "full_name": "Super Admin",
                "nim_nip": "00000000",
                "email": "admin@example.com",
                "password": "12345",
                "role": 2,
                "progres": 100,
            },
            {
                "full_name": "Dosen",
                "nim_nip": "11111111",
                "email": "teacher@example.com",
                "password": "12345",
                "role": 1,
                "progres": 100,
            },
            {
                "full_name": "Student Progres",
                "nim_nip": "22222222",
                "email": "student1@example.com",
                "password": "12345",
                "role": 0,
                "progres": 100,
            },
                        {
                "full_name": "Student",
                "nim_nip": "22222223",
                "email": "student2@example.com",
                "password": "12345",
                "role": 0,
                "progres": 0,
            },
        ]

        for u in users:
            hashed_pw = generate_password_hash(u["password"])
            new_user = User(
                full_name=u["full_name"],
                nim_nip=u["nim_nip"],
                email=u["email"],
                password=hashed_pw,
                role=u["role"],
                token=token.token,
                progres=u["progres"],
                last_submission=datetime.utcnow(),
            )
            db.session.add(new_user)
            db.session.flush()  # agar ID user ter-generate sebelum relasi ditambahkan

            # Tambahkan relasi ke tabel user_classes
            user_class = UserClasses(user_id=new_user.id, class_id=kelas.id)
            db.session.add(user_class)

        db.session.commit()
        print("✅ Seeder User berhasil! Data user dan relasi ke kelas sudah masuk.")
