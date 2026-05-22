from rest_framework import serializers
from .models import Repository, ResearchSession, Finding, ToolCallLog


class ResearchCreateSerializer(serializers.Serializer):
    repo_url = serializers.URLField()
    question = serializers.CharField()


class FindingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Finding
        fields = [
            "id",
            "file_path",
            "function_name",
            "start_line",
            "end_line",
            "note",
            "created_at",
        ]


class ToolCallLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToolCallLog
        fields = [
            "id",
            "tool_name",
            "arguments",
            "result_preview",
            "created_at",
        ]


class ResearchSessionSerializer(serializers.ModelSerializer):
    findings = FindingSerializer(many=True, read_only=True)
    tool_calls = ToolCallLogSerializer(many=True, read_only=True)

    class Meta:
        model = ResearchSession
        fields = [
            "id",
            "repository",
            "question",
            "final_answer",
            "status",
            "error_message",
            "token_usage",
            "findings",
            "tool_calls",
            "created_at",
            "completed_at",
        ]


class RepositorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Repository
        fields = [
            "id",
            "url",
            "name",
            "local_path",
            "last_analyzed_at",
            "created_at",
        ]
