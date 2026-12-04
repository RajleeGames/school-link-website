# School Link Academy — Premium Public Website

## Phase 18 — public registrations and WorldLink approval

The public registration form is **`/register/`** on this website. It sends
applicant and school details to the *separate* School Link Academy server's
WorldLink approval queue. It does not create a login or store student records.

**Website server environment** (port 8001 in local development):

```powershell
$env:SCHOOLINK_ACADEMY_INTAKE_URL="http://127.0.0.1:8000/integrations/website/applications/"
$env:SCHOOLINK_WEBSITE_INTAKE_SECRET="USE_THE_SAME_LONG_PRIVATE_RANDOM_SECRET"
```

**Academy server environment** (port 8000 in local development):

```powershell
$env:SCHOOLLINK_MULTI_SCHOOL_ENABLED="true"
$env:SCHOOLLINK_PUBLIC_SCHOOL_APPLICATIONS_ENABLED="true"
$env:SCHOOLLINK_WEBSITE_INTAKE_SECRET="USE_THE_SAME_LONG_PRIVATE_RANDOM_SECRET"
```

Use HTTPS for the Academy URL in production; HTTP is only accepted for local
development. Both environment secret values must match; keep them on the
server, out of Git and browser code. Apply the Academy's additive
`schools.0012` migration to the existing Academy database before accepting
applications. WorldLink must independently verify the applicant before
approval; a reviewed school receives a private expiring password-setup link.
See `PHASE18_SETUP.md` in the **separate Academy ZIP** for installation details.

A complete **Django-powered public website** for School Link Academy, developed by **WORLD LINK SECURITY SYSTEMS** for schools in Tanzania. This website is a **separate project** from the private school-management software in `RajleeGames/school-link-academy`.

## Included

- **V6:** School Link crest replaces letter placeholders in the laptop, school workspace, academic report and parent-message interface; CMS feature cards use a consistent SVG icon library instead of initial letters.
- **V6:** polished WhatsApp-style interactive preview with illustrative photographic avatars, contact search, conversation filters, sent/received bubbles and local-only message composition; no real chats or student records are used.
- **V6:** dedicated `/security/` page and homepage trust section explaining permissions, record handling, hosting, recovery, student privacy and responsible parent messaging without promising perfect security.
- **V6:** informative desktop navigation, two WorldLink phone lines, colour-accurate Facebook, YouTube, TikTok, X, Instagram and LinkedIn icons, redesigned social/footer details and clear contact options. Every link is visible; when an official social profile has **not** been entered in the CMS, it opens a labelled platform search rather than pretending an unverified account is official.
- **V6:** global CSS hover refinements, small-screen improvements and additional plain-language English/Kiswahili translations. The legal-page CTA text visibility is fixed in both languages.
- Responsive, polished multi-page website with a detailed laptop, phone, and report-card presentation; smooth dropdowns, FAQs, and mobile menu.
- V5: straight, responsive role-based product workspace (School leaders / Teachers / Parents), with useful module labels, task lists, and no invented school metrics. Role tabs update both the explanation and the preview.
- V5: richer homepage laptop interface with school tasks, categories, daily workflow preview, accompanying mobile family portal, and report card.
- V5: actual Privacy Policy (`/privacy/`) and Terms & Conditions (`/terms/`) pages with clear information about the *public marketing website* and separate school system, links from the footer and contact form, search metadata and sitemap entries. **Review legal wording and hosting/provider facts before public deployment.**
- V5: brand-color social icons for real WorldLink profiles, with URL fields configurable through `/admin/` and no invented accounts. The verified company website link is always available.
- Home, Features, Solutions, How It Works, Pricing, About, Contact, Insights, and **working website search**.
- **New Parent Communication page** (`/parent-communication/`): a WhatsApp-style interactive desktop/mobile preview with four fictional contacts, contact search, Results/Notices filters, selectable conversations and a local-only sample-message composer. It is an illustrative demonstration, not a live WhatsApp connection.
- More useful product stories throughout the Home, Features, Solutions, About, How It Works and Contact pages, supported by two additional responsive school and family photos.
- Official blue-and-gold School Link Academy crest provided by Miraji, plus official WorldLink blue/white icons and a matching compact SVG favicon.
- Dedicated parent-communication areas for WhatsApp exam results, bulk SMS notices, reminders and approved guardian communication.
- English (UK flag) and simple Kiswahili (Tanzania flag) buttons, using bundled SVG flag images that display even on Windows browsers without flag emoji support. The visitor's language choice is remembered across pages. Built-in pages, feature descriptions, FAQs and introductory articles have translation entries in `static/js/translations.js`.
- Back-to-top button, refined dropdown navigation, clearer contact form, stronger footer and optional social media links.
- Website CMS via `/admin/`: edit features, pricing plans, FAQs, articles, site contact details, school and WorldLink logo uploads, verified social links, and the school-portal destination.
- Genuine demo/pricing enquiries saved to a **separate** website database; enquiry statuses and private staff notes in the admin.
- Contact form CSRF protection, simple submission throttling, and spam honeypot.
- Search-engine friendly page titles, descriptions, canonical URLs, schema.org JSON-LD, sitemap, and robots.txt.
- **One global stylesheet** at `static/css/app.css` shared by every public page; behavior in `static/js/app.js` and text translations in `static/js/translations.js`.
- Initial content seeding command and Django tests.
- A published introductory School Link article at `/blog/schoolink-academy-tanzania-schools/` created during migration; the legacy slug is intentionally retained for old links.
- Refined navy/blue/white product website design with responsive layouts, small readable typography, subtle scroll reveals and hover feedback. Full-width calls to action now use a lightweight bundled classroom photograph, a dark accessible overlay and a subtle scroll-controlled parallax effect; reduced-motion visitors see a stationary picture.
- Detailed Features filtering, school-type comparison, onboarding timeline, quotation explanation, company story and clearer contact form.
- Motion respects the visitor's reduced-motion setting; content remains visible when JavaScript is disabled.
- Every added marketing paragraph and interface label has a simple Kiswahili translation in `static/js/translations.js`, with live conversation-preview translations handled in `static/js/app.js` when the Tanzania flag is selected.

