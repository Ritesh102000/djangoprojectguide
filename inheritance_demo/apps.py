from django.apps import AppConfig

class InheritanceDemoConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'inheritance_demo'
    verbose_name = 'Inheritance, ORM & Admin Demo'
