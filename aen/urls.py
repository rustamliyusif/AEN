from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns

from core.seo import robots_txt, sitemap_xml

urlpatterns = [
    # Language switcher route or other non-i18n patterns can go here
    path('i18n/', include('django.conf.urls.i18n')),
    path('robots.txt', robots_txt),
    path('sitemap.xml', sitemap_xml),
]

urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
)
