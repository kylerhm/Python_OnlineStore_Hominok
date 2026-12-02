"""Загрузка демо-данных: категории и 30 продуктов питания."""

from io import BytesIO

from django.core.files.uploadedfile import InMemoryUploadedFile
from django.core.management.base import BaseCommand
from PIL import Image

from store.models import Category, Product


def create_placeholder_image(width=400, height=300, color=(255, 255, 255)):
    """Создать placeholder-изображение заданного цвета."""
    img = Image.new("RGB", (width, height), color)
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=80)
    buf.seek(0)
    return InMemoryUploadedFile(
        file=buf,
        field_name="image",
        name="demo.jpg",
        content_type="image/jpeg",
        size=buf.getbuffer().nbytes,
        charset=None,
    )


FOOD_DATA = [
    {
        "name": "Молоко Простоквашино 3.2%",
        "description": "Свежее пастеризованное молоко высокой категории. Идеально для каш, кофе и выпечки.",
        "price": "89.90",
        "stock": 50,
        "color": (220, 240, 255),
    },
    {
        "name": "Сыр Российский 45%",
        "description": "Классический полутвёрдый сыр с нежным вкусом. Отлично подходит для бутербродов и горячих блюд.",
        "price": "549.00",
        "stock": 30,
        "color": (255, 245, 180),
    },
    {
        "name": "Йогурт Данон клубника",
        "description": "Натуральный йогурт с клубничным наполнителем. Богат кальцием и живыми бактериями.",
        "price": "59.90",
        "stock": 80,
        "color": (255, 200, 200),
    },
    {
        "name": "Масло сливочное 82.5%",
        "description": "Натуральное сливочное масло из отборных сливок. Для тостов, выпечки и горячих блюд.",
        "price": "129.00",
        "stock": 40,
        "color": (255, 250, 200),
    },
    {
        "name": "Творог Простоквашино 5%",
        "description": "Мягкий зернёный творог средней жирности. Подходит для запеканок, сырников и ленивых вареников.",
        "price": "79.90",
        "stock": 60,
        "color": (255, 255, 230),
    },
    {
        "name": "Сметана 20%",
        "description": "Густая сметана для супов, соусов и выпечки. Натуральное сквашивание сливок.",
        "price": "69.90",
        "stock": 45,
        "color": (255, 255, 240),
    },
    {
        "name": "Мороженое пломбир",
        "description": "Классический пломбир из натуральных сливок. Нежная сливочная текстура.",
        "price": "99.90",
        "stock": 100,
        "color": (255, 255, 220),
    },
    {
        "name": "Масло оливковое Extra Virgin",
        "description": "Оливковое масло первого холодного отжима. Для салатов и средиземноморской кухни.",
        "price": "399.00",
        "stock": 25,
        "color": (200, 230, 150),
    },
    {
        "name": "Яйца куриные С1 (10 шт)",
        "description": "Свежие куриные яйца первой категории. От местных фермеров.",
        "price": "99.00",
        "stock": 70,
        "color": (255, 240, 220),
    },
    {
        "name": "Сгущённое молоко",
        "description": "Сгущённое молоко с сахаром по ГОСТу. Насыщенный сливочный вкус.",
        "price": "69.90",
        "stock": 55,
        "color": (255, 245, 210),
    },
    {
        "name": "Хлеб Бородинский",
        "description": "Традиционный ржаной хлеб с кориандром. Выпечка дня.",
        "price": "49.90",
        "stock": 30,
        "color": (180, 130, 80),
    },
    {
        "name": "Круассан с шоколадом",
        "description": "Воздушный круассан из слоёного теста с начинкой из тёмного шоколада.",
        "price": "79.90",
        "stock": 20,
        "color": (210, 170, 110),
    },
    {
        "name": "Багет французский",
        "description": "Хрустящий багет с нежным мякишем. Классика французской выпечки.",
        "price": "59.90",
        "stock": 25,
        "color": (220, 190, 140),
    },
    {
        "name": "Печенье овсяное",
        "description": "Хрустящее овсяное печенье с изюмом. Идеально к чаю.",
        "price": "89.00",
        "stock": 40,
        "color": (210, 180, 140),
    },
    {
        "name": "Торт Наполеон",
        "description": "Слоёный торт с нежным заварным кремом. Вес 800 г.",
        "price": "499.00",
        "stock": 15,
        "color": (255, 230, 180),
    },
    {
        "name": "Шоколад молочный Алёнка",
        "description": "Классический молочный шоколад 33%. Ностальгия детства.",
        "price": "89.90",
        "stock": 60,
        "color": (180, 120, 80),
    },
    {
        "name": "Конфеты Птичье молоко",
        "description": "Воздушные конфеты с кремовой начинкой в шоколаде. Классика советской кондитерской.",
        "price": "249.00",
        "stock": 35,
        "color": (255, 255, 240),
    },
    {
        "name": "Мармелад фруктовый набор",
        "description": "Набор мармелада из натурального фруктового пюре. 5 вкусов в одной упаковке.",
        "price": "149.00",
        "stock": 45,
        "color": (255, 180, 200),
    },
    {
        "name": "Мёд липовый 1 кг",
        "description": "Натуральный липовый мёд с алтайских пасек. Ароматный и полезный.",
        "price": "499.00",
        "stock": 20,
        "color": (255, 220, 100),
    },
    {
        "name": "Чай зелёный Greenfield",
        "description": "Листовой зелёный чай с жасмином. 100 пакетиков. Нежный цветочный аромат.",
        "price": "199.00",
        "stock": 50,
        "color": (180, 220, 180),
    },
    {
        "name": "Кофе молотый Nescafe G7",
        "description": "Растворимый кофе 3 в 1 с сахаром и сливками. Удобный формат для офиса и дома.",
        "price": "249.00",
        "stock": 65,
        "color": (120, 80, 50),
    },
    {
        "name": "Сок Яблочный Добрый",
        "description": "Светлый яблочный сок прямого отжима. Без сахара и консервантов. 1 литр.",
        "price": "79.90",
        "stock": 40,
        "color": (180, 220, 100),
    },
    {
        "name": "Вода минеральная Боржоми",
        "description": "Природная газированная минеральная вода. 0.5 л.",
        "price": "69.90",
        "stock": 100,
        "color": (150, 210, 230),
    },
    {
        "name": "Кетчуп Heinz классический",
        "description": "Классический томатный кетчуп с мягким вкусом. Идеальная пара к картофелю и мясу.",
        "price": "129.00",
        "stock": 35,
        "color": (220, 50, 50),
    },
    {
        "name": "Макароны Barilla спагетти",
        "description": "Итальянские спагетти из твёрдых сортов пшеницы. Варятся 10 минут.",
        "price": "99.00",
        "stock": 50,
        "color": (255, 235, 180),
    },
    {
        "name": "Паста томатная Barilla",
        "description": "Готовый соус для пасты с томатами и базиликом. 250 мл.",
        "price": "149.00",
        "stock": 30,
        "color": (200, 50, 50),
    },
    {
        "name": "Чипсы Lay's сметана и зелень",
        "description": "Хрустящие картофельные чипсы со вкусом сметаны и зелени. 150 г.",
        "price": "119.00",
        "stock": 45,
        "color": (255, 220, 100),
    },
    {
        "name": "Орехи кешью жареные",
        "description": "Отборные жареные орехи кешью без соли. Полезный перекус. 200 г.",
        "price": "349.00",
        "stock": 25,
        "color": (230, 200, 150),
    },
    {
        "name": "Сухофрукты микс",
        "description": "Набор из кураги, чернослива и изюма. Натуральный источник витаминов.",
        "price": "299.00",
        "stock": 20,
        "color": (180, 120, 80),
    },
    {
        "name": "Галеты крекер",
        "description": "Хрустящие несладкие галеты. Идеальны к супам и напиткам. 200 г.",
        "price": "59.90",
        "stock": 55,
        "color": (240, 220, 180),
    },
]

