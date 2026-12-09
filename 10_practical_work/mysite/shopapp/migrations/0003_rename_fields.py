# Generated manual migration for field renames

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('shopapp', '0002_create_order'),
    ]

    operations = [
        migrations.RenameField(
            model_name='product',
            old_name='stock',
            new_name='discount',
        ),
        migrations.RenameField(
            model_name='product',
            old_name='is_active',
            new_name='archived',
        ),
    ]
