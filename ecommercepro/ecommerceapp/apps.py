from django.apps import AppConfig


class EcommerceappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ecommerceapp'

class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'