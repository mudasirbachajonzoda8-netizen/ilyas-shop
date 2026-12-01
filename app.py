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


def _pack_imgs(urls):
    return "|".join(urls)


def build_pdd_catalog():
    items = []

    tee_photos = [
        "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=700&q=80",
        "https://images.unsplash.com/photo-1583743814966-8936f5b7be1a?w=700&q=80",
        "https://images.unsplash.com/photo-1562157873-818bc0726f68?w=700&q=80",
        "https://images.unsplash.com/photo-1618354691373-d851c5c3a990?w=700&q=80",
        "https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=700&q=80",
    ]
    tee_styles = [
        "Базовая футболка", "Футболка оверсайз", "Футболка с принтом", "Футболка поло",
        "Свободная футболка", "Хлопковая футболка", "Спортивная футболка", "Футболка унисекс",
        "Удлинённая футболка", "Футболка в полоску",
    ]
    tee_colors = [
        "Белая", "Чёрная", "Серая", "Бежевая", "Тёмно-синяя",
        "Оливковая", "Коричневая", "Бордовая", "Голубая", "Молочная",
    ]
    tee_sizes = "XS, S, M, L, XL, XXL"

    # 100 разных футболок
    idx = 0
    for style in tee_styles:
        for color in tee_colors:
            idx += 1
            g_price = 45 + (idx % 35)
            s_price = g_price + 20 + (idx % 15)
            p1 = tee_photos[idx % len(tee_photos)]
            p2 = tee_photos[(idx + 1) % len(tee_photos)]
            p3 = tee_photos[(idx + 2) % len(tee_photos)]
            items.append((
                f"{style} {color} №{idx}",
                "Футболки",
                g_price,
                s_price,
                tee_sizes,
                _pack_imgs([p1, p2, p3]),
            ))

    sneaker_men_photos = [
        "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700&q=80",
        "https://images.unsplash.com/photo-1600269452121-4f2416e55c28?w=700&q=80",
        "https://images.unsplash.com/photo-1606107557195-0e29a4b5b4aa?w=700&q=80",
        "https://images.unsplash.com/photo-1549298916-b41d501d3772?w=700&q=80",
        "https://images.unsplash.com/photo-1605348532760-6753d2c43329?w=700&q=80",
    ]
    sneaker_women_photos = [
        "https://images.unsplash.com/photo-1595950653106-6c9ebd614d3a?w=700&q=80",
        "https://images.unsplash.com/photo-1539185441755-769473a23570?w=700&q=80",
        "https://images.unsplash.com/photo-1512374382149-233c42b6a83b?w=700&q=80",
        "https://images.unsplash.com/photo-1600185365483-26d7a4cc7519?w=700&q=80",
        "https://images.unsplash.com/photo-1515955656352-a1fa3ffcd111?w=700&q=80",
    ]
    casual_shoe_photos = [
        "https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77?w=700&q=80",
        "https://images.unsplash.com/photo-1551107696-a4b0c5a0d9a2?w=700&q=80",
        "https://images.unsplash.com/photo-1608231387042-66d1773070a5?w=700&q=80",
        "https://images.unsplash.com/photo-1587563871167-1ee9c731aefb?w=700&q=80",
        "https://images.unsplash.com/photo-1460353581641-37baddab0fa2?w=700&q=80",
    ]

    shoe_models = [
        ("Мужские кроссовки беговые", "Мужские кроссовки", "40, 41, 42, 43, 44, 45", sneaker_men_photos),
        ("Мужские кроссовки повседневные", "Мужские кроссовки", "40, 41, 42, 43, 44, 45", sneaker_men_photos),
        ("Женские кроссовки повседневные", "Женские кроссовки", "36, 37, 38, 39, 40, 41", sneaker_women_photos),
        ("Женские кроссовки на мягкой подошве", "Женские кроссовки", "36, 37, 38, 39, 40, 41", sneaker_women_photos),
        ("Кроссовки для мальчиков лёгкие", "Детская обувь", "30, 31, 32, 33, 34, 35, 36", casual_shoe_photos),
        ("Кроссовки для мальчиков на липучке/шнурках", "Детская обувь", "28, 29, 30, 31, 32, 33, 34", casual_shoe_photos),
        ("Кеды текстильные низкие", "Обувь", "36, 37, 38, 39, 40, 41, 42, 43", casual_shoe_photos),
        ("Кеды на плоской подошве", "Обувь", "36, 37, 38, 39, 40, 41, 42, 43", casual_shoe_photos),
        ("Слипоны удобные для прогулок", "Обувь", "36, 37, 38, 39, 40, 41, 42, 43", casual_shoe_photos),
        ("Ботинки повседневные на плоском ходу", "Обувь", "37, 38, 39, 40, 41, 42, 43, 44", sneaker_men_photos),
    ]
    shoe_colors = [
        "Белый", "Чёрный", "Серый", "Бежевый", "Синий",
        "Тёмно-серый", "Хаки", "Коричневый", "Красно-белый", "Молочный",
    ]

    # 100 позиций обуви (мужские, женские, для мальчиков, кеды/слипоны/ботинки — без каблуков)
    s_idx = 0
    for model_name, cat, sizes_str, pool in shoe_models:
        for color in shoe_colors:
            s_idx += 1
            g_price = 85 + (s_idx % 75)
            s_price = g_price + 35 + (s_idx % 25)
            p1 = pool[s_idx % len(pool)]
            p2 = pool[(s_idx + 1) % len(pool)]
            p3 = pool[(s_idx + 2) % len(pool)]
            items.append((
                f"{model_name} ({color}) №{s_idx}",
                cat,
                g_price,
                s_price,
                sizes_str,
                _pack_imgs([p1, p2, p3]),
            ))

    # Все виды резинок для волос
    hair_tie_photos = [
        "https://images.unsplash.com/photo-1522338242992-e1a54906a8da?w=700&q=80",
        "https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=700&q=80",
        "https://images.unsplash.com/photo-1512496015851-a90fb38ba796?w=700&q=80",
    ]
    hair_ties = [
        ("Набор резинок для волос Scrunchies бархат (12 шт)", "Резинки", 25, 40, "Набор 12 шт"),
        ("Набор резинок для волос шёлк/атлас (10 шт)", "Резинки", 28, 45, "Набор 10 шт"),
        ("Спиральные резинки для волос прозрачные и цветные (8 шт)", "Резинки", 20, 35, "Набор 8 шт"),
        ("Резинки для волос с бантами в стиле PDD (6 шт)", "Резинки", 26, 42, "Набор 6 шт"),
        ("Бесшовные тонкие резинки для волос (30 шт)", "Резинки", 22, 38, "Набор 30 шт"),
        ("Резинки с мини-крабиками для волос (8 шт)", "Резинки", 30, 48, "Набор 8 шт"),
        ("Спортивные эластичные резинки для волос (15 шт)", "Резинки", 24, 39, "Набор 15 шт"),
        ("Вязаные объёмные резинки для волос (6 шт)", "Резинки", 27, 44, "Набор 6 шт"),
    ]
    for idx_t, (title, cat, gp, sp, sz) in enumerate(hair_ties):
        p = hair_tie_photos[idx_t % len(hair_tie_photos)]
        items.append((title, cat, gp, sp, sz, _pack_imgs([p, p, p])))

    # Наушники
    earphone_photos = [
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=700&q=80",
        "https://images.unsplash.com/photo-1583394838336-acd977736f90?w=700&q=80",
        "https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=700&q=80",
    ]
    earphones = [
        ("Беспроводные наушники TWS Pro с шумоподавлением", "Наушники", 85, 125, "Белые, Чёрные"),
        ("Полноразмерные беспроводные наушники Bluetooth", "Наушники", 110, 160, "Чёрные, Серебристые, Бежевые"),
        ("Игровые наушники с микрофоном и подсветкой", "Наушники", 95, 140, "Чёрно-красные, Серые"),
        ("Проводные наушники с микрофоном Type-C / 3.5mm", "Наушники", 35, 55, "Белые, Чёрные"),
        ("Спортивные наушники с заушным креплением", "Наушники", 75, 110, "Чёрные, Синие"),
        ("Мини-наушники вкладыши ультралёгкие TWS", "Наушники", 65, 98, "Белые, Чёрные, Розовые"),
    ]
    for idx_e, (title, cat, gp, sp, sz) in enumerate(earphones):
        p = earphone_photos[idx_e % len(earphone_photos)]
        items.append((title, cat, gp, sp, sz, _pack_imgs([p, p, p])))

    # Куртки (обычные повседневные, без вычурного стиля)
    jacket_photos = [
        "https://images.unsplash.com/photo-1591047139829-d91aecb6caea?w=700&q=80",
        "https://images.unsplash.com/photo-1548126032-079a0fb0099d?w=700&q=80",
        "https://images.unsplash.com/photo-1551028719-00167b16eac5?w=700&q=80",
    ]
    jackets = [
        ("Куртка ветровка базовая на молнии", "Куртки", 115, 165, "S, M, L, XL, XXL"),
        ("Куртка бомбер повседневная гладкая", "Куртки", 125, 180, "S, M, L, XL, XXL"),
        ("Лёгкая парка повседневная с капюшоном", "Куртки", 145, 205, "S, M, L, XL"),
        ("Стёганая куртка на весну/осень базовая", "Куртки", 135, 190, "S, M, L, XL, XXL"),
        ("Джинсовая куртка классическая прямого кроя", "Куртки", 140, 198, "S, M, L, XL"),
        ("Утеплённая куртка повседневная матовая", "Куртки", 160, 225, "S, M, L, XL, XXL"),
    ]
    for idx_j, (title, cat, gp, sp, sz) in enumerate(jackets):
        p = jacket_photos[idx_j % len(jacket_photos)]
        items.append((title, cat, gp, sp, sz, _pack_imgs([p, p, p])))

    # Свитеры
    sweater_photos = [
        "https://images.unsplash.com/photo-1434389677669-e08b4cac3105?w=700&q=80",
        "https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=700&q=80",
        "https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=700&q=80",
    ]
    sweaters = [
        ("Свитер крупной вязки мягкий оверсайз", "Свитеры", 95, 140, "S, M, L, XL"),
        ("Водолазка базовая трикотажная", "Свитеры", 75, 112, "XS, S, M, L, XL"),
        ("Свитер с воротом поло на молнии", "Свитеры", 105, 150, "S, M, L, XL, XXL"),
        ("Джемпер в рубчик классический", "Свитеры", 80, 118, "S, M, L, XL"),
        ("Тёплый зимний свитер с узором косы", "Свитеры", 110, 158, "S, M, L, XL"),
        ("Свитер свободного кроя молочный/серый", "Свитеры", 90, 132, "S, M, L, XL"),
    ]
    for idx_sw, (title, cat, gp, sp, sz) in enumerate(sweaters):
        p = sweater_photos[idx_sw % len(sweater_photos)]
        items.append((title, cat, gp, sp, sz, _pack_imgs([p, p, p])))

    # Кепки
    cap_photos = [
        "https://images.unsplash.com/photo-1588850561407-ed78c282e89b?w=700&q=80",
        "https://images.unsplash.com/photo-1521369909029-2afed882baee?w=700&q=80",
        "https://images.unsplash.com/photo-1575428652377-a2d80e2277fc?w=700&q=80",
    ]
    caps = [
        ("Кепка бейсболка хлопковая с регулировкой", "Кепки", 45, 70, "Универсальный"),
        ("Кепка-тракер с сеткой сзади", "Кепки", 48, 75, "Универсальный"),
        ("Кепка минимализм без логотипа", "Кепки", 42, 65, "Универсальный"),
        ("Панама двусторонняя повседневная", "Кепки", 50, 78, "Универсальный"),
        ("Вельветовая кепка в ретро-стиле", "Кепки", 52, 80, "Универсальный"),
        ("Кепка с вышивкой в стиле уличной моды", "Кепки", 49, 76, "Универсальный"),
    ]
    for idx_c, (title, cat, gp, sp, sz) in enumerate(caps):
        p = cap_photos[idx_c % len(cap_photos)]
        items.append((title, cat, gp, sp, sz, _pack_imgs([p, p, p])))

    # Духи
    perfume_photos = [
        "https://images.unsplash.com/photo-1541643600914-78b084683601?w=700&q=80",
        "https://images.unsplash.com/photo-1594035910387-fea47794261f?w=700&q=80",
        "https://images.unsplash.com/photo-1523293182086-7651a899d37f?w=700&q=80",
    ]
    perfumes = [
        ("Духи свежие цитрусовые 50 мл", "Духи", 75, 115, "50 мл"),
        ("Духи древесно-пряные стойкие 100 мл", "Духи", 95, 145, "100 мл"),
        ("Духи цветочно-фруктовые нежные 50 мл", "Духи", 78, 120, "50 мл"),
        ("Духи восточные ваниль и амбра 50 мл", "Духи", 85, 130, "50 мл"),
        ("Набор мини-духов в дорогу (3x15 мл)", "Духи", 65, 100, "3x15 мл"),
        ("Парфюмированный спрей для тела и одежды 150 мл", "Духи", 55, 85, "150 мл"),
    ]
    for idx_p, (title, cat, gp, sp, sz) in enumerate(perfumes):
        p = perfume_photos[idx_p % len(perfume_photos)]
        items.append((title, cat, gp, sp, sz, _pack_imgs([p, p, p])))

    # Чехлы
    case_photos = [
        "https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=700&q=80",
        "https://images.unsplash.com/photo-1541877944-ac82a091518a?w=700&q=80",
        "https://images.unsplash.com/photo-1586953208448-b95a79798f07?w=700&q=80",
    ]
    cases = [
        ("Чехол силиконовый матовый soft-touch", "Чехлы", 30, 50, "iPhone / Android / Xiaomi"),
        ("Чехол противоударный с защитой камеры", "Чехлы", 40, 65, "iPhone / Android / Xiaomi"),
        ("Чехол с кольцом-держателем и подставкой", "Чехлы", 45, 70, "iPhone / Android / Xiaomi"),
        ("Прозрачный чехол с усиленными углами", "Чехлы", 28, 45, "iPhone / Android / Xiaomi"),
        ("Чехол с милым принтом в стиле PDD", "Чехлы", 35, 55, "iPhone / Android / Xiaomi"),
        ("Чехол под кожу классический тонкий", "Чехлы", 38, 60, "iPhone / Android / Xiaomi"),
    ]
    for idx_cs, (title, cat, gp, sp, sz) in enumerate(cases):
        p = case_photos[idx_cs % len(case_photos)]
        items.append((title, cat, gp, sp, sz, _pack_imgs([p, p, p])))

    return items


