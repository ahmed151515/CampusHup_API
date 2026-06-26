from django.apps import AppConfig


class AttendanceConfig(AppConfig):
    name = "attendances"

    def ready(self):
        import attendances.docs
        import attendances.signals
