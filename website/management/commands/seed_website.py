from django.core.management.base import BaseCommand
from django.utils import timezone
from website.models import BlogPost, FAQ, Feature, PricingPlan, SiteSettings


FEATURES = [
    ("Students & admissions", "administration", "Organise admissions, student details, guardians and class assignments.", "Student profiles\nParent and guardian records\nClass assignments\nAdmissions"),
    ("Academics & examinations", "academics", "Manage subjects, classes, assessment records and report cards.", "Academic years and terms\nClass levels and streams\nExam entry and grading\nStudent report cards"),
    ("Fees & school finance", "finance", "Follow fee structures, invoices, payments and school expenses.", "Fee structures\nInvoices and payments\nReceipts\nFinancial reporting"),
    ("Attendance & timetables", "academics", "Support daily student and staff registers, and school schedules.", "Student attendance\nStaff attendance\nClass timetable\nTeacher timetable"),
    ("Staff & operations", "operations", "Keep staff profiles, payroll and school inventory organised.", "Staff records\nPayroll module\nSchool inventory\nSchool branches"),
    ("Parent portal & homework", "academics", "Give parents access to relevant school records and learning information.", "Parent portal\nResults access\nAttendance access\nHomework module"),
    ("Transport & boarding", "operations", "Manage school transport and hostel allocation workflows.", "Vehicles and routes\nHostel rooms and beds\nBoarding allocation\nDiscipline records"),
    ("Permissions & audit", "administration", "Control staff permissions and review important application activity.", "User roles\nAccess permissions\nAudit log\nOperational reports"),
    ("Library & learning resources", "academics", "Organise the school's learning resources alongside its academic records.", "Book catalogue\nBorrowing records\nLibrary activity\nResource management"),
    ("Reports & school insights", "administration", "Bring everyday school information together for easier review.", "Student summaries\nAttendance reporting\nAcademic results\nOperational insights"),
    ("WhatsApp results & parent updates", "academics", "Plan secure results sharing and school-to-parent messaging through an approved WhatsApp channel.", "Individual parent results updates\nVerified guardian contacts\nMessage delivery configuration\nPrivate learner data handling"),
    ("Bulk SMS communication", "operations", "Prepare school announcements, reminders and term messages for authorised parents and guardians.", "Select classes or parent groups\nBulk announcements\nAttendance and fee reminders\nProvider credit and delivery review"),
    ("School announcements & calendar", "operations", "Keep the school community informed about important activities and dates.", "Term calendar\nSchool notices\nExam timetable communication\nParent meetings"),
]

FAQS = [
    ("Is School Link Academy designed for Tanzanian schools?", "Yes. Our product's existing modules cover everyday academic and administrative workflows used in Tanzania."),
    ("Can our school request a demonstration?", "Yes. Complete the demo enquiry form on our contact page and the WorldLink team will review your request."),
    ("Are subscription prices final?", "Not yet. We'll provide a quotation after understanding your school's needs and the modules it requires."),
    ("Does the product include parent access?", "The existing school-management application includes a parent portal. Access is managed by each school's authorised users."),
    ("Can you help us move from spreadsheets or paper records?", "We can discuss data preparation and migration during onboarding. The exact migration scope, checks and responsibilities are confirmed in a proposal."),
    ("Can School Link be used across more than one campus?", "We can assess campus structures and shared reporting requirements. Multi-campus capabilities and any extra development must be confirmed during technical scoping."),
    ("Is training included?", "We discuss setup, training and support needs with each school. The quotation will make clear what is included."),
    ("How is student information protected?", "The school-management application is separate from this public marketing site. Access rules, hosting and data-handling responsibilities should be reviewed during onboarding."),
    ("Can we send examination results to parents on WhatsApp?", "Schools can discuss individual results notifications through an approved WhatsApp provider. Delivery depends on the school app setup, guardian verification, consent and messaging configuration."),
    ("Does School Link Academy support bulk SMS for parents?", "Bulk SMS announcements can be discussed for classes, selected parent groups or approved guardian contacts. An SMS provider, sufficient messaging credit and consent are required."),
    ("Can parents receive attendance or fee reminders?", "Attendance and fee communication workflows can be assessed during a demo. Exact automation rules, message templates and provider costs are confirmed for each school."),
    ("Can we use both English and Kiswahili?", "The public website offers English and simple Kiswahili. Languages available inside the separate school-management application are confirmed in a demonstration."),
]


