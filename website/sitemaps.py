from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils import timezone
from .models import BlogPost


class MarketingSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return ["home", "features", "parent_communication", "solutions", "how_it_works", "pricing", "about", "contact", "blog", "privacy", "terms", "security"]

    def location(self, item):
        return reverse(item)


class PostSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.6

    def items(self):
        return BlogPost.objects.filter(published=True, published_at__lte=timezone.now())

    def lastmod(self, item):
        return item.updated_at
