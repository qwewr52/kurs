import sys
import sqlite3
import hashlib
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
    QMessageBox, QGridLayout, QScrollArea, QListWidget, QListWidgetItem, QFormLayout, QTabWidget
)
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtCore import Qt, QSize

# Инициализация базы данных
def initialize_database():
    conn = sqlite3.connect('marketplace.db')
    cursor = conn.cursor()
    
    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            registration_date TEXT NOT NULL,
            role_id INTEGER,
            FOREIGN KEY (role_id) REFERENCES Roles(id)
        )
    ''')
    
    # Таблица ролей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
     
    # Таблица товаров
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image TEXT DEFAULT '',
            available INTEGER DEFAULT 1
        )
    ''')
    
    # Таблица изображений товаров (может хранить до 3-х фото, например)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Product_images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            image_path TEXT NOT NULL,
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
    ''')
    
    # Таблица заказов (без поля product_ids)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_address TEXT NOT NULL,
            total_price REAL NOT NULL,
            order_date TEXT NOT NULL,
            user_id INTEGER,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    # Таблица товаров в заказах
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER DEFAULT 1,
            FOREIGN KEY(order_id) REFERENCES orders(id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
    ''')
    conn.commit()
    conn.close()

# Функция для проверки наличия роли у пользователя
def has_role(user_id, role_name):
    try:
        conn = sqlite3.connect('marketplace.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT Roles.name 
            FROM Users 
            JOIN Roles ON Users.role_id = Roles.id 
            WHERE Users.id = ?
        ''', (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result and result[0].lower() == role_name.lower()  # Сравнение без учета регистра
    except sqlite3.Error as e:
        print(f"Ошибка базы данных: {e}")
        return False

# Хэширование пароля
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Заполнение базы данных начальными данными
def populate_database():
    conn = sqlite3.connect('marketplace.db')
    cursor = conn.cursor()

    # 1. Добавляем базовые роли ПЕРВЫМИ
    roles = [('admin',), ('editor',), ('client',)]
    cursor.executemany('INSERT OR IGNORE INTO Roles (name) VALUES (?)', roles)

    # 2. Создаем администратора (только одна запись)
    admin_password = hash_password('admin123')
    cursor.execute('''
        INSERT OR IGNORE INTO Users 
        (username, password_hash, email, registration_date, role_id)
        VALUES (?, ?, ?, ?, 
            (SELECT id FROM Roles WHERE name = 'admin')
        )
    ''', (
        'admin',
        admin_password,
        'admin@example.com',
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))


    # 4. Добавляем тестовые товары, если их ещё нет
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        # Для каждого товара добавляем пустую строку для image, если не указано
        products = [
            ("Футболка", "Яркая футболка с логотипом", 15.99, "", 1),
            ("Джинсы", "Классические синие джинсы", 49.99, "", 1),
            ("Куртка", "Тёплая зимняя куртка", 99.99, "", 1),
            ("Шорты", "Лёгкие летние шорты", 24.99, "", 1),
            ("Свитер", "Мягкий и уютный свитер", 39.99, "", 1),
            ("Рубашка", "Классическая рубашка", 29.99, "", 1),
            ("Юбка", "Элегантная юбка", 34.99, "", 1),
            ("Брюки", "Стильные брюки", 44.99, "", 1)
        ]
        cursor.executemany('''
            INSERT INTO Products 
            (name, description, price, image, available)
            VALUES (?, ?, ?, ?, ?)
        ''', products)

        # Добавляем изображения для товаров
        images = [
            # Футболка (id=1) - 3 изображения
            (1, r"D:\WinData\Sasha\python\tshirt.jpg"),
            (1, r"D:\WinData\Sasha\python\tshirt2.jpg"),
            (1, r"D:\WinData\Sasha\python\tshirt3.jpg"),
                
            # Джинсы (id=2) - 2 изображения
            (2, r"D:\WinData\Sasha\python\jeans.jpg"),
            (2, r"D:\WinData\Sasha\python\jeans2.jpg"),
                
            # Куртка (id=3) - 1 изображение
            (3, r"D:\WinData\Sasha\python\jacket.jpg"),
                
            # Шорты (id=4) - 1 изображение
            (4, r"D:\WinData\Sasha\python\shorts.jpg"),
                
            # Свитер (id=5) - 1 изображение
            (5, r"D:\WinData\Sasha\python\sweater.jpg"),
                
            # Рубашка (id=6) - 1 изображение
            (6, r"D:\WinData\Sasha\python\shirt.jpg"),
                
            # Юбка (id=7) - 1 изображение
            (7, r"D:\WinData\Sasha\python\skirt.jpg"),
                
            # Брюки (id=8) - 1 изображение
            (8, r"D:\WinData\Sasha\python\pants.jpg")
        ]
        cursor.executemany('''
            INSERT INTO Product_images (product_id, image_path)
            VALUES (?, ?)
        ''', images)

    conn.commit()
    conn.close()

# Окно регистрации
class RegistrationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Регистрация")
        self.setFixedSize(300, 250)
        
        layout = QVBoxLayout()
        
        self.username_input = QLineEdit(placeholderText="Логин")
        self.password_input = QLineEdit(placeholderText="Пароль", echoMode=QLineEdit.EchoMode.Password)
        self.confirm_password_input = QLineEdit(placeholderText="Подтвердите пароль", echoMode=QLineEdit.EchoMode.Password)
        self.email_input = QLineEdit(placeholderText="Email")
        
        self.register_btn = QPushButton("Зарегистрироваться")
        self.register_btn.clicked.connect(self.register_user)
        
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addWidget(self.confirm_password_input)
        layout.addWidget(self.email_input)
        layout.addWidget(self.register_btn)
        
        self.setLayout(layout)

    def register_user(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        confirm_password = self.confirm_password_input.text().strip()
        email = self.email_input.text().strip()

        if not all([username, password, confirm_password, email]):
            QMessageBox.warning(self, "Ошибка", "Все поля обязательны для заполнения")
            return

        if password != confirm_password:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают")
            return

        if len(password) < 6:
            QMessageBox.warning(self, "Ошибка", "Пароль должен содержать минимум 6 символов")
            return

        password_hash = hash_password(password)
        registration_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()
            cursor.execute('''
            INSERT INTO Users 
            (username, password_hash, email, registration_date, role_id)
            VALUES (?, ?, ?, ?, 
                (SELECT id FROM Roles WHERE name = 'client')
            )
            ''', (username, password_hash, email, registration_date))
            conn.commit()
            QMessageBox.information(self, "Успех", "Регистрация прошла успешно!")
            self.accept()
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Ошибка", "Пользователь с таким логином или email уже существует")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {str(e)}")
        finally:
            conn.close()

# Окно авторизации
class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Авторизация")
        self.setFixedSize(300, 200)
        
        layout = QVBoxLayout()
        
        self.username_input = QLineEdit(placeholderText="Логин")
        self.password_input = QLineEdit(placeholderText="Пароль", echoMode=QLineEdit.EchoMode.Password)
        
        self.login_btn = QPushButton("Войти")
        self.login_btn.clicked.connect(self.authenticate)
        
        self.register_btn = QPushButton("Регистрация")
        self.register_btn.clicked.connect(self.open_registration)
        
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addWidget(self.login_btn)
        layout.addWidget(self.register_btn)
        
        self.setLayout(layout)
        self.current_user = None

    def authenticate(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль")
            return

        password_hash = hash_password(password)

        try:
            conn = sqlite3.connect('marketplace.db')  # Добавлено соединение
            cursor = conn.cursor()  # Создан курсор
            cursor.execute('''
                SELECT id, username, role_id FROM Users 
                WHERE username = ? AND password_hash = ?
            ''', (username, password_hash))
            
            user = cursor.fetchone()
            if user:
                self.current_user = {
                    'id': user[0], 
                    'username': user[1],
                    'role_id': user[2]  # Сохраняем role_id
                }
                self.accept()
            else:
                QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {str(e)}")
        finally:
            conn.close()

    def open_registration(self):
        registration_dialog = RegistrationDialog(self)
        if registration_dialog.exec() == QDialog.DialogCode.Accepted:
            QMessageBox.information(self, "Успех", "Теперь вы можете войти, используя свои данные")

# Страница товара
class ProductPage(QDialog):
    def __init__(self, product, parent=None):
        super().__init__(parent)
        self.setWindowTitle(product['name'])
        self.setGeometry(200, 200, 600, 400)
        self.product = product

        main_layout = QVBoxLayout()
        self.tab_widget = QTabWidget()

        # Добавляем только существующие изображения
        images = [product['image'], product.get('image2'), product.get('image3')]
        for idx, path in enumerate(filter(None, images), 1):
            tab = QWidget()
            tab_layout = QVBoxLayout()
            image_label = QLabel()
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                image_label.setPixmap(pixmap)
            else:
                image_label.setText("Изображение не найдено")
            image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            tab_layout.addWidget(image_label)
            tab.setLayout(tab_layout)
            self.tab_widget.addTab(tab, f"Фото {idx}")

        main_layout.addWidget(self.tab_widget)

        # Описание
        description_label = QLabel(product['description'])
        description_label.setWordWrap(True)
        main_layout.addWidget(description_label)

        # Цена
        price_label = QLabel(f"Цена: ${product['price']:.2f}")
        main_layout.addWidget(price_label)

        self.setLayout(main_layout)

# Диалог оформления заказа
class CheckoutDialog(QDialog):
    def __init__(self, cart, total_price, user_id, parent=None):
        super().__init__(parent)
        self.cart = cart
        self.total_price = total_price
        self.user_id = user_id
        self.setWindowTitle("Оформление заказа")
        self.setGeometry(300, 300, 400, 300)

        main_layout = QVBoxLayout()

        # Поля для ввода имени и адреса
        self.name_label = QLabel("Имя:")
        self.name_input = QLineEdit()
        self.address_label = QLabel("Адрес:")
        self.address_input = QLineEdit()

        main_layout.addWidget(self.name_label)
        main_layout.addWidget(self.name_input)
        main_layout.addWidget(self.address_label)
        main_layout.addWidget(self.address_input)

        # Отображение общей суммы
        self.total_label = QLabel(f"Итого к оплате: ${self.total_price:.2f}")
        main_layout.addWidget(self.total_label)

        # Кнопки "Оформить заказ" и "Отмена"
        self.order_button = QPushButton("Оформить заказ")
        self.cancel_button = QPushButton("Отмена")
        self.order_button.clicked.connect(self.accept_order)
        self.cancel_button.clicked.connect(self.reject)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.order_button)
        button_layout.addWidget(self.cancel_button)

        main_layout.addLayout(button_layout)
        self.setLayout(main_layout)

    def accept_order(self):
        name = self.name_input.text().strip()
        address = self.address_input.text().strip()

        if not name or not address:
            QMessageBox.warning(self, "Ошибка", "Пожалуйста, заполните все поля.")
            return

        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()

            order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Вставляем заказ без product_ids
            cursor.execute('''
                INSERT INTO Orders (customer_name, customer_address, total_price, order_date, user_id)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, address, self.total_price, order_date, self.user_id))
            order_id = cursor.lastrowid

            # Для каждого товара из корзины вставляем запись в order_items
            for product in self.cart:
                cursor.execute('''
                    INSERT INTO Order_items (order_id, product_id, quantity)
                    VALUES (?, ?, ?)
                ''', (order_id, product['id'], 1))
                # Обновляем доступность товара
                cursor.execute("UPDATE products SET available = 0 WHERE id = ?", (product['id'],))

            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при оформлении заказа: {e}")
            return

        message = f"Заказ оформлен на имя: {name}\nАдрес доставки: {address}\nИтого: ${self.total_price:.2f}"
        QMessageBox.information(self, "Заказ принят", message)
        self.accept()

