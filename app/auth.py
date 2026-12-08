"""Cookie sesi, pengguna anonim, dan login magic link (docs/specs/web-mvp.md, docs/specs/progres-anonim.md)."""
from __future__ import annotations

import logging
import os
import re
import secrets
import smtplib
from email.message import EmailMessage

from itsdangerous import BadSignature, URLSafeTimedSerializer

log = logging.getLogger("belajar-excel")

UMUR_TOKEN = 15 * 60
UMUR_SESI = 365 * 24 * 3600  # sesi anonim mengikat progres ke browser (ADR 0010)
POLA_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def mode_dev() -> bool:
    return not os.environ.get("APP_SECRET")


def akun_email_aktif() -> bool:
    """Login magic link mati secara bawaan sampai paket Pro (ADR 0010)."""
    return os.environ.get("AKUN_EMAIL", "").strip() == "1"


def produksi() -> bool:
    return os.environ.get("APP_ENV", "").strip().lower() == "produksi"


def masalah_konfigurasi() -> list[str]:
    """Konfigurasi yang wajib ada di produksi (APP_ENV=produksi). Daftar kosong berarti siap."""
    masalah = []
    if len(os.environ.get("APP_SECRET", "")) < 32:
        masalah.append("APP_SECRET wajib diisi, minimal 32 karakter acak")
    if not os.environ.get("APP_BASE_URL", "").startswith("https://"):
        masalah.append("APP_BASE_URL wajib diisi dan memakai https://")
    if len(os.environ.get("ADMIN_TOKEN", "")) < 24:
        masalah.append("ADMIN_TOKEN wajib diisi, minimal 24 karakter acak (sandi halaman admin)")
    if akun_email_aktif():
        if not os.environ.get("SMTP_HOST"):
            masalah.append("SMTP_HOST wajib diisi bila AKUN_EMAIL=1 (tautan masuk dikirim lewat email)")
        if "@" not in os.environ.get("SMTP_FROM", "") or os.environ.get("SMTP_FROM", "").endswith("@localhost"):
            masalah.append("SMTP_FROM wajib berisi alamat pengirim di domain sendiri bila AKUN_EMAIL=1")
    return masalah


def _rahasia() -> str:
    return os.environ.get("APP_SECRET") or "dev-rahasia-jangan-dipakai-di-produksi"


def _ser(salt: str) -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(_rahasia(), salt=salt)


def base_url() -> str:
    return os.environ.get("APP_BASE_URL", "http://localhost:8000").rstrip("/")


def normalisasi_email(email: str) -> str | None:
    email = (email or "").strip().lower()
    return email if len(email) <= 254 and POLA_EMAIL.match(email) else None


def path_aman(next_: str | None) -> str:
    """Hanya izinkan path lokal untuk redirect (cegah open redirect)."""
    if next_ and next_.startswith("/") and not next_.startswith("//") and "\\" not in next_:
        return next_
    return "/progress"


def buat_token_masuk(email: str, next_: str) -> str:
    return _ser("masuk").dumps({"e": email, "j": secrets.token_urlsafe(12), "n": path_aman(next_)})


def baca_token_masuk(token: str) -> dict | None:
    try:
        return _ser("masuk").loads(token, max_age=UMUR_TOKEN)
    except BadSignature:  # termasuk SignatureExpired
        return None


def buat_sesi(pengguna_id: int) -> str:
    return _ser("sesi").dumps(pengguna_id)


def baca_sesi(nilai: str | None) -> int | None:
    if not nilai:
        return None
    try:
        return int(_ser("sesi").loads(nilai, max_age=UMUR_SESI))
    except (BadSignature, ValueError, TypeError):
        return None


def kirim_tautan(email: str, tautan: str) -> bool:
    """Kirim tautan masuk lewat SMTP. Mengembalikan False bila SMTP belum dikonfigurasi."""
    host = os.environ.get("SMTP_HOST")
    if not host:
        log.info("SMTP belum dikonfigurasi; tautan masuk hanya ditampilkan di halaman (mode dev).")
        return False
    msg = EmailMessage()
    from .i18n import _  # diimpor di sini karena i18n memakai auth

    msg["Subject"] = _("Your Learn Excel 365 sign-in link")
    msg["From"] = os.environ.get("SMTP_FROM", "noreply@localhost")
    msg["To"] = email
    msg.set_content(
        _("Hi!\n\nClick this link to sign in (valid for 15 minutes, single use):\n\n%(tautan)s\n\n"
          "Ignore this email if you didn't ask to sign in.") % {"tautan": tautan}
    )
    port = int(os.environ.get("SMTP_PORT", "587"))
    if port == 465:  # TLS langsung (SMTPS)
        koneksi = smtplib.SMTP_SSL(host, port, timeout=15)
    else:  # STARTTLS
        koneksi = smtplib.SMTP(host, port, timeout=15)
    with koneksi as s:
        if port != 465:
            s.starttls()
        if os.environ.get("SMTP_USER"):
            s.login(os.environ["SMTP_USER"], os.environ.get("SMTP_PASSWORD", ""))
        s.send_message(msg)
    return True
