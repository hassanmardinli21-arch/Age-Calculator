import streamlit as st
from datetime import datetime
import calendar
import pandas as pd

# إعداد الصفحة
st.set_page_config(page_title="حاسبة العمر", page_icon="🎂", layout="centered")

# عنوان التطبيق
st.title("🎂 حاسبة العمر المتقدمة")
st.markdown("برنامج لحساب العمر بالسنوات والأشهر والأيام مع حفظ البيانات (يعمل على الآيفون والكمبيوتر).")

# تهيئة الجلسة (لحفظ البيانات مؤقتاً أثناء فتح التطبيق)
if 'records' not in st.session_state:
    st.session_state.records = []

# --- قسم الإدخال ---
with st.container():
    st.subheader("إدخال البيانات")
    col1, col2, col3 = st.columns(3)
    with col1:
        name = st.text_input("اسم الشخص")
    with col2:
        year = st.number_input("سنة الميلاد", min_value=1900, max_value=datetime.now().year, value=2000)
    with col3:
        month = st.number_input("الشهر", min_value=1, max_value=12, value=1)
    day = st.number_input("اليوم", min_value=1, max_value=31, value=1)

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
                    # حساب العمر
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
                    
                    # حفظ في الجلسة
                    st.session_state.records.append({
                        "الاسم": name,
                        "تاريخ الميلاد": f"{year}-{month:02d}-{day:02d}",
                        "العمر": f"{years} سنة، {months} شهر، {days} يوم",
                        "إجمالي الأيام": total_days
                    })
                    
                    # عرض النتيجة
                    st.success(f"🎂 عمر **{name}**: {years} سنة، {months} شهر، {days} يوم")
                    st.info(f"📅 إجمالي الأيام: {total_days:,} يوم | ⏰ إجمالي الساعات: {total_days * 24:,} ساعة")
            except ValueError:
                st.error("الرجاء إدخال تاريخ صحيح.")

st.divider()

# --- قسم السجل ---
st.subheader("📋 سجل الأشخاص المحفوظين")
if st.session_state.records:
    df = pd.DataFrame(st.session_state.records)
    st.dataframe(df, use_container_width=True)
    
    # خيارات الحذف
    person_to_delete = st.selectbox("اختر شخصاً لحذفه من السجل:", ["لا شيء"] + [r["الاسم"] for r in st.session_state.records])
    if st.button("حذف الشخص المحدد", type="secondary"):
        if person_to_delete != "لا شيء":
            st.session_state.records = [r for r in st.session_state.records if r["الاسم"] != person_to_delete]
            st.rerun()
else:
    st.info("لا يوجد أشخاص في السجل حالياً. قم بإضافة شخص من الأعلى.")

# تذييل
st.caption("تم التطوير بواسطة hassanmardinli21-arch")