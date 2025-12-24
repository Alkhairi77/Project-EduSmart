from rest_framework import serializers
from .models import StudentAnswer, ExamResult, SubtestResult, Ranking, IRTParameter
from questions.serializers import QuestionSerializer, SubtestSerializer
from accounts.serializers import UserSerializer


class StudentAnswerSerializer(serializers.ModelSerializer):
    """Serializer untuk StudentAnswer model"""
    question_text = serializers.CharField(source='question.question_text', read_only=True)
    question_subtest = serializers.CharField(source='question.subtest.name', read_only=True)
    selected_choice_text = serializers.CharField(source='selected_choice.choice_text', read_only=True)
    
    class Meta:
        model = StudentAnswer
        fields = [
            'id', 'participation', 'question', 'question_text', 'question_subtest',
            'selected_choice', 'selected_choice_text', 'essay_answer',
            'is_correct', 'answered_at', 'time_spent_seconds'
        ]
        read_only_fields = ['id', 'answered_at']


class SubtestResultSerializer(serializers.ModelSerializer):
    """Serializer untuk SubtestResult model"""
    subtest_name = serializers.CharField(source='subtest.name', read_only=True)
    
    class Meta:
        model = SubtestResult
        fields = [
            'id', 'exam_result', 'subtest', 'subtest_name', 'total_questions',
            'correct_answers', 'raw_score', 'scaled_score', 'theta_score'
        ]


class ExamResultSerializer(serializers.ModelSerializer):
    """Serializer untuk ExamResult model"""
    student_name = serializers.CharField(source='participation.student.get_full_name', read_only=True)
    exam_name = serializers.CharField(source='participation.exam.name', read_only=True)
    subtest_results = SubtestResultSerializer(many=True, read_only=True)
    accuracy_percentage = serializers.FloatField(read_only=True)
    
    class Meta:
        model = ExamResult
        fields = [
            'id', 'participation', 'student_name', 'exam_name',
            'total_questions', 'correct_answers', 'wrong_answers', 'unanswered',
            'theta_score', 'theta_se', 'raw_score', 'scaled_score', 'percentile',
            'accuracy_percentage', 'subtest_results', 'calculated_at', 'is_final'
        ]
        read_only_fields = [
            'id', 'total_questions', 'correct_answers', 'wrong_answers', 'unanswered',
            'theta_score', 'theta_se', 'raw_score', 'scaled_score', 'percentile',
            'accuracy_percentage', 'calculated_at'
        ]


class RankingSerializer(serializers.ModelSerializer):
    """Serializer untuk Ranking model"""
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    student_id = serializers.CharField(source='student.student_id', read_only=True)
    exam_name = serializers.CharField(source='exam.name', read_only=True)
    
    class Meta:
        model = Ranking
        fields = [
            'id', 'exam', 'exam_name', 'student', 'student_name', 'student_id',
            'rank', 'scaled_score', 'percentile', 'total_participants', 'calculated_at'
        ]
        read_only_fields = ['id', 'calculated_at']


class IRTParameterSerializer(serializers.ModelSerializer):
    """Serializer untuk IRTParameter model"""
    question_text = serializers.CharField(source='question.question_text', read_only=True)
    subtest_name = serializers.CharField(source='question.subtest.name', read_only=True)
    
    class Meta:
        model = IRTParameter
        fields = [
            'id', 'question', 'question_text', 'subtest_name',
            'discrimination', 'difficulty', 'guessing', 'sample_size',
            'reliability', 'calibrated_at', 'calibrated_by'
        ]
        read_only_fields = ['id', 'calibrated_at']


class AnswerSubmissionSerializer(serializers.Serializer):
    """Serializer untuk submit jawaban"""
    question_id = serializers.IntegerField()
    selected_choice_id = serializers.IntegerField(required=False, allow_null=True)
    essay_answer = serializers.CharField(required=False, allow_blank=True)
    time_spent_seconds = serializers.IntegerField(default=0)
    
    def validate(self, attrs):
        selected_choice_id = attrs.get('selected_choice_id')
        essay_answer = attrs.get('essay_answer')
        
        if not selected_choice_id and not essay_answer:
            raise serializers.ValidationError('Harus memilih jawaban atau menulis esai')
        
        return attrs


class IRTCalculationSerializer(serializers.Serializer):
    """Serializer untuk kalkulasi IRT"""
    participation_id = serializers.IntegerField()
    recalculate = serializers.BooleanField(default=False)

