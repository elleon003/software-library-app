from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.urls import reverse_lazy, reverse
from django.db.models import Sum, Q, Count
from decimal import Decimal

from .models import Team, TeamMembership, App, Owner, Tag, Category
from .forms import TeamForm, AppForm, AppQuickAddForm, OwnerForm, TagForm
from .permissions import (
    TeamAccessMixin, TeamAdminRequiredMixin,
    TeamOwnerRequiredMixin, AppAccessMixin, CanEditAppMixin
)
from .enums import TeamRole


# Team Views

class TeamListView(LoginRequiredMixin, ListView):
    """List all teams user belongs to"""
    model = TeamMembership
    template_name = 'library/team_list.html'
    context_object_name = 'memberships'

    def get_queryset(self):
        return TeamMembership.objects.for_user(self.request.user).select_related('team')


class TeamCreateView(LoginRequiredMixin, CreateView):
    """Create a new team"""
    model = Team
    form_class = TeamForm
    template_name = 'library/team_form.html'

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)

        # Create owner membership for the creator
        TeamMembership.objects.create(
            team=self.object,
            user=self.request.user,
            role=TeamRole.OWNER
        )

        messages.success(self.request, f'Team "{self.object.name}" created successfully!')
        return response

    def get_success_url(self):
        return reverse('library:dashboard', kwargs={'team_slug': self.object.slug})


class TeamUpdateView(TeamOwnerRequiredMixin, UpdateView):
    """Update team settings (owners only)"""
    model = Team
    form_class = TeamForm
    template_name = 'library/team_form.html'
    slug_url_kwarg = 'team_slug'

    def get_object(self):
        return self.team

    def form_valid(self, form):
        messages.success(self.request, 'Team settings updated successfully!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('library:dashboard', kwargs={'team_slug': self.object.slug})


# Dashboard View

class DashboardView(TeamAccessMixin, DetailView):
    """Team dashboard with statistics"""
    model = Team
    template_name = 'library/dashboard.html'
    slug_url_kwarg = 'team_slug'

    def get_object(self):
        return self.team

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        apps = App.objects.for_team(self.team)

        # Statistics
        context['total_apps'] = apps.count()
        context['active_apps'] = apps.active().count()
        context['lifetime_deals'] = apps.lifetime_deals().count()
        context['trial_apps'] = apps.trials().count()

        # Calculate total costs
        monthly_cost = Decimal('0.00')
        annual_cost = Decimal('0.00')

        for app in apps.active():
            annual_cost += app.annual_cost

        if annual_cost > 0:
            monthly_cost = annual_cost / 12

        context['monthly_cost'] = monthly_cost
        context['annual_cost'] = annual_cost

        # Expiring soon (next 30 days)
        context['expiring_soon'] = apps.expiring_soon(days=30).count()

        # Recent apps
        context['recent_apps'] = apps.active().order_by('-created_at')[:5]

        # Apps by type
        context['apps_by_type'] = apps.values('app_type').annotate(count=Count('id'))

        # Expiring apps list
        context['expiring_apps'] = apps.expiring_soon(days=30).order_by('renewal_date')[:10]

        return context


# App Views

class AppListView(TeamAccessMixin, ListView):
    """List all apps for a team"""
    model = App
    template_name = 'library/app_list.html'
    context_object_name = 'apps'
    paginate_by = 20

    def get_queryset(self):
        qs = App.objects.for_team(self.team).select_related(
            'category', 'owner'
        ).prefetch_related('tags')

        # Filter by type
        app_type = self.request.GET.get('type')
        if app_type:
            qs = qs.filter(app_type=app_type)

        # Filter by category
        category_id = self.request.GET.get('category')
        if category_id:
            qs = qs.filter(category_id=category_id)

        # Filter by status
        status = self.request.GET.get('status')
        if status == 'active':
            qs = qs.active()
        elif status == 'inactive':
            qs = qs.inactive()
        elif status == 'ltd':
            qs = qs.lifetime_deals()
        elif status == 'trial':
            qs = qs.trials()
        elif status == 'expiring':
            qs = qs.expiring_soon(days=30)

        # Search
        search = self.request.GET.get('q')
        if search:
            qs = qs.filter(
                Q(name__icontains=search) |
                Q(description__icontains=search)
            )

        # Sort
        sort = self.request.GET.get('sort', '-created_at')
        qs = qs.order_by(sort)

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_filters'] = {
            'type': self.request.GET.get('type', ''),
            'category': self.request.GET.get('category', ''),
            'status': self.request.GET.get('status', ''),
            'q': self.request.GET.get('q', ''),
            'sort': self.request.GET.get('sort', '-created_at'),
        }
        return context


