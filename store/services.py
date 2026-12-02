"""Бизнес-логика интернет-магазина (без зависимости от request и форм)."""

from decimal import Decimal
from typing import Tuple

from django.db import transaction
from django.db.models import QuerySet

from store.models import Cart, CartItem, Order, OrderItem, Product


# ─── Корзина ────────────────────────────────────────────────────────────────


def get_or_create_cart(user) -> Cart:
    """Возвращает корзину пользователя (создаёт при необходимости)."""
    return Cart.objects.get_or_create(user=user)[0]


def add_product_to_cart(cart: Cart, product: Product, quantity: int) -> Tuple[CartItem, bool]:
    """
    Добавляет товар в корзину.

    Returns:
        (cart_item, created) — True если создана новая позиция, False если обновлена.

    Raises:
        ValueError: если недостаточно товара на складе.
    """
    if quantity < 1:
        raise ValueError("Количество должно быть больше 0")

    with transaction.atomic():
        product = Product.objects.select_for_update().get(pk=product.pk)

        if product.stock_quantity < quantity:
            raise ValueError(
                f"На складе доступно только {product.stock_quantity} шт."
            )

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
        )
        if created:
            cart_item.quantity = quantity
        else:
            cart_item.quantity += quantity

        # Повторная проверка после сложения
        if product.stock_quantity < cart_item.quantity:
            raise ValueError(
                f"На складе доступно только {product.stock_quantity} шт."
            )

        cart_item.save()
    return cart_item, created


def update_cart_item_quantity(cart_item: CartItem, quantity: int) -> CartItem | None:
    """
    Обновляет количество товара в позиции корзины.

    Returns:
        Обновлённый cart_item, или None если позиция удалена (quantity < 1).

    Raises:
        ValueError: если недостаточно товара на складе.
    """
    if quantity < 1:
        cart_item.delete()
        return None

    with transaction.atomic():
        product = Product.objects.select_for_update().get(pk=cart_item.product.pk)
        if product.stock_quantity < quantity:
            raise ValueError(
                f"На складе доступно только {product.stock_quantity} шт."
            )

        cart_item.quantity = quantity
        cart_item.save()
    return cart_item


def remove_cart_item(cart_item: CartItem):
    """Удаляет позицию из корзины."""
    cart_item.delete()


def clear_cart(cart: Cart):
    """Очищает корзину (удаляет все позиции)."""
    cart.items.all().delete()


def get_cart_total(cart: Cart) -> Decimal:
    """Возвращает общую сумму корзины."""
    return cart.get_total()


# ─── Заказы ─────────────────────────────────────────────────────────────────


@transaction.atomic
def create_order(user, first_name, last_name, middle_name, address, city, postal_code, email, phone, cart: Cart) -> Order:
    """
    Создаёт заказ из корзины пользователя.

    1. Проверяет что корзина не пуста и все товары есть на складе.
    2. Создаёт Order и OrderItem.
    3. Списывает остатки со склада.
    4. Очищает корзину.

    Returns:
        Созданный Order.

    Raises:
        ValueError: если корзина пуста или недостаточно товаров.
    """
    # Загружаем позиции с блокировкой товаров для защиты от гонок
    items = cart.items.select_related("product").all()

    if not items.exists():
        raise ValueError("Корзина пуста")

    # Блокировка строк товаров и проверка наличия
    products_to_lock = list(items.values_list("product", flat=True))
    locked_products = {
        p.pk: p
        for p in Product.objects.select_for_update().filter(pk__in=products_to_lock)
    }

    for item in items:
        product = locked_products[item.product.pk]
        if product.stock_quantity < item.quantity:
            raise ValueError(
                f"На складе недостаточно '{product.name}' "
                f"(доступно: {product.stock_quantity})"
            )

    # Создание заказа
    order = Order.objects.create(
        user=user,
        first_name=first_name,
        last_name=last_name,
        middle_name=middle_name,
        address=address,
        city=city,
        postal_code=postal_code,
        email=email,
        phone=phone,
        total_amount=get_cart_total(cart),
    )

    # Создание позиций заказа и списание остатков
    for item in items:
        product = locked_products[item.product.pk]
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=item.quantity,
            price=product.price,
        )
        product.stock_quantity -= item.quantity
        product.save()

    # Очистка корзины
    clear_cart(cart)

    return order


def get_user_orders(user) -> QuerySet:
    """Возвращает заказы пользователя, отсортированные по дате (новые первые)."""
    return Order.objects.filter(user=user).prefetch_related("items").order_by("-created_at")


def get_order_by_user(order_id, user) -> Order:
    """Возвращает заказ пользователя или None."""
    return Order.objects.filter(pk=order_id, user=user).prefetch_related("items").first()


# ─── Отчёты по заказам ──────────────────────────────────────────────────────


def get_unshipped_orders() -> QuerySet:
    """Возвращает неотправленные заказы (status != 'shipped')."""
    return Order.objects.exclude(status="shipped").prefetch_related("items")


def get_shipped_orders() -> QuerySet:
    """Возвращает отправленные заказы."""
    return Order.objects.filter(status="shipped").prefetch_related("items")