MORE_ARTICLES = [
    {"slug": "parents-results-whatsapp-schools-tanzania", "title": "Keeping parents informed: exam results and WhatsApp",
     "excerpt": "How schools can plan convenient result notifications while protecting learner information.",
     "body": "Parents want to understand how their children are progressing at school. Clear, timely updates help families support learners without unnecessary journeys to the school office.\n\nWith a suitable WhatsApp messaging provider, a school can discuss sending result notifications to verified parents or guardians. The school should first agree who can view a learner's results, how contacts are verified and how messages will be protected.\n\nA good workflow starts with approved marks and report cards, checks the guardian contact, and sends only the information authorised by the school. Individual student results should never be posted to an open group.\n\nSchool Link Academy helps schools explore this connected approach. Provider fees, templates and setup need to be confirmed during onboarding."},
    {"slug": "bulk-sms-parent-communication-schools", "title": "Bulk SMS for schools: messages that parents actually need",
     "excerpt": "Practical examples of school notices, term reminders and group announcements by SMS.",
     "body": "Not every parent checks email every day. SMS is a useful channel for short updates, especially when the message should reach many guardians.\n\nSchool-wide announcements can include opening dates, parent meetings, examination schedules and changes to the timetable. Smaller groups may need class-specific reminders.\n\nBefore sending, school staff should review recipient groups, message wording, the sender name, consent and available SMS credit. Avoid including personal student data in bulk broadcasts.\n\nAsk the WorldLink team how bulk SMS communication could fit your school's administrative workflow and what provider setup would be required."},
    {"slug": "choosing-school-management-system-tanzania", "title": "What to check before choosing school management software",
     "excerpt": "A practical checklist for records, staff roles, fees, exams and school onboarding.",
     "body": "A good school system should fit the work teachers and administrators actually do. Start by listing the tasks that cause the most delays.\n\nCheck student admissions, class and guardian records, subjects, marks, report cards, attendance, fee statements, receipts and staff roles. Ask what happens when a student changes class or a fee payment needs correcting.\n\nMake sure each member of staff sees only the information they need. Discuss how existing records will be imported, who will check them and how staff will be trained.\n\nFinally, ask how the school will communicate with parents and how data backups, support and maintenance are handled. School Link Academy can be demonstrated against these questions before a quotation is agreed."},
]


INTRODUCTORY_ARTICLE = {
    "slug": "schoolink-academy-tanzania-schools",
    "title": "School Link Academy: School Management for Tanzanian Schools",
    "excerpt": (
        "Discover how School Link Academy helps schools organise student records, "
        "academics, attendance, fees and communication in one connected system."
    ),
    "body": (
        "Running a school involves more than classroom teaching. Admissions, student records, "
        "attendance, examinations, fee follow-up and parent communication all need care and coordination. "
        "School Link Academy is a school-management platform developed by WORLD LINK SECURITY SYSTEMS "
        "with these everyday workflows in mind.\n\n"
        "One place for school records\n\n"
        "School Link Academy brings together areas such as student admissions, guardian details, "
        "class organisation and staff records. Instead of looking for information across disconnected "
        "documents, authorised school staff can work from a shared system.\n\n"
        "Academics and attendance\n\n"
        "The platform covers academic workflows including subjects, assessment records, "
        "report cards and attendance. Schools can discuss their existing processes with the "
        "WorldLink team during a demonstration to understand how the available modules fit.\n\n"
        "Fees and school operations\n\n"
        "Fee structures, invoices, payments and reporting are also part of the School Link product scope. "
        "A school can request a walkthrough of the relevant features and an individual quotation.\n\n"
        "A practical approach for Tanzanian schools\n\n"
        "Primary schools, secondary schools and schools operating across multiple campuses have "
        "different needs. School Link Academy focuses on connecting core information while allowing "
        "each school to discuss onboarding, permissions and implementation with WorldLink.\n\n"
        "Want to see School Link Academy? Visit the Contact page to request a guided demonstration "
        "and discuss your school's requirements."
    ),
}


class Command(BaseCommand):
    help = "Load initial website content without replacing CMS edits on subsequent runs."

    def handle(self, *args, **options):
        SiteSettings.objects.get_or_create(pk=1)
        from django.utils.text import slugify
        for order, (title, category, description, highlights) in enumerate(FEATURES, start=1):
            Feature.objects.get_or_create(slug=slugify(title), defaults={
                "title": title, "category": category, "description": description,
                "highlights": highlights, "sort_order": order, "is_featured": order <= 6,
            })
        PricingPlan.objects.get_or_create(slug="school-quotation", defaults={
            "name": "School Plan", "tagline": "A quotation matched to your school's requirements.",
            "benefits": "Student and staff management\nAcademic and financial modules\nSetup and onboarding discussion\nSupport scope by agreement",
            "is_featured": True,
        })
        for order, (question, answer) in enumerate(FAQS, start=1):
            FAQ.objects.get_or_create(question=question, defaults={"answer": answer, "sort_order": order})
        BlogPost.objects.get_or_create(
            slug=INTRODUCTORY_ARTICLE["slug"],
            defaults={
                "title": INTRODUCTORY_ARTICLE["title"],
                "excerpt": INTRODUCTORY_ARTICLE["excerpt"],
                "body": INTRODUCTORY_ARTICLE["body"],
                "published": True,
                "published_at": timezone.now(),
            },
        )
        for entry in MORE_ARTICLES:
            BlogPost.objects.get_or_create(slug=entry["slug"], defaults={**entry, "published": True, "published_at": timezone.now()})
        self.stdout.write(self.style.SUCCESS("School Link Academy website content is ready. Existing CMS edits were preserved."))
