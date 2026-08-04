from django.apps import apps
from django.contrib import admin


for model in apps.get_app_config('HTKT').get_models():
    if model.__name__ == 'ChiTietGiaoNhan':
        continue
    try:
        admin.site.register(model)
    except admin.sites.AlreadyRegistered:
        pass
