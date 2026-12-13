import streamlit as st
from datetime import datetime
import calendar
import pandas as pd
import sqlite3
import json
import os

# إعداد الصفحة
st.set_page_config(page_title="حاسبة العمر المتقدمة", page_icon="🎂", layout="wide")

# --- إعداد مسار قاعدة البيانات ليكون دائماً على Streamlit Cloud ---
# استخدام مجلد /tmp يمنع مسح البيانات عند إعادة تشغيل التطبيق
DB_PATH = "/tmp/age_data.db" if os.path.exists("/tmp") else "age_data.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # جدول المستخدمين
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (username TEXT PRIMARY KEY, password TEXT)''')
    # جدول السجلات
    c.execute('''CREATE TABLE IF NOT EXISTS records
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT,
                  person_name TEXT,
                  birth_date TEXT,
                  age TEXT,
                  total_days INTEGER)''')
    conn.commit()
    conn.close()

init_db()

# --- دوال التعامل مع قاعدة البيانات ---
def check_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    user = c.fetchone()
    conn.close()
    return user is not None

def add_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users VALUES (?, ?)", (username, password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_user_records(username):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, person_name, birth_date, age, total_days FROM records WHERE username=?", (username,))
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "الاسم": r[1], "تاريخ الميلاد": r[2], "العمر": r[3], "إجمالي الأيام": r[4]} for r in rows]

def add_record(username, person_name, birth_date, age, total_days):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO records (username, person_name, birth_date, age, total_days) VALUES (?, ?, ?, ?, ?)",
              (username, person_name, birth_date, age, total_days))
    conn.commit()
    conn.close()

def update_record(record_id, new_name, new_birth_date, new_age, new_total_days):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE records SET person_name=?, birth_date=?, age=?, total_days=? WHERE id=?",
              (new_name, new_birth_date, new_age, new_total_days, record_id))
    conn.commit()
    conn.close()

def delete_record(record_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM records WHERE id=?", (record_id,))
    conn.commit()
    conn.close()

# --- تهيئة الجلسة ---
if "username" not in st.session_state:
    st.session_state.username = None
if "records" not in st.session_state:
    st.session_state.records = []

# --- شاشة الدخول والتسجيل ---
if st.session_state.username is None:
    st.title("🎂 حاسبة العمر المتقدمة")
    
    tab1, tab2 = st.tabs(["🔑 تسجيل الدخول", "📝 إنشاء حساب جديد"])
    
    with tab1:
        st.markdown("مرحباً بك! الرجاء إدخال اسمك وكلمة المرور للدخول.")
        with st.form("login_form"):
            username = st.text_input("اسم المستخدم", key="login_user")
            password = st.text_input("كلمة المرور", type="password", key="login_pass")
            submit = st.form_submit_button("دخول", type="primary")
            
            if submit:
                if not username.strip() or not password.strip():
                    st.warning("الرجاء إدخال اسم المستخدم وكلمة المرور.")
                else:
                    user_key = username.lower()
                    if check_user(user_key, password):
                        st.session_state.username = user_key
                        st.session_state.records = get_user_records(user_key)
                        st.rerun()
                    else:
                        st.error("اسم المستخدم أو كلمة المرور غير صحيحة.")
    
    with tab2:
        st.markdown("أنشئ حساباً جديداً للبدء.")
        with st.form("register_form"):
            new_username = st.text_input("اسم المستخدم الجديد", key="reg_user")
            new_password = st.text_input("كلمة المرور الجديدة", type="password", key="reg_pass")
            confirm_password = st.text_input("تأكيد كلمة المرور", type="password", key="reg_confirm")
            register_submit = st.form_submit_button("إنشاء حساب", type="primary")
            
            if register_submit:
                if not new_username.strip() or not new_password.strip():
                    st.warning("الرجاء إدخال جميع الحقول.")
                elif new_password != confirm_password:
                    st.error("كلمتا المرور غير متطابقتين.")
                else:
                    user_key = new_username.lower()
                    if add_user(user_key, new_password):
                        st.success("تم إنشاء الحساب بنجاح! يمكنك الآن تسجيل الدخول من التبويب الأول.")
                    else:
                        st.error("اسم المستخدم موجود مسبقاً، الرجاء اختيار اسم آخر.")
    
    st.stop()

# --- من هنا فصاعداً، المستخدم مسجل الدخول ---
st.sidebar.success(f"مرحباً {st.session_state.username}")

# زر تسجيل الخروج
if st.sidebar.button("تسجيل الخروج"):
    st.session_state.username = None
    st.session_state.records = []
    st.rerun()

# --- 🎨 لوحة الألوان في الشريط الجانبي ---
st.sidebar.header("🎨 إعدادات المظهر")
theme_color = st.sidebar.color_picker("اختر لون التطبيق:", "#1E88E5")
bg_color = st.sidebar.color_picker("اختر لون الخلفية:", "#D2B48C")
text_color = st.sidebar.color_picker("اختر لون النص:", "#000000")

st.markdown(f"""
    <style>
    .stApp {{ background-color: {bg_color}; color: {text_color}; }}
    h1, h2, h3, h4, h5, h6, p, div, span, label {{ color: {text_color} !important; }}
    .stTextInput>div>div>input {{ color: {text_color}; background-color: #FFF8DC; }}
    </style>
""", unsafe_allow_html=True)

st.markdown(f"<h1 style='color: {theme_color}; text-align: right;'>🎂 حاسبة العمر المتقدمة</h1>", unsafe_allow_html=True)
st.markdown("برنامج لحساب العمر بالسنوات والأشهر والأيام (يعمل على الآيفون والكمبيوتر).")

# --- قسم الإدخال ---
with st.container():
    st.subheader("إدخال البيانات")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        person_name = st.text_input("اسم الشخص", key="input_name")
    with col2:
        year = st.number_input("سنة الميلاد", min_value=1900, max_value=datetime.now().year, value=2000, key="input_year")
    with col3:
        month = st.number_input("الشهر", min_value=1, max_value=12, value=1, key="input_month")
    with col4:
        day = st.number_input("اليوم", min_value=1, max_value=31, value=1, key="input_day")

    if st.button("احسب العمر واحفظ", type="primary"):
        if not person_name.strip():
            st.error("الرجاء إدخال اسم الشخص!")
        else:
            try:
                birth_date = datetime(int(year), int(month), int(day))
                today = datetime.now()
                
                if birth_date > today:
                    st.error("تاريخ الميلاد لا يمكن أن يكون في المستقبل!")
                else:
                    years = today.year - birth_date.year
                    months = today.month - birth_date.month
                    days = today.day - birth_date.day
                    
                    if days < 0:
                        months -= 1
                        prev_month = today.month - 1 if today.month > 1 else 12
                        prev_year = today.year if today.month > 1 else today.year - 1
                        days += calendar.monthrange(prev_year, prev_month)[1]
                    if months < 0:
                        years -= 1
                        months += 12
                    
                    total_days = (today - birth_date).days
                    age_str = f"{years} سنة، {months} شهر، {days} يوم"
                    birth_date_str = f"{year}-{month:02d}-{day:02d}"
                    
                    # حفظ في قاعدة البيانات
                    add_record(st.session_state.username, person_name, birth_date_str, age_str, total_days)
                    
                    # تحديث القائمة في الجلسة
                    st.session_state.records = get_user_records(st.session_state.username)
                    
                    st.success(f"🎂 عمر **{person_name}**: {age_str}")
                    st.info(f"📅 إجمالي الأيام: {total_days:,} يوم | ⏰ إجمالي الساعات: {total_days * 24:,} ساعة")
                    st.rerun()
            except ValueError:
                st.error("الرجاء إدخال تاريخ صحيح.")

st.divider()

# --- قسم السجل ---
st.subheader("📋 سجل الأشخاص المحفوظين")

if st.session_state.records:
    df = pd.DataFrame(st.session_state.records)
    # إخفاء عمود id من العرض
    st.dataframe(df.drop(columns=["id"]), use_container_width=True)
    
    # قائمة بأسماء الأشخاص مع الـ id الخاص بهم
    person_options = {f"{r['الاسم']} (ID: {r['id']})": r['id'] for r in st.session_state.records}
    selected_option = st.selectbox("اختر شخصاً للتعديل أو الحذف:", ["لا شيء"] + list(person_options.keys()))

    if selected_option != "لا شيء":
        selected_id = person_options[selected_option]
        person_data = next((r for r in st.session_state.records if r["id"] == selected_id), None)
        
        if person_data:
            st.markdown("### ✏️ تعديل بيانات الشخص المحدد")
            
            new_name = st.text_input("الاسم الجديد:", value=person_data["الاسم"], key="edit_name")
            y, m, d = map(int, person_data["تاريخ الميلاد"].split("-"))
            
            col_y, col_m, col_d = st.columns(3)
            with col_y:
                new_y = st.number_input("سنة الميلاد الجديدة", min_value=1900, max_value=datetime.now().year, value=y, key="edit_y")
            with col_m:
                new_m = st.number_input("الشهر الجديد", min_value=1, max_value=12, value=m, key="edit_m")
            with col_d:
                new_d = st.number_input("اليوم الجديد", min_value=1, max_value=31, value=d, key="edit_d")
            
            col_edit, col_delete = st.columns(2)
            
            with col_edit:
                if st.button("💾 حفظ التعديلات", type="primary"):
                    try:
                        new_birth = datetime(int(new_y), int(new_m), int(new_d))
                        today = datetime.now()
                        
                        years = today.year - new_birth.year
                        months = today.month - new_birth.month
                        days = today.day - new_birth.day
                        if days < 0:
                            months -= 1
                            prev_month = today.month - 1 if today.month > 1 else 12
                            prev_year = today.year if today.month > 1 else today.year - 1
                            days += calendar.monthrange(prev_year, prev_month)[1]
                        if months < 0:
                            years -= 1
                            months += 12
                        
                        total_days = (today - new_birth).days
                        age_str = f"{years} سنة، {months} شهر، {days} يوم"
                        birth_date_str = f"{new_y}-{new_m:02d}-{new_d:02d}"
                        
                        # تحديث في قاعدة البيانات
                        update_record(selected_id, new_name, birth_date_str, age_str, total_days)
                        
                        # تحديث القائمة في الجلسة
                        st.session_state.records = get_user_records(st.session_state.username)
                        
                        st.success("تم التعديل بنجاح!")
                        st.rerun()
                    except ValueError:
                        st.error("تاريخ غير صحيح")
            
            with col_delete:
                if st.button("🗑️ حذف الشخص", type="secondary"):
                    # حذف من قاعدة البيانات
                    delete_record(selected_id)
                    # تحديث القائمة في الجلسة
                    st.session_state.records = get_user_records(st.session_state.username)
                    st.rerun()
else:
    st.info("لا يوجد أشخاص في السجل حالياً. قم بإضافة شخص من الأعلى.")

st.caption("تم التطوير بواسطة hassanmardinli21-arch")
