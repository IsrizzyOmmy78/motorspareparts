from django.db import migrations


DEFAULT_CATEGORIES = [
    ("Engine Parts", "fas fa-cogs"),
    ("Brake System", "fas fa-compact-disc"),
    ("Tires & Wheels", "fas fa-circle"),
    ("Oils & Lubricants", "fas fa-oil-can"),
    ("Batteries", "fas fa-car-battery"),
    ("Lights", "fas fa-lightbulb"),
    ("Suspension Parts", "fas fa-shockwave"),
    ("Accessories", "fas fa-tools"),
]


def seed_default_categories(apps, schema_editor):
    Category = apps.get_model("products", "Category")
    for name, icon in DEFAULT_CATEGORIES:
        Category.objects.get_or_create(
            name=name,
            defaults={
                "icon": icon,
                "is_active": True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("products", "0002_initial"),
    ]

    operations = [
        migrations.RunPython(seed_default_categories, migrations.RunPython.noop),
    ]
