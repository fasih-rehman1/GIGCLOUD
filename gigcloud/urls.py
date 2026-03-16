from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('portfolio/', include('portfolios.urls')),
    path('gigs/', include('gigs.urls')),
    path('chat/', include('chatbox.urls')),
    path('bookings/', include('bookings.urls')),
    path('notifications/', include('notifications_app.urls')),
    path('reviews/', include('reviews.urls')),
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
