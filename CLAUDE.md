# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Software Library SaaS** - A multi-tenant Django application for teams to track and manage their software subscriptions, lifetime deals, WordPress plugins, and desktop software. Features comprehensive financial tracking, renewal management, team collaboration with role-based permissions, and a modern dark-themed UI with purple/cyan accents.

Built on a production-ready Django starter with email-based authentication, Tailwind CSS + DaisyUI, Django Social Auth, and Cloudflare Turnstile CAPTCHA protection.

## Development Commands

### Local Development Setup
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Tailwind dependencies
python manage.py tailwind install

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### Development Server
```bash
# Recommended: Run both Django and Tailwind in one command
python manage.py tailwind dev

# Alternative: Run separately in different terminals
python manage.py runserver
python manage.py tailwind start
```

### Database Operations
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### Frontend Development
```bash
# Install Tailwind dependencies
python manage.py tailwind install

# Start Tailwind watcher (development)
python manage.py tailwind start

# Build for production
python manage.py tailwind build
```

### Docker Development
```bash
# Basic setup (Django + PostgreSQL + Redis)
docker compose up --build

# With Tailwind development (recommended for frontend work)
docker compose --profile dev up --build

# Run migrations in Docker
docker compose exec web python manage.py migrate

# Create superuser in Docker
docker compose exec web python manage.py createsuperuser

# View logs
docker compose logs -f web
```

**Docker Services:**
- **db**: PostgreSQL 15 with health checks
- **redis**: Redis 7-alpine for caching
- **web**: Django application (Python 3.12 + Node.js build)
- **tailwind**: CSS compilation (dev profile only)

## Architecture

### Settings Structure
- **Split settings architecture**: `config/settings/base.py`, `development.py`, `production.py`
- **Environment-based configuration**: Uses environment variables with sensible defaults
- **Development vs Production**: Automatic security settings based on environment

### Authentication System
- **Custom User Model**: `users.CustomUser` with email as primary identifier
- **Social Authentication**: Django Social Auth with Google and LinkedIn OAuth2 support
- **CAPTCHA Protection**: Cloudflare Turnstile integration for forms
- **Session-based**: Uses Django's built-in session authentication

### Frontend Stack
- **Tailwind CSS 4.x**: Utility-first CSS framework
- **DaisyUI 5.x**: Component library built on Tailwind
- **django-tailwind**: Integration with live reload
- **PostCSS**: CSS processing with plugins

### Database Configuration
- **Development**: SQLite (default)
- **Production**: PostgreSQL support with environment variables
- **Docker**: PostgreSQL 15 container with health checks and Redis 7-alpine
- **Multi-tenancy**: Shared database with team-scoped row-level filtering via ORM

### Media Files
- **Storage**: Local filesystem (development) with optional S3 support (production)
- **Uploads**: Team logos, owner logos, app logos, user avatars
- **Location**: `media/` directory (configurable via MEDIA_ROOT)

## Key Apps and Models

### Users App (`users/`)
- **CustomUser**: Email-based authentication model with avatar, timezone, notification_preferences
- **CustomUserManager**: Manager for email-based user creation (users/models.py:5)
- **Authentication views**: Register, login, logout, dashboard, settings (users/views.py)
- **User Profile**: Avatar uploads, timezone selection, notification preferences

### Library App (`library/`) - MAIN APPLICATION
Multi-tenant software tracking system with the following models:

- **Team**: Multi-tenant organization model with UUID, subscription tiers, team settings
- **TeamMembership**: Junction table for team access with roles (Owner, Admin, Member, Viewer)
- **Category**: Global software categories (Design Tool, Productivity, etc.) with colors and icons
- **Tag**: Team-scoped flexible tagging system for custom organization
- **Owner**: Software vendors/publishers tracking (team-scoped)
- **App**: Core software tracking entity with:
  - Software types: SaaS, Lifetime Deal, WordPress Plugin, Desktop Software, Mobile App
  - Comprehensive renewal intervals: Weekly, bi-weekly, monthly, quarterly, bi-annual, yearly, 2/3/5 years, custom intervals
  - Financial tracking: initial cost, renewal cost, currency, automatic annual cost calculations
  - Dates: purchase date, renewal date, trial end date
  - Flags: is_lifetime_deal, is_active, is_trial
  - Computed properties: days_until_renewal, annual_cost
- **AuthToken**: Encrypted credential storage using django-cryptography
- **Subscription**: Payment history tracking
- **BusinessMetadata**: Department, license count, ROI tracking

