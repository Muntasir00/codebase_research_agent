from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Repository, ResearchSession
from .serializers import (
    ResearchCreateSerializer,
    ResearchSessionSerializer,
    RepositorySerializer,
)
from .repo_utils import clone_or_get_repo
from .agent import run_research_agent


class StartResearchView(APIView):
    def post(self, request):
        serializer = ResearchCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        repo_url = serializer.validated_data["repo_url"]
        question = serializer.validated_data["question"]

        repo_name, local_path = clone_or_get_repo(repo_url)

        repository, _ = Repository.objects.get_or_create(
            url=repo_url,
            defaults={
                "name": repo_name,
                "local_path": local_path,
            },
        )

        repository.local_path = local_path
        repository.last_analyzed_at = timezone.now()
        repository.save()

        session = ResearchSession.objects.create(
            repository=repository,
            question=question,
            status="pending",
        )

        # For the take-home task, sync execution is simpler.
        # At scale, move this to Celery/RQ.
        session = run_research_agent(session.id)

        return Response(
            ResearchSessionSerializer(session).data,
            status=status.HTTP_201_CREATED,
        )


class ResearchDetailView(APIView):
    def get(self, request, session_id):
        session = ResearchSession.objects.get(id=session_id)
        return Response(ResearchSessionSerializer(session).data)


class RepositoryListView(APIView):
    def get(self, request):
        repos = Repository.objects.all().order_by("-created_at")
        return Response(RepositorySerializer(repos, many=True).data)


class RepositorySessionsView(APIView):
    def get(self, request, repo_id):
        sessions = ResearchSession.objects.filter(repository_id=repo_id).order_by(
            "-created_at"
        )

        return Response(ResearchSessionSerializer(sessions, many=True).data)


class ResearchSessionListView(APIView):
    def get(self, request):
        sessions = ResearchSession.objects.all().order_by("-created_at")
        return Response(ResearchSessionSerializer(sessions, many=True).data)
