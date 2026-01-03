from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Team, TeamMembership, App
from .enums import TeamRole


class TeamAccessMixin(LoginRequiredMixin):
    """Mixin to ensure user has access to the team"""

    def dispatch(self, request, *args, **kwargs):
        self.team_slug = kwargs.get('team_slug')
        self.team = get_object_or_404(Team, slug=self.team_slug)

        # Check if user has access to this team
        try:
            self.membership = TeamMembership.objects.get(
                team=self.team,
                user=request.user,
                is_active=True
            )
        except TeamMembership.DoesNotExist:
            messages.error(request, "You don't have access to this team.")
            return redirect('library:team_list')

        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['team'] = self.team
        context['membership'] = self.membership
        context['user_role'] = self.membership.role
        return context


class TeamAdminRequiredMixin(TeamAccessMixin):
    """Mixin to ensure user is team owner or admin"""

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)

        # Check if response is a redirect (user doesn't have team access)
        if response.status_code == 302:
            return response

        # Check if user is owner or admin
        if self.membership.role not in [TeamRole.OWNER, TeamRole.ADMIN]:
            messages.error(request, "You don't have permission to perform this action.")
            return redirect('library:dashboard', team_slug=self.team_slug)

        return response


class TeamOwnerRequiredMixin(TeamAccessMixin):
    """Mixin to ensure user is team owner"""

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)

        # Check if response is a redirect (user doesn't have team access)
        if response.status_code == 302:
            return response

        # Check if user is owner
        if self.membership.role != TeamRole.OWNER:
            messages.error(request, "Only team owners can perform this action.")
            return redirect('library:dashboard', team_slug=self.team_slug)

        return response


class AppAccessMixin(TeamAccessMixin):
    """Mixin to ensure user has access to the app through team membership"""

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)

        # Check if response is a redirect (user doesn't have team access)
        if response.status_code == 302:
            return response

        # Get the app and verify it belongs to the team
        app_slug = kwargs.get('app_slug') or kwargs.get('slug')
        self.app = get_object_or_404(App, slug=app_slug, team=self.team)

        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['app'] = self.app
        return context


class CanEditAppMixin(AppAccessMixin):
    """Mixin to check if user can edit apps (not viewers)"""

    def dispatch(self, request, *args, **kwargs):
        response = super().dispatch(request, *args, **kwargs)

        # Check if response is a redirect
        if response.status_code == 302:
            return response

        # Viewers cannot edit
        if self.membership.role == TeamRole.VIEWER:
            messages.error(request, "You don't have permission to edit apps.")
            return redirect('library:app_detail', team_slug=self.team_slug, slug=self.app.slug)

        return response
