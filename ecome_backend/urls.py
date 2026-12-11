"""
URL configuration for ecome_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve
from debug_toolbar.toolbar import debug_toolbar_urls


urlpatterns = [
    path("admin/", admin.site.urls),
    path("store/", include("store.urls")),
]

if settings.DEBUG:
    urlpatterns += debug_toolbar_urls()
    # Product and user images are saved under BASE_DIR/<folder>/ and the API
    # returns relative URLs such as "/product_image/x.png", so serve them
    # during development (production should use Cloudinary/nginx instead).
    urlpatterns += [
        re_path(
            r"^(?P<path>(?:product_image|userImage)/.+)$",
            serve,
            {"document_root": settings.BASE_DIR},
        ),
    ]