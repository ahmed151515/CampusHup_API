from django.urls import include, path
from rest_framework.routers import DefaultRouter

from quiz.views import QuizViewSetV2

router = DefaultRouter()
router.register("", QuizViewSetV2, basename="quiz")

urlpatterns = [path("", include(router.urls))]
