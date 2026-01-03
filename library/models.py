import uuid
from decimal import Decimal
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from .enums import (
    AppType, RenewalFrequency, TeamRole,
    SubscriptionTier, Currency, SubscriptionStatus
)
from .managers import AppManager, TeamMembershipManager


class Team(models.Model):
    """Multi-tenant organization model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='teams/logos/', blank=True, null=True)

    # Subscription info
    subscription_tier = models.CharField(
        max_length=20,
        choices=SubscriptionTier.choices,
        default=SubscriptionTier.FREE
    )

    # Team settings
    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        default=Currency.USD
    )
    date_format = models.CharField(max_length=20, default='%Y-%m-%d')

    # Tracking
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_teams'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class TeamMembership(models.Model):
    """Junction table for team access with roles"""
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='memberships')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='team_memberships'
    )
    role = models.CharField(
        max_length=20,
        choices=TeamRole.choices,
        default=TeamRole.MEMBER
    )

    # Tracking
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_invitations'
    )
    joined_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    objects = TeamMembershipManager()

    class Meta:
        unique_together = ['team', 'user']
        ordering = ['team', '-joined_at']

    def __str__(self):
        return f"{self.user.email} - {self.team.name} ({self.role})"


class Category(models.Model):
    """Global software categories"""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Icon class or emoji")
    color = models.CharField(max_length=7, default='#6366f1', help_text="Hex color code")

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Tag(models.Model):
    """Team-scoped flexible tagging system"""
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='tags')
    name = models.CharField(max_length=50)
    slug = models.SlugField(max_length=50)
    color = models.CharField(max_length=7, default='#8b5cf6', help_text="Hex color code")

    class Meta:
        unique_together = ['team', 'slug']
        ordering = ['team', 'name']

    def __str__(self):
        return f"{self.name} ({self.team.name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Owner(models.Model):
    """Software vendors/publishers"""
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='owners')
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200)
    website = models.URLField(blank=True)
    support_email = models.EmailField(blank=True)
    logo = models.ImageField(upload_to='owners/logos/', blank=True, null=True)
    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['team', 'slug']
        ordering = ['team', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class App(models.Model):
    """Core software tracking entity"""
    # Basic info
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='apps')
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200)
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='apps/logos/', blank=True, null=True)

    # URLs
    app_url = models.URLField(blank=True, verbose_name="App URL")
    login_url = models.URLField(blank=True, verbose_name="Login URL")

    # Type and classification
    app_type = models.CharField(
        max_length=20,
        choices=AppType.choices,
        default=AppType.SAAS
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='apps'
    )
    owner = models.ForeignKey(
        Owner,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='apps'
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name='apps')

    # Financial tracking
    initial_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Initial purchase or setup cost"
    )
    renewal_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Recurring cost per billing cycle"
    )
    currency = models.CharField(
        max_length=3,
        choices=Currency.choices,
        default=Currency.USD
    )
    renewal_frequency = models.CharField(
        max_length=20,
        choices=RenewalFrequency.choices,
        default=RenewalFrequency.MONTHLY
    )
    custom_interval_months = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Custom renewal interval in months (only for 'custom' frequency)"
    )

    # Important dates
    purchase_date = models.DateField(null=True, blank=True)
    renewal_date = models.DateField(null=True, blank=True)
    last_renewal_date = models.DateField(null=True, blank=True)
    trial_end_date = models.DateField(null=True, blank=True)

    # Status flags
    is_lifetime_deal = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_trial = models.BooleanField(default=False)

    # Additional info
    notes = models.TextField(blank=True)

    # Tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_apps'
    )

    objects = AppManager()

    class Meta:
        unique_together = ['team', 'slug']
        ordering = ['team', 'name']

    def __str__(self):
        return f"{self.name} ({self.team.name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def days_until_renewal(self):
        """Calculate days until next renewal"""
        if not self.renewal_date or self.is_lifetime_deal:
            return None
        delta = self.renewal_date - timezone.now().date()
        return delta.days

    @property
    def annual_cost(self):
        """Calculate annualized cost based on renewal frequency"""
        if self.is_lifetime_deal or self.renewal_frequency == RenewalFrequency.ONE_TIME:
            return Decimal('0.00')

        # Map renewal frequency to months
        months_map = {
            RenewalFrequency.WEEKLY: Decimal('0.23'),  # ~1 week in months
            RenewalFrequency.BIWEEKLY: Decimal('0.46'),  # ~2 weeks in months
            RenewalFrequency.MONTHLY: Decimal('1'),
            RenewalFrequency.QUARTERLY: Decimal('3'),
            RenewalFrequency.BIANNUAL: Decimal('6'),
            RenewalFrequency.YEARLY: Decimal('12'),
            RenewalFrequency.TWO_YEARS: Decimal('24'),
            RenewalFrequency.THREE_YEARS: Decimal('36'),
            RenewalFrequency.FIVE_YEARS: Decimal('60'),
            RenewalFrequency.CUSTOM: Decimal(str(self.custom_interval_months or 1)),
        }

        months = months_map.get(self.renewal_frequency, Decimal('12'))
        return (Decimal('12.0') / months) * self.renewal_cost

    @property
    def is_expiring_soon(self):
        """Check if renewal is within 30 days"""
        days = self.days_until_renewal
        return days is not None and 0 <= days <= 30

    @property
    def is_expired(self):
        """Check if renewal date has passed"""
        days = self.days_until_renewal
        return days is not None and days < 0


class AuthToken(models.Model):
    """Secure credential storage with encryption"""
    app = models.ForeignKey(App, on_delete=models.CASCADE, related_name='auth_tokens')
    credential_type = models.CharField(
        max_length=50,
        help_text="Type of credential (API Key, Password, OAuth Token, etc.)"
    )
    key_name = models.CharField(max_length=100, help_text="Name/identifier for this credential")

    # Encrypted field - using TextField for now, will add encryption layer in Phase 6
    # Note: In production, use environment-specific encryption or django-fernet-encrypted-fields
    encrypted_value = models.TextField(help_text="The actual credential value (to be encrypted)")

    # Tracking
    expires_at = models.DateTimeField(null=True, blank=True)
    last_used = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['app', 'key_name']

    def __str__(self):
        return f"{self.app.name} - {self.key_name}"


class Subscription(models.Model):
    """Payment history tracking"""
    app = models.ForeignKey(App, on_delete=models.CASCADE, related_name='subscriptions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, choices=Currency.choices, default=Currency.USD)

    payment_date = models.DateField()
    period_start = models.DateField(null=True, blank=True)
    period_end = models.DateField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.ACTIVE
    )

    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['app', '-payment_date']

    def __str__(self):
        return f"{self.app.name} - {self.amount} {self.currency} on {self.payment_date}"


class BusinessMetadata(models.Model):
    """Additional business context for apps"""
    app = models.OneToOneField(App, on_delete=models.CASCADE, related_name='business_metadata')

    department = models.CharField(max_length=100, blank=True)
    license_count = models.PositiveIntegerField(default=1, help_text="Number of licenses")
    primary_user = models.CharField(max_length=200, blank=True, help_text="Main user or team")

    # ROI tracking
    estimated_hours_saved = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Estimated hours saved per month"
    )

    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Business metadata'

    def __str__(self):
        return f"Metadata for {self.app.name}"
