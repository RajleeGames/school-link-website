"""Read-only public package guide for the separate marketing website.

The fallback catalog mirrors the proposed School Link Academy subscription
plans. Existing website CMS plan rows with these slugs override the defaults;
this module never creates or modifies any database records.
"""

from dataclasses import dataclass
from decimal import Decimal

from .models import PricingPlan


@dataclass(frozen=True)
class PublicPackage:
    slug: str
    name: str
    tagline: str
    monthly_price: Decimal | None
    annual_price: Decimal | None
    benefits: tuple[str, ...]
    is_featured: bool = False

    @property
    def has_fixed_price(self):
        return self.monthly_price is not None

    @property
    def monthly_display(self):
        return f"{self.monthly_price:,.0f}" if self.monthly_price is not None else ""

    @property
    def annual_display(self):
        return f"{self.annual_price:,.0f}" if self.annual_price is not None else ""

    @property
    def annual_saving_display(self):
        if self.monthly_price is None or self.annual_price is None:
            return ""
        saving = self.monthly_price * 12 - self.annual_price
        return f"{saving:,.0f}" if saving > 0 else ""


# Source: schools/management/commands/seed_schoollink_plans.py (proposed
# default plans). Marketing data is not a live subscription entitlement lookup.
PACKAGE_DEFAULTS = (
    PublicPackage(
        slug="starter", name="Starter", tagline="A confident start for smaller schools.",
        monthly_price=Decimal("49000"), annual_price=Decimal("490000"),
        benefits=(
            "Up to 250 students and 15 staff",
            "One school campus",
            "Admissions and student records",
            "Fees, attendance and exams",
            "Secure parent portal",
        ),
    ),
    PublicPackage(
        slug="professional", name="Professional", tagline="More connected tools for growing schools.",
        monthly_price=Decimal("119000"), annual_price=Decimal("1190000"),
        benefits=(
            "Up to 1,000 students and 75 staff",
            "Up to 2 school campuses",
            "Everything in Starter",
            "Parent SMS module (credits separate)",
            "Homework, library and inventory",
            "Hostel, transport and discipline",
        ),
        is_featured=True,
    ),
    PublicPackage(
        slug="enterprise", name="Enterprise", tagline="A tailored setup for larger school groups.",
        monthly_price=None, annual_price=None,
        benefits=(
            "Unlimited students, staff and campuses",
            "Everything in Professional",
            "Advanced reports and payroll",
            "Tailored configuration and rollout",
            "Scope and support agreed in a quotation",
        ),
    ),
)


def get_public_packages():
    """Return public packages; respect existing active/inactive CMS overrides."""
    existing = {
        entry.slug: entry
        for entry in PricingPlan.objects.filter(slug__in=[p.slug for p in PACKAGE_DEFAULTS])
    }
    results = []
    for fallback in PACKAGE_DEFAULTS:
        override = existing.get(fallback.slug)
        if override is None:
            results.append(fallback)
        elif override.is_active:
            results.append(PublicPackage(
                slug=override.slug,
                name=override.name,
                tagline=override.tagline,
                monthly_price=override.monthly_price,
                annual_price=override.annual_price,
                benefits=tuple(override.benefit_list),
                is_featured=override.is_featured,
            ))
    return results
