# Software Library Multi-Tenant SaaS Implementation Plan

## Executive Summary

Transform the Django starter template into a **Software Library SaaS** - a multi-tenant application for teams to track SaaS subscriptions, lifetime deals, WordPress plugins, and desktop software with financial tracking, renewal management, and team collaboration.

## Key Features

- **Multi-tenant architecture** with team-based data isolation
- **Track 4 software types**: SaaS Subscriptions, Lifetime Deals, WordPress Plugins, Desktop Software
- **Comprehensive renewal intervals**: Weekly, bi-weekly, monthly, quarterly, bi-annual, yearly, 2/3/5 years, custom intervals (any # of months)
- **Financial management**: Initial costs, renewal tracking, automatic annual cost calculations across all intervals
- **Team collaboration**: Multiple teams per user with role-based permissions (Owner, Admin, Member, Viewer)
- **Dashboard analytics**: Total apps, monthly costs, expiring subscriptions, LTD counts
- **Dark theme UI**: Purple/cyan color scheme matching provided screenshots
- **Category & tag organization**: Flexible classification system
- **Vendor/owner tracking**: Maintain software vendor information
- **User profile & preferences**: Extended in users app with avatar, timezone, notification settings
- **Secure credential storage**: Encrypted auth tokens/API keys using django-cryptography
- **Payment system ready**: Subscription model structure for future Stripe integration

## Architecture Overview

### Technology Stack
- **Backend**: Django 5.2.9 with email-based CustomUser authentication
- **API**: Django Ninja 1.5.1 for RESTful endpoints
- **Frontend**: Tailwind CSS 4.x + DaisyUI 5.x with dark theme customization
- **Database**: PostgreSQL (production) / SQLite (development)
- **File Storage**: Local media files for logos (with S3 option)
- **Task Queue**: Celery + Redis for renewal notifications (deferred to future phase)

### Multi-Tenancy Model
- **Shared database** with team-scoped row-level filtering
- Users belong to multiple teams via `TeamMembership` junction table
- All app data filtered by `team` foreign key in ORM queries
- Role-based permissions enforced at view/API layer

---

## Implementation Phases

### Phase 1: Database Models (Priority: Critical)

**File**: `library/models.py`

Create Django app and define core models:

1. **Team** - Multi-tenant organization model
   - UUID primary key, name, slug, description, logo
   - Subscription tier tracking (free, pro, enterprise)
   - Settings: currency, date_format
   - Foreign keys: created_by → CustomUser

2. **TeamMembership** - Junction table for team access
   - Many-to-many relationship: Team ↔ CustomUser
   - Role field: OWNER, ADMIN, MEMBER, VIEWER (TextChoices)
   - Track invited_by, joined_at, is_active

3. **Category** - Software categories (Design Tool, Productivity, etc.)
   - Name, slug, icon, color hex
   - Global categories (not team-scoped)

4. **Tag** - Flexible tagging system
   - Team-scoped tags for custom organization
   - Name, slug, color

5. **Owner** - Software vendors/publishers
   - Team-scoped vendor tracking
   - Name, website, support_email, logo

6. **App** - Core software tracking entity (matches Supabase schema)
   - Basic: name, slug, description, logo, team FK
   - URLs: app_url, login_url
   - Type: AppType enum (SAAS, LTD, WORDPRESS, DESKTOP, MOBILE, OTHER)
   - Financial: initial_cost, renewal_cost, currency, renewal_frequency, custom_interval_months
   - Dates: purchase_date, renewal_date, last_renewal_date
   - Flags: is_lifetime_deal, is_active, is_trial
   - Relationships: category FK, owner FK, tags M2M
   - Computed property: `days_until_renewal`, `annual_cost`

   **Renewal Frequency Options** (RenewalFrequency TextChoices):
   - `WEEKLY` = 'weekly' → Every 7 days
   - `BIWEEKLY` = 'biweekly' → Every 14 days
   - `MONTHLY` = 'monthly' → Every month (30 days)
   - `QUARTERLY` = 'quarterly' → Every 3 months
   - `BIANNUAL` = 'biannual' → Every 6 months
   - `YEARLY` = 'yearly' → Every 12 months
   - `TWO_YEARS` = 'two_years' → Every 2 years
   - `THREE_YEARS` = 'three_years' → Every 3 years
   - `FIVE_YEARS` = 'five_years' → Every 5 years
   - `CUSTOM` = 'custom' → User-defined interval (uses custom_interval_months field)
   - `ONE_TIME` = 'one_time' → No renewal (one-time purchase)

   **Custom Interval Field**:
   - `custom_interval_months` (IntegerField, null=True, blank=True) → For CUSTOM frequency
   - Allows any interval like 18 months, 4 months, etc.
   - Only used when renewal_frequency = 'custom'

   **Annual Cost Calculation Logic**:
   ```python
   def annual_cost(self):
       if self.is_lifetime_deal or self.renewal_frequency == 'one_time':
           return 0

       months_map = {
           'weekly': 0.23,      # ~1 week in months
           'biweekly': 0.46,    # ~2 weeks in months
           'monthly': 1,
           'quarterly': 3,
           'biannual': 6,
           'yearly': 12,
           'two_years': 24,
           'three_years': 36,
           'five_years': 60,
           'custom': self.custom_interval_months or 1,
       }

       months = months_map.get(self.renewal_frequency, 12)
       return (Decimal('12.0') / Decimal(str(months))) * self.renewal_cost
   ```

7. **AuthToken** - Secure credential storage **with encryption**
   - App FK, credential_type, key_name
   - Use `django-cryptography` for field-level encryption
   - Encrypted fields: `encrypted_value` (EncryptedTextField)
   - expires_at, last_used tracking
   - **Security**: Encryption key stored in environment variable

8. **Subscription** - Payment history tracking
   - App FK, amount, payment_date, period_start, period_end, status

9. **BusinessMetadata** - Additional business context
   - OneToOne with App, department, license_count, primary_user

**Managers**: Create custom `AppManager` with `.for_team()`, `.active()`, `.expiring_soon()` methods

**Migration Strategy**:
```bash
python manage.py startapp library
python manage.py makemigrations library
python manage.py migrate library
python manage.py seed_categories  # Management command
```

---

### Phase 2: Forms and Validation

**File**: `library/forms.py`

Create Django forms with team-scoped querysets:

1. **TeamForm** - Create/edit teams
2. **AppForm** - Comprehensive app creation/editing with all fields
3. **AppQuickAddForm** - Simplified form for fast entry
4. **TeamInvitationForm** - Invite users to team

**Renewal Frequency UI Logic**:
- Dropdown shows all frequency options
- When "Custom" selected: Show additional numeric input for months
- JavaScript: Toggle visibility of custom_interval_months field
- Validation: If frequency = 'custom', custom_interval_months must be > 0

---

### Phase 3: Views and URL Routing

**File**: `library/views.py`

Build Class-Based Views with custom mixins for team-based permissions.

**URL Structure**:
```
/library/teams/ → Team list
/library/teams/create/ → Create team
/library/<team_slug>/ → Dashboard
/library/<team_slug>/apps/ → App list
/library/<team_slug>/apps/add/ → Create app
/library/<team_slug>/apps/<slug>/ → App detail
/library/<team_slug>/apps/<slug>/edit/ → Edit app
```

---

### Phase 4: Template Structure

**Directory**: `theme/templates/library/`

**Main Templates**:
1. **dashboard.html** - Team dashboard with stats
2. **app_list.html** - Searchable/filterable app grid
3. **app_detail.html** - Full app information page
4. **app_form.html** - Create/edit form
5. **team_list.html** - User's teams
6. **team_detail.html** - Team settings

**Component Templates**: app_card, stats_card, renewal_alert

---

### Phase 5: Styling and Theme

**File**: `theme/static_src/src/styles.css`

Custom DaisyUI theme with purple/cyan dark colors:
- Primary: #a855f7 (Purple)
- Secondary: #06b6d4 (Cyan)
- Base-100: #0f172a (Very dark blue)
- Base-200: #1e293b (Dark slate)

---

### Phase 6-10: Admin, Permissions, API, Landing Page, User Profiles

See full plan document for complete details on remaining phases.

---

## Additional Python Requirements

```txt
Pillow==11.1.0                    # Image handling
django-cryptography==1.1          # Field encryption
pandas==2.2.3                     # Data export
openpyxl==3.1.5                   # Excel export
django-filter==24.3               # Advanced filtering
python-slugify==8.0.4             # Better slugs
```

---

## Configuration Updates

### Settings (`config/settings/base.py`)

```python
INSTALLED_APPS = [
    # ... existing apps ...
    'library',  # Add this
]

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

LOGIN_REDIRECT_URL = '/library/teams/'
```

### URLs (`config/urls.py`)

```python
urlpatterns = [
    # ... existing patterns ...
    path('library/', include('library.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

## Implementation Checklist

### Phase 1: Core Setup
- [ ] Create library app
- [ ] Add library to INSTALLED_APPS
- [ ] Create all models
- [ ] Create managers and enums
- [ ] Run migrations
- [ ] Update requirements.txt
- [ ] Configure media files

### Phase 2: Admin & Data
- [ ] Create admin classes
- [ ] Register all models
- [ ] Test admin interface
- [ ] Create seed data

### Phase 3: Forms & Views
- [ ] Create forms
- [ ] Create permission mixins
- [ ] Create all views
- [ ] Configure URLs

### Phase 4-10
See full implementation plan for complete checklist.

---

## Success Metrics

Upon completion:
1. ✅ Support multiple teams per user with role-based access
2. ✅ Track SaaS, LTD, WordPress, and Desktop software
3. ✅ Display dashboard with stats matching screenshots
4. ✅ Purple/cyan dark theme throughout
5. ✅ Calculate monthly/annual costs automatically
6. ✅ Alert users about upcoming renewals
7. ✅ Full CRUD operations with team isolation
8. ✅ Logo uploads for teams, owners, and apps
9. ✅ Filter apps by type, category, status
10. ✅ API endpoints for external integrations

---

## Timeline Estimate

- **MVP**: 5-7 days (Phases 1-6)
- **Full Feature Set**: 9-11 days
- **Production Ready**: 12-14 days

---

**See full detailed plan at** [`/home/elleon003/.claude/plans/proud-noodling-reef.md`] for complete implementation details.
