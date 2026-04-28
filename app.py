import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'davsport_secret_key'
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

TRANSLATIONS = {
    'en': {
        'catalog': 'Catalog', 'my_shop': 'My Shop', 'add_product': 'Add Product', 'logout': 'Logout',
        'login': 'Login', 'register': 'Register', 'search': 'Search', 'search_placeholder': 'Search products...',
        'all_categories': 'All Categories', 'protein': 'Protein', 'creatine': 'Creatine', 'gainer': 'Gainer',
        'vitamins': 'Vitamins', 'other': 'Other', 'price': 'Price', 'description': 'Description',
        'show_phone': 'Show Phone Number', 'view_all': 'View all products', 'delete': 'Delete Product',
        'edit': 'Edit', 'save': 'Save Changes', 'cancel': 'Cancel', 'phone': 'Phone Number',
        'password': 'Password', 'first_name': 'First Name', 'last_name': 'Last Name', 'birth_year': 'Birth Year',
        'welcome': 'Welcome Back', 'join': 'Join the Community', 'already_have': 'Already have an account?',
        'new_here': 'New here?', 'create_account': 'Create Account', 'sign_in': 'Sign In',
        'list_new': 'List a New Product', 'edit_title': 'Edit Your Product', 'product_name': 'Product Name',
        'current_images': 'Current Images', 'add_more': 'Add More Images', 'no_products': 'No products found.',
        'seller_shop': "'s Shop", 'browse_all': 'Browse all active listings from this seller',
        'phone_exists': 'Phone number already exists. Please login.',
        'invalid_phone': 'Invalid Armenian phone number format.',
        'short_password': 'Password must be at least 8 characters long.'
    },
    'ru': {
        'catalog': 'Каталог', 'my_shop': 'Мой магазин', 'add_product': 'Добавить товар', 'logout': 'Выйти',
        'login': 'Вход', 'register': 'Регистрация', 'search': 'Поиск', 'search_placeholder': 'Поиск товаров...',
        'all_categories': 'Все категории', 'protein': 'Протеин', 'creatine': 'Креатин', 'gainer': 'Гейнер',
        'vitamins': 'Витамины', 'other': 'Другое', 'price': 'Цена', 'description': 'Описание',
        'show_phone': 'Показать номер', 'view_all': 'Все товары продавца', 'delete': 'Удалить товар',
        'edit': 'Редактировать', 'save': 'Сохранить', 'cancel': 'Отмена', 'phone': 'Номер телефона',
        'password': 'Пароль', 'first_name': 'Имя', 'last_name': 'Фамилия', 'birth_year': 'Год рождения',
        'welcome': 'С возвращением', 'join': 'Присоединяйтесь к нам', 'already_have': 'Уже есть аккаунт?',
        'new_here': 'Впервые здесь?', 'create_account': 'Создать аккаунт', 'sign_in': 'Войти',
        'list_new': 'Добавить новый товар', 'edit_title': 'Редактировать товар', 'product_name': 'Название товара',
        'current_images': 'Текущие фото', 'add_more': 'Добавить еще фото', 'no_products': 'Товары не найдены.',
        'seller_shop': " — Магазин", 'browse_all': 'Все активные объявления этого продавца',
        'phone_exists': 'Этот номер телефона уже зарегистрирован. Пожалуйста, войдите.',
        'invalid_phone': 'Неверный формат армянского номера телефона.',
        'short_password': 'Пароль должен содержать не менее 8 символов.'
    },
    'hy': {
        'catalog': 'Կատալոգ', 'my_shop': 'Իմ խանութը', 'add_product': 'Ավելացնել ապրանք', 'logout': 'Ելք',
        'login': 'Մուտք', 'register': 'Գրանցում', 'search': 'Փնտրել', 'search_placeholder': 'Փնտրել ապրանքներ...',
        'all_categories': 'Բոլոր բաժինները', 'protein': 'Պրոտեին', 'creatine': 'Կրեատին', 'gainer': 'Գեյներ',
        'vitamins': 'Վիտամիններ', 'other': 'Այլ', 'price': 'Գին', 'description': 'Նկարագրություն',
        'show_phone': 'Ցույց տալ համարը', 'view_all': 'Վաճառողի բոլոր ապրանքները', 'delete': 'Ջնջել ապրանքը',
        'edit': 'Խմբագրել', 'save': 'Պահպանել', 'cancel': 'Չեղարկել', 'phone': 'Հեռախոսի համար',
        'password': 'Գաղտնաբառ', 'first_name': 'Անուն', 'last_name': 'Ազգանուն', 'birth_year': 'Ծննդյան թիվ',
        'welcome': 'Բարի վերադարձ', 'join': 'Միացեք մեզ', 'already_have': 'Արդեն ունե՞ք հաշիվ:',
        'new_here': 'Նորե՞կ եք:', 'create_account': 'Ստեղծել հաշիվ', 'sign_in': 'Մուտք գործել',
        'list_new': 'Ավելացնել նոր ապրանք', 'edit_title': 'Խմբագրել ապրանքը', 'product_name': 'Ապրանքի անվանումը',
        'current_images': 'Ընթացիկ նկարները', 'add_more': 'Ավելացնել այլ նկարներ', 'no_products': 'Ապրանքներ չեն գտնվել:',
        'seller_shop': "-ի խանութը", 'browse_all': 'Տեսնել վաճառողի բոլոր հայտարարությունները',
        'phone_exists': 'Այս հեռախոսահամարն արդեն գրանցված է: Խնդրում ենք մուտք գործել:',
        'invalid_phone': 'Հեռախոսահամարի սխալ ֆորմատ (հայկական համար):',
        'short_password': 'Գաղտնաբառը պետք է լինի առնվազն 8 նիշ:'
    }
}

