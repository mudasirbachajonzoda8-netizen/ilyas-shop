import os
import time
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'ilyas_shop_pdd_secret_key'

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'shop.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(basedir, 'static', 'receipts')

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    contact = db.Column(db.String(120), unique=True, nullable=False)
    name = db.Column(db.String(80), nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    solo_price = db.Column(db.Float, nullable=False)
    group_price = db.Column(db.Float, nullable=False)
    sizes = db.Column(db.String(200), default="Стандарт")
    description = db.Column(db.Text, nullable=False)
    sold_count = db.Column(db.Integer, default=0)
    images = db.Column(db.Text, nullable=False)
    badge = db.Column(db.String(50), default="Хит PDD")
    reviews = db.relationship('Review', backref='product', lazy=True)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    author = db.Column(db.String(80), nullable=False)
    rating = db.Column(db.Integer, default=5)
    comment = db.Column(db.Text, nullable=False)
    date_str = db.Column(db.String(30), default="Сегодня")

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_title = db.Column(db.String(180), nullable=False)
    size = db.Column(db.String(50), nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    prepay_amount = db.Column(db.Float, nullable=False)
    customer_phone = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(250), nullable=False)
    receipt_file = db.Column(db.String(250), nullable=True)
    created_at = db.Column(db.String(50), nullable=False)

def init_db():
    with app.app_context():
        db.create_all()
        if Product.query.count() == 0:
            # Каждый товар со своей уникальной главной фотографией
            items = [
                # --- ЖЕНСКИЕ КРОССОВКИ (36 - 41) ---
                ("Женские кроссовки Nike Air Force 1 Shadow Пастель", "Женские кроссовки", 105, 150, "36, 37, 38, 39, 40, 41",
                 "https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?w=700&q=80|https://images.unsplash.com/photo-1600269452121-4f2416e55c28?w=700&q=80|https://images.unsplash.com/photo-1515955656352-a1fa3ffcd111?w=700&q=80"),
                ("Женские кроссовки New Balance 530 Белые с серебром", "Женские кроссовки", 100, 145, "36, 37, 38, 39, 40, 41",
                 "https://images.unsplash.com/photo-1539185441755-769473a23570?w=700&q=80|https://images.unsplash.com/photo-1551107696-a4b0c5a0d9a2?w=700&q=80|https://images.unsplash.com/photo-1600185365483-26d7a4cc7519?w=700&q=80"),
                ("Женские кроссовки Adidas Samba OG Белые/Черные", "Женские кроссовки", 98, 140, "36, 37, 38, 39, 40, 41",
                 "https://images.unsplash.com/photo-1512374382149-233c42b6a83b?w=700&q=80|https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77?w=700&q=80|https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=700&q=80"),
                ("Женские кроссовки Nike Dunk Low Розово-белые", "Женские кроссовки", 110, 155, "36, 37, 38, 39, 40, 41",
                 "https://images.unsplash.com/photo-1600185365483-26d7a4cc7519?w=700&q=80|https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?w=700&q=80|https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700&q=80"),
                ("Женские кроссовки Puma Cali Star Белые на платформе", "Женские кроссовки", 95, 138, "36, 37, 38, 39, 40, 41",
                 "https://images.unsplash.com/photo-1608231387042-66d1773070a5?w=700&q=80|https://images.unsplash.com/photo-1587563871167-1ee9c731aefb?w=700&q=80|https://images.unsplash.com/photo-1539185441755-769473a23570?w=700&q=80"),
                ("Женские кроссовки Nike Air Max 90 Бежевые", "Женские кроссовки", 115, 165, "36, 37, 38, 39, 40, 41",
                 "https://images.unsplash.com/photo-1515955656352-a1fa3ffcd111?w=700&q=80|https://images.unsplash.com/photo-1460353581641-37baddab0fa2?w=700&q=80|https://images.unsplash.com/photo-1551107696-a4b0c5a0d9a2?w=700&q=80"),

                # --- ЖЕНСКАЯ ОБУВЬ (Туфли, лоферы, ботильоны, мюли) ---
                ("Женские туфли лодочки Классика на шпильке", "Женская обувь", 120, 175, "36, 37, 38, 39, 40",
                 "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=700&q=80|https://images.unsplash.com/photo-1535043934128-cf0b28d52f95?w=700&q=80|https://images.unsplash.com/photo-1518049362265-d5b2a6467637?w=700&q=80"),
                ("Женские туфли Мэри Джейн на низком каблуке", "Женская обувь", 110, 160, "36, 37, 38, 39, 40, 41",
                 "https://images.unsplash.com/photo-1535043934128-cf0b28d52f95?w=700&q=80|https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=700&q=80|https://images.unsplash.com/photo-1560769629-975ec94e6a86?w=700&q=80"),
                ("Женские лоферы кожаные на массивной подошве", "Женская обувь", 125, 180, "36, 37, 38, 39, 40, 41",
                 "https://images.unsplash.com/photo-1518049362265-d5b2a6467637?w=700&q=80|https://images.unsplash.com/photo-1449505278894-297fdb3edbc1?w=700&q=80|https://images.unsplash.com/photo-1614252369475-531eba835eb1?w=700&q=80"),
                ("Женские ботильоны Челси Эко-кожа", "Женская обувь", 145, 205, "36, 37, 38, 39, 40, 41",
                 "https://images.unsplash.com/photo-1638247025967-b4e38f787b76?w=700&q=80|https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=700&q=80|https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=700&q=80"),
                ("Женские балетки атласные с ремешком", "Женская обувь", 95, 135, "36, 37, 38, 39, 40",
                 "https://images.unsplash.com/photo-1560769629-975ec94e6a86?w=700&q=80|https://images.unsplash.com/photo-1535043934128-cf0b28d52f95?w=700&q=80|https://images.unsplash.com/photo-1518049362265-d5b2a6467637?w=700&q=80"),

                # --- ЖЕНСКИЕ КУРТКИ (Пуховики, косухи, тренчи, ветровки) ---
                ("Женский пуховик укороченный Оверсайз (Зима)", "Женские куртки", 185, 265, "XS, S, M, L, XL",
                 "https://images.unsplash.com/photo-1544022613-e87ca75a784a?w=700&q=80|https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=700&q=80|https://images.unsplash.com/photo-1551028719-00167b16eac5?w=700&q=80"),
                ("Женская куртка косуха Эко-кожа Стиль", "Женские куртки", 160, 230, "XS, S, M, L, XL",
                 "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=700&q=80|https://images.unsplash.com/photo-1520975954732-35dd22299614?w=700&q=80|https://images.unsplash.com/photo-1544022613-e87ca75a784a?w=700&q=80"),
                ("Женский тренч классический Бежевый", "Женские куртки", 175, 250, "XS, S, M, L, XL",
                 "https://images.unsplash.com/photo-1539533018447-63fcce2678e3?w=700&q=80|https://images.unsplash.com/photo-1544923246-77307dd654cb?w=700&q=80|https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=700&q=80"),
                ("Женская ветровка бомбер Весна/Осень", "Женские куртки", 125, 180, "XS, S, M, L, XL",
                 "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=700&q=80|https://images.unsplash.com/photo-1548126032-079a0fb0099d?w=700&q=80|https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=700&q=80"),
                ("Женский длинный пуховик с капюшоном", "Женские куртки", 210, 295, "S, M, L, XL",
                 "https://images.unsplash.com/photo-1520975954732-35dd22299614?w=700&q=80|https://images.unsplash.com/photo-1544022613-e87ca75a784a?w=700&q=80|https://images.unsplash.com/photo-1539533018447-63fcce2678e3?w=700&q=80"),

                # --- КАРДИГАНЫ (Вязаные, укороченные, оверсайз) ---
                ("Кардиган вязаный оверсайз Мягкая пряжа", "Кардиганы", 110, 158, "XS, S, M, L, XL",
                 "https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=700&q=80|https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=700&q=80|https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=700&q=80"),
                ("Кардиган укороченный на пуговицах Молочный", "Кардиганы", 95, 138, "XS, S, M, L, XL",
                 "https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=700&q=80|https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=700&q=80|https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=700&q=80"),
                ("Кардиган удлиненный теплый в рубчик", "Кардиганы", 120, 172, "S, M, L, XL",
                 "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=700&q=80|https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=700&q=80|https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=700&q=80"),
                ("Кардиган с V-образным вырезом Стиль Пиндодо", "Кардиганы", 90, 130, "XS, S, M, L, XL",
                 "https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=700&q=80|https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=700&q=80|https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=700&q=80"),

                # --- МУЖСКИЕ КРОССОВКИ И КЛАССИКА ---
                ("Кроссовки Nike Air Force 1 Low White", "Кроссовки", 100, 145, "39, 40, 41, 42, 43, 44",
                 "https://images.unsplash.com/photo-1600269452121-4f2416e55c28?w=700&q=80|https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?w=700&q=80|https://images.unsplash.com/photo-1549298916-b41d501d3772?w=700&q=80"),
                ("Кроссовки Nike Air Jordan 1 High Red/Black", "Кроссовки", 125, 175, "40, 41, 42, 43, 44, 45",
                 "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700&q=80|https://images.unsplash.com/photo-1608231387042-66d1773070a5?w=700&q=80|https://images.unsplash.com/photo-1600185365483-26d7a4cc7519?w=700&q=80"),
                ("Кроссовки Nike Dunk Low Panda", "Кроссовки", 105, 150, "39, 40, 41, 42, 43, 44",
                 "https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=700&q=80|https://images.unsplash.com/photo-1605348532760-6753d2c43329?w=700&q=80|https://images.unsplash.com/photo-1512374382149-233c42b6a83b?w=700&q=80"),
                ("Классические мужские туфли Дерби Кожа", "Классика", 145, 210, "39, 40, 41, 42, 43, 44",
                 "https://images.unsplash.com/photo-1614252369475-531eba835eb1?w=700&q=80|https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=700&q=80|https://images.unsplash.com/photo-1449505278894-297fdb3edbc1?w=700&q=80"),
                ("Туфли классические Оксфорды Коричневые", "Классика", 155, 220, "39, 40, 41, 42, 43, 44",
                 "https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=700&q=80|https://images.unsplash.com/photo-1614252369475-531eba835eb1?w=700&q=80|https://images.unsplash.com/photo-1449505278894-297fdb3edbc1?w=700&q=80"),
                ("Лоферы замшевые классические", "Классика", 130, 185, "39, 40, 41, 42, 43, 44",
                 "https://images.unsplash.com/photo-1449505278894-297fdb3edbc1?w=700&q=80|https://images.unsplash.com/photo-1614252369475-531eba835eb1?w=700&q=80|https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=700&q=80"),

                # --- КУРТКИ И ГЕЙМИНГ ---
                ("Пуховик The North Face 1996 Nuptse", "Куртки", 195, 280, "S, M, L, XL, XXL",
                 "https://images.unsplash.com/photo-1544022613-e87ca75a784a?w=700&q=80|https://images.unsplash.com/photo-1551028719-00167b16eac5?w=700&q=80|https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=700&q=80"),
                ("Механическая клавиатура RGB Hot-Swap", "Гейминг", 135, 195, "Бело-серая, Черная",
                 "https://images.unsplash.com/photo-1595225476474-87563907a212?w=700&q=80|https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=700&q=80|https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?w=700&q=80"),
                ("Беспроводная игровая мышь Pro Superlight", "Гейминг", 110, 160, "Белая, Черная",
                 "https://images.unsplash.com/photo-1527814050087-3793815479db?w=700&q=80|https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=700&q=80|https://images.unsplash.com/photo-1629429408209-1f912961dbd8?w=700&q=80"),
                ("Игровые наушники 7.1 с микрофоном", "Гейминг", 120, 175, "Черно-красные, Серые",
                 "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=700&q=80|https://images.unsplash.com/photo-1583394838336-acd977736f90?w=700&q=80|https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=700&q=80"),
            ]

            all_products = []
            for idx, (title, cat, g_price, s_price, sizes, imgs) in enumerate(items):
                all_products.append(Product(
                    title=title,
                    category=cat,
                    group_price=g_price,
                    solo_price=s_price,
                    sizes=sizes,
                    description="Фабричное качество напрямую с Pinduoduo. Проверка фото перед отправкой! Доставка 15–25 дней. Предоплата 50% (гарантия сделки), остальные 50% при получении.",
                    sold_count=320 + idx * 53,
                    images=imgs,
                    badge="Топ PDD" if idx % 2 == 0 else "Новинка"
                ))

            db.session.add_all(all_products)
            db.session.commit()

            sample_reviews = [
                Review(product_id=1, author="Мадина", rating=5, comment="Кроссовки супер красивые и легкие! Размер 37 подошел отлично, пришли за 17 дней.", date_str="Сегодня"),
                Review(product_id=7, author="Нигора", rating=5, comment="Туфли очень аккуратные, колодка удобная. Оплатила 50% и скинула чек прямо здесь.", date_str="Вчера"),
                Review(product_id=17, author="Сабрина", rating=5, comment="Кардиган мягкий, приятный к телу, цвет как на фото.", date_str="2 дня назад"),
            ]
            db.session.add_all(sample_reviews)
            db.session.commit()

@app.route('/')
def index():
    category = request.args.get('category', 'Все')
    search = request.args.get('search', '')
    
    query = Product.query
    if category != 'Все':
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Product.title.ilike(f'%{search}%'))
        
    products = query.all()
    categories = [
        'Все',
        'Женские кроссовки',
        'Женская обувь',
        'Женские куртки',
        'Кардиганы',
        'Кроссовки',
        'Классика',
        'Куртки',
        'Гейминг'
    ]
    
    return render_template(
        'index.html', 
        products=products, 
        categories=categories, 
        current_cat=category,
        search=search,
        user=session.get('user_name')
    )

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    photo_list = [img.strip() for img in product.images.split('|') if img.strip()]
    size_list = [s.strip() for s in product.sizes.split(',') if s.strip()]
    reviews = Review.query.filter_by(product_id=product.id).order_by(Review.id.desc()).all()
    
    return render_template(
        'product.html',
        product=product,
        photos=photo_list,
        sizes=size_list,
        reviews=reviews,
        user=session.get('user_name')
    )