**Key Features**:
- Multi-tenant architecture with team-based data isolation
- Role-based permissions (Owner, Admin, Member, Viewer)
- Dashboard with statistics and charts
- Dark theme UI with purple (#a855f7) and cyan (#06b6d4) accents
- Renewal notifications and expiration tracking
- Logo uploads for teams, owners, and apps

### Theme App (`theme/`)
- **Template organization**: Base templates with partials system
- **Dark theme**: Custom DaisyUI theme "darkLibrary" with purple/cyan colors
- **Static file handling**: Tailwind CSS 4.x compilation and distribution
- **Component templates**: Reusable UI components in partials/

### URL Structure
- `/`: Landing page (Software Library sales page)
- `/users/register/`: User registration
- `/users/login/`: User login
- `/users/logout/`: User logout
- `/users/settings/`: User profile and preferences (login required)
- `/library/teams/`: Team list and selection (login required)
- `/library/teams/create/`: Create new team
- `/library/<team_slug>/`: Team dashboard with stats
- `/library/<team_slug>/apps/`: App list with filters
- `/library/<team_slug>/apps/add/`: Add new app
- `/library/<team_slug>/apps/<slug>/`: App detail view
- `/library/<team_slug>/apps/<slug>/edit/`: Edit app
- `/admin/`: Django admin panel

## Environment Configuration

### Required Environment Variables
```bash
SECRET_KEY=your-secret-key
DEBUG=True  # False for production
DJANGO_SETTINGS_MODULE=config.settings.development
```

### Optional Environment Variables
```bash
# Database (defaults to SQLite)
DB_ENGINE=django.db.backends.postgresql
DB_NAME=database_name
DB_USER=database_user
DB_PASSWORD=database_password
DB_HOST=localhost
DB_PORT=5432

# Django Social Auth - OAuth Provider Configuration
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
LINKEDIN_CLIENT_ID=your-linkedin-client-id
LINKEDIN_CLIENT_SECRET=your-linkedin-client-secret

# Turnstile CAPTCHA
TURNSTILE_SITE_KEY=your-turnstile-site-key
TURNSTILE_SECRET_KEY=your-turnstile-secret-key

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email
EMAIL_HOST_PASSWORD=your-password

# Media Files (for logo uploads)
MEDIA_ROOT=/path/to/media
MEDIA_URL=/media/

# Encryption (for secure credential storage)
DJANGO_CRYPTOGRAPHY_KEY=your-encryption-key  # Generate with cryptography.fernet.Fernet.generate_key()

# AWS S3 (optional, for cloud storage)
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_STORAGE_BUCKET_NAME=your-bucket-name
AWS_S3_REGION_NAME=us-east-1
```

## Development Workflows

### Adding New Features
1. Create Django app: `python manage.py startapp myapp`
2. Add to `INSTALLED_APPS` in `config/settings/base.py`
3. Create models and run migrations
4. Add templates to `theme/templates/`
5. Configure URLs in app and include in `config/urls.py`

### Styling and Templates
1. Edit CSS in `theme/static_src/src/styles.css`
2. Templates extend `base.html` with `{% extends 'base.html' %}`
3. Use DaisyUI components and Tailwind utilities
4. Partials in `theme/templates/partials/` for reusable components

### Social Authentication Setup
1. Configure OAuth providers (Google, LinkedIn)
2. Set environment variables for client credentials
3. Authentication backends configured in `base.py` (line 123-127)
4. URLs included via `social_django.urls` (config/urls.py:11)
5. Google: `/complete/google-oauth2/` callback URL
6. LinkedIn: `/complete/linkedin-oauth2/` callback URL

### Testing Locally
- Use test Turnstile keys for development:
  - Site Key: `1x00000000000000000000AA`
  - Secret Key: `1x0000000000000000000000000000000AA`

## Important Files and Locations

### Configuration
- **Main configuration**: `config/settings/base.py`
- **URL routing**: `config/urls.py`, `users/urls.py`, `library/urls.py`
- **Package deps**: `requirements.txt`, `theme/static_src/package.json`

### Library App (Main Application)
- **Models**: `library/models.py` - All database models for software tracking
- **Views**: `library/views.py` - CBVs for dashboard, CRUD operations
- **Forms**: `library/forms.py` - Team and app forms with validation
- **Admin**: `library/admin.py` - Django admin configuration
- **Permissions**: `library/permissions.py` - Team-based access control
- **Managers**: `library/managers.py` - Custom querysets for team scoping
- **Enums**: `library/enums.py` - TextChoices for app types, renewal frequencies, roles

### Users App
- **User model**: `users/models.py` - CustomUser with avatar, timezone, preferences

### Templates
- **Base templates**: `theme/templates/base.html`
- **Library templates**: `theme/templates/library/` - Dashboard, app list, app detail, forms
- **Library components**: `theme/templates/library/components/` - app_card, stats_card, renewal_alert
- **Partials**: `theme/templates/partials/` - Header with team switcher, footer

### Frontend
- **Static files**: `theme/static_src/`
- **Styles**: `theme/static_src/src/styles.css` - DaisyUI darkLibrary theme
- **Tailwind config**: `theme/static_src/tailwind.config.js`

### Documentation
- **Implementation plan**: `docs/IMPLEMENTATION_PLAN.md` - Full development roadmap
- **Schema reference**: `docs/supabase-schema-qzdxhwsujkaivysqdqgg.png` - Database schema diagram

## Production Deployment

### Required Steps
```bash
# Set production environment
export DJANGO_SETTINGS_MODULE=config.settings.production

# Install dependencies
pip install -r requirements.txt

# Collect static files
python manage.py collectstatic

# Build CSS
python manage.py tailwind build

# Run migrations
python manage.py migrate
```

### Security Notes
- Production settings automatically enable SSL redirects and secure cookies
- Custom user model requires proper email validation
- CAPTCHA protection recommended for production forms
- Social auth requires proper OAuth callback URLs