class AppDetailView(AppAccessMixin, DetailView):
    """App detail view"""
    model = App
    template_name = 'library/app_detail.html'
    context_object_name = 'app'
    slug_url_kwarg = 'slug'

    def get_object(self):
        return self.app


class AppCreateView(TeamAccessMixin, CreateView):
    """Create a new app"""
    model = App
    form_class = AppForm
    template_name = 'library/app_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['team'] = self.team
        return kwargs

    def form_valid(self, form):
        form.instance.team = self.team
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, f'App "{self.object.name}" added successfully!')
        return response

    def get_success_url(self):
        return reverse('library:app_detail', kwargs={
            'team_slug': self.team.slug,
            'slug': self.object.slug
        })


class AppUpdateView(CanEditAppMixin, UpdateView):
    """Update an existing app"""
    model = App
    form_class = AppForm
    template_name = 'library/app_form.html'
    slug_url_kwarg = 'slug'

    def get_object(self):
        return self.app

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['team'] = self.team
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, f'App "{self.object.name}" updated successfully!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('library:app_detail', kwargs={
            'team_slug': self.team.slug,
            'slug': self.object.slug
        })


class AppDeleteView(TeamAdminRequiredMixin, DeleteView):
    """Delete an app"""
    model = App
    template_name = 'library/app_confirm_delete.html'
    slug_url_kwarg = 'slug'

    def get_object(self):
        return get_object_or_404(App, slug=self.kwargs['slug'], team=self.team)

    def delete(self, request, *args, **kwargs):
        app_name = self.get_object().name
        response = super().delete(request, *args, **kwargs)
        messages.success(request, f'App "{app_name}" deleted successfully.')
        return response

    def get_success_url(self):
        return reverse('library:app_list', kwargs={'team_slug': self.team.slug})


# Owner Views

class OwnerListView(TeamAccessMixin, ListView):
    """List all owners/vendors for a team"""
    model = Owner
    template_name = 'library/owner_list.html'
    context_object_name = 'owners'

    def get_queryset(self):
        return Owner.objects.filter(team=self.team).order_by('name')


class OwnerCreateView(TeamAccessMixin, CreateView):
    """Create a new owner/vendor"""
    model = Owner
    form_class = OwnerForm
    template_name = 'library/owner_form.html'

    def form_valid(self, form):
        form.instance.team = self.team
        response = super().form_valid(form)
        messages.success(self.request, f'Vendor "{self.object.name}" added successfully!')
        return response

    def get_success_url(self):
        return reverse('library:owner_list', kwargs={'team_slug': self.team.slug})


# Tag Views

class TagListView(TeamAccessMixin, ListView):
    """List all tags for a team"""
    model = Tag
    template_name = 'library/tag_list.html'
    context_object_name = 'tags'

    def get_queryset(self):
        return Tag.objects.filter(team=self.team).order_by('name')


class TagCreateView(TeamAccessMixin, CreateView):
    """Create a new tag"""
    model = Tag
    form_class = TagForm
    template_name = 'library/tag_form.html'

    def form_valid(self, form):
        form.instance.team = self.team
        response = super().form_valid(form)
        messages.success(self.request, f'Tag "{self.object.name}" created successfully!')
        return response

    def get_success_url(self):
        return reverse('library:tag_list', kwargs={'team_slug': self.team.slug})