@app.route('/product/<int:product_id>/review', methods=['POST'])
def add_review(product_id):
    product = Product.query.get_or_404(product_id)
    author = session.get('user_name') or request.form.get('author') or "Покупатель"
    rating = int(request.form.get('rating', 5))
    comment = request.form.get('comment')
    
    if comment:
        rev = Review(product_id=product.id, author=author, rating=rating, comment=comment, date_str="Только что")
        db.session.add(rev)
        db.session.commit()
        flash('Спасибо! Ваш отзыв опубликован.', 'success')
    return redirect(url_for('product_detail', product_id=product.id))

@app.route('/order', methods=['POST'])
def order():
    product_id = int(request.form.get('product_id'))
    mode = request.form.get('mode', 'group')
    selected_size = request.form.get('selected_size', 'Стандарт')
    customer_phone = request.form.get('customer_phone', '')
    address = request.form.get('address', '')
    
    product = Product.query.get_or_404(product_id)
    product.sold_count += 1
    
    total_price = product.group_price if mode == 'group' else product.solo_price
    prepay = total_price / 2

    receipt_filename = None
    file = request.files.get('receipt')
    if file and file.filename:
        safe_name = f"{int(time.time())}_{secure_filename(file.filename)}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], safe_name))
        receipt_filename = safe_name

    new_order = Order(
        product_title=product.title,
        size=selected_size,
        total_price=total_price,
        prepay_amount=prepay,
        customer_phone=customer_phone,
        address=address,
        receipt_file=receipt_filename,
        created_at=time.strftime("%d.%m.%Y %H:%M")
    )
    db.session.add(new_order)
    db.session.commit()
    
    flash(f'Заказ №{new_order.id} и чек успешно приняты! Товар: «{product.title}» (Размер: {selected_size}). Ожидайте подтверждения от @ddavlatovvv!', 'success')
    return redirect(url_for('product_detail', product_id=product.id))