CATEGORIES = [
    {"name": "Молочные продукты", "slug": "dairy"},
    {"name": "Выпечка и хлеб", "slug": "bakery"},
    {"name": "Сладости и кондитерские", "slug": "sweets"},
    {"name": "Напитки", "slug": "drinks"},
    {"name": "Бакалея и соусы", "slug": "grocery"},
    {"name": "Снеки и перекусы", "slug": "snacks"},
]


def assign_category(index):
    """Определить категорию для товара по индексу."""
    return CATEGORIES[index % len(CATEGORIES)]


class Command(BaseCommand):
    help = "Загрузка демо-данных: категории и 30 продуктов питания"

    def handle(self, *args, **options):
        # Создаём категории
        created_categories = 0
        for cat_data in CATEGORIES:
            cat, created = Category.objects.get_or_create(
                slug=cat_data["slug"],
                defaults={"name": cat_data["name"]},
            )
            if created:
                created_categories += 1
                self.stdout.write(
                    self.style.SUCCESS(f'  + Категория: "{cat.name}"')
                )

        # Создаём товары
        created_products = 0
        updated_products = 0
        for i, product_data in enumerate(FOOD_DATA):
            category = Category.objects.get(
                slug=assign_category(i)["slug"]
            )

            # Генерируем placeholder-изображение
            img_buf = create_placeholder_image(
                width=400, height=300, color=product_data["color"]
            )
            img_buf.name = "demo_product_%02d.jpg" % (i + 1)

            product, created = Product.objects.update_or_create(
                name=product_data["name"],
                defaults={
                    "description": product_data["description"],
                    "price": product_data["price"],
                    "stock_quantity": product_data["stock"],
                    "category": category,
                    "image": img_buf,
                },
            )
            if created:
                created_products += 1
            else:
                updated_products += 1

        self.stdout.write(
            self.style.SUCCESS(
                "\n" + "=" * 50 + "\n"
                f"✅ Демо-данные загружены успешно!\n"
                f"   Категории: {created_categories}\n"
                f"   Товары создано: {created_products}\n"
                f"   Товаров обновлено: {updated_products}\n"
                f"   Итого товаров: {Product.objects.count()}\n"
                + "=" * 50
            )
        )
