from django.db import models
from django.utils import timezone
from datetime import timedelta


class AppQuerySet(models.QuerySet):
    """Custom queryset for App model with team-scoped filtering"""

    def for_team(self, team):
        """Filter apps for a specific team"""
        return self.filter(team=team)

    def active(self):
        """Filter only active apps"""
        return self.filter(is_active=True)

    def inactive(self):
        """Filter only inactive apps"""
        return self.filter(is_active=False)

    def lifetime_deals(self):
        """Filter only lifetime deal apps"""
        return self.filter(is_lifetime_deal=True)

    def subscriptions(self):
        """Filter only subscription-based apps (not LTDs)"""
        return self.filter(is_lifetime_deal=False)

    def trials(self):
        """Filter only apps in trial period"""
        return self.filter(is_trial=True)

    def expiring_soon(self, days=30):
        """Filter apps expiring within specified days"""
        cutoff_date = timezone.now().date() + timedelta(days=days)
        return self.filter(
            renewal_date__isnull=False,
            renewal_date__lte=cutoff_date,
            is_lifetime_deal=False,
            is_active=True
        )

    def expired(self):
        """Filter apps with past renewal dates"""
        return self.filter(
            renewal_date__isnull=False,
            renewal_date__lt=timezone.now().date(),
            is_lifetime_deal=False
        )

    def by_type(self, app_type):
        """Filter apps by type"""
        return self.filter(app_type=app_type)

    def by_category(self, category):
        """Filter apps by category"""
        return self.filter(category=category)


class AppManager(models.Manager):
    """Custom manager for App model"""

    def get_queryset(self):
        return AppQuerySet(self.model, using=self._db)

    def for_team(self, team):
        return self.get_queryset().for_team(team)

    def active(self):
        return self.get_queryset().active()

    def inactive(self):
        return self.get_queryset().inactive()

    def lifetime_deals(self):
        return self.get_queryset().lifetime_deals()

    def subscriptions(self):
        return self.get_queryset().subscriptions()

    def trials(self):
        return self.get_queryset().trials()

    def expiring_soon(self, days=30):
        return self.get_queryset().expiring_soon(days=days)

    def expired(self):
        return self.get_queryset().expired()

    def by_type(self, app_type):
        return self.get_queryset().by_type(app_type)

    def by_category(self, category):
        return self.get_queryset().by_category(category)


class TeamMembershipQuerySet(models.QuerySet):
    """Custom queryset for TeamMembership model"""

    def for_user(self, user):
        """Filter memberships for a specific user"""
        return self.filter(user=user, is_active=True)

    def for_team(self, team):
        """Filter memberships for a specific team"""
        return self.filter(team=team, is_active=True)

    def owners(self):
        """Filter only owner memberships"""
        return self.filter(role='owner')

    def admins(self):
        """Filter only admin memberships"""
        return self.filter(role='admin')

    def can_manage(self):
        """Filter memberships that can manage (owners and admins)"""
        return self.filter(role__in=['owner', 'admin'])


class TeamMembershipManager(models.Manager):
    """Custom manager for TeamMembership model"""

    def get_queryset(self):
        return TeamMembershipQuerySet(self.model, using=self._db)

    def for_user(self, user):
        return self.get_queryset().for_user(user)

    def for_team(self, team):
        return self.get_queryset().for_team(team)

    def owners(self):
        return self.get_queryset().owners()

    def admins(self):
        return self.get_queryset().admins()

    def can_manage(self):
        return self.get_queryset().can_manage()
