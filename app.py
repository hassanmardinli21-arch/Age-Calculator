import streamlit as st
from datetime import datetime
import calendar
import pandas as pd
import json
from streamlit_js import st_js_blocking

# إعداد الصفحة
st.set_page_config(page_title="حاسبة العمر المتقدمة", page_icon="🎂", layout="wide")

# --- دوال التخزين المحلي المتزامنة (Blocking) ---
# هذه الدوال تجبر بايثون على الانتظار حتى يرد المتصفح بالقيمة
def get_local_storage(key):
    try:
        # نستخدم JSON.parse لتحويل النص إلى كائن جافاسكريبت
        result = st_js_blocking(f"return localStorage.getItem('{key}');")
        if result:
            return json.loads(result)
        return None
    except Exception:
        return None

def set_local_storage(key, value):
    try:
        json_value = json.dumps(value)
        # نستخدم JSON.stringify لتحويل الكائن إلى نص قبل الحفظ
        st_js_blocking(f"localStorage.setItem('{key}', JSON.stringify({json_value}));")
    except Exception:
        pass

def delete_local_storage(key):
    try:
        st_js_blocking(f"localStorage.removeItem('{key}');")
    except Exception:
        pass

# --- قائمة المستخدمين ---
USERS = {
    "hassan": "123456",
    "ahmed": "123",
    "sara": "456"
}

# --- تهيئة المتغيرات في الجلسة ---
if "username" not in st.session_state:
    st.session_state.username = None
if "records" not in st.session_state:
    st.session_state.records = []

# --- محاولة قراءة اسم المستخدم من التخزين المحلي (تحدث مرة واحدة عند التحميل) ---
if "app_initialized" not in st.session_state:
    saved_username = get_local_storage("username")
    if saved_username:
        st.session_state.username = saved_username
        # تحميل سجلات المستخدم المحفوظة
        data_key = f"data_{saved_username}"
        saved_records = get_local_storage(data_key)
        if saved_records:
            st.session_state.records = saved_records
    st.session_state.app_initialized = True
    st.rerun() # إعادة تشغيل سريعة لتطبيق الحالة الجديدة

# --- شاشة الدخول ---
if st.session_state.username is None:
    st.title("🎂 حاسبة العمر المتقدمة")
    st.markdown("مرحباً بك! الرجاء إدخال اسمك وكلمة المرور للدخول.")
    
    with st.form("login_form"):
        username = st.text_input("اسم المستخدم")
        password = st.text_input("كلمة المرور", type="password")
        remember = st.checkbox("تذكرني على هذا الجهاز")
        
        submit = st.form_submit_button("دخول", type="primary")
        
        if submit:
            if not username.strip() or not password.strip():
                st.warning("الرجاء إدخال اسم المستخدم وكلمة المرور.")
            else:
                user_key = username.lower()
                if user_key in USERS and USERS[user_key] == password:
                    st.session_state.username = user_key
                    
                    # تحميل البيانات القديمة إن وجدت
                    data_key = f"data_{user_key}"
                    saved_records = get_local_storage(data_key)
                    if saved_records:
                        st.session_state.records = saved_records
                    else:
                        st.session_state.records = []
                    
                    if remember:
                        set_local_storage("username", user_key)
                    
                    st.rerun()
                else:
                    st.error("اسم المستخدم أو كلمة المرور غير صحيحة.")
    
    st.stop()

# --- من هنا فصاعداً، المستخدم مسجل الدخول ---
st.sidebar.success(f"مرحباً {st.session_state.username}")

# زر تسجيل الخروج
if st.sidebar.button("تسجيل الخروج"):
    delete_local_storage("username")
    st.session_state.username = None
    st.session_state.records = []
    st.session_state.app_initialized = False # إعادة تهيئة عند الخروج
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
                    
                    # حفظ البيانات في التخزين المحلي
                    data_key = f"data_{st.session_state.username}"
                    set_local_storage(data_key, st.session_state.records)
                    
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
                        
                        data_key = f"data_{st.session_state.username}"
                        set_local_storage(data_key, st.session_state.records)
                        
                        st.success("تم التعديل بنجاح!")
                        st.rerun()
                    except ValueError:
                        st.error("تاريخ غير صحيح")
            
            with col_delete:
                if st.button("🗑️ حذف الشخص", type="secondary"):
                    st.session_state.records = [r for r in st.session_state.records if r["الاسم"] != selected_person]
                    data_key = f"data_{st.session_state.username}"
                    set_local_storage(data_key, st.session_state.records)
                    st.rerun()
else:
    st.info("لا يوجد أشخاص في السجل حالياً. قم بإضافة شخص من الأعلى.")

st.caption("تم التطوير بواسطة hassanmardinli21-arch")
