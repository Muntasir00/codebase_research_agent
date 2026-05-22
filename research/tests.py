from django.test import TestCase
from .models import Repository, ResearchSession, Finding

class ResearchModelsRelationshipTest(TestCase):
    def test_create_research_session_with_finding(self):
        repo = Repository.objects.create(
            url="https://github.com/example/repo",
            name="repo",
            local_path="./repositories/repo",
        )

        session = ResearchSession.objects.create(
            repository=repo,
            question="Where is auth handled?",
        )

        Finding.objects.create(
            session=session,
            file_path="app/auth.py",
            function_name="login",
            start_line=10,
            end_line=40,
            note="Login function handles user authentication.",
        )

        self.assertEqual(session.findings.count(), 1)
