from django.db import migrations, models
from django.utils.text import slugify


def fill_slugs(apps, schema_editor):
    products = apps.get_model("catalog", "Product").objects.using(schema_editor.connection.alias)
    seen = set()
    for product in products.order_by("pk").iterator():
        slug = product.slug or slugify(product.name) or "product"
        candidate = slug
        suffix = 1
        while candidate in seen:
            suffix += 1
            candidate = f"{slug[:200]}-{suffix}"
        seen.add(candidate)
        if candidate != product.slug:
            products.filter(pk=product.pk).update(slug=candidate)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]
    operations = [
        migrations.RunPython(fill_slugs, migrations.RunPython.noop),
        migrations.AlterField(model_name="product", name="slug", field=models.SlugField(max_length=220, unique=True)),
    ]