# Database Setup
DATABASE = 'davsport.db'

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        # Users table
        db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                birth_year INTEGER NOT NULL,
                phone TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        ''')
        # Products table
        db.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                price REAL NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        # Product images table
        db.execute('''
            CREATE TABLE IF NOT EXISTS product_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                image_path TEXT NOT NULL,
                FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE CASCADE
            )
        ''')
        db.commit()

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- Filters ---
@app.context_processor
def inject_user():
    user = None
    lang = session.get('lang', 'hy')
    if 'user_id' in session:
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    
    def translate(key):
        return TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)
        
    return dict(current_user=user, _=translate, lang=lang)

@app.route('/set_lang/<lang>')
def set_lang(lang):
    if lang in TRANSLATIONS:
        session['lang'] = lang
    return redirect(request.referrer or url_for('index'))

# --- Routes ---

@app.route('/')
def index():
    q = request.args.get('q', '')
    cat = request.args.get('cat', 'All')
    db = get_db()
    
    query = "SELECT p.*, (SELECT image_path FROM product_images WHERE product_id = p.id LIMIT 1) as main_image FROM products p"
    params = []
    
    where_clauses = []
    if q:
        where_clauses.append("title LIKE ?")
        params.append(f'%{q}%')
    if cat != 'All':
        where_clauses.append("category = ?")
        params.append(cat)
        
    if where_clauses:
        query += " WHERE " + " AND ".join(where_clauses)
    
    products = db.execute(query, params).fetchall()
    return render_template('index.html', products=products, q=q, cat=cat)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        birth_year = request.form['birth_year']
        phone = request.form['phone']
        password = request.form['password']
        
        # Validation
        import re
        lang = session.get('lang', 'hy')
        t = lambda key: TRANSLATIONS.get(lang).get(key, key)
        
        if not re.match(r'^(\+374|0)[0-9]{8}$', phone):
            flash(t('invalid_phone'))
            return render_template('register.html')
        
        if len(password) < 8:
            flash(t('short_password'))
            return render_template('register.html')
        
        db = get_db()
        try:
            db.execute(
                'INSERT INTO users (first_name, last_name, birth_year, phone, password_hash) VALUES (?, ?, ?, ?, ?)',
                (first_name, last_name, birth_year, phone, generate_password_hash(password))
            )
            db.commit()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash(t('phone_exists'))
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        phone = request.form['phone']
        password = request.form['password']
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE phone = ?', (phone,)).fetchone()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            return redirect(url_for('index'))
        else:
            flash('Invalid phone or password.')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/add', methods=['GET', 'POST'])
def add_product():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        title = request.form['title']
        price = request.form['price']
        category = request.form['category']
        description = request.form['description']
        images = request.files.getlist('images')
        
        db = get_db()
        cursor = db.execute(
            'INSERT INTO products (user_id, title, price, category, description) VALUES (?, ?, ?, ?, ?)',
            (session['user_id'], title, price, category, description)
        )
        product_id = cursor.lastrowid
        
        for file in images:
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{product_id}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                db.execute('INSERT INTO product_images (product_id, image_path) VALUES (?, ?)', (product_id, filename))
        
        db.commit()
        return redirect(url_for('product', id=product_id))
        
    return render_template('add_product.html')

@app.route('/product/<int:id>')
def product(id):
    db = get_db()
    product = db.execute('SELECT p.*, u.first_name, u.last_name, u.phone FROM products p JOIN users u ON p.user_id = u.id WHERE p.id = ?', (id,)).fetchone()
    if not product:
        return "Product not found", 404
        
    images = db.execute('SELECT * FROM product_images WHERE product_id = ?', (id,)).fetchall()
    return render_template('product.html', product=product, images=images)

@app.route('/seller/<int:id>')
def seller(id):
    db = get_db()
    seller = db.execute('SELECT first_name, last_name, id FROM users WHERE id = ?', (id,)).fetchone()
    if not seller:
        return "Seller not found", 404
        
    products = db.execute(
        'SELECT p.*, (SELECT image_path FROM product_images WHERE product_id = p.id LIMIT 1) as main_image FROM products p WHERE user_id = ?',
        (id,)
    ).fetchall()
    return render_template('seller.html', seller=seller, products=products)

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_product(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    db = get_db()
    product = db.execute('SELECT * FROM products WHERE id = ?', (id,)).fetchone()
    
    if not product or product['user_id'] != session['user_id']:
        return "Unauthorized", 403
        
    if request.method == 'POST':
        title = request.form['title']
        price = request.form['price']
        category = request.form['category']
        description = request.form['description']
        
        db.execute(
            'UPDATE products SET title = ?, price = ?, category = ?, description = ? WHERE id = ?',
            (title, price, category, description, id)
        )
        
        # Adding more images if uploaded
        images = request.files.getlist('images')
        for file in images:
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{id}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                db.execute('INSERT INTO product_images (product_id, image_path) VALUES (?, ?)', (id, filename))
                
        db.commit()
        return redirect(url_for('product', id=id))
        
    images = db.execute('SELECT * FROM product_images WHERE product_id = ?', (id,)).fetchall()
    return render_template('edit_product.html', product=product, images=images)

@app.route('/delete/<int:id>', methods=['POST'])
def delete_product(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    db = get_db()
    product = db.execute('SELECT * FROM products WHERE id = ?', (id,)).fetchone()
    
    if not product or product['user_id'] != session['user_id']:
        return "Unauthorized", 403
        
    # Delete images from filesystem
    images = db.execute('SELECT image_path FROM product_images WHERE product_id = ?', (id,)).fetchall()
    for img in images:
        try:
            os.remove(os.path.join(app.config['UPLOAD_FOLDER'], img['image_path']))
        except OSError:
            pass
            
    db.execute('DELETE FROM products WHERE id = ?', (id,))
    db.commit()
    return redirect(url_for('index'))

@app.route('/delete_image/<int:img_id>', methods=['POST'])
def delete_image(img_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    db = get_db()
    # Check if user owns the product associated with this image
    img = db.execute('''
        SELECT pi.image_path, p.user_id, p.id as product_id 
        FROM product_images pi 
        JOIN products p ON pi.product_id = p.id 
        WHERE pi.id = ?
    ''', (img_id,)).fetchone()
    
    if img and img['user_id'] == session['user_id']:
        try:
            os.remove(os.path.join(app.config['UPLOAD_FOLDER'], img['image_path']))
        except OSError:
            pass
        db.execute('DELETE FROM product_images WHERE id = ?', (img_id,))
        db.commit()
        return redirect(url_for('edit_product', id=img['product_id']))
    
    return "Unauthorized", 403

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
#test