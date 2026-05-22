from django.contrib import admin
from .models import Repository, ResearchSession, Finding, ToolCallLog


@admin.register(Repository)
class RepositoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "url", "last_analyzed_at", "created_at")
    search_fields = ("name", "url")


@admin.register(ResearchSession)
class ResearchSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "repository", "status", "created_at", "completed_at")
    search_fields = ("question", "final_answer")


@admin.register(Finding)
class FindingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "session",
        "file_path",
        "function_name",
        "start_line",
        "end_line",
    )
    search_fields = ("file_path", "function_name", "note")


@admin.register(ToolCallLog)
class ToolCallLogAdmin(admin.ModelAdmin):
    list_display = ("id", "session", "tool_name", "created_at")
    search_fields = ("tool_name", "result_preview")
