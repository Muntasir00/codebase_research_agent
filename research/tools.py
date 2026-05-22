import json
from pathlib import Path
from django.conf import settings
from .models import ResearchSession, Finding, ToolCallLog
from .repo_utils import iter_code_files, relative_path


class CodebaseTools:
    def __init__(self, session: ResearchSession):
        self.session = session
        self.repo = session.repository
        self.root_path = self.repo.local_path

    def _log(self, tool_name: str, arguments: dict, result: str):
        ToolCallLog.objects.create(
            session=self.session,
            tool_name=tool_name,
            arguments=arguments,
            result_preview=result[:1000],
        )

    def list_files(self, path: str = "") -> str:
        base = Path(self.root_path) / path
        files = []

        for file_path in iter_code_files(str(base)):
            files.append(relative_path(self.root_path, file_path))

        result = "\n".join(files[:300])
        self._log("list_files", {"path": path}, result)
        return result

    def read_file(self, path: str) -> str:
        file_path = Path(self.root_path) / path

        if not file_path.exists():
            result = f"File not found: {path}"
        else:
            content = file_path.read_text(errors="ignore")
            result = content[: settings.MAX_FILE_CHARS]

        self._log("read_file", {"path": path}, result)
        return result

    def search_code(self, query: str, path: str = "") -> str:
        matches = []

        search_root = Path(self.root_path) / path

        if not search_root.exists():
            result = f"Search path not found: {path}"
            self._log("search_code", {"query": query, "path": path}, result)
            return result

        for file_path in iter_code_files(str(search_root)):
            try:
                lines = file_path.read_text(errors="ignore").splitlines()
            except Exception:
                continue

            for idx, line in enumerate(lines, start=1):
                if query.lower() in line.lower():
                    rel = relative_path(self.root_path, file_path)
                    matches.append(f"{rel}:{idx}: {line.strip()}")

                    if len(matches) >= 80:
                        break

            if len(matches) >= 80:
                break

        result = "\n".join(matches) or f"No matches found for: {query}"

        self._log(
            "search_code",
            {
                "query": query,
                "path": path,
            },
            result,
        )

        return result

    def save_finding(
        self,
        file_path: str,
        note: str,
        function_name: str = "",
        start_line: int | None = None,
        end_line: int | None = None,
    ) -> str:
        Finding.objects.create(
            session=self.session,
            file_path=file_path,
            function_name=function_name,
            start_line=start_line,
            end_line=end_line,
            note=note,
        )

        result = "Finding saved."
        self._log(
            "save_finding",
            {
                "file_path": file_path,
                "function_name": function_name,
                "start_line": start_line,
                "end_line": end_line,
                "note": note,
            },
            result,
        )
        return result

    def get_previous_findings(self) -> str:
        previous = (
            Finding.objects.filter(session__repository=self.repo)
            .exclude(session=self.session)
            .order_by("-created_at")[:20]
        )

        data = [
            {
                "file_path": item.file_path,
                "function_name": item.function_name,
                "lines": [item.start_line, item.end_line],
                "note": item.note,
            }
            for item in previous
        ]

        result = json.dumps(data, indent=2)
        self._log("get_previous_findings", {}, result)
        return result


    def run_tool(self, tool_name: str, arguments: dict) -> str:
        allowed_tools = {
            "list_files": self.list_files,
            "read_file": self.read_file,
            "search_code": self.search_code,
            "save_finding": self.save_finding,
            "get_previous_findings": self.get_previous_findings,
        }

        if tool_name not in allowed_tools:
            return f"Unknown tool: {tool_name}"

        try:
            return allowed_tools[tool_name](**arguments)
        except TypeError as exc:
            result = f"Tool argument error for {tool_name}: {str(exc)}"

            self._log(
                tool_name,
                arguments,
                result,
            )

            return result
        except Exception as exc:
            result = f"Tool execution error for {tool_name}: {str(exc)}"

            self._log(
                tool_name,
                arguments,
                result,
            )

            return result
