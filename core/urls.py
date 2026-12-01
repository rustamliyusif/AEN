from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('opportunities/', views.opportunities, name='opportunities'),
    path('opportunities/<slug:slug>/', views.opportunity_detail, name='opportunity_detail'),
    path('opportunities/<slug:slug>/preview.png', views.opportunity_og_image, name='opportunity_og_image'),
    path('admin-signup/', views.admin_signup, name='admin_signup'),
    path('t/', views.track_click, name='track_click'),
]
