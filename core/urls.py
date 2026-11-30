from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('opportunities/', views.opportunities, name='opportunities'),
    path('admin-signup/', views.admin_signup, name='admin_signup'),
]