def init_db():
    db.create_all()
    if Product.query.count() == 0:
        raw_items = build_pdd_catalog()
        all_products = []
        for idx, (title, cat, g_price, s_price, sizes, imgs) in enumerate(raw_items):
            all_products.append(Product(
                title=title,
                category=cat,
                group_price=g_price,
                solo_price=s_price,
                sizes=sizes,
                description="Прямые поставки с Pinduoduo. Проверка перед отправкой! Доставка 15–25 дней. Предоплата 50%, остаток 50% при получении.",
                sold_count=150 + idx * 17,
                images=imgs,
                badge="Хит PDD" if idx % 2 == 0 else "Новинка"
            ))

        db.session.add_all(all_products)
        db.session.commit()

        sample_reviews = [
            Review(product_id=1, author="Мадина", rating=5, comment="Футболка приятная к телу, ткань хорошая за свою цену!", date_str="Сегодня"),
            Review(product_id=101, author="Рустам", rating=5, comment="Кроссовки лёгкие и удобные, размер подошёл точно.", date_str="Вчера"),
            Review(product_id=201, author="Нигора", rating=5, comment="Резинки классные, хорошо держат волосы и не тянут.", date_str="2 дня назад"),
        ]
        db.session.add_all(sample_reviews)
        db.session.commit()


