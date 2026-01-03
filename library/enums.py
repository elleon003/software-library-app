from django.db import models


class AppType(models.TextChoices):
    """Software application types"""
    SAAS = 'saas', 'SaaS Subscription'
    LIFETIME_DEAL = 'ltd', 'Lifetime Deal'
    WORDPRESS = 'wordpress', 'WordPress Plugin'
    DESKTOP = 'desktop', 'Desktop Software'
    MOBILE = 'mobile', 'Mobile App'
    OTHER = 'other', 'Other'


class RenewalFrequency(models.TextChoices):
    """Renewal frequency options for subscriptions"""
    WEEKLY = 'weekly', 'Weekly (7 days)'
    BIWEEKLY = 'biweekly', 'Bi-weekly (14 days)'
    MONTHLY = 'monthly', 'Monthly'
    QUARTERLY = 'quarterly', 'Quarterly (3 months)'
    BIANNUAL = 'biannual', 'Bi-annual (6 months)'
    YEARLY = 'yearly', 'Yearly'
    TWO_YEARS = 'two_years', 'Every 2 Years'
    THREE_YEARS = 'three_years', 'Every 3 Years'
    FIVE_YEARS = 'five_years', 'Every 5 Years'
    CUSTOM = 'custom', 'Custom Interval'
    ONE_TIME = 'one_time', 'One-Time Purchase'


class TeamRole(models.TextChoices):
    """Team membership roles"""
    OWNER = 'owner', 'Owner'
    ADMIN = 'admin', 'Admin'
    MEMBER = 'member', 'Member'
    VIEWER = 'viewer', 'Viewer'


class SubscriptionTier(models.TextChoices):
    """Team subscription tiers"""
    FREE = 'free', 'Free'
    PRO = 'pro', 'Pro'
    ENTERPRISE = 'enterprise', 'Enterprise'


class Currency(models.TextChoices):
    """Supported currencies"""
    USD = 'USD', 'US Dollar ($)'
    EUR = 'EUR', 'Euro (€)'
    GBP = 'GBP', 'British Pound (£)'
    CAD = 'CAD', 'Canadian Dollar (CA$)'
    AUD = 'AUD', 'Australian Dollar (A$)'
    INR = 'INR', 'Indian Rupee (₹)'
    JPY = 'JPY', 'Japanese Yen (¥)'


class SubscriptionStatus(models.TextChoices):
    """Payment subscription status"""
    ACTIVE = 'active', 'Active'
    CANCELLED = 'cancelled', 'Cancelled'
    EXPIRED = 'expired', 'Expired'
    PENDING = 'pending', 'Pending'
    TRIAL = 'trial', 'Trial'
