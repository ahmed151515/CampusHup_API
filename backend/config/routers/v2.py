"""
config/routers/v2.py
====================
v2 URL root. Delegates to per-app urls_v2 modules following the same
include() style as v1.py. Never import ViewSets here directly.
"""

from django.urls import include, path

app_name = "v2"
urlpatterns = [
    path("accounts/", include("accounts.urls.urls_v2")),
    path("courses/", include("courses.urls.urls_v2")),
    path("<str:course_code>/quiz/", include("quiz.urls.urls_v2")),
    path("chatbot/", include("chatbot.urls")),
]