### Classroom photograph and language flags

- The CTA classroom photo is `static/assets/classroom-parallax.webp` (optimized for fast loading) and is reused on every public page through **the one shared stylesheet** `static/css/app.css`.
- The slight vertical photo movement is controlled by `static/js/app.js` while scrolling. It automatically pauses motion if the device asks for reduced motion.
- Both flags are real bundled SVG files, `static/assets/flag-uk.svg` and `static/assets/flag-tanzania.svg`; there is no external CDN and no emoji/font dependency.
- To swap the classroom scene later, replace `classroom-parallax.webp` with another suitable image of the same name. Keep the dark overlay so text stays readable in English and Kiswahili.

### New school photography and interactive messages

- `static/assets/school-team.webp` shows an illustrative Tanzanian school team reviewing records; `static/assets/parent-updates.webp` shows an illustrative family checking a phone. Both are optimized for the web and reusable across public pages.
- The parent communication mockup is a complete HTML/CSS/JavaScript preview in `templates/website/parent_chat_demo.html` (included on the Home page and the new Parent Communication page).
- Visitors can search and filter fictional contacts, select chats, and type a sample message. Typed messages remain **only in the browser tab's memory**; there are no API calls, WhatsApp delivery, real phone numbers, or student records.
- The conversation list becomes a horizontally scrollable selector on narrow mobile screens, with the selected conversation underneath. The same global CSS file styles both versions.

## Start on Windows in VS Code (PowerShell)

1. Extract this ZIP **directly** into a short folder like:

   `C:\Users\user\worldlink-projects\school-link-academy`

   **Do not create an extra nested folder inside it.** The `manage.py` file should be directly inside `school-link-academy`.

2. Open that folder in VS Code. In its PowerShell terminal run the following commands **one by one**:

   ```powershell
   cd "C:\Users\user\worldlink-projects\school-link-academy"
   py -3 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_website
   python manage.py createsuperuser
   python manage.py runserver
   ```

