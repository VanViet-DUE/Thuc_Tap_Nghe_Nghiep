from django.contrib.auth.hashers import make_password
from django.db import migrations


def reset_demo_passwords(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    for username in ['VNUK', 'Thukycoithi', 'KhaoThi', 'khaothi', 'Chuyenvienhethong', 'GV005', 'Giangvien']:
        User.objects.filter(username=username).update(password=make_password('123456789012'), is_active=True)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('HTKT', '0013_normalize_demo_data_and_seed_phach'),
    ]

    operations = [
        migrations.RunPython(reset_demo_passwords, noop_reverse),
    ]
