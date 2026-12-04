from django.conf import settings
from django.contrib import admin
from django.urls import path, include
from django.views.static import serve


urlpatterns = [

    path(
        "admin/",
        admin.site.urls
    ),

    path(
        "",
        include("ff1.urls")
    ),

]

# User-uploaded photos live on MEDIA_ROOT. The Render Blueprint uses one
# persistent disk for this capstone deployment; use object storage for scale.
urlpatterns += [
    path("media/<path:path>", serve, {"document_root": settings.MEDIA_ROOT}),
]
