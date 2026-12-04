import json
from datetime import timedelta

from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape
from django.views.decorators.http import require_http_methods

from .forms import DemoEnquiryForm, SchoolRegistrationForm
from .onboarding import IntakeRejected, IntakeUnavailable, submit_school_application
from .models import BlogPost, DemoEnquiry, FAQ, Feature, PricingPlan
from .public_packages import PACKAGE_DEFAULTS, get_public_packages


TITLES = {
    "home": ("School Link Academy | School Management System for Tanzania", "School Link Academy, developed by WorldLink Security Systems, helps Tanzanian schools organise students, exams, fees, attendance and parent access."),
    "features": ("School Management Features | School Link Academy", "Explore School Link Academy modules including admissions, fees, examination results, attendance, staff, timetables and reports."),
    "parent_communication": ("Parent Communication & School Messages | School Link Academy", "Explore School Link Academy's interactive parent-messaging preview, private result notices and bulk SMS planning for Tanzanian schools."),
    "solutions": ("Solutions for Tanzanian Schools | School Link Academy", "Explore school management workflows for Tanzanian primary, secondary and multi-campus schools."),
    "how_it_works": ("How School Link Works | School Management Software", "Discover how School Link Academy helps schools organise their everyday administration and academics."),
    "pricing": ("School Link Academy Pricing & Quotations", "Request pricing and discuss the school management software modules that matter to your school."),
    "about": ("About School Link Academy | Powered by WorldLink", "School Link Academy is developed by WorldLink Security Systems to help simplify school operations in Tanzania."),
    "contact": ("Contact School Link Academy | Request a Demo", "Book a School Link Academy walkthrough or request a school management quotation from WorldLink Security Systems."),
    "blog": ("School Link Academy Insights | School Technology Tanzania", "Practical articles, product updates and school technology insights from School Link Academy."),
    "search": ("Search | School Link Academy", "Find School Link Academy modules, school solutions, pricing questions and articles."),
    "privacy": ("Privacy Policy | School Link Academy", "Read how WorldLink Security Systems handles enquiries and personal information on the School Link Academy website."),
    "terms": ("Terms & Conditions | School Link Academy", "Read the conditions for using the public School Link Academy website and requesting product information."),
    "security": ("School Data Security & Privacy | School Link Academy", "Understand how School Link Academy approaches school information, permissions, backups, privacy and secure parent communication."),
    "register_school": ("Register Your School | School Link Academy", "Apply to join School Link Academy. WorldLink verifies each school before granting its administrator access."),
}

# Static pages belong in the same real search results as CMS content.
PAGE_SEARCH_ALIASES = {
    "features": "student admissions examination reports library hostel transport payroll",
    "parent_communication": "whatsapp sms bulk messages parents guardians results notices",
    "solutions": "primary secondary campuses branches guardians parents",
    "how_it_works": "training setup onboarding support process",
    "pricing": "price quotation quote cost packages fees",
    "about": "worldlink developer company schoolink academy",
    "contact": "email phone enquiry ask contact support walkthrough",
    "blog": "articles news insights school technology",
    "privacy": "privacy personal data protection rights cookies consent security",
    "terms": "terms conditions contract agreement legal policy",
    "security": "security protected secure private student data backups permissions roles encrypted https safeguarding audit access trust",
}


def _render(request, template, name, *, seo_title=None, seo_description=None, article=None, **context):
    title, description = TITLES[name]
    title = seo_title or title
    description = seo_description or description
    canonical = request.build_absolute_uri(request.path)
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Organization", "name": "WORLD LINK SECURITY SYSTEMS", "url": "https://worldlinksecurity.co.tz/"},
            {"@type": "SoftwareApplication", "name": "School Link Academy", "applicationCategory": "EducationalApplication", "operatingSystem": "Web browser", "description": "School management platform developed for Tanzanian schools.", "url": request.build_absolute_uri("/")},
            {"@type": "WebPage", "name": title, "url": canonical, "description": description},
        ],
    }
    if article is not None:
        schema["@graph"].append({
            "@type": "BlogPosting",
            "headline": article.title,
            "description": article.excerpt,
            "url": canonical,
            "datePublished": article.published_at.isoformat(),
            "dateModified": article.updated_at.isoformat(),
            "publisher": {"@type": "Organization", "name": "WORLD LINK SECURITY SYSTEMS"},
        })
    serialized = json.dumps(schema, ensure_ascii=False).replace("<", "\\u003c")
    return render(request, template, {
        "page_title": title, "page_description": description,
        "og_type": "article" if article is not None else "website",
        "canonical_url": canonical, "schema_json": serialized, "active_page": name,
        **context,
    })


def home(request):
    return _render(
        request, "website/home.html", "home",
        featured_features=Feature.objects.filter(is_active=True, is_featured=True)[:6],
        public_packages=get_public_packages(),
    )


def features(request):
    return _render(request, "website/features.html", "features", features=Feature.objects.filter(is_active=True))


