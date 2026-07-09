from django.urls import path

from .views import (
    AccountLinkView,
    LinkedAccountsListView,
    LoginView,
    ProfileView,
    RegisterView,
    SwitchAccountView,
)

app_name = 'users'

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('account-link/', AccountLinkView.as_view(), name='account-link'),
    path('accounts-linked/', LinkedAccountsListView.as_view(), name='accounts-linked'),
    path('switch/', SwitchAccountView.as_view(), name='switch'),
]
