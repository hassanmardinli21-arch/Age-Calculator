import streamlit as st
from datetime import datetime
import calendar
import pandas as pd
from supabase import create_client, Client

# إعداد الصفحة
st.set_page_config(page_title="حاسبة العمر المتقدمة", page_icon="🎂", layout="wide")

# ✅ الرابط والمفتاح (مرة واحدة فقط)
SUPABASE_URL = "https://bjxdacugvpmfrlqcklif.supabase.co"
SUPABASE_KEY = "sb_publishable_z-sPSrYMsRkFnkDWBxpDHQ_v3KW5H4P"

@st.cache_resource
def init_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

supabase = init_supabase()

# --- 🎨 لوحة الألوان في الشريط الجانبي ---
st.sidebar.header("🎨 إعدادات المظهر")

# اختيار لون التطبيق (العنوان والأزرار)
theme_color = st.sidebar.color_picker("اختر لون التطبيق:", "#1E88E5")

# اختيار لون الخلفية
bg_color = st.sidebar.color_picker("اختر لون الخلفية:", "#FFFFFF")

# اختيار لون النص
text_color = st.sidebar.color_picker("اختر لون النص:", "#000000")

# تطبيق الألوان باستخدام CSS
st.markdown(f"""
    <style>
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
    }}
    h1, h2, h3, h4, h5, h6, p, div, span, label {{
        color: {text_color} !important;
    }}
    .stTextInput>div>div>input {{
        color: {text_color};
    }}
    </style>
""", unsafe_allow_html=True)

# العنوان بلون التطبيق
st.markdown(f"<h1 style='color: {theme_color}; text-align: right;'>🎂 حاسبة العمر المتقدمة</h1>", unsafe_allow_html=True)
st.markdown("برنامج لحساب العمر بالسنوات والأشهر والأيام مع حفظ البيانات (يعمل على الآيفون والكمبيوتر).")

# --- قسم الإدخال ---
with st.container():
    st.subheader("إدخال البيانات")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        name = st.text_input("اسم الشخص", key="input_name")
    with col2:
        year = st.number_input("سنة الميلاد", min_value=1900, max_value=datetime.now().year, value=2000, key="input_year")
    with col3:
        month = st.number_input("الشهر", min_value=1, max_value=12, value=1, key="input_month")
    with col4:
        day = st.number_input("اليوم", min_value=1, max_value=31, value=1, key="input_day")

    if st.button("احسب العمر واحفظ", type="primary"):
        if not name.strip():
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
                    
                    data = {
                        "name": name,
                        "birth_date": f"{year}-{month:02d}-{day:02d}",
                        "age_years": years,
                        "age_months": months,
                        "age_days": days
                    }
                    supabase.table("persons").insert(data).execute()
                    
                    st.success(f"🎂 عمر **{name}**: {years} سنة، {months} شهر، {days} يوم")
                    st.info(f"📅 إجمالي الأيام: {total_days:,} يوم | ⏰ إجمالي الساعات: {total_days * 24:,} ساعة")
                    st.rerun()
            except ValueError:
                st.error("الرجاء إدخال تاريخ صحيح.")

st.divider()

# --- قسم السجل ---
st.subheader("📋 سجل الأشخاص المحفوظين")
try:
    response = supabase.table("persons").select("*").order("id", desc=True).execute()
    records = response.data

    if records:
        df_data = []
        for row in records:
            df_data.append({
                "الرقم": row["id"],
                "الاسم": row["name"],
                "تاريخ الميلاد": row["birth_date"],
                "العمر": f"{row['age_years']} سنة، {row['age_months']} شهر، {row['age_days']} يوم"
            })
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True)
        
        person_names = [r["name"] for r in records]
        selected_person = st.selectbox("اختر شخصاً للتعديل أو الحذف:", ["لا شيء"] + person_names)

        if selected_person != "لا شيء":
            person_data = next((r for r in records if r["name"] == selected_person), None)
            
            if person_data:
                st.markdown("### ✏️ تعديل بيانات الشخص المحدد")
                
                new_name = st.text_input("الاسم الجديد:", value=person_data["name"], key="edit_name")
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
                            
                            new_date_str = f"{new_y}-{new_m:02d}-{new_d:02d}"
                            
                            update_data = {
                                "name": new_name,
                                "birth_date": new_date_str,
                                "age_years": years,
                                "age_months": months,
                                "age_days": days
                            }
                            supabase.table("persons").update(update_data).eq("id", person_data["id"]).execute()
                            
                            st.success("تم التعديل بنجاح!")
                            st.rerun()
                        except ValueError:
                            st.error("تاريخ غير صحيح")
                
                with col_delete:
                    if st.button("🗑️ حذف الشخص", type="secondary"):
                        supabase.table("persons").delete().eq("id", person_data["id"]).execute()
                        st.rerun()
    else:
        st.info("لا يوجد أشخاص في السجل حالياً. قم بإضافة شخص من الأعلى.")
        
except Exception as e:
    st.warning("⚠️ حدث خطأ في الاتصال بقاعدة البيانات. يرجى التأكد من أن مشروع Supabase يعمل (Active) أو مراجعة الرابط والمفتاح.")
    st.error(f"تفاصيل الخطأ: {e}")

st.caption("تم التطوير بواسطة hassanmardinli21-arch")