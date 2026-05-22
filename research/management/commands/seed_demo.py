from django.core.management.base import BaseCommand
from research.models import Repository, ResearchSession, Finding, ToolCallLog


class Command(BaseCommand):
    help = "Create demo research records"

    def handle(self, *args, **options):
        repo, _ = Repository.objects.get_or_create(
            url="https://github.com/pallets/click",
            defaults={
                "name": "click",
                "local_path": "./repositories/click",
            },
        )

        session = ResearchSession.objects.create(
            repository=repo,
            question="Where is command parsing implemented?",
            final_answer=(
                "Command parsing is mainly implemented in click/core.py. "
                "The Command and Group classes coordinate parsing and invocation."
            ),
            status="completed",
        )

        Finding.objects.create(
            session=session,
            file_path="src/click/core.py",
            function_name="Command.main",
            start_line=1200,
            end_line=1300,
            note="Command.main handles command-line entry and delegates parsing.",
        )

        ToolCallLog.objects.create(
            session=session,
            tool_name="search_code",
            arguments={"query": "parse_args"},
            result_preview="src/click/core.py:...",
        )

        self.stdout.write(self.style.SUCCESS("Demo records created."))
