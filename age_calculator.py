import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import calendar
import sqlite3

# ==================== إعداد قاعدة البيانات ====================
def init_db():
    conn = sqlite3.connect('age_data.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            birth_date TEXT NOT NULL,
            age_years INTEGER,
            age_months INTEGER,
            age_days INTEGER
        )
    ''')
    conn.commit()
    conn.close()

def save_to_db(name, birth_date, years, months, days):
    conn = sqlite3.connect('age_data.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO persons (name, birth_date, age_years, age_months, age_days) VALUES (?, ?, ?, ?, ?)',
                   (name, birth_date, years, months, days))
    conn.commit()
    conn.close()

def get_all_records():
    conn = sqlite3.connect('age_data.db')
    cursor = conn.cursor()
    cursor.execute('SELECT name, birth_date, age_years, age_months, age_days FROM persons ORDER BY id DESC')
    records = cursor.fetchall()
    conn.close()
    return records

# ==================== دالة حساب العمر ====================
def calculate_age():
    name = entry_name.get().strip()
    if not name:
        messagebox.showwarning("تنبيه", "الرجاء إدخال اسم الشخص أولاً!")
        return

    try:
        year = int(entry_year.get())
        month = int(entry_month.get())
        day = int(entry_day.get())
        
        birth_date = datetime(year, month, day)
        today = datetime.now()
        
        if birth_date > today:
            messagebox.showerror("خطأ", "تاريخ الميلاد لا يمكن أن يكون في المستقبل!")
            return
        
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
            
        # عرض النتيجة
        result_text = f"🎂 عمر {name}:\n{years} سنة، {months} شهر، {days} يوم\n\n"
        
        total_days = (today - birth_date).days
        result_text += f"📅 إجمالي الأيام: {total_days:,}\n"
        result_text += f"⏰ إجمالي الساعات: {total_days * 24:,}\n"
        
        # عيد الميلاد القادم
        try:
            next_bday = datetime(today.year, month, day)
        except ValueError:
            next_bday = datetime(today.year, 3, 1)
        
        if next_bday < today:
            try:
                next_bday = datetime(today.year + 1, month, day)
            except ValueError:
                next_bday = datetime(today.year + 1, 3, 1)
                
        days_left = (next_bday - today).days
        result_text += f"\n🎉 عيد الميلاد القادم بعد: {days_left} يوم"
        
        label_result.config(text=result_text, fg="#2E7D32")
        
        # حفظ في قاعدة البيانات
        birth_date_str = f"{year}-{month:02d}-{day:02d}"
        save_to_db(name, birth_date_str, years, months, days)
        messagebox.showinfo("تم الحفظ", f"تم حساب عمر {name} وحفظه بنجاح في قاعدة البيانات!")
        
    except ValueError:
        messagebox.showerror("خطأ", "الرجاء إدخال تاريخ صحيح (تأكد من صحة الشهر واليوم)")

# ==================== نافذة عرض السجل ====================
def show_records():
    records_window = tk.Toplevel(root)
    records_window.title("سجل الأشخاص")
    records_window.geometry("600x400")
    records_window.configure(bg="#F5F5F5")
    
    tk.Label(records_window, text="📋 سجل الأشخاص المحفوظين", font=("Arial", 16, "bold"), bg="#F5F5F5", fg="#333").pack(pady=10)
    
    # إنشاء جدول (Treeview)
    columns = ("name", "birth_date", "age")
    tree = ttk.Treeview(records_window, columns=columns, show="headings", height=12)
    tree.heading("name", text="الاسم")
    tree.heading("birth_date", text="تاريخ الميلاد")
    tree.heading("age", text="العمر")
    
    tree.column("name", width=200, anchor="center")
    tree.column("birth_date", width=150, anchor="center")
    tree.column("age", width=200, anchor="center")
    
    tree.pack(fill="both", expand=True, padx=10, pady=10)
    
    # جلب البيانات وعرضها
    records = get_all_records()
    for row in records:
        age_str = f"{row[2]} سنة، {row[3]} شهر، {row[4]} يوم"
        tree.insert("", "end", values=(row[0], row[1], age_str))
    
    # شريط التمرير
    scrollbar = ttk.Scrollbar(records_window, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

# ==================== الواجهة الرئيسية ====================
# تهيئة قاعدة البيانات
init_db()

root = tk.Tk()
root.title("حاسبة العمر المتقدمة 🎂")
root.geometry("500x650")
root.configure(bg="#F5F5F5")  # لون خلفية فاتح

# إطار علوي للعنوان
header_frame = tk.Frame(root, bg="#1E88E5", height=80)
header_frame.pack(fill="x")
tk.Label(header_frame, text="🎂 حاسبة العمر", font=("Arial", 22, "bold"), bg="#1E88E5", fg="white").pack(pady=20)

# إطار الإدخال
input_frame = tk.Frame(root, bg="#F5F5F5")
input_frame.pack(pady=20)

# الاسم
tk.Label(input_frame, text="اسم الشخص:", font=("Arial", 12, "bold"), bg="#F5F5F5", fg="#333").grid(row=0, column=0, padx=10, pady=10, sticky="e")
entry_name = tk.Entry(input_frame, font=("Arial", 12), width=20, relief="solid", bd=1)
entry_name.grid(row=0, column=1, padx=10, pady=10)

# السنة
tk.Label(input_frame, text="سنة الميلاد:", font=("Arial", 12, "bold"), bg="#F5F5F5", fg="#333").grid(row=1, column=0, padx=10, pady=10, sticky="e")
entry_year = tk.Entry(input_frame, font=("Arial", 12), width=20, relief="solid", bd=1)
entry_year.grid(row=1, column=1, padx=10, pady=10)

# الشهر
tk.Label(input_frame, text="الشهر (1-12):", font=("Arial", 12, "bold"), bg="#F5F5F5", fg="#333").grid(row=2, column=0, padx=10, pady=10, sticky="e")
entry_month = tk.Entry(input_frame, font=("Arial", 12), width=20, relief="solid", bd=1)
entry_month.grid(row=2, column=1, padx=10, pady=10)

# اليوم
tk.Label(input_frame, text="اليوم (1-31):", font=("Arial", 12, "bold"), bg="#F5F5F5", fg="#333").grid(row=3, column=0, padx=10, pady=10, sticky="e")
entry_day = tk.Entry(input_frame, font=("Arial", 12), width=20, relief="solid", bd=1)
entry_day.grid(row=3, column=1, padx=10, pady=10)

# الأزرار
button_frame = tk.Frame(root, bg="#F5F5F5")
button_frame.pack(pady=10)

btn_calc = tk.Button(button_frame, text="احسب عمري", font=("Arial", 13, "bold"), bg="#43A047", fg="white", padx=20, pady=8, command=calculate_age, cursor="hand2", relief="flat")
btn_calc.grid(row=0, column=0, padx=10)

btn_records = tk.Button(button_frame, text="📋 عرض السجل", font=("Arial", 13, "bold"), bg="#1E88E5", fg="white", padx=20, pady=8, command=show_records, cursor="hand2", relief="flat")
btn_records.grid(row=0, column=1, padx=10)

# منطقة النتيجة
result_frame = tk.Frame(root, bg="#FFFFFF", relief="solid", bd=1)
result_frame.pack(pady=20, padx=20, fill="both", expand=True)

label_result = tk.Label(result_frame, text="النتيجة ستظهر هنا...", font=("Arial", 12), bg="#FFFFFF", fg="#555", justify="right")
label_result.pack(pady=20, padx=10)

root.mainloop()