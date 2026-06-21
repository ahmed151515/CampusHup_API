from rest_framework.routers import DefaultRouter
from ..views import StudentViewSetV2, DepartmentViewSet
from django.urls import path, include

router = DefaultRouter()

router.register(r"students", StudentViewSetV2, basename="v2-student")
router.register(r"departments", DepartmentViewSet, basename="v2-department")

urlpatterns = [
    path("", include(router.urls)),
]