def parent_communication(request):
    return _render(request, "website/parent-communication.html", "parent_communication")


def solutions(request):
    return _render(request, "website/solutions.html", "solutions")


def how_it_works(request):
    return _render(request, "website/how-it-works.html", "how_it_works")


def pricing(request):
    return _render(
        request, "website/pricing.html", "pricing",
        public_packages=get_public_packages(),
        plans=PricingPlan.objects.filter(is_active=True).exclude(slug__in=[p.slug for p in PACKAGE_DEFAULTS]),
        faqs=FAQ.objects.filter(is_active=True),
    )


def about(request):
    return _render(request, "website/about.html", "about")


def privacy(request):
    return _render(request, "website/privacy.html", "privacy")


def terms(request):
    return _render(request, "website/terms.html", "terms")


def security(request):
    return _render(request, "website/security.html", "security")


@require_http_methods(["GET", "POST"])
def contact(request):
    initial = {}
    if request.method == "GET":
        requested_slug = request.GET.get("plan", "")[:100]
        selected_plan = PricingPlan.objects.filter(slug=requested_slug, is_active=True).first()
        if selected_plan is None:
            selected_plan = next((p for p in get_public_packages() if p.slug == requested_slug), None)
        if selected_plan:
            initial = {"inquiry_type": "pricing", "message": f"I would like a quotation for the {selected_plan.name} plan."}
    form = DemoEnquiryForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        recent = DemoEnquiry.objects.filter(email__iexact=form.cleaned_data["email"], created_at__gte=timezone.now() - timedelta(minutes=10)).count()
        if recent >= 3:
            form.add_error(None, "Please wait a few minutes before sending another enquiry.")
        else:
            form.save()
            messages.success(request, "Thank you. Your enquiry has been received by the School Link team.")
            return redirect("contact")
    return _render(request, "website/contact.html", "contact", form=form)


@require_http_methods(["GET", "POST"])
def register_school(request):
    form = SchoolRegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        previous = request.session.get("schoolink_registration_submitted_at", 0)
        if timezone.now().timestamp() - previous < 600:
            form.add_error(None, "Your application was received recently. Please allow WorldLink time to review it.")
        else:
            try:
                submit_school_application(form.payload())
            except IntakeRejected as exc:
                for field, errors in exc.errors.items():
                    target = field if field in form.fields else None
                    for error in errors:
                        text = error.get("message", "Please check this field.") if isinstance(error, dict) else str(error)
                        form.add_error(target, text)
            except IntakeUnavailable:
                form.add_error(None, "We could not securely submit your school registration right now. Please try again later or contact our team.")
            else:
                request.session["schoolink_registration_submitted_at"] = int(timezone.now().timestamp())
                return redirect("registration_success")
    return _render(request, "website/register_school.html", "register_school", form=form)


def registration_success(request):
    if not request.session.get("schoolink_registration_submitted_at"):
        return redirect("register_school")
    return _render(request, "website/registration_success.html", "register_school")


def blog(request):
    return _render(request, "website/blog.html", "blog", posts=BlogPost.objects.filter(published=True, published_at__lte=timezone.now()))


def site_search(request):
    query = request.GET.get("q", "").strip()[:80]
    features_found = Feature.objects.none()
    posts_found = BlogPost.objects.none()
    faqs_found = FAQ.objects.none()
    plans_found = PricingPlan.objects.none()
    pages_found = []
    if query:
        needle = query.casefold()
        for name, aliases in PAGE_SEARCH_ALIASES.items():
            title, description = TITLES[name]
            if needle in f"{title} {description} {aliases}".casefold():
                pages_found.append({"title": title.split(" | ")[0], "description": description, "url": reverse(name)})
        features_found = Feature.objects.filter(is_active=True).filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(highlights__icontains=query)
        )[:20]
        posts_found = BlogPost.objects.filter(published=True, published_at__lte=timezone.now()).filter(
            Q(title__icontains=query) | Q(excerpt__icontains=query) | Q(body__icontains=query)
        )[:12]
        faqs_found = FAQ.objects.filter(is_active=True).filter(
            Q(question__icontains=query) | Q(answer__icontains=query)
        )[:15]
        plans_found = PricingPlan.objects.filter(is_active=True).filter(
            Q(name__icontains=query) | Q(tagline__icontains=query) | Q(benefits__icontains=query)
        )[:10]
    return _render(request, "website/search.html", "search", query=query, found_features=features_found,
                   found_posts=posts_found, found_faqs=faqs_found, found_plans=plans_found, found_pages=pages_found)


def blog_post(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, published=True, published_at__lte=timezone.now())
    return _render(
        request, "website/blog_post.html", "blog",
        post=post, article=post,
        seo_title=f"{post.title} | School Link Academy",
        seo_description=post.excerpt,
    )


def robots(request):
    url = escape(request.build_absolute_uri("/sitemap.xml"))
    return HttpResponse(f"User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: {url}\n", content_type="text/plain")
