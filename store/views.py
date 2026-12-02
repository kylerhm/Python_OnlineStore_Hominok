"""Вьюшки интернет-магазина (обработка request, форм и рендеринг шаблонов)."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from store.forms import OrderForm
from store.models import Cart, CartItem, Category, Product
from store.services import (
    add_product_to_cart,
    clear_cart,
    create_order,
    get_cart_total,
    get_or_create_cart,
    get_order_by_user,
    get_user_orders,
    remove_cart_item,
    update_cart_item_quantity,
)

PRODUCTS_PER_PAGE = 12


def product_list(request):
    """Отображение списка всех товаров с пагинацией."""
    products = Product.objects.all()
    categories = Category.objects.all()
    page_number = request.GET.get("page", 1)
    paginator = Paginator(products, PRODUCTS_PER_PAGE)
    page_obj = paginator.get_page(page_number)

    context = {
        "products": page_obj,
        "categories": categories,
        "is_paginated": paginator.num_pages > 1,
    }
    return render(request, "store/product_list.html", context)


def product_detail(request, pk):
    """Отображение карточки товара."""
    product = get_object_or_404(Product, pk=pk)
    context = {"product": product}
    return render(request, "store/product_detail.html", context)


def category_products(request, pk):
    """Отображение товаров категории."""
    category = get_object_or_404(Category, pk=pk)
    products = category.products.all()
    page_number = request.GET.get("page", 1)
    paginator = Paginator(products, PRODUCTS_PER_PAGE)
    page_obj = paginator.get_page(page_number)

    context = {
        "products": page_obj,
        "category": category,
        "is_paginated": paginator.num_pages > 1,
    }
    return render(request, "store/product_list.html", context)


@login_required
def add_to_cart_from_link(request, product_id):
    """Добавление товара в корзину по прямой ссылке (кнопка «В корзину»)."""
    product = get_object_or_404(Product, pk=product_id)
    cart = get_or_create_cart(request.user)

    try:
        cart_item, created = add_product_to_cart(cart, product, quantity=1)
        messages.success(request, f"{product.name} добавлен в корзину")
    except ValueError as e:
        messages.error(request, str(e))
        return redirect("store:product_detail", pk=product.pk)

    return redirect("store:cart")


@login_required
def cart(request):
    """Отображение корзины."""
    cart = get_object_or_404(Cart, user=request.user)
    items = cart.items.all()
    total = get_cart_total(cart)

    context = {
        "cart": cart,
        "items": items,
        "total": total,
    }
    return render(request, "store/cart.html", context)


@login_required
def update_cart_item(request, item_id):
    """Обновление количества товара в корзине."""
    if request.method == "POST":
        cart = get_object_or_404(Cart, user=request.user)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)

        try:
            quantity = int(request.POST.get("quantity", 1))
            update_cart_item_quantity(item, quantity)
        except ValueError as e:
            messages.error(request, str(e))
            return redirect("store:cart")

        return redirect("store:cart")


@login_required
def remove_from_cart(request, item_id):
    """Удаление товара из корзины."""
    cart = get_object_or_404(Cart, user=request.user)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    remove_cart_item(item)
    return redirect("store:cart")


@login_required
def checkout(request):
    """Оформление заказа."""
    cart = get_object_or_404(Cart, user=request.user)

    # Проверка пустой корзины для любого метода запроса
    if not cart.items.exists():
        messages.error(request, "Корзина пуста")
        return redirect("store:cart")

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            try:
                order = create_order(
                    user=request.user,
                    first_name=form.cleaned_data["first_name"],
                    last_name=form.cleaned_data["last_name"],
                    middle_name=form.cleaned_data["middle_name"],
                    address=form.cleaned_data["address"],
                    city=form.cleaned_data["city"],
                    postal_code=form.cleaned_data["postal_code"],
                    email=form.cleaned_data["email"],
                    phone=form.cleaned_data["phone"],
                    cart=cart,
                )
                messages.success(request, "Заказ успешно оформлен!")
                return redirect("store:order_history")
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = OrderForm()

    context = {
        "form": form,
        "cart": cart,
        "items": cart.items.all(),
        "total": get_cart_total(cart),
    }
    return render(request, "store/checkout.html", context)


@login_required
def order_history(request):
    """История заказов пользователя с пагинацией."""
    orders = get_user_orders(request.user)
    page_number = request.GET.get("page", 1)
    paginator = Paginator(orders, 10)
    page_obj = paginator.get_page(page_number)

    context = {
        "orders": page_obj,
        "is_paginated": paginator.num_pages > 1,
    }
    return render(request, "store/order_history.html", context)


@login_required
def order_detail(request, pk):
    """Детали заказа."""
    order = get_order_by_user(pk, request.user)
    if order is None:
        messages.error(request, "Заказ не найден")
        return redirect("store:order_history")
    items = order.items.all()
    context = {
        "order": order,
        "items": items,
    }
    return render(request, "store/order_detail.html", context)
