#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bot de Telegram para consultar libros desde un JSON generado por el scraper.
Comandos:
/start        - Ayuda y atajos
/listado      - Muestra los 10 primeros libros
/buscar <q>   - Busca por título o autor
/stock        - Lista 10 libros con stock > 0
"""
import os, json, re
from pathlib import Path
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

DATA_PATH = Path("data/libros.json")

def cargar_libros():
    if not DATA_PATH.exists():
        return []
    with DATA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)

def fmt_precio(p):
    if p is None:
        return "s/ precio"
    try:
        s = f"{float(p):,.0f}".replace(",", ".")
        return f"${s}"
    except Exception:
        return str(p)

def fmt_libro(b):
    nombre = b.get("titulo") or "Sin título"
    autor = b.get("autor") or "Autor desconocido"
    isbn = b.get("isbn") or "-"
    precio = fmt_precio(b.get("precio"))
    sin_stock = b.get("sin_stock", False)
    stock_txt = "❌ No me quedo justo ese" if sin_stock else "✅ En stock"
    url = b.get("url") or ""
    return f"📘 *{nombre}*\n👤 {autor}  |  ISBN: `{isbn}`\n{stock_txt}  |  💸 {precio}\n{url}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "Hola! Soy el *bot de Jazz Libros* 📚\n\n"
        "• /listado — primeros 10 libros\n"
        "• /buscar <texto> — por título o autor\n"
        "• /isbn <número> — búsqueda exacta por ISBN\n"
        "• /stock — 10 libros con stock"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")

async def listado(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = cargar_libros()
    if not data:
        return await update.message.reply_text("No encontré `data/libros.json`.")
    txt = "\n\n".join(fmt_libro(b) for b in data[:10])
    await update.message.reply_text(txt, parse_mode="Markdown", disable_web_page_preview=True)

async def buscar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = " ".join(context.args).strip()
    if not q:
        return await update.message.reply_text("Uso: /buscar texto")
    data = cargar_libros()
    res = [b for b in data if q.lower() in str(b.get('titulo','')).lower() or q.lower() in str(b.get('autor','')).lower()]
    if not res:
        return await update.message.reply_text("Justo ahora ese no me quedo. Consultame por instagram y lo conseguimos")
    txt = "\n\n".join(fmt_libro(b) for b in res[:10])
    await update.message.reply_text(txt, parse_mode="Markdown", disable_web_page_preview=True)

async def isbn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        return await update.message.reply_text("Uso: /isbn 978...")
    needle = context.args[0]
    data = cargar_libros()
    b = next((x for x in data if str(x.get("isbn","")) == needle), None)
    if not b:
        return await update.message.reply_text("No encontré ese ISBN.")
    await update.message.reply_text(fmt_libro(b), parse_mode="Markdown", disable_web_page_preview=True)

async def stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = cargar_libros()
    res = [b for b in data if not b.get("sin_stock")]
    if not res:
        return await update.message.reply_text("No hay libros en stock.")
    txt = "\n\n".join(fmt_libro(b) for b in res[:10])
    await update.message.reply_text(txt, parse_mode="Markdown", disable_web_page_preview=True)

def main():
    load_dotenv()
    token = os.getenv("TG_TOKEN")
    if not token:
        raise SystemExit("Falta TG_TOKEN en .env")
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("listado", listado))
    app.add_handler(CommandHandler("buscar", buscar))
    app.add_handler(CommandHandler("isbn", isbn))
    app.add_handler(CommandHandler("stock", stock))
    app.run_polling()

if __name__ == "__main__":
    main()
