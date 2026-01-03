from django.contrib import admin
from .models import (
    Team, TeamMembership, Category, Tag, Owner,
    App, AuthToken, Subscription, BusinessMetadata
)


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'subscription_tier', 'created_by', 'created_at']
    list_filter = ['subscription_tier', 'created_at']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(TeamMembership)
class TeamMembershipAdmin(admin.ModelAdmin):
    list_display = ['user', 'team', 'role', 'is_active', 'joined_at']
    list_filter = ['role', 'is_active', 'joined_at']
    search_fields = ['user__email', 'team__name']
    raw_id_fields = ['user', 'team', 'invited_by']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'color']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'team', 'color']
    list_filter = ['team']
    search_fields = ['name', 'slug', 'team__name']
    prepopulated_fields = {'slug': ('name',)}
    raw_id_fields = ['team']


@admin.register(Owner)
class OwnerAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'team', 'website', 'support_email']
    list_filter = ['team', 'created_at']
    search_fields = ['name', 'slug', 'team__name', 'website']
    prepopulated_fields = {'slug': ('name',)}
    raw_id_fields = ['team']
    readonly_fields = ['created_at', 'updated_at']


class AuthTokenInline(admin.TabularInline):
    model = AuthToken
    extra = 0
    readonly_fields = ['created_at', 'updated_at']


class SubscriptionInline(admin.TabularInline):
    model = Subscription
    extra = 0
    readonly_fields = ['created_at']


class BusinessMetadataInline(admin.StackedInline):
    model = BusinessMetadata
    extra = 0
    readonly_fields = ['created_at', 'updated_at']


@admin.register(App)
class AppAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'team', 'app_type', 'category', 'owner',
        'renewal_cost', 'renewal_frequency', 'renewal_date',
        'is_lifetime_deal', 'is_active', 'is_trial'
    ]
    list_filter = [
        'app_type', 'category', 'is_lifetime_deal', 'is_active',
        'is_trial', 'renewal_frequency', 'team'
    ]
    search_fields = ['name', 'slug', 'description', 'team__name']
    prepopulated_fields = {'slug': ('name',)}
    raw_id_fields = ['team', 'category', 'owner', 'created_by']
    filter_horizontal = ['tags']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [AuthTokenInline, SubscriptionInline, BusinessMetadataInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'team', 'description', 'logo')
        }),
        ('URLs', {
            'fields': ('app_url', 'login_url')
        }),
        ('Classification', {
            'fields': ('app_type', 'category', 'owner', 'tags')
        }),
        ('Financial Details', {
            'fields': (
                'initial_cost', 'renewal_cost', 'currency',
                'renewal_frequency', 'custom_interval_months'
            )
        }),
        ('Important Dates', {
            'fields': (
                'purchase_date', 'renewal_date',
                'last_renewal_date', 'trial_end_date'
            )
        }),
        ('Status Flags', {
            'fields': ('is_lifetime_deal', 'is_active', 'is_trial')
        }),
        ('Additional Info', {
            'fields': ('notes',)
        }),
        ('Tracking', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(AuthToken)
class AuthTokenAdmin(admin.ModelAdmin):
    list_display = ['app', 'key_name', 'credential_type', 'expires_at', 'last_used']
    list_filter = ['credential_type', 'app__team']
    search_fields = ['app__name', 'key_name', 'credential_type']
    raw_id_fields = ['app']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['app', 'amount', 'currency', 'payment_date', 'period_start', 'period_end', 'status']
    list_filter = ['status', 'currency', 'payment_date', 'app__team']
    search_fields = ['app__name']
    raw_id_fields = ['app']
    readonly_fields = ['created_at']


@admin.register(BusinessMetadata)
class BusinessMetadataAdmin(admin.ModelAdmin):
    list_display = ['app', 'department', 'license_count', 'primary_user']
    list_filter = ['department', 'app__team']
    search_fields = ['app__name', 'department', 'primary_user']
    raw_id_fields = ['app']
    readonly_fields = ['created_at', 'updated_at']
