import json

from django.core.management.base import BaseCommand

from store.models import Category, Product


class Command(BaseCommand):
    help = "Импорт товаров из JSON файла"

    def add_arguments(self, parser):
        parser.add_argument(
            "filename",
            type=str,
            help="Путь к JSON файлу с данными товаров",
        )
        parser.add_argument(
            "--category",
            type=str,
            required=True,
            help="PK или slug категории для импортируемых товаров",
        )

    def handle(self, *args, **options):
        filename = options["filename"]
        category_input = options["category"]

        # Определение категории
        try:
            category = Category.objects.get(pk=category_input)
        except (Category.DoesNotExist, ValueError):
            try:
                category = Category.objects.get(slug=category_input)
            except Category.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f"Категория '{category_input}' не найдена")
                )
                return

        # Чтение JSON
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            self.stdout.write(self.style.ERROR(f"Файл '{filename}' не найден"))
            return
        except json.JSONDecodeError:
            self.stdout.write(self.style.ERROR("Ошибка чтения JSON файла"))
            return

        created_count = 0
        updated_count = 0
        for item in data:
            _, created = Product.objects.update_or_create(
                pk=item.get("id"),
                defaults={
                    "name": item.get("name", ""),
                    "description": item.get("description", ""),
                    "price": item.get("price", 0),
                    "stock_quantity": item.get("stock_quantity", 0),
                    "category": category,
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        msg = f"Импортировано {created_count} товаров из {filename}"
        if updated_count:
            msg += f" (обновлено {updated_count})"
        self.stdout.write(self.style.SUCCESS(msg))
