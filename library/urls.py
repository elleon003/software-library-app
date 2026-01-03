from django.urls import path
from . import views

app_name = 'library'

urlpatterns = [
    # Team URLs
    path('teams/', views.TeamListView.as_view(), name='team_list'),
    path('teams/create/', views.TeamCreateView.as_view(), name='team_create'),
    path('<slug:team_slug>/settings/', views.TeamUpdateView.as_view(), name='team_settings'),

    # Dashboard
    path('<slug:team_slug>/', views.DashboardView.as_view(), name='dashboard'),

    # App URLs
    path('<slug:team_slug>/apps/', views.AppListView.as_view(), name='app_list'),
    path('<slug:team_slug>/apps/add/', views.AppCreateView.as_view(), name='app_create'),
    path('<slug:team_slug>/apps/<slug:slug>/', views.AppDetailView.as_view(), name='app_detail'),
    path('<slug:team_slug>/apps/<slug:slug>/edit/', views.AppUpdateView.as_view(), name='app_edit'),
    path('<slug:team_slug>/apps/<slug:slug>/delete/', views.AppDeleteView.as_view(), name='app_delete'),

    # Owner/Vendor URLs
    path('<slug:team_slug>/owners/', views.OwnerListView.as_view(), name='owner_list'),
    path('<slug:team_slug>/owners/add/', views.OwnerCreateView.as_view(), name='owner_create'),

    # Tag URLs
    path('<slug:team_slug>/tags/', views.TagListView.as_view(), name='tag_list'),
    path('<slug:team_slug>/tags/add/', views.TagCreateView.as_view(), name='tag_create'),
]
