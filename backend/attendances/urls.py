from rest_framework.routers import DefaultRouter
from .view import AttendanceViewSet
from django.urls import include, path

routers = DefaultRouter()

routers.register("", AttendanceViewSet, basename="attendance")

urlpatterns = [path("", include(routers.urls))]
