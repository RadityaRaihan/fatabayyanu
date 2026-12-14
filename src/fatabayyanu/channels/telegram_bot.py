"""Bot Telegram Fatabayyanu (python-telegram-bot v21+, async).

Jalankan API terlebih dahulu, lalu:  python -m fatabayyanu.channels.telegram_bot
"""

from __future__ import annotations

import base64
import io
import logging

import httpx
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto, Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from fatabayyanu.channels.formatting import report_to_html
from fatabayyanu.config import get_settings
from fatabayyanu.core.messages_id import ABOUT_TABAYYUN, IDENTIFICATION_REFUSAL, PRIVACY_POLICY
from fatabayyanu.privacy.guards import is_identification_request

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("fatabayyanu.bot")
settings = get_settings()

TELEGRAM_BOT_DOWNLOAD_LIMIT = 20 * 1024 * 1024

WELCOME = (
    "Assalamu'alaikum 👋\n\n"
    "Saya <b>Fatabayyanu</b>, asisten tabayyun digital. Kirim atau teruskan <b>foto, voice note/audio, "
    "atau video</b> yang Anda ragukan, dan saya akan memeriksa indikasi rekayasa (deepfake, kloning suara, "
    "gambar buatan AI) beserta metadata dan tautan cek fakta.\n\n"
    "Tambahkan <i>keterangan/caption</i> berisi klaim yang beredar agar pencarian cek fakta lebih tepat.\n\n"
)


def consent_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Saya setuju", callback_data="consent:yes"),
        InlineKeyboardButton("❌ Tidak", callback_data="consent:no"),
    ]])


def has_consent(context: ContextTypes.DEFAULT_TYPE) -> bool:
    return bool(context.user_data.get("consent"))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        WELCOME + PRIVACY_POLICY + "\n\nApakah Anda menyetujui kebijakan di atas?",
        parse_mode=ParseMode.HTML, reply_markup=consent_keyboard(),
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "<b>Perintah</b>\n/start — mulai & persetujuan privasi\n/tabayyun — dasar syariat bot ini\n"
        "/privasi — kebijakan privasi\n/hapus_data — tarik persetujuan & anonimkan riwayat\n\n"
        "Cukup kirim foto, voice note, audio, atau video (maks. 20 MB).",
        parse_mode=ParseMode.HTML,
    )


async def tabayyun_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(ABOUT_TABAYYUN, parse_mode=ParseMode.HTML)


async def privacy_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(PRIVACY_POLICY, parse_mode=ParseMode.HTML)


async def forget_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.clear()
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(f"{settings.api_url}/v1/forget", data={"user_ref": str(update.effective_user.id)})
            n = r.json().get("anonymized_records", 0)
    except Exception:
        n = "?"
    await update.effective_message.reply_text(
        f"🗑️ Persetujuan ditarik dan {n} riwayat analisis Anda telah dilepas kaitannya dari akun Anda. "
        "Ketik /start bila ingin memakai bot kembali."
    )


async def on_consent(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    await q.answer()
    if q.data == "consent:yes":
        context.user_data["consent"] = True
        await q.edit_message_text("✅ Terima kasih. Silakan kirim media yang ingin diperiksa.")
    else:
        context.user_data["consent"] = False
        await q.edit_message_text("Baik. Media tidak akan diproses tanpa persetujuan. Ketik /start kapan saja.")


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.effective_message.text or ""
    if is_identification_request(text):
        await update.effective_message.reply_text(IDENTIFICATION_REFUSAL)
        return
    await update.effective_message.reply_text(
        "Silakan kirim <b>foto, voice note/audio, atau video</b> yang ingin diperiksa. "
        "Untuk klaim berbentuk teks, gunakan tautan berikut:",
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📰 TurnBackHoax", url="https://turnbackhoax.id/")],
            [InlineKeyboardButton("📰 CekFakta.com", url="https://cekfakta.com/")],
        ]),
    )


def _pick_file(update: Update):
    msg = update.effective_message
    if msg.photo:
        return msg.photo[-1], "photo.jpg"
    for attr, default in (("voice", "voice.ogg"), ("audio", "audio.mp3"), ("video", "video.mp4"),
                          ("video_note", "video_note.mp4"), ("document", "file")):
        obj = getattr(msg, attr, None)
        if obj:
            return obj, getattr(obj, "file_name", None) or default
    return None, None


