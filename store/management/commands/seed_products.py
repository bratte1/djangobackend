"""Seed the database with the demo catalogue shown by the storefront.

The React app renders products from ecom/data/data.js (ids 1-30), while the
API validates product ids against the database. This command mirrors that
demo catalogue into the database so add-to-cart, cart merge and checkout all
resolve real products.

Run:  python manage.py seed_products
"""

from django.core.management.base import BaseCommand
from django.db import connection

from store.models import Category, Product

# Stock level given to every seeded product (the demo data.js ships quantity: 0,
# which the API's stock validation would reject).
STOCK = 100

_IMAGE_QUERY = "?auto=format&fit=crop&w=600&h=600&q=80"

# (id, name, price, category, unsplash photo id, new_hit, defaultSize)
_PRODUCTS = [
    (1, "Running Sneaker 1", 32000, "men", "photo-1542291026-7eec264c27ff", False, "L"),
    (2, "Casual Sneaker 2", 41000, "women", "photo-1543163521-1bf539c55dd2", True, "M"),
    (3, "Sport Sneaker 3", 18000, "kids", "photo-1514989940723-e8e51635b782", True, "S"),
    (4, "Air Sneaker 4", 27000, "men", "photo-1552346154-21d32810aba3", False, "L"),
    (5, "Classic Sneaker 5", 35000, "women", "photo-1560769629-975ec94e6a86", False, "M"),
    (6, "Street Sneaker 6", 16000, "kids", "photo-1525966222134-fcfa99b8ae77", True, "M"),
    (7, "Pro Sneaker 7", 45000, "men", "photo-1549298916-b41d501d3772", True, "XL"),
    (8, "Lite Sneaker 8", 30000, "women", "photo-1595950653106-6c9ebd614d3a", False, "S"),
    (9, "Flex Sneaker 9", 14000, "kids", "photo-1495555961986-6d4c1ecb7be3", True, "S"),
    (10, "Zoom Sneaker 10", 38000, "men", "photo-1600185365483-26d7a4cc7519", False, "M"),
    (11, "Boost Sneaker 11", 42000, "women", "photo-1539185441755-769473a23570", False, "M"),
    (12, "Play Sneaker 12", 17000, "kids", "photo-1542291026-7eec264c27ff", False, "L"),
    (13, "Urban Sneaker 13", 29000, "men", "photo-1495555961986-6d4c1ecb7be3", True, "L"),
    (14, "Edge Sneaker 14", 36000, "women", "photo-1554137734-2d7f7f4f5e17", True, "M"),
    (15, "Jump Sneaker 15", 15000, "kids", "photo-1552346154-21d32810aba3", False, "M"),
    (16, "Max Sneaker 16", 47000, "men", "photo-1460353581641-37baddab0fa2", False, "XL"),
    (17, "Nova Sneaker 17", 33000, "women", "photo-1556048219-bb6978360b84", True, "M"),
    (18, "Run Sneaker 18", 19000, "kids", "photo-1600185365483-26d7a4cc7519", True, "S"),
    (19, "Track Sneaker 19", 31000, "men", "photo-1525966222134-fcfa99b8ae77", True, "L"),
    (20, "Glow Sneaker 20", 39000, "women", "photo-1512374382149-233c42b6b83b", True, "S"),
    (21, "Mini Sneaker 21", 16000, "kids", "photo-1549298916-b41d501d3772", False, "S"),
    (22, "Elite Sneaker 22", 44000, "men", "photo-1551107696-a4b0c5a0d9a2", False, "XL"),
    (23, "Chic Sneaker 23", 37000, "women", "photo-1515347619252-60a4bf4fff4f", True, "M"),
    (24, "Fun Sneaker 24", 18000, "kids", "photo-1460353581641-37baddab0fa2", True, "M"),
    (25, "Prime Sneaker 25", 50000, "men", "photo-1608231387042-66d1773070a5", False, "XL"),
    (26, "Soft Sneaker 26", 34000, "women", "photo-1605408499391-6368c628ef42", False, "L"),
    (27, "Kiddo Sneaker 27", 15500, "kids", "photo-1551107696-a4b0c5a0d9a2", True, "S"),
    (28, "Speed Sneaker 28", 42000, "men", "photo-1600185365926-3a2ce3cdb9eb", True, "L"),
    (29, "Vibe Sneaker 29", 36000, "women", "photo-1595341888016-a392ef81b7de", True, "M"),
    (30, "Tiny Sneaker 30", 17000, "kids", "photo-1608231387042-66d1773070a5", True, "S"),
]


class Command(BaseCommand):
    help = "Seed the database with the demo catalogue used by the storefront."

    @staticmethod
    def _reset_id_sequence(model):
        """Point the Postgres id sequence past the highest existing id.

        Postgres picks the next primary key from a sequence. Inserting rows
        with explicit ids (as this seed does) never advances that sequence,
        so the next normal create() would reuse id=1 and crash with a
        duplicate-key IntegrityError.
        """
        if connection.vendor != "postgresql":
            return  # SQLite derives ids without a separate sequence
        # pg_get_serial_sequence() takes text literals, while MAX()/FROM need
        # quoted identifiers. Both values come from the model's _meta, not
        # user input, so interpolating them is safe.
        table = model._meta.db_table
        pk_column = model._meta.pk.column
        table_ident = connection.ops.quote_name(table)
        pk_ident = connection.ops.quote_name(pk_column)
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT setval(pg_get_serial_sequence('{table}', '{pk_column}'), "
                f"GREATEST(COALESCE((SELECT MAX({pk_ident}) FROM {table_ident}), 0) + 1, 1), "
                f"false)"
            )

    def handle(self, *args, **options):
        for product_id, name, price, category_name, photo, new_hit, default_size in _PRODUCTS:
            category, _ = Category.objects.get_or_create(name=category_name)
            Product.objects.update_or_create(
                id=product_id,
                defaults={
                    "name": name,
                    "price": price,
                    "category": category,
                    "image": f"https://images.unsplash.com/{photo}{_IMAGE_QUERY}",
                    "new_hit": new_hit,
                    "defaultSize": default_size,
                    "quantity": STOCK,
                },
            )

        self._reset_id_sequence(Product)

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {Product.objects.count()} products "
                f"across {Category.objects.count()} categories."
            )
        )
