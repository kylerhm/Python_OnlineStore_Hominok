# Data migration to populate empty slugs

from django.db import migrations


def populate_slugs(apps, schema_editor):
    """Заполнить пустые slug на основе name."""
    Product = apps.get_model('store', 'Product')
    Category = apps.get_model('store', 'Category')

    from django.utils.text import slugify

    # Заполняем slug для продуктов
    for product in Product.objects.filter(slug=''):
        product.slug = slugify(product.name)
        base_slug = product.slug
        counter = 1
        while Product.objects.filter(slug=product.slug).exclude(pk=product.pk).exists():
            product.slug = f'{base_slug}-{counter}'
            counter += 1
        product.save(update_fields=['slug'])

    # Заполняем slug для категорий
    for category in Category.objects.filter(slug=''):
        category.slug = slugify(category.name)
        base_slug = category.slug
        counter = 1
        while Category.objects.filter(slug=category.slug).exclude(pk=category.pk).exists():
            category.slug = f'{base_slug}-{counter}'
            counter += 1
        category.save(update_fields=['slug'])


def reverse_populate_slugs(apps, schema_editor):
    """Обратная миграция — очищаем slug."""
    Product = apps.get_model('store', 'Product')
    Category = apps.get_model('store', 'Category')
    Product.objects.all().update(slug='')
    Category.objects.all().update(slug='')


class Migration(migrations.Migration):

    dependencies = [
        ('store', '0005_field_changes'),
    ]

    operations = [
        migrations.RunPython(populate_slugs, reverse_populate_slugs),
    ]
