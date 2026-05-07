import telebot
from telebot import types
import sqlite3

# --- إعدادات البوت ---
TOKEN = '8735543269:AAEcE4UVx94UT6jeEJfVSCH63NijdMsp8vg'
bot = telebot.TeleBot(TOKEN)

# --- إعداد قاعدة البيانات المحلية ---
def init_db():
    conn = sqlite3.connect('university.db', check_same_thread=False)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS lectures 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  doctor_name TEXT, 
                  lec_name TEXT, 
                  file_id TEXT)''')
    conn.commit()
    return conn

db_conn = init_db()
bot.remove_webhook()

# --- أوامر البوت ---

@bot.message_handler(commands=['start'])
def start(m):
    # إنشاء الأزرار بالإيموجيات الجديدة
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    
    # توزيع الأزرار بشكل مرتب
    btn_add = "➕ إضافة محاضرة"
    btn_folders = "📂 مجلدات الدكاترة"
    btn_search = "🔍 بحث في ملفاتي"
    btn_delete = "🗑 حذف محاضرة"
    btn_refresh = "🔄 تحديث البوت"
    
    kb.row(btn_add, btn_folders)
    kb.row(btn_search, btn_delete)
    kb.row(btn_refresh)
    
    # الرسالة التي طلبتها بالضبط
    bot.send_message(m.chat.id, "مرحباً بك في بوت الطالب الجامعي لتنظيم ملازمك", reply_markup=kb)

# --- استجابة زر التحديث (الجديد) ---
@bot.message_handler(func=lambda m: m.text == "🔄 تحديث البوت")
def refresh(m):
    bot.send_message(m.chat.id, "🔄 جاري تحديث القوائم...")
    start(m)

# --- إضافة محاضرة ---
@bot.message_handler(func=lambda m: m.text == "➕ إضافة محاضرة")
def add(m):
    q = bot.send_message(m.chat.id, "👤 أرسل اسم الدكتور:")
    bot.register_next_step_handler(q, get_doc)

def get_doc(m):
    d = m.text
    q = bot.send_message(m.chat.id, f"📝 أرسل اسم المحاضرة لـ {d}:")
    bot.register_next_step_handler(q, get_file, d)

def get_file(m, d):
    l = m.text
    q = bot.send_message(m.chat.id, "📎 أرسل الملف الآن:")
    bot.register_next_step_handler(q, save_to_db, d, l)

def save_to_db(m, d, l):
    if m.content_type == 'document':
        try:
            cursor = db_conn.cursor()
            cursor.execute("INSERT INTO lectures (doctor_name, lec_name, file_id) VALUES (?, ?, ?)", 
                          (d, l, m.document.file_id))
            db_conn.commit()
            bot.send_message(m.chat.id, "✅ تم حفظ المحاضرة بنجاح")
        except Exception as e:
            bot.send_message(m.chat.id, f"❌ خطأ: {e}")
    else:
        bot.send_message(m.chat.id, "⚠️ يرجى إرسال ملف فقط")

# --- بحث في ملفاتي ---
@bot.message_handler(func=lambda m: m.text == "🔍 بحث في ملفاتي")
def search(m):
    q = bot.send_message(m.chat.id, "🔎 أدخل اسم الدكتور للبحث:")
    bot.register_next_step_handler(q, run_search)

def run_search(m):
    query = m.text
    cursor = db_conn.cursor()
    cursor.execute("SELECT lec_name, file_id FROM lectures WHERE doctor_name LIKE ?", (f'%{query}%',))
    res = cursor.fetchall()
    
    if res:
        for lec in res:
            bot.send_document(m.chat.id, lec[1], caption=f"📄 المحاضرة: {lec[0]}")
    else:
        bot.send_message(m.chat.id, "❌ لا توجد ملفات بهذا الاسم")

# تشغيل البوت
print("البوت شغال بالتنسيق الجديد والإيموجيات...")
bot.infinity_polling()
