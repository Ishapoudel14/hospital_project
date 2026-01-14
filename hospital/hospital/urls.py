from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views  # <-- add this line
from django.conf.urls.static import static
from django.conf import settings
urlpatterns = [
    path('admin/', admin.site.urls),
    path('patient/', include('patient.urls')),
    path('accounts/', include('accounts.urls')),
     path('doctor/', include('doctor.urls', namespace='doctor')),

    # Logout URL
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path("reports/", include(("reports.urls", "reports"), namespace="reports")),

]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)