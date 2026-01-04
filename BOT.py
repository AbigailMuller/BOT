import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

# COSTOS (AJUSTÁ ESTO A TU NEGOCIO)
MATERIALS = {
    "PLA": 18000,
    "PETG": 22000
}

COSTO_HORA_MAQUINA = 800
VALOR_HORA_HUMANA = 2000
MARGEN = 1.30

user_data = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Calculadora de impresión 3D\n\n"
        "Material (PLA / PETG):"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    text = update.message.text.upper()

    if chat_id not in user_data:
        user_data[chat_id] = {}

    data = user_data[chat_id]

    if "material" not in data:
        if text not in MATERIALS:
            await update.message.reply_text("Material inválido. Usá PLA o PETG.")
            return
        data["material"] = text
        await update.message.reply_text("Gramos a imprimir:")
        return

    if "gramos" not in data:
        data["gramos"] = float(text)
        await update.message.reply_text("Horas de impresión:")
        return

    if "horas_impresion" not in data:
        data["horas_impresion"] = float(text)
        await update.message.reply_text("Horas de post-procesado:")
        return

    if "horas_humano" not in data:
        data["horas_humano"] = float(text)

        material = (data["gramos"] / 1000) * MATERIALS[data["material"]]
        maquina = data["horas_impresion"] * COSTO_HORA_MAQUINA
        humano = data["horas_humano"] * VALOR_HORA_HUMANA

        subtotal = material + maquina + humano
        total = subtotal * MARGEN

        await update.message.reply_text(
            f"🧾 Presupuesto estimado:\n\n"
            f"Material: ${material:,.0f}\n"
            f"Máquina: ${maquina:,.0f}\n"
            f"Mano de obra: ${humano:,.0f}\n\n"
            f"💰 TOTAL: ${total:,.0f}\n\n"
            f"*Precio estimado*"
        )

        user_data.pop(chat_id)
        return

TOKEN = os.getenv("BOT_TOKEN")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
app.run_polling()
