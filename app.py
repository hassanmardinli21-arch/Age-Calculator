import streamlit as st
from datetime import datetime
import calendar
import pandas as pd
from supabase import create_client, Client

# --- إصلاح توافق مكتبة الكوكيز مع Streamlit الحديث ---
if hasattr(st, "cache"):
    st.cache = st.cache_data
from streamlit_cookies_manager import EncryptedCookieManager
# -----------------------------------------------------

# إعداد الصفحة
st.set_page_config(page_title="حاسبة العمر المتقدمة", page_icon="🎂", layout="wide")

# ⚠️ ضع هنا الرابط والمفتاح الخاصين بك من Supabase
SUPABASE_URL = "https://bjxdacugvpmfrlqcklif.supabase.co"
SUPABASE_KEY = "sb_publishable_z-sPSrYMsRkFnkDWBxpDHQ_v3KW5H4P"

@st.cache_resource
def init_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

supabase = init_supabase()

# --- إعداد مدير الكوكيز (لحفظ بيانات الدخول محلياً في المتصفح) ---
cookies = EncryptedCookieManager(
    prefix="age_calc_",
    password="MySecretPassword123",  # كلمة سر لتشفير الكوكيز
)

if not cookies.ready():
    st.stop()

# --- دوال المصادقة (التحقق من كلمة المرور) ---
def verify_user(username, password):
    try:
        # للتبسيط، سنستخدم كلمة مرور مخزنة في الكود أو نربطها بـ Supabase
        # هنا نستخدم كلمة مرور ثابتة لكل مستخدم (لتجنب تعقيد قاعدة البيانات)
        # يمكنك تغييرها لكل صديق
        users_passwords = {
            "ahmed": "123",
            "sara": "456",
            "hassan": "123456"
        }
        return users_passwords.get(username) == password
    except:
        return False

# --- تهيئة الجلسة ---
if 'username' not in st.session_state:
    # محاولة قراءة اسم المستخدم من الكوكيز (إذا كان محفوظاً)
    if "username" in cookies:
        st.session_state.username = cookies["username"]
        # تحميل بيانات المستخدم من Supabase
        response = supabase.table("records").select("*").eq("username", st.session_state.username).execute()
        st.session_state.records = response.data if response.data else []
    else:
        st.session_state.username = None
        st.session_state.records = []

# --- شاشة الدخول (إذا لم يكن هناك مستخدم محفوظ في الكوكيز) ---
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
            elif verify_user(username, password):
                # حفظ اسم المستخدم في الكوكيز إذا اختار "تذكرني"
                if remember:
                    cookies["username"] = username
                    cookies.save()
                
                st.session_state.username = username
                # تحميل بيانات المستخدم من Supabase
                response = supabase.table("records").select("*").eq("username", username).execute()
                st.session_state.records = response.data if response.data else []
                st.rerun()
            else:
                st.error("اسم المستخدم أو كلمة المرور غير صحيحة.")
    
    st.stop()

# --- من هنا فصاعداً، المستخدم مسجل الدخول ---
st.sidebar.success(f"مرحباً {st.session_state.username}")

# زر تسجيل الخروج (يمسح الكوكيز)
if st.sidebar.button("تسجيل الخروج"):
    if "username" in cookies:
        del cookies["username"]
        cookies.save()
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
                    
                    new_record = {
                        "username": st.session_state.username,
                        "person_name": person_name,
                        "birth_date": f"{year}-{month:02d}-{day:02d}",
                        "age": f"{years} سنة، {months} شهر، {days} يوم",
                        "total_days": total_days
                    }
                    supabase.table("records").insert(new_record).execute()
                    
                    # تحديث الجلسة من Supabase
                    response = supabase.table("records").select("*").eq("username", st.session_state.username).execute()
                    st.session_state.records = response.data if response.data else []
                    
                    # عرض النتيجة في أسطر منفصلة
                    st.success(f"🎂 عمر **{person_name}**")
                    st.info(f"📅 العمر: {years} سنة، {months} شهر، {days} يوم")
                    st.info(f"📊 إجمالي الأيام: {total_days:,} يوم")
                    st.info(f"⏰ إجمالي الساعات: {total_days * 24:,} ساعة")
                    st.rerun()
            except ValueError:
                st.error("الرجاء إدخال تاريخ صحيح.")

st.divider()

# --- قسم السجل ---
st.subheader("📋 سجل الأشخاص المحفوظين")

if st.session_state.records:
    df = pd.DataFrame(st.session_state.records)
    st.dataframe(df[["person_name", "birth_date", "age", "total_days"]], use_container_width=True)
    
    person_names = [r["person_name"] for r in st.session_state.records]
    selected_person = st.selectbox("اختر شخصاً للتعديل أو الحذف:", ["لا شيء"] + person_names)

    if selected_person != "لا شيء":
        person_data = next((r for r in st.session_state.records if r["person_name"] == selected_person), None)
        
        if person_data:
            st.markdown("### ✏️ تعديل بيانات الشخص المحدد")
            
            new_name = st.text_input("الاسم الجديد:", value=person_data["person_name"], key="edit_name")
            y, m, d = map(int, person_data["birth_date"].split("-"))
            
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
                        
                        update_data = {
                            "person_name": new_name,
                            "birth_date": f"{new_y}-{new_m:02d}-{new_d:02d}",
                            "age": f"{years} سنة، {months} شهر، {days} يوم",
                            "total_days": total_days
                        }
                        supabase.table("records").update(update_data).eq("id", person_data["id"]).execute()
                        
                        # تحديث الجلسة من Supabase
                        response = supabase.table("records").select("*").eq("username", st.session_state.username).execute()
                        st.session_state.records = response.data if response.data else []
                        
                        st.success("تم التعديل بنجاح!")
                        st.rerun()
                    except ValueError:
                        st.error("تاريخ غير صحيح")
            
            with col_delete:
                if st.button("🗑️ حذف الشخص", type="secondary"):
                    supabase.table("records").delete().eq("id", person_data["id"]).execute()
                    # تحديث الجلسة من Supabase
                    response = supabase.table("records").select("*").eq("username", st.session_state.username).execute()
                    st.session_state.records = response.data if response.data else []
                    st.rerun()
else:
    st.info("لا يوجد أشخاص في السجل حالياً. قم بإضافة شخص من الأعلى.")

st.caption("تم التطوير بواسطة hassanmardinli21-arch")