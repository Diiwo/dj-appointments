from django.apps import AppConfig


class DjUsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dj_appointments'
    label = 'dj_appointments'
    verbose_name = 'Gestión de citas'

    def ready(self):
        import dj_appointments.models  # noqa
