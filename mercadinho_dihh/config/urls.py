from django.contrib.auth import views as auth_views
from estoque.views import OwnerLoginView
from django.urls import include, path

urlpatterns = [
    path("login/", OwnerLoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("estoque.urls")),
]
