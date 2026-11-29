"""Seed demo restaurants, menus, coupons and reviews into an empty database.

Render runs `manage.py migrate` during the build and its free plan has no shell,
so a fresh production database would otherwise stay empty. This runs once, only
when no restaurants exist, and never during `manage.py test`.

Unlike the `seed_restaurants` command it does not create the admin superuser
(that command's admin uses a well-known dev password).
"""
import copy
import sys

from django.contrib.auth.hashers import make_password
from django.db import migrations


def seed_demo_data(apps, schema_editor):
    if sys.argv[1:2] == ["test"]:
        return

    Restaurant = apps.get_model("api", "Restaurant")
    if Restaurant.objects.exists():
        return

    from api.management.commands.seed_restaurants import COUPONS_DATA, RESTAURANTS_DATA

    MenuItem = apps.get_model("api", "MenuItem")
    Coupon = apps.get_model("api", "Coupon")
    Review = apps.get_model("api", "Review")
    User = apps.get_model("api", "User")

    demo_user, _ = User.objects.get_or_create(
        mobile="9876543210",
        defaults={
            "full_name": "Zomato User",
            "email": "zomato@example.com",
            "default_address": "Flat 402, Sunshine Heights, Indore",
            "password": make_password(None),
        },
    )

    for entry in copy.deepcopy(RESTAURANTS_DATA):
        menu_items = entry.pop("menu_items", [])
        restaurant = Restaurant.objects.create(**entry)
        MenuItem.objects.bulk_create(MenuItem(restaurant=restaurant, **item) for item in menu_items)
        Review.objects.create(
            restaurant=restaurant,
            user=demo_user,
            rating=5 if entry["rating"] >= 4.5 else 4,
            comment=f"Great taste and fast delivery from {restaurant.name}!",
        )

    for entry in copy.deepcopy(COUPONS_DATA):
        Coupon.objects.update_or_create(code=entry["code"], defaults=entry)


class Migration(migrations.Migration):

    dependencies = [
        ("api", "0003_coupon_order_discount_amount_order_payment_status_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_demo_data, migrations.RunPython.noop),
    ]
