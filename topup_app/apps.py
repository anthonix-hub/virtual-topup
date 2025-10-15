from django.apps import AppConfig


class TopupAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'topup_app'

    def ready(self):
        # from . import signals
        import topup_app.signals


