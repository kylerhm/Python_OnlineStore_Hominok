from io import StringIO

from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Экспорт остатков товаров в JSON"

    def handle(self, *args, **options):
        output = StringIO()
        call_command(
            "dumpdata",
            "store.product",
            indent=2,
            use_natural_primary_key=False,
            stdout=output,
        )
        self.stdout.write(output.getvalue())
