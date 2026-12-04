
import os
import random
import traceback
from pathlib import Path

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from supabase import create_client
from google import genai

# .env faylini yuklash
load_dotenv(Path(__file__).resolve().parent / ".env")

app = Flask(__name__)

# Supabase sozlamalari
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Gemini AI sozlamalari
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

gemini_client = genai.Client(
    api_key=GEMINI_API_KEY
) if GEMINI_API_KEY else None


# Bosh sahifa
@app.route("/")
def bosh_sahifa():
    natija = supabase.table("maqollar").select("*").execute()
    maqollar = natija.data

    tasodifiy_maqol = random.choice(maqollar) if maqollar else None

    return render_template(
        "index.html",
        maqol=tasodifiy_maqol,
        maqollar=maqollar
    )


# HIKMAT AI
@app.route("/ai", methods=["POST"])
def hikmat_ai():
    try:
        if not gemini_client:
            raise ValueError("GEMINI_API_KEY topilmadi.")

        data = request.get_json(silent=True) or {}
        savol = data.get("savol", "").strip()

        if not savol:
            return jsonify({
                "javob": "Iltimos, savolingizni yozing."
            }), 400

        if len(savol) > 1000:
            return jsonify({
                "javob": "Savol juda uzun. Iltimos, qisqartiring."
            }), 400

        response = gemini_client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=(
                "Sen HIKMAT nomli o‘zbek maqollari yordamchisisan. "
                "O‘zbek tilida sodda va tushunarli javob ber. "
                "Maqollarning ma'nosini tushuntir, misollar keltir "
                "va foydali tavsiyalar ber. "
                "Foydalanuvchining savoli: " + savol
            )
        )

        return jsonify({
            "javob": response.text or "Javob olinmadi."
        })

    except Exception as xato:
        print("\n========== HIKMAT AI XATOSI ==========")
        print("Xatolik turi:", type(xato).__name__)
        print("Xatolik matni:", str(xato))
        traceback.print_exc()
        print("======================================\n")

        return jsonify({
            "javob": "AI bilan bog‘lanishda xatolik: " + type(xato).__name__
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