3. Open:

   - Public website: http://127.0.0.1:8000/
   - Website backend: http://127.0.0.1:8000/admin/
   - Pricing: http://127.0.0.1:8000/pricing/
   - Demo form: http://127.0.0.1:8000/contact/
   - Website search: http://127.0.0.1:8000/search/?q=SMS
   - Introduction article: http://127.0.0.1:8000/blog/schoolink-academy-tanzania-schools/
   - Parent messaging demo: http://127.0.0.1:8000/parent-communication/

   If PowerShell prevents activating a virtual environment, use `.\.venv\Scripts\python.exe manage.py runserver` and the corresponding `.venv` Python executable for other commands. Do not change your machine-wide execution policy just for this project.

4. In `/admin/` open **Website settings**:
   - **School logo:** Leave empty to use the supplied School Link Academy crest. Upload another PNG/JPG/WebP if needed.
   - **Developer logo:** Leave empty to use the supplied WorldLink icon. You can replace it with your own PNG/JPG/WebP; it appears in the footer, while supplied WorldLink branding is also used on the Contact and About pages.
   - **Social media:** Paste your **verified** Facebook, Instagram, TikTok, YouTube, X or LinkedIn profile URLs. Until you do, each colourful social icon opens a clearly labelled social-search page, not a fictitious "official" account.
   - **Phone numbers:** Primary `+255780850748` and secondary `+255761989473` are editable in Website settings. Both are in the top desktop utility strip, footer and contact page.
   - **Portal URL:** Add the separate school-management app URL once deployed. Until then, the portal button explains how to contact your team.

5. In the admin, use **Pricing plans**, **Features**, **Frequently asked questions**, **Blog posts**, and **Demo enquiries** to manage the site without editing code.

### Fixed: old blog URL returned 404

The original starter ZIP did not seed the introductory article, so
`/blog/schoolink-academy-tanzania-schools/` returned 404. This version has a
**data migration that safely creates the published introductory article when
you run `python manage.py migrate`**, even if you forget `seed_website`.
Run `python manage.py seed_website` after migration to add the full feature list,
questions and other articles. Existing CMS edits are preserved.
If an article with the same slug already exists as a draft, review its
**Published** checkbox and **Published at** date in `/admin/` before making it public.
The optional `?utm_source=chatgpt.com` query parameter does not cause a 404.

### Updating an existing School Link marketing website

Back up your current Django source and **keep the existing `db.sqlite3` or
production database configuration**. This ZIP does not contain a database or
secrets. Copy the updated website source over your marketing-site code, not
over a separate School Link school-management application. The public styling is
all in `static/css/app.css`; avoid merging an older copy over that file.

For Miraji's existing Windows folder, run these PowerShell commands with the
new V6 ZIP already in Downloads (do not delete the existing project folder):

```powershell
cd "C:\Users\user\worldlink-projects\schoolink-web-premium"
if (Test-Path .\db.sqlite3) { Copy-Item .\db.sqlite3 .\db.sqlite3.before-v6.bak }
Expand-Archive `
  -Path "$env:USERPROFILE\Downloads\School_Link_Academy_Django_Website_v6.zip" `
  -DestinationPath "C:\Users\user\worldlink-projects\schoolink-web-premium" `
  -Force
```

Then run:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_website
python manage.py check
python manage.py test website
python manage.py runserver
```

The seed command only creates **missing** features, FAQs, plans and blog
articles. It intentionally preserves content already edited
through the CMS. The UI's added content sections are visible immediately
after updating the templates and static assets.

### New legal and social pages

- `https://your-domain/privacy/` explains what the public enquiry form stores, how to request access/correction/deletion, and the distinction between this public site and the separately secured school application.
- `https://your-domain/terms/` covers use of this public website, product scope, external integrations, separate quotation and contract requirements, and Tanzanian law.
- Both pages have simple English/Kiswahili text in the same flag toggle. They are substantive pages, not placeholder popups. They should still be checked against WorldLink's actual live hosting and data-processing contracts before publication.
- WorldLink's exact social profiles could not be independently confirmed from its public website at build time. Enter verified URLs in `/admin/` → **Website settings**. Meanwhile the footer shows colour-branded icons with honest social-search destinations, and the official WorldLink website remains directly linked.
- The security page describes the safeguards to discuss and configure for each school; a marketing site cannot verify or guarantee the protection level of a future school data deployment. The local development settings use a placeholder secret and HTTP. For public deployment set `SCHOOLINK_DEBUG=0`, a long random `SCHOOLINK_SECRET_KEY`, production `SCHOOLINK_ALLOWED_HOSTS`, HTTPS, a reverse proxy and appropriate HSTS only after confirming TLS works. Run `python manage.py check --deploy` with the real deployment environment.

