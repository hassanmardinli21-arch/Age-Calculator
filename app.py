import streamlit as st
from datetime import datetime
import calendar
import pandas as pd
import json
import os
import hashlib

# إعداد الصفحة
st.set_page_config(page_title="حاسبة العمر المتقدمة", page_icon="🎂", layout="wide")

# --- دوال إدارة المستخدمين ---
USERS_FILE = "users.json"

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- دوال حفظ بيانات كل مستخدم ---
def get_user_data_file(username):
    return f"data_{username}.json"

def load_user_data(username):
    file = get_user_data_file(username)
    if os.path.exists(file):
        with open(file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_user_data(username, data):
    file = get_user_data_file(username)
    with open(file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- تهيئة الجلسة ---
if 'username' not in st.session_state:
    st.session_state.username = None
if 'records' not in st.session_state:
    st.session_state.records = []
if 'auth_mode' not in st.session_state:
    st.session_state.auth_mode = "login"  # "login" أو "register"

# --- شاشة الدخول/التسجيل ---
if st.session_state.username is None:
    st.title("🎂 حاسبة العمر المتقدمة")
    
    # اختيار الوضع (دخول أو تسجيل جديد)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("تسجيل الدخول", use_container_width=True, type="primary" if st.session_state.auth_mode == "login" else "secondary"):
            st.session_state.auth_mode = "login"
            st.rerun()
    with col2:
        if st.button("إنشاء حساب جديد", use_container_width=True, type="primary" if st.session_state.auth_mode == "register" else "secondary"):
            st.session_state.auth_mode = "register"
            st.rerun()
    
    st.divider()
    
    if st.session_state.auth_mode == "login":
        st.subheader("تسجيل الدخول")
        username = st.text_input("اسم المستخدم", key="login_user")
        password = st.text_input("كلمة المرور", type="password", key="login_pass")
        
        if st.button("دخول", type="primary", use_container_width=True):
            users = load_users()
            if username in users and users[username] == hash_password(password):
                st.session_state.username = username
                st.session_state.records = load_user_data(username)
                st.rerun()
            else:
                st.error("اسم المستخدم أو كلمة المرور غير صحيحة.")
    
    else:  # register
        st.subheader("إنشاء حساب جديد")
        new_user = st.text_input("اختر اسم مستخدم", key="reg_user")
        new_pass = st.text_input("اختر كلمة مرور", type="password", key="reg_pass")
        confirm_pass = st.text_input("تأكيد كلمة المرور", type="password", key="reg_confirm")
        
        if st.button("إنشاء الحساب", type="primary", use_container_width=True):
            if not new_user.strip() or not new_pass.strip():
                st.warning("الرجاء إدخال اسم المستخدم وكلمة المرور.")
            elif new_pass != confirm_pass:
                st.error("كلمتا المرور غير متطابقتين.")
            else:
                users = load_users()
                if new_user in users:
                    st.error("اسم المستخدم موجود بالفعل. اختر اسماً آخر.")
                else:
                    users[new_user] = hash_password(new_pass)
                    save_users(users)
                    st.success("تم إنشاء الحساب بنجاح! يمكنك الآن تسجيل الدخول.")
                    st.session_state.auth_mode = "login"
                    st.rerun()
    
    st.stop()  # إيقاف تنفيذ باقي الكود حتى يتم الدخول

# --- من هنا فصاعداً، المستخدم مسجل الدخول ---
st.sidebar.success(f"مرحباً {st.session_state.username}")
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
                    
                    st.session_state.records.append({
                        "الاسم": person_name,
                        "تاريخ الميلاد": f"{year}-{month:02d}-{day:02d}",
                        "العمر": f"{years} سنة، {months} شهر، {days} يوم",
                        "إجمالي الأيام": total_days
                    })
                    
                    save_user_data(st.session_state.username, st.session_state.records)
                    
                    st.success(f"🎂 عمر **{person_name}**: {years} سنة، {months} شهر، {days} يوم")
                    st.info(f"📅 إجمالي الأيام: {total_days:,} يوم | ⏰ إجمالي الساعات: {total_days * 24:,} ساعة")
                    st.rerun()
            except ValueError:
                st.error("الرجاء إدخال تاريخ صحيح.")

st.divider()

# --- قسم السجل ---
st.subheader("📋 سجل الأشخاص المحفوظين")

if st.session_state.records:
    df = pd.DataFrame(st.session_state.records)
    st.dataframe(df, use_container_width=True)
    
    person_names = [r["الاسم"] for r in st.session_state.records]
    selected_person = st.selectbox("اختر شخصاً للتعديل أو الحذف:", ["لا شيء"] + person_names)

    if selected_person != "لا شيء":
        person_data = next((r for r in st.session_state.records if r["الاسم"] == selected_person), None)
        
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
                        
                        for r in st.session_state.records:
                            if r["الاسم"] == selected_person:
                                r["الاسم"] = new_name
                                r["تاريخ الميلاد"] = f"{new_y}-{new_m:02d}-{new_d:02d}"
                                r["العمر"] = f"{years} سنة، {months} شهر، {days} يوم"
                                r["إجمالي الأيام"] = total_days
                                break
                        save_user_data(st.session_state.username, st.session_state.records)
                        st.success("تم التعديل بنجاح!")
                        st.rerun()
                    except ValueError:
                        st.error("تاريخ غير صحيح")
            
            with col_delete:
                if st.button("🗑️ حذف الشخص", type="secondary"):
                    st.session_state.records = [r for r in st.session_state.records if r["الاسم"] != selected_person]
                    save_user_data(st.session_state.username, st.session_state.records)
                    st.rerun()
else:
    st.info("لا يوجد أشخاص في السجل حالياً. قم بإضافة شخص من الأعلى.")

st.caption("تم التطوير بواسطة hassanmardinli21-arch")