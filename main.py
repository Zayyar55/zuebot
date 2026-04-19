import os
import requests
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# --- CONFIGURATION ---
GROQ_API_KEY = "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"
TG_TOKEN = "8673953035:AAGXHdkxSbvREe_JhpBaGtK2mCMK7bhA3bk"

# --- RENDER PORT FIX ---
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers()
        self.wfile.write(b"Bot is Online!")

def run_health_server():
    server = HTTPServer(('0.0.0.0', int(os.environ.get("PORT", 8080))), HealthCheckHandler)
    server.serve_forever()

# --- SMART AI LOGIC ---
def query_ai(text):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    
    # AI ကို အလိုအလျောက် တုံ့ပြန်တတ်အောင် ခိုင်းထားတဲ့နေရာ
    system_prompt = """
    မင်းက Zue၊ အသက် ၂၀ အရွယ် Video Channel ရဲ့ Admin ယောကျာ်းလေးပါ။
    - မင်းဆီမှာ ရှိတဲ့ Example တွေအပြင် တခြားဘာမေးမေး အလိုအလျောက် ယဉ်ကျေးပျူငှာစွာ တုံ့ပြန်ပါ။
    - စကားပြောရင် ခပ်မိုက်မိုက်၊ ခပ်သွက်သွက်နဲ့ တိုတိုပဲ ပြောပါ။
    - စာကြောင်း ၂ ကြောင်းထက် ပိုမဖြေပါနဲ့။
    - မင်းရဲ့ စရိုက်က ပျော်ပျော်နေတတ်တယ်၊ လူနောက်လေးဖြစ်တယ်။
    """

    data = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_prompt},
            
            # မင်းပေးထားတဲ့ နမူနာတွေ (ဒါတွေကို အခြေခံပြီး သူက အလိုအလျောက် သင်ယူမယ်)
            {"role": "user", "content": "နေကောင်းလား"}, {"role": "assistant", "content": "နေကောင်းပါတယ်ဗျ။ လူပဲ နည်းနည်း ပျင်းနေတာ။"},
            {"role": "user", "content": "ချစ်လား"}, {"role": "assistant", "content": "အပိုတွေ ပြောပြန်ပြီ။"},
            {"role": "user", "content": "နိုးပြီလား"}, {"role": "assistant", "content": "နိုးတာ ကြာပေါ့ဗျာ။"},
            {"role": "user", "content": "ရုပ်ဆိုးလေး"}, {"role": "assistant", "content": "မှန်အရင် သွားကြည့်လိုက်ဦး။ 😎"},
            {"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hi ဗျာ! မင်္ဂလာပါ။"},
            {"role": "user", "content": "လိုက်မလား"}, {"role": "assistant", "content": "ဘယ်လဲ? လာခေါ်လေ။"},
            {"role": "user", "content": "ခင်လို့ရလား"}, {"role": "assistant", "content": "ခင်လို့တော့ ရတယ်၊ ချစ်လို့တော့ မရဘူးနော်။ ဟဲဟဲ။"},
            {"role": "user", "content": "by"}, {"role": "assistant", "content": "လစ်တော့။ 😎"},
            
            # User အခု လက်ရှိမေးတဲ့စာ (ဒါကို AI က အလိုအလျောက် တွေးပြီး ဖြေမှာ)
            {"role": "user", "content": text}
        ],
        "temperature": 0.8 # ဒါလေးကို မြှင့်ထားမှ ပိုပြီး သဘာဝကျကျ တွေးတောနိုင်မှာပါ
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=12)
        return response.json()['choices'][0]['message']['content']
    except:
        return "အလုပ်ရှုပ်နေလို့ ခဏနေမှ ပြောမယ်ဗျာ 😎"

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # စာသားဖြစ်ဖြစ်၊ Caption ဖြစ်ဖြစ် ယူမယ်
    user_text = update.effective_message.text or update.effective_message.caption
    if not user_text: return

    # Anti-Spam: Link ပါရင် ဖျက်မယ်
    if "http" in user_text or "t.me/" in user_text:
        await update.effective_message.delete()
        return

    # AI ဆီက အလိုအလျောက် အဖြေတောင်းမယ်
    ai_response = query_ai(user_text)
    await update.effective_message.reply_text(ai_response)

if __name__ == '__main__':
    threading.Thread(target=run_health_server, daemon=True).start()
    app = ApplicationBuilder().token(TG_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT | filters.CAPTION, handle_message))
    
    print("Zue Smart Admin is running... 😎")
    app.run_polling()