### English and Kiswahili

Use 🇬🇧 / 🇹🇿 in the header to switch languages; the choice is stored in the
visitor's browser and remains when changing pages. The translations use simple
Tanzanian Kiswahili. The original English content remains the source. Existing
built-in pages, default module descriptions, FAQ answers and included article
copy have Swahili entries in `static/js/translations.js`. If you add or rewrite
text **through the CMS**, add the new English/Swahili phrase to that dictionary
to translate it too. This translation changes website display text only and
does not translate school records or modify the separate school app.

### WhatsApp results and bulk parent SMS

These sections **describe school-platform capabilities for a demonstration**;
the **public marketing website does not send actual SMS or student results**.
To make messages deliver in the separate school-management app, you must set up
an authorised SMS gateway and/or WhatsApp Business messaging provider, sender
approval/templates where necessary, guardian contact verification, opt-in/
permission checks, message charges and private-learner data safeguards. Confirm
the real integration and any automation in a live school-app walkthrough before
advertising it as active for a school.

### User-uploaded logos on production

Uploaded logos are saved under `media/branding/`. In local DEBUG mode Django
serves `/media/` automatically. In production, point Nginx `/media/` to the
dedicated website `media/` directory and back up this directory alongside the
website database. Do not expose arbitrary uploaded files through a private
school-system path.

### Changing pricing

Pricing is intentionally **quotation-based** at first; this project does not invent subscription amounts or promise functionality not yet built. Edit or add plans in `/admin/` to display confirmed TZS prices, descriptions, and included modules. Clicking a plan's quotation button pre-fills the contact form.

### Separate databases and security

This public marketing website stores its own content and enquiries. **It does not access pupil records, payments, attendance, or school databases.** Your actual Schoolink School Management System should remain its own separately configured Django application, database, credentials, and URL. Sharing a server is possible with separate system users, database permissions and Nginx/Gunicorn services, but isolation is stronger when infrastructure is separated too.

### VPS / production checklist

- Use a fresh production `SCHOOLINK_SECRET_KEY`, set `SCHOOLINK_DEBUG=0`, specify actual `SCHOOLINK_ALLOWED_HOSTS` and `SCHOOLINK_CSRF_TRUSTED_ORIGINS` environment variables, and serve only over HTTPS.
- Use `requirements-production.txt` (Django, PostgreSQL adapter and Gunicorn), and point `config.wsgi:application` behind Nginx.
- Configure **a separate PostgreSQL database** (`SCHOOLINK_DB_ENGINE=postgresql`, `SCHOOLINK_DB_NAME`, `SCHOOLINK_DB_USER`, `SCHOOLINK_DB_PASSWORD`, `SCHOOLINK_DB_HOST`). Keep secrets outside Git.
- Run `python manage.py migrate`, `python manage.py seed_website`, `python manage.py collectstatic --noinput`, and create the administrator securely.
- Configure Nginx to serve `/static/` from `staticfiles/`, then proxy application requests to Gunicorn.
- Behind a trusted Nginx reverse proxy that sets `X-Forwarded-Proto` itself, `SCHOOLINK_TRUST_PROXY_HTTPS=1` enables Django's HTTPS detection. Confirm cookie, CSRF and redirect settings before enabling public traffic.
- Protect `/admin/` with strong passwords, limited users, HTTPS, network access controls or MFA, and backups of the **website database**. Configure email delivery and operational monitoring separately if needed.
- Update page content, school portal URL, privacy notices, and contact details before announcing the site. A public domain, verified Google Search Console ownership and a submitted sitemap are needed for normal Google indexing.

`*.env` values are ordinary environment variables, not automatically loaded from `.env.example`. Configure them in your process manager or environment. `SCHOOLINK_DEBUG=1` is for local development only.

## Tests

```powershell
python manage.py check
python manage.py test website
```

This package includes source code, migrations and assets, **not a production database, deployment, or purchased domain**. Existing WorldLink and school-management repositories are untouched.
