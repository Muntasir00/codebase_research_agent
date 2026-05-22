from django.urls import path
from .views import (
    ResearchSessionListView,
    StartResearchView,
    ResearchDetailView,
    RepositoryListView,
    RepositorySessionsView,
)

urlpatterns = [
    path("research/", StartResearchView.as_view()),
    path("research/<int:session_id>/", ResearchDetailView.as_view()),
    path("repos/", RepositoryListView.as_view()),
    path("repos/<int:repo_id>/sessions/", RepositorySessionsView.as_view()),
    path("research/sessions/", ResearchSessionListView.as_view()),
]