with app.app_context():
    init_db()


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
        'Футболки',
        'Мужские кроссовки',
        'Женские кроссовки',
        'Детская обувь',
        'Обувь',
        'Резинки',
        'Наушники',
        'Куртки',
        'Свитеры',
        'Кепки',
        'Духи',
        'Чехлы',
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

    flash(
        f'Заказ №{new_order.id} и чек успешно приняты! Товар: «{product.title}» (Размер: {selected_size}). Ожидайте подтверждения от @ddavlatovvv!',
        'success'
    )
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
    img1 = request.form.get('image_url') or "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=700&q=80"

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
    app.run(debug=True, host='0.0.0.0', port=5000)
# Чехлы на разные модели телефонов
    case_photos = [
        "https://images.unsplash.com/photo-1601784551446-20c9e07cdbdb?w=700&q=80",
        "https://images.unsplash.com/photo-1541877944-ac82a091518a?w=700&q=80",
        "https://images.unsplash.com/photo-1586953208448-b95a79798f07?w=700&q=80",
        "https://images.unsplash.com/photo-1512054502232-10a0a035d672?w=700&q=80",
        "https://images.unsplash.com/photo-1556656793-08538906a9f8?w=700&q=80",
        "https://images.unsplash.com/photo-1592899677977-9c10ca588bbd?w=700&q=80",
    ]
    phone_models = [
        ("iPhone 11 / 12 / 13 / 14 / 15 / 16 Pro Max", "iPhone 11, iPhone 12, iPhone 13, iPhone 14, iPhone 15, iPhone 16 Pro Max"),
        ("Samsung Galaxy S22 / S23 / S24 / A54 / A55", "Galaxy S22, Galaxy S23, Galaxy S24, Galaxy A54, Galaxy A55"),
        ("Xiaomi / Redmi Note 12 / Note 13 / Poco X6", "Redmi Note 12, Redmi Note 13, Poco X6, Poco F6"),
        ("Realme 11 / 12 / C55 / GT", "Realme 11, Realme 12, Realme C55, Realme GT"),
        ("Huawei / Honor X7 / X8 / X9 / 90 / 200", "Honor X7b, Honor X8b, Honor X9b, Honor 200, Huawei Nova"),
        ("Tecno Spark / Camon / Infinix Hot / Note", "Tecno Spark 20, Tecno Camon 30, Infinix Hot 40, Infinix Note 40"),
    ]
    case_types = [
        ("Чехол силиконовый soft-touch", 30, 50),
        ("Чехол противоударный с защитой камеры", 40, 65),
        ("Чехол с кольцом-держателем", 45, 70),
        ("Прозрачный чехол с усиленными углами", 28, 45),
        ("Чехол матовый полупрозрачный", 35, 55),
        ("Чехол с принтом в стиле PDD", 36, 58),
    ]

    cs_idx = 0
    for model_label, model_sizes in phone_models:
        for c_name, gp, sp in case_types:
            cs_idx += 1
            p1 = case_photos[cs_idx % len(case_photos)]
            p2 = case_photos[(cs_idx + 2) % len(case_photos)]
            p3 = case_photos[(cs_idx + 4) % len(case_photos)]
            items.append((
                f"{c_name} на {model_label}",
                "Чехлы",
                gp,
                sp,
                model_sizes,
                _pack_imgs([p1, p2, p3]),
            ))