def result_keyboard(report: dict) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(link["label"][:60], url=link["url"])] for link in report["factcheck_links"][:6]]
    rows.append([InlineKeyboardButton("🙋 Ajukan tinjauan manual",
                                      callback_data=f"review:{report['analysis_id']}")])
    # Anti-namimah: tidak ada tombol berbagi untuk media yang berindikasi/meragukan.
    if report["tabayyun"]["allow_share"]:
        rows.append([InlineKeyboardButton("📤 Bagikan hasil pemeriksaan",
                                          switch_inline_query=f"Hasil tabayyun: {report['tabayyun']['headline']}")])
    return InlineKeyboardMarkup(rows)


async def on_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if not has_consent(context):
        await msg.reply_text("Sebelum memeriksa media, mohon setujui kebijakan privasi terlebih dahulu.",
                             reply_markup=consent_keyboard())
        return
    tg_file, filename = _pick_file(update)
    if tg_file is None:
        return
    if (tg_file.file_size or 0) > TELEGRAM_BOT_DOWNLOAD_LIMIT:
        await msg.reply_text("Ukuran file melebihi 20 MB (batas unduhan bot Telegram).")
        return
    if msg.caption and is_identification_request(msg.caption):
        await msg.reply_text(IDENTIFICATION_REFUSAL)

    progress = await msg.reply_text("⏳ Sedang ber-tabayyun… memeriksa media Anda.")
    await context.bot.send_chat_action(msg.chat_id, ChatAction.TYPING)

    buf = io.BytesIO()
    file = await tg_file.get_file()
    await file.download_to_memory(buf)  # tidak ditulis ke disk oleh bot
    try:
        async with httpx.AsyncClient(timeout=180) as client:
            resp = await client.post(
                f"{settings.api_url}/v1/analyze",
                files={"file": (filename, buf.getvalue())},
                data={"consent": "true", "caption": msg.caption or "", "channel": "telegram",
                      "user_ref": str(update.effective_user.id)},
            )
        buf.close()
        if resp.status_code != 200:
            detail = resp.json().get("detail", resp.text) if resp.headers.get("content-type", "").startswith(
                "application/json") else resp.text
            await progress.edit_text(f"⚠️ Analisis gagal: {detail}")
            return
        report = resp.json()
    except httpx.HTTPError as exc:
        logger.exception("API tidak dapat dihubungi")
        await progress.edit_text(f"⚠️ Server analisis tidak dapat dihubungi ({type(exc).__name__}). Coba lagi nanti.")
        return

    await progress.delete()
    await msg.reply_text(report_to_html(report), parse_mode=ParseMode.HTML, reply_markup=result_keyboard(report),
                         disable_web_page_preview=True)

    evidences = [e for m in report["modules"] for e in m.get("evidence", [])]
    if evidences:
        media = [InputMediaPhoto(base64.b64decode(e["png_base64"]), caption=e["title"][:1000]) for e in evidences[:4]]
        await msg.reply_media_group(media)


async def on_review(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    await q.answer()
    analysis_id = q.data.split(":", 1)[1]
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(f"{settings.api_url}/v1/report",
                                  json={"analysis_id": analysis_id, "reason": "diajukan via Telegram"})
        r.raise_for_status()
        ticket = r.json()["ticket_id"]
        await q.message.reply_text(
            f"🙋 Permintaan tinjauan manual tercatat (tiket <code>{ticket}</code>). "
            "Hanya hash dan hasil analisis yang diteruskan; media Anda tidak disimpan.",
            parse_mode=ParseMode.HTML,
        )
    except Exception:
        await q.message.reply_text("⚠️ Gagal mencatat permintaan tinjauan. Coba lagi nanti.")


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Kesalahan tak tertangani", exc_info=context.error)


def build_application(token: str) -> Application:
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("tabayyun", tabayyun_cmd))
    app.add_handler(CommandHandler("privasi", privacy_cmd))
    app.add_handler(CommandHandler("hapus_data", forget_cmd))
    app.add_handler(CallbackQueryHandler(on_consent, pattern=r"^consent:"))
    app.add_handler(CallbackQueryHandler(on_review, pattern=r"^review:"))
    media_filter = (filters.PHOTO | filters.VOICE | filters.AUDIO | filters.VIDEO | filters.VIDEO_NOTE
                    | filters.Document.IMAGE | filters.Document.AUDIO | filters.Document.VIDEO)
    app.add_handler(MessageHandler(media_filter, on_media))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.add_error_handler(on_error)
    return app


def main() -> None:
    if not settings.telegram_token:
        raise SystemExit("FTB_TELEGRAM_TOKEN belum diisi di file .env (dapatkan dari @BotFather).")
    build_application(settings.telegram_token).run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