@app.route('/admin')
def admin_orders():
    orders = Order.query.order_by(Order.id.desc()).all()
    return render_template('admin.html', orders=orders)

@app.route('/register', methods=['POST'])
def register():
    name = request.form.get('name')
    contact = request.form.get('contact')
    password = request.form.get('password')
    
    if User.query.filter_by(contact=contact).first():
        flash('Этот Gmail или телефон уже зарегистрирован!', 'error')
        return redirect(request.referrer or url_for('index'))
        
    hashed_pw = generate_password_hash(password)
    new_user = User(name=name, contact=contact, password=hashed_pw)
    db.session.add(new_user)
    db.session.commit()
    
    session['user_id'] = new_user.id
    session['user_name'] = new_user.name
    flash(f'Добро пожаловать в ILYAS SHOP, {name}!', 'success')
    return redirect(request.referrer or url_for('index'))

@app.route('/login', methods=['POST'])
def login():
    contact = request.form.get('contact')
    password = request.form.get('password')
    
    user = User.query.filter_by(contact=contact).first()
    if user and check_password_hash(user.password, password):
        session['user_id'] = user.id
        session['user_name'] = user.name
        flash(f'С возвращением, {user.name}!', 'success')
    else:
        flash('Неверный логин или пароль', 'error')
    return redirect(request.referrer or url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из аккаунта', 'info')
    return redirect(url_for('index'))

@app.route('/add_product', methods=['POST'])
def add_product():
    title = request.form.get('title')
    category = request.form.get('category')
    solo_price = float(request.form.get('solo_price'))
    group_price = float(request.form.get('group_price'))
    sizes = request.form.get('sizes') or "Стандарт"
    description = request.form.get('description') or "Доставка 15–25 дней. Предоплата 50%."
    img1 = request.form.get('image_url') or "https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?w=700&q=80"
    
    new_item = Product(
        title=title,
        category=category,
        solo_price=solo_price,
        group_price=group_price,
        sizes=sizes,
        description=description,
        sold_count=1,
        images=f"{img1}|{img1}|{img1}",
        badge="Новинка"
    )
    db.session.add(new_item)
    db.session.commit()
    flash('Товар добавлен в каталог!', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)