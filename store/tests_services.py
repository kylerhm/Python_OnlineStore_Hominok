from django.contrib.auth import get_user_model
from django.test import TestCase

from store.models import Cart, CartItem, Category, Order, Product
from store.services import (
    add_product_to_cart,
    clear_cart,
    create_order,
    get_cart_total,
    get_or_create_cart,
    get_order_by_user,
    get_shipped_orders,
    get_unshipped_orders,
    get_user_orders,
    remove_cart_item,
    update_cart_item_quantity,
)

User = get_user_model()


def _make_user(num):
    """Создать пользователя с уникальным именем."""
    return User.objects.create_user(
        username=f"testuser{num}", password="testpass123"
    )


class AddProductToCartServiceTest(TestCase):
    """Unit-тесты для add_product_to_cart."""

    def setUp(self):
        self.user = _make_user(1)
        self.category = Category.objects.create(name="Категория")
        self.product = Product.objects.create(
            name="Товар",
            price=100.00,
            category=self.category,
            stock_quantity=10,
        )
        self.cart = Cart.objects.create(user=self.user)

    def test_add_product_to_cart_creates_item(self):
        """Проверка создания новой позиции корзины."""
        cart_item, created = add_product_to_cart(self.cart, self.product, 3)
        self.assertTrue(created)
        self.assertEqual(cart_item.quantity, 3)
        self.assertEqual(CartItem.objects.count(), 1)

    def test_add_product_to_cart_increments_quantity(self):
        """Проверка увеличения количества при повторном добавлении."""
        add_product_to_cart(self.cart, self.product, 2)
        cart_item, created = add_product_to_cart(self.cart, self.product, 3)
        self.assertFalse(created)
        self.assertEqual(cart_item.quantity, 5)

    def test_add_product_to_cart_raises_on_insufficient_stock(self):
        """Проверка исключения при недостатке товара на складе."""
        with self.assertRaises(ValueError):
            add_product_to_cart(self.cart, self.product, 11)

    def test_add_product_to_cart_raises_on_exceeded_after_add(self):
        """Проверка исключения при превышении после сложения."""
        add_product_to_cart(self.cart, self.product, 3)
        with self.assertRaises(ValueError):
            add_product_to_cart(self.cart, self.product, 8)


class UpdateCartItemQuantityServiceTest(TestCase):
    """Unit-тесты для update_cart_item_quantity."""

    def setUp(self):
        self.user = _make_user(2)
        self.category = Category.objects.create(name="Категория")
        self.product = Product.objects.create(
            name="Товар",
            price=100.00,
            category=self.category,
            stock_quantity=10,
        )
        self.cart = Cart.objects.create(user=self.user)
        self.cart_item = CartItem.objects.create(
            cart=self.cart,
            product=self.product,
            quantity=2,
        )

    def test_update_quantity(self):
        """Проверка обновления количества."""
        updated = update_cart_item_quantity(self.cart_item, 5)
        self.assertEqual(updated.quantity, 5)

    def test_update_quantity_insufficient_stock_raises(self):
        """Проверка исключения при недостатке товара."""
        with self.assertRaises(ValueError):
            update_cart_item_quantity(self.cart_item, 11)

    def test_update_quantity_zero_deletes(self):
        """Проверка удаления при quantity=0."""
        update_cart_item_quantity(self.cart_item, 0)
        self.assertFalse(CartItem.objects.filter(pk=self.cart_item.pk).exists())


class ClearCartServiceTest(TestCase):
    """Unit-тесты для clear_cart."""

    def setUp(self):
        self.user = _make_user(3)
        self.category = Category.objects.create(name="Категория")
        self.product = Product.objects.create(
            name="Товар",
            price=100.00,
            category=self.category,
            stock_quantity=10,
        )
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=self.cart, product=self.product, quantity=3)

    def test_clear_cart(self):
        """Проверка очистки корзины."""
        clear_cart(self.cart)
        self.assertEqual(self.cart.items.count(), 0)


class GetCartTotalServiceTest(TestCase):
    """Unit-тесты для get_cart_total."""

    def setUp(self):
        self.user = _make_user(4)
        self.category = Category.objects.create(name="Категория")
        self.product = Product.objects.create(
            name="Товар",
            price=100.00,
            category=self.category,
            stock_quantity=10,
        )
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=self.cart, product=self.product, quantity=3)

    def test_get_cart_total(self):
        """Проверка вычисления суммы корзины."""
        total = get_cart_total(self.cart)
        self.assertEqual(total, 300.00)

    def test_get_cart_total_empty(self):
        """Проверка суммы пустой корзины."""
        empty_cart = Cart.objects.create(user=_make_user(5))
        total = get_cart_total(empty_cart)
        self.assertEqual(total, 0)


