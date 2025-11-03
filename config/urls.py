"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views

admin.site.site_header= 'Kumi University Alumni Admin'
admin.site.index_title = 'Admin Panel'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls')),        # root -> home app’s landing page
    path('accounts/', include('accounts.urls')),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('events/', include('events.urls', namespace='events')),
    path("payments/",include("payments.urls")),
    path('mentors/', include('mentors.urls')),
    path('messages/', include(('messaging.urls', 'messaging'), namespace='messaging')),
    path('stories/', include(('stories.urls', 'stories'), namespace='stories')),


]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
