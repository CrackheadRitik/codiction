"""
Codiction — Problems Serializers
"""

from rest_framework import serializers

from apps.problems.models import (
    Problem,
    ProblemTopic,
    TestCase,
    Topic,
)


class TopicSerializer(serializers.ModelSerializer):
    problem_count = serializers.IntegerField(source="problems.count", read_only=True)

    class Meta:
        model = Topic
        fields = ["id", "name", "slug", "description", "problem_count"]


class TopicListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Topic
        fields = ["id", "name", "slug"]


class TestCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCase
        fields = ["id", "input_data", "expected_output", "is_sample", "is_hidden", "order"]


class TestCasePublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCase
        fields = ["id", "input_data", "expected_output", "order"]


class ProblemListSerializer(serializers.ModelSerializer):
    topics = TopicListSerializer(many=True, read_only=True)
    companies = serializers.SerializerMethodField()
    difficulty_display = serializers.CharField(source="get_difficulty_display", read_only=True)

    class Meta:
        model = Problem
        fields = [
            "id",
            "title",
            "slug",
            "difficulty",
            "difficulty_display",
            "acceptance_rate",
            "topics",
            "companies",
            "is_premium",
            "created_at",
        ]

    def get_companies(self, obj):
        return [pc.company.name for pc in obj.companies.all()]


class ProblemDetailSerializer(serializers.ModelSerializer):
    topics = TopicListSerializer(many=True, read_only=True)
    companies = serializers.SerializerMethodField()
    sample_test_cases = serializers.SerializerMethodField()
    difficulty_display = serializers.CharField(source="get_difficulty_display", read_only=True)
    source_display = serializers.CharField(source="get_source_display", read_only=True)

    class Meta:
        model = Problem
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "difficulty",
            "difficulty_display",
            "acceptance_rate",
            "examples",
            "constraints",
            "hints",
            "topics",
            "companies",
            "sample_test_cases",
            "source",
            "source_display",
            "is_premium",
            "created_at",
            "updated_at",
        ]

    def get_companies(self, obj):
        return [pc.company.name for pc in obj.companies.all()]

    def get_sample_test_cases(self, obj):
        sample_cases = obj.test_cases.filter(is_sample=True)
        return TestCasePublicSerializer(sample_cases, many=True).data


class ProblemCreateUpdateSerializer(serializers.ModelSerializer):
    topic_ids = serializers.PrimaryKeyRelatedField(
        queryset=Topic.objects.all(),
        many=True,
        write_only=True,
        required=False,
    )

    class Meta:
        model = Problem
        fields = [
            "id",
            "title",
            "slug",
            "description",
            "difficulty",
            "acceptance_rate",
            "examples",
            "constraints",
            "hints",
            "solution_python",
            "solution_java",
            "solution_cpp",
            "solution_javascript",
            "source",
            "is_published",
            "is_premium",
            "topic_ids",
        ]
        read_only_fields = ["id"]

    def create(self, validated_data):
        topic_ids = validated_data.pop("topic_ids", [])
        problem = Problem.objects.create(**validated_data)
        for topic in topic_ids:
            ProblemTopic.objects.create(problem=problem, topic=topic)
        return problem

    def update(self, instance, validated_data):
        topic_ids = validated_data.pop("topic_ids", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if topic_ids is not None:
            ProblemTopic.objects.filter(problem=instance).delete()
            for topic in topic_ids:
                ProblemTopic.objects.create(problem=instance, topic=topic)

        return instance