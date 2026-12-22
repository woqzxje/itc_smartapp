from django.conf import settings
from django.db import migrations


def backfill(apps, schema_editor):
    db = schema_editor.connection.alias
    users = apps.get_model(settings.AUTH_USER_MODEL).objects.using(db)
    profile = apps.get_model("accounts", "Profile")
    profile.objects.using(db).bulk_create(
        [profile(user_id=pk) for pk in users.filter(profile__isnull=True).values_list("pk", flat=True)]
    )


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]
    operations = [migrations.RunPython(backfill, migrations.RunPython.noop)]