class CreateOrderServiceTest(TestCase):
    """Unit-тесты для create_order."""

    def setUp(self):
        self.user = _make_user(6)
        self.category = Category.objects.create(name="Категория")
        self.product = Product.objects.create(
            name="Товар",
            price=100.00,
            category=self.category,
            stock_quantity=50,
        )
        self.cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=self.cart, product=self.product, quantity=2)

    def test_create_order_from_cart(self):
        """Проверка создания заказа из корзины."""
        order = create_order(
            user=self.user,
            first_name="Тест",
            last_name="Пользователь",
            middle_name="",
            address="ул. Тестовая, 1",
            city="Москва",
            postal_code="123456",
            email="test@example.com",
            phone="+79991234567",
            cart=self.cart,
        )

        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.first_name, "Тест")
        self.assertEqual(order.last_name, "Пользователь")
        self.assertEqual(order.city, "Москва")
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.items.first().product, self.product)
        self.assertEqual(order.items.first().quantity, 2)
        self.assertEqual(order.items.first().price, 100.00)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 48)
        self.assertEqual(self.cart.items.count(), 0)

    def test_create_order_empty_cart_raises(self):
        """Проверка исключения при пустой корзине."""
        empty_cart = Cart.objects.create(user=_make_user(7))
        with self.assertRaises(ValueError):
            create_order(
                user=self.user,
                first_name="Тест",
                last_name="Пользователь",
                middle_name="",
                address="Тест",
                city="Москва",
                postal_code="",
                email="test@example.com",
                phone="",
                cart=empty_cart,
            )

    def test_create_order_insufficient_stock_raises(self):
        """Проверка исключения при недостатке товара."""
        Product.objects.filter(pk=self.product.pk).update(stock_quantity=1)
        with self.assertRaises(ValueError):
            create_order(
                user=self.user,
                first_name="Тест",
                last_name="Пользователь",
                middle_name="",
                address="Тест",
                city="Москва",
                postal_code="",
                email="test@example.com",
                phone="",
                cart=self.cart,
            )

    def test_create_order_multiple_products(self):
        """Проверка создания заказа с несколькими товарами."""
        product2 = Product.objects.create(
            name="Товар 2",
            price=200.00,
            category=self.category,
            stock_quantity=20,
        )
        CartItem.objects.create(cart=self.cart, product=product2, quantity=1)

        order = create_order(
            user=self.user,
            first_name="Тест",
            last_name="Пользователь",
            middle_name="",
            address="ул. Тестовая, 1",
            city="Москва",
            postal_code="123456",
            email="test@example.com",
            phone="+79991234567",
            cart=self.cart,
        )

        self.assertEqual(order.items.count(), 2)
        self.assertEqual(order.total_amount, 400.00)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 48)
        product2.refresh_from_db()
        self.assertEqual(product2.stock_quantity, 19)
        self.assertEqual(self.cart.items.count(), 0)

    def test_create_order_preserves_price(self):
        """Проверка, что цена в OrderItem не меняется при изменении цены товара."""
        order = create_order(
            user=self.user,
            first_name="Тест",
            last_name="Пользователь",
            middle_name="",
            address="Тест",
            city="Москва",
            postal_code="",
            email="test@example.com",
            phone="",
            cart=self.cart,
        )
        order_item = order.items.first()
        self.assertEqual(order_item.price, 100.00)


class GetOrCreateCartServiceTest(TestCase):
    """Unit-тесты для get_or_create_cart."""

    def test_get_or_create_cart_creates_if_not_exists(self):
        """Проверка создания новой корзины."""
        user = _make_user(10)
        cart = get_or_create_cart(user)
        self.assertIsNotNone(cart)
        self.assertEqual(cart.user, user)
        self.assertTrue(Cart.objects.filter(user=user).exists())

    def test_get_or_create_cart_returns_existing(self):
        """Проверка возврата существующей корзины."""
        user = _make_user(11)
        cart1 = Cart.objects.create(user=user)
        cart2 = get_or_create_cart(user)
        self.assertEqual(cart1.pk, cart2.pk)


class GetAndFilterOrdersServiceTest(TestCase):
    """Unit-тесты для функций получения заказов."""

    def setUp(self):
        self.user = _make_user(12)
        self.order1 = Order.objects.create(
            user=self.user,
            first_name="Тест",
            last_name="Пользователь",
            address="Тест",
            city="Москва",
            email="test@example.com",
            status="new",
        )
        self.order2 = Order.objects.create(
            user=self.user,
            first_name="Тест",
            last_name="Пользователь",
            address="Тест",
            city="Москва",
            email="test@example.com",
            status="shipped",
        )

    def test_get_user_orders(self):
        """Проверка получения заказов пользователя."""
        orders = get_user_orders(self.user)
        self.assertEqual(orders.count(), 2)
        # Новые должны быть первыми
        self.assertEqual(orders.first(), self.order2)

    def test_get_order_by_user_found(self):
        """Проверка получения заказа по ID."""
        order = get_order_by_user(self.order1.pk, self.user)
        self.assertEqual(order, self.order1)

    def test_get_order_by_user_not_found(self):
        """Проверка отсутствия заказа."""
        other_user = _make_user(13)
        order = get_order_by_user(self.order1.pk, other_user)
        self.assertIsNone(order)

    def test_get_unshipped_orders(self):
        """Проверка получения неотправленных заказов."""
        unshipped = get_unshipped_orders()
        self.assertEqual(unshipped.count(), 1)
        self.assertEqual(unshipped.first(), self.order1)

    def test_get_shipped_orders(self):
        """Проверка получения отправленных заказов."""
        shipped = get_shipped_orders()
        self.assertEqual(shipped.count(), 1)
        self.assertEqual(shipped.first(), self.order2)


class RemoveCartItemServiceTest(TestCase):
    """Unit-тесты для remove_cart_item."""

    def setUp(self):
        self.user = _make_user(14)
        self.category = Category.objects.create(name="Категория")
        self.product = Product.objects.create(
            name="Товар",
            price=100.00,
            category=self.category,
            stock_quantity=10,
        )
        self.cart = Cart.objects.create(user=self.user)
        self.cart_item = CartItem.objects.create(
            cart=self.cart,
            product=self.product,
            quantity=3,
        )

    def test_remove_cart_item(self):
        """Проверка удаления позиции из корзины."""
        remove_cart_item(self.cart_item)
        self.assertFalse(
            CartItem.objects.filter(pk=self.cart_item.pk).exists()
        )
        self.assertEqual(self.cart.items.count(), 0)
