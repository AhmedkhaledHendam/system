from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # مفتاح الأمان للجلسات، استبدله بأي نص عشوائي قوي

# كلمة السر الخاصة بيك كأدمن (تقدر تغيرها لأي باسورد تحبه)
ADMIN_PASSWORD = "ahmed..ahmed"

EXCEL_FILE = 'inventory.xlsx'

def load_data():
    if os.path.exists(EXCEL_FILE):
        return pd.read_excel(EXCEL_FILE)
    else:
        return pd.DataFrame(columns=['Item_Name', 'Active_Ingredient', 'Price', 'Usage'])

def save_data(df):
    df.to_excel(EXCEL_FILE, index=False)

@app.route('/', methods=['GET', 'POST'])
def index():
    df = load_data()
    
    # التعامل مع طلب إضافة صنف جديد (محمي بكلمة السر)
    if request.method == 'POST':
        # نتأكد الأول إن المستخدم مسجل دخول كأدمن
        if not session.get('is_admin'):
            return redirect(url_for('login'))
            
        name = request.form.get('name')
        ingredient = request.form.get('ingredient')
        price = request.form.get('price')
        usage = request.form.get('usage')
        
        new_row = pd.DataFrame({
            'Item_Name': [name],
            'Active_Ingredient': [ingredient],
            'Price': [float(price)],
            'Usage': [usage]
        })
        
        df = pd.concat([df, new_row], ignore_index=True)
        save_data(df)
        return redirect(url_for('index'))

    # البحث
    search_query = request.args.get('search', '')
    if search_query:
        df = df[df.apply(lambda row: row.astype(str).str.contains(search_query, case=False).any(), axis=1)]

    # الترتيب
    sort_by = request.args.get('sort', '')
    if sort_by == 'name':
        df = df.sort_values(by='Item_Name')
    elif sort_by == 'usage':
        df = df.sort_values(by='Usage')
    elif sort_by == 'price_asc':
        df = df.sort_values(by='Price', ascending=True)
    elif sort_by == 'price_desc':
        df = df.sort_values(by='Price', ascending=False)

    data = df.to_dict(orient='records')
    is_admin = session.get('is_admin', False)
    
    return render_template('index.html', data=data, search_query=search_query, is_admin=is_admin)

# صفحة تسجيل الدخول للأدمن
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        password = request.form.get('password')
        if password == ADMIN_PASSWORD:
            session['is_admin'] = True
            return redirect(url_for('index'))
        else:
            error = 'كلمة المرور غير صحيحة!'
    return render_template('login.html', error=error)

# تسجيل الخروج
@app.route('/logout')
def logout():
    session.pop('is_admin', None)
    return redirect(url_for('index'))

# حذف صنف (محمي بكلمة السر)
@app.route('/delete/<int:index>', methods=['POST'])
def delete_item(index):
    if not session.get('is_admin'):
        return redirect(url_for('login'))
        
    df = load_data()
    if 0 <= index < len(df):
        df = df.drop(index).reset_index(drop=True)
        save_data(df)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)