# Главное окно приложения
class MarketplaceWindow(QWidget):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user

        self.setWindowTitle("Маркетплейс одежды")
        self.setGeometry(100, 100, 800, 600)

        self.main_layout = QVBoxLayout(self)

        # Корзина
        self.cart = []
        self.cart_list_widget = QListWidget()
        self.total_price_label = QLabel("Итого: $0.00")
        self.cart_widget = QWidget()

        # Кнопка для сворачивания/разворачивания корзины
        self.toggle_cart_button = QPushButton()
        self.toggle_cart_button.setIcon(QIcon("cart_icon.png"))
        self.toggle_cart_button.setIconSize(QSize(32, 32))
        self.toggle_cart_button.setFixedSize(36, 36)
        self.toggle_cart_button.clicked.connect(self.toggle_cart)
        self.is_cart_visible = True
        self.toggle_cart_button.setToolTip("Свернуть/развернуть корзину")

        # Кнопка "Оформить заказ"
        self.checkout_button = QPushButton("Оформить заказ")
        self.checkout_button.clicked.connect(self.open_checkout_dialog)

        # Scroll Area для размещения товаров
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area_widget_contents = QWidget()
        self.grid_layout = QGridLayout(self.scroll_area_widget_contents)

        # Layout для корзины
        self.cart_layout = QVBoxLayout()
        cart_label = QLabel("Корзина:")
        self.cart_layout.addWidget(cart_label)
        self.cart_layout.addWidget(self.cart_list_widget)

        # Кнопка "Удалить из корзины"
        self.remove_from_cart_button = QPushButton("Удалить из корзины")
        self.remove_from_cart_button.clicked.connect(self.remove_selected_from_cart)
        self.cart_layout.addWidget(self.remove_from_cart_button)

        self.cart_layout.addWidget(self.total_price_label)
        self.cart_layout.addWidget(self.checkout_button)

        self.cart_widget.setLayout(self.cart_layout)

        # Загрузка товаров из базы данных
        self.load_products_from_database()

        # Добавляем grid layout в Scroll Area
        self.scroll_area.setWidget(self.scroll_area_widget_contents)

        # Layout для основного содержимого: товары и корзина
        main_content_layout = QHBoxLayout()
        main_content_layout.addWidget(self.scroll_area, 3)
        main_content_layout.addWidget(self.cart_widget, 1)

        # Layout для кнопки сворачивания корзины в правом нижнем углу
        bottom_right_layout = QHBoxLayout()
        bottom_right_layout.addStretch()
        bottom_right_layout.addWidget(self.toggle_cart_button)

        self.main_layout.addLayout(main_content_layout)
        self.main_layout.addLayout(bottom_right_layout)

        self.setLayout(self.main_layout)

        # Админ-панель
        self.admin_panel_button = QPushButton("Админ-панель")
        self.admin_panel_button.clicked.connect(self.open_admin_panel)
        self.admin_panel_button.setVisible(
            has_role(current_user['id'], 'admin') or 
            has_role(current_user['id'], 'editor')
        )
        self.main_layout.addWidget(self.admin_panel_button)

        self.products_data = []
        self.load_products_from_database()

        if has_role(current_user['id'], 'editor'):
            self.setWindowTitle(f"Маркетплейс | Редактор: {current_user['username']}")

    def open_admin_panel(self):
        if has_role(self.current_user['id'], 'admin') or has_role(self.current_user['id'], 'editor'):
            admin_panel = AdminPanel(self.current_user['id'], self)
            admin_panel.exec()
        else:
            QMessageBox.warning(self, "Ошибка", "Недостаточно прав!")

    def load_products_from_database(self):
        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()
            # Загружаем товары, где available = 1
            cursor.execute("SELECT id, name, description, price, image, available FROM products WHERE available = 1")
            self.products_data = []
            for row in cursor.fetchall():
                product = {
                    'id': row[0],
                    'name': row[1],
                    'description': row[2],
                    'price': row[3],
                    'available': row[5]
                }
                # Получаем до 3 изображений из product_images
                cursor.execute("SELECT image_path FROM Product_images WHERE product_id = ? ORDER BY id LIMIT 3", (row[0],))
                images = cursor.fetchall()
                if images:
                    product['image'] = images[0][0]
                    product['image2'] = images[1][0] if len(images) > 1 else None
                    product['image3'] = images[2][0] if len(images) > 2 else None
                else:
                    product['image'] = ''
                    product['image2'] = None
                    product['image3'] = None

                self.products_data.append(product)
            conn.close()
            self.create_product_widgets()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при загрузке товаров: {e}")

    def create_product_widgets(self):
        """Создаем виджеты для карточек товаров."""
        for i in reversed(range(self.grid_layout.count())):
            widget = self.grid_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        row, col = 0, 0
        for product in self.products_data:
            product_widget = self.create_product_widget(product)
            self.grid_layout.addWidget(product_widget, row, col)
            col += 1
            if col > 2:
                col = 0
                row += 1

    def create_product_widget(self, product):
        """Создает виджет для отображения товара."""
        widget = QWidget()
        layout = QVBoxLayout()

        # Кнопка с изображением товара
        image_button = QPushButton()
        pixmap = QPixmap(product["image"])
        if not pixmap.isNull():
            pixmap = pixmap.scaled(150, 150, Qt.AspectRatioMode.KeepAspectRatio)
            image_button.setIcon(QIcon(pixmap))
            image_button.setIconSize(QSize(150, 150))
        image_button.clicked.connect(lambda _, p=product: self.open_product_page(p))
        image_button.setStyleSheet("QPushButton { border: none; }")
        
        # Информация о товаре
        name_label = QLabel(product["name"])
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        price_label = QLabel(f"${product['price']:.2f}")
        price_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Кнопка добавления в корзину
        add_to_cart_btn = QPushButton("В корзину")
        add_to_cart_btn.clicked.connect(lambda _, p=product: self.add_to_cart(p))

        layout.addWidget(image_button)
        layout.addWidget(name_label)
        layout.addWidget(price_label)
        layout.addWidget(add_to_cart_btn)
        widget.setLayout(layout)
        return widget

    def open_product_page(self, product):
        """Открывает страницу товара."""
        dialog = ProductPage(product, self)
        dialog.exec()

    def add_to_cart(self, product):
        """Добавляет товар в корзину."""
        self.cart.append(product)
        self.update_cart_display()

    def update_cart_display(self):
        """Обновляет отображение корзины."""
        self.cart_list_widget.clear()
        total = 0.0
        for item in self.cart:
            self.cart_list_widget.addItem(f"{item['name']} - ${item['price']:.2f}")
            total += item['price']
        self.total_price_label.setText(f"Итого: ${total:.2f}")

    def toggle_cart(self):
        """Сворачивает/разворачивает корзину."""
        self.is_cart_visible = not self.is_cart_visible
        self.cart_widget.setVisible(self.is_cart_visible)

    def remove_selected_from_cart(self):
        """Удаляет выбранный товар из корзины."""
        selected = self.cart_list_widget.currentRow()
        if selected >= 0:
            del self.cart[selected]
            self.update_cart_display()

    def open_checkout_dialog(self):
        """Открывает диалог оформления заказа."""
        if not self.cart:
            QMessageBox.warning(self, "Ошибка", "Корзина пуста!")
            return
        total = sum(item['price'] for item in self.cart)
        dialog = CheckoutDialog(self.cart, total, self.current_user['id'], self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.cart.clear()
            self.update_cart_display()
            self.load_products_from_database()

# Админ-панель
class AdminPanel(QDialog):
    def __init__(self, user_id, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.setWindowTitle("Админ-панель")
        self.setGeometry(100, 100, 600, 400)
        
        layout = QVBoxLayout()
        
        # Кнопки управления
        self.manage_products_btn = QPushButton("Управление товарами")
        self.manage_products_btn.clicked.connect(self.manage_products)
        
        self.manage_orders_btn = QPushButton("Управление заказами")
        self.manage_orders_btn.clicked.connect(self.manage_orders)
        
        self.manage_roles_btn = QPushButton("Управление ролями")
        self.manage_roles_btn.clicked.connect(self.manage_roles)
        
        layout.addWidget(self.manage_products_btn)
        layout.addWidget(self.manage_orders_btn)
        layout.addWidget(self.manage_roles_btn)
        
        self.setLayout(layout)

        if not has_role(user_id, 'admin'):
            self.manage_roles_btn.setVisible(False)
            self.manage_roles_btn.setEnabled(False)

    def manage_products(self):
        """Открывает управление товарами."""
        dialog = ManageProductsDialog(self)
        dialog.exec()

    def manage_orders(self):
        """Открывает управление заказами."""
        dialog = ManageOrdersDialog(self)
        dialog.exec()

    def manage_roles(self):
        """Открывает управление ролями."""
        dialog = ManageRolesDialog(self)
        dialog.exec()

class ManageRolesDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Управление ролями")
        self.setGeometry(100, 100, 400, 300)
        
        layout = QVBoxLayout()
        self.users_list = QListWidget()
        self.roles_list = QListWidget()
        self.load_data()
        
        btn_layout = QHBoxLayout()
        self.assign_btn = QPushButton("Назначить роль")
        self.assign_btn.clicked.connect(self.assign_role)
        
        layout.addWidget(QLabel("Пользователи:"))
        layout.addWidget(self.users_list)
        layout.addWidget(QLabel("Роли:"))
        layout.addWidget(self.roles_list)
        btn_layout.addWidget(self.assign_btn)
        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def load_data(self):
        """Загрузка пользователей и ролей"""
        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()
            
            # Загрузка пользователей
            cursor.execute("SELECT id, username FROM Users")
            self.users_list.clear()
            for user in cursor.fetchall():
                item = QListWidgetItem(f"{user[0]}: {user[1]}")
                item.setData(Qt.ItemDataRole.UserRole, user[0])
                self.users_list.addItem(item)
            
            # Загрузка ролей
            cursor.execute("SELECT id, name FROM Roles")
            self.roles_list.clear()
            for role in cursor.fetchall():
                item = QListWidgetItem(f"{role[0]}: {role[1]}")
                item.setData(Qt.ItemDataRole.UserRole, role[0])
                self.roles_list.addItem(item)
                
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")

    def assign_role(self):
        """Назначение выбранной роли пользователю"""
        selected_user = self.users_list.currentItem()
        selected_role = self.roles_list.currentItem()
        
        if not selected_user or not selected_role:
            QMessageBox.warning(self, "Ошибка", "Выберите пользователя и роль")
            return

        user_id = selected_user.data(Qt.ItemDataRole.UserRole)
        role_id = selected_role.data(Qt.ItemDataRole.UserRole)

        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE Users 
                SET role_id = ? 
                WHERE id = ?
            ''', (role_id, user_id))
            conn.commit()
            QMessageBox.information(self, "Успех", "Роль назначена!")
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")
        finally:
            conn.close()

# Управление товарами
class ManageProductsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Управление товарами")
        self.setGeometry(100, 100, 600, 400)
        
        layout = QVBoxLayout()
        self.products_list = QListWidget()
        self.load_products()
        
        # Кнопки управления
        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton("Добавить")
        self.edit_btn = QPushButton("Редактировать")
        self.delete_btn = QPushButton("Удалить")
        
        self.add_btn.clicked.connect(self.add_product)
        self.edit_btn.clicked.connect(self.edit_product)
        self.delete_btn.clicked.connect(self.delete_product)
        
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        
        layout.addWidget(self.products_list)
        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def load_products(self):
        """Загружает список товаров."""
        self.products_list.clear()
        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Products")
            for product in cursor.fetchall():
                item = QListWidgetItem(f"{product[0]}: {product[1]}")
                item.setData(Qt.ItemDataRole.UserRole, product[0])
                self.products_list.addItem(item)
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")

    def add_product(self):
        """Добавляет новый товар."""
        dialog = ProductEditorDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_products()

    def edit_product(self):
        """Редактирует существующий товар."""
        selected = self.products_list.currentItem()
        if selected:
            product_id = selected.data(Qt.ItemDataRole.UserRole)
            dialog = ProductEditorDialog(self, product_id)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.load_products()

    def delete_product(self):
        """Удаляет выбранный товар."""
        selected = self.products_list.currentItem()
        if selected:
            product_id = selected.data(Qt.ItemDataRole.UserRole)
            try:
                conn = sqlite3.connect('marketplace.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Products WHERE id = ?", (product_id,))
                conn.commit()
                conn.close()
                self.load_products()
            except sqlite3.Error as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")

# Редактор товаров
class ProductEditorDialog(QDialog):
    def __init__(self, parent=None, product_id=None):
        super().__init__(parent)
        self.product_id = product_id
        self.setWindowTitle("Добавить товар" if not product_id else "Редактировать товар")
        self.setGeometry(200, 200, 400, 300)
        
        layout = QVBoxLayout()
        
        self.name_input = QLineEdit()
        self.description_input = QLineEdit()
        self.price_input = QLineEdit()
        self.image_input = QLineEdit()
        
        form_layout = QFormLayout()
        form_layout.addRow("Название:", self.name_input)
        form_layout.addRow("Описание:", self.description_input)
        form_layout.addRow("Цена:", self.price_input)
        form_layout.addRow("Изображение:", self.image_input)
        
        self.save_btn = QPushButton("Сохранить")
        self.save_btn.clicked.connect(self.save_product)
        
        layout.addLayout(form_layout)
        layout.addWidget(self.save_btn)
        self.setLayout(layout)
        
        if product_id:
            self.load_product_data()

    def load_product_data(self):
        """Загружает данные товара для редактирования."""
        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()
            cursor.execute("SELECT name, description, price, image FROM Products WHERE id = ?", (self.product_id,))
            product = cursor.fetchone()
            if product:
                self.name_input.setText(product[0])
                self.description_input.setText(product[1])
                self.price_input.setText(str(product[2]))
                self.image_input.setText(product[3])
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")

    def save_product(self):
        """Сохраняет изменения товара."""
        name = self.name_input.text().strip()
        description = self.description_input.text().strip()
        price = self.price_input.text().strip()
        image = self.image_input.text().strip()
        
        if not all([name, description, price]):
            QMessageBox.warning(self, "Ошибка", "Заполните обязательные поля!")
            return
        
        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()
            if self.product_id:
                cursor.execute('''UPDATE Products SET 
                    name = ?, description = ?, price = ?, image = ?
                    WHERE id = ?''',
                    (name, description, float(price), image, self.product_id))
            else:
                cursor.execute('''INSERT INTO products 
                    (name, description, price, image, available) 
                    VALUES (?, ?, ?, ?, 1)''',
                    (name, description, float(price), image))
            conn.commit()
            conn.close()
            self.accept()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")

# Управление заказами
class ManageOrdersDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Управление заказами")
        self.setGeometry(100, 100, 800, 600)
        
        layout = QVBoxLayout()
        self.orders_list = QListWidget()
        self.load_orders()
        
        self.view_btn = QPushButton("Просмотреть детали")
        self.view_btn.clicked.connect(self.view_order_details)
        
        layout.addWidget(self.orders_list)
        layout.addWidget(self.view_btn)
        self.setLayout(layout)

    def load_orders(self):
        """Загружает список заказов."""
        self.orders_list.clear()
        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()
            cursor.execute("SELECT id, customer_name, total_price, order_date FROM Orders")
            for order in cursor.fetchall():
                item = QListWidgetItem(
                    f"Заказ #{order[0]} - {order[1]} - ${order[2]:.2f} - {order[3]}"
                )
                item.setData(Qt.ItemDataRole.UserRole, order[0])
                self.orders_list.addItem(item)
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")

    def view_order_details(self):
        """Показывает детали заказа."""
        selected = self.orders_list.currentItem()
        if selected:
            order_id = selected.data(Qt.ItemDataRole.UserRole)
            dialog = OrderDetailsDialog(order_id, self)
            dialog.exec()

# Детали заказа
class OrderDetailsDialog(QDialog):
    def __init__(self, order_id, parent=None):
        super().__init__(parent)
        self.order_id = order_id
        self.setWindowTitle(f"Детали заказа #{order_id}")
        self.setGeometry(200, 200, 400, 300)
        
        layout = QVBoxLayout()
        try:
            conn = sqlite3.connect('marketplace.db')
            cursor = conn.cursor()
            cursor.execute('''
                SELECT customer_name, customer_address, total_price, order_date
                FROM Orders WHERE id = ?
            ''', (order_id,))
            order = cursor.fetchone()
            details = ""
            if order:
                details = (
                    f"Имя: {order[0]}\n"
                    f"Адрес: {order[1]}\n"
                    f"Сумма: ${order[2]:.2f}\n"
                    f"Дата: {order[3]}\n"
                    f"Товары: "
                )
                # Получаем товары заказа
                cursor.execute("SELECT product_id, quantity FROM order_items WHERE order_id = ?", (order_id,))
                items = cursor.fetchall()
                product_details = []
                for item in items:
                    product_id, quantity = item
                    cursor.execute("SELECT name FROM Products WHERE id = ?", (product_id,))
                    product = cursor.fetchone()
                    if product:
                        product_details.append(f"{product[0]} x{quantity}")
                details += ", ".join(product_details)
                label = QLabel(details)
                label.setWordWrap(True)
                layout.addWidget(label)
            conn.close()
        except sqlite3.Error as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")
        
        self.setLayout(layout)

if __name__ == "__main__":
    initialize_database()
    populate_database()
    
    app = QApplication(sys.argv)
    
    login_dialog = LoginDialog()
    if login_dialog.exec() == QDialog.DialogCode.Accepted:
        main_window = MarketplaceWindow(login_dialog.current_user)
        main_window.show()
        sys.exit(app.exec())
    else:
        sys.exit()
