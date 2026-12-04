from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register_user, name="register"),
    path("login/", views.login_user, name="login"),
    path("user-home/", views.user_home, name="user_home"),
    path("profile/", views.profile_page, name="profile"),
    path("logout/", views.logout_user, name="logout"),
    path("karting/", views.booking_list, name="booking_list"),
    path("karting/add/", views.booking_create, name="booking_create"),
    path("karting/<int:pk>/edit/", views.booking_update, name="booking_update"),
    path("karting/<int:pk>/delete/", views.booking_delete, name="booking_delete"),
    path("shop/", views.order_list, name="order_list"),
    path("shop/buy/", views.order_create, name="order_create"),
    path("shop/<int:pk>/edit/", views.order_update, name="order_update"),
    path("shop/<int:pk>/delete/", views.order_delete, name="order_delete"),
]
