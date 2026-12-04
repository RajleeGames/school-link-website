from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static as serve_media
from django.contrib.sitemaps.views import sitemap
from django.urls import path
from django.templatetags.static import static
from django.views.generic import RedirectView
from website import views
from website.sitemaps import MarketingSitemap, PostSitemap

admin.site.site_header = "School Link Website Control"
admin.site.site_title = "School Link CMS"
admin.site.index_title = "Manage public website content"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.home, name="home"),
    path("features/", views.features, name="features"),
    path("parent-communication/", views.parent_communication, name="parent_communication"),
    path("solutions/", views.solutions, name="solutions"),
    path("how-it-works/", views.how_it_works, name="how_it_works"),
    path("pricing/", views.pricing, name="pricing"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("register/", views.register_school, name="register_school"),
    path("register/success/", views.registration_success, name="registration_success"),
    path("privacy/", views.privacy, name="privacy"),
    path("terms/", views.terms, name="terms"),
    path("security/", views.security, name="security"),
    path("search/", views.site_search, name="site_search"),
    path("blog/", views.blog, name="blog"),
    path("blog/<slug:slug>/", views.blog_post, name="blog_post"),
    path("robots.txt", views.robots, name="robots"),
    path("favicon.ico", RedirectView.as_view(url=static("assets/favicon.svg"), permanent=True), name="favicon"),
    path("sitemap.xml", sitemap, {"sitemaps": {"pages": MarketingSitemap, "posts": PostSitemap}}, name="sitemap"),
]
if settings.DEBUG:
    urlpatterns += serve_media(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
