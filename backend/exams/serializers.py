from rest_framework import serializers
from .models import Subtest, Exam, ExamParticipation
from accounts.serializers import UserSerializer


class SubtestSerializer(serializers.ModelSerializer):
    """Serializer untuk Subtest model"""
    
    class Meta:
        model = Subtest
        fields = [
            'id', 'name', 'description', 'duration_minutes', 'is_active', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ExamParticipationSerializer(serializers.ModelSerializer):
    """Serializer untuk ExamParticipation model"""
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    student_id = serializers.CharField(source='student.student_id', read_only=True)
    
    class Meta:
        model = ExamParticipation
        fields = [
            'id', 'student', 'student_name', 'student_id', 'status',
            'started_at', 'completed_at', 'time_spent_minutes',
            'attempt_number', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'time_spent_minutes', 'created_at', 'updated_at'
        ]


class ExamSerializer(serializers.ModelSerializer):
    """Serializer untuk Exam model"""
    subtests = SubtestSerializer(many=True, read_only=True)
    participant_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        read_only=True,
        source='participants'
    )
    created_by_id = serializers.IntegerField(source='created_by.id', read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    is_upcoming = serializers.BooleanField(read_only=True)
    is_past = serializers.BooleanField(read_only=True)
    participant_count = serializers.IntegerField(source='participants.count', read_only=True)
    
    class Meta:
        model = Exam
        fields = [
            'id', 'name', 'description', 'subtests', 'total_duration_minutes',
            'status', 'start_time', 'end_time', 'max_attempts',
            'is_randomized', 'show_correct_answer', 'participant_ids',
            'participant_count', 'created_by_id', 'created_at',
            'updated_at', 'is_active', 'is_upcoming', 'is_past'
        ]
        read_only_fields = [
            'id', 'total_duration_minutes', 'created_by_id', 'created_at', 'updated_at',
            'is_active', 'is_upcoming', 'is_past', 'participant_count', 'participant_ids'
        ]


class ExamCreateSerializer(serializers.ModelSerializer):
    """Serializer untuk membuat exam baru (digabung dengan session management)"""
    participant_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text='List ID siswa yang akan mengikuti ujian (opsional, siswa bisa join otomatis)'
    )
    subtest_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text='List ID subtest yang akan diujikan (deprecated, gunakan subtests)'
    )
    subtests = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        help_text='List ID subtest yang akan diujikan'
    )
    
    class Meta:
        model = Exam
        fields = [
            'name', 'description', 'subtest_ids', 'subtests', 'start_time', 'end_time',
            'max_attempts', 'is_randomized', 'show_correct_answer',
            'participant_ids', 'status'
        ]
    
    def create(self, validated_data):
        participant_ids = validated_data.pop('participant_ids', [])
        # Support both subtest_ids (deprecated) dan subtests (new)
        subtest_ids = validated_data.pop('subtest_ids', []) or validated_data.pop('subtests', [])
        
        # REVISI: Auto set created_by dari request user
        validated_data['created_by'] = self.context['request'].user
        
        exam = Exam.objects.create(**validated_data)
        
        # Set subtests
        if subtest_ids:
            exam.subtests.set(subtest_ids)
            # Calculate total duration
            total_duration = sum(
                Subtest.objects.filter(id__in=subtest_ids).values_list('duration_minutes', flat=True)
            )
            exam.total_duration_minutes = total_duration
            exam.save()
        
        # Set participants (opsional - siswa bisa join otomatis via start_exam)
        if participant_ids:
            exam.participants.set(participant_ids)
        
        return exam
    
    def update(self, instance, validated_data):
        participant_ids = validated_data.pop('participant_ids', None)
        # Support both subtest_ids (deprecated) dan subtests (new)
        subtest_ids = validated_data.pop('subtest_ids', None) or validated_data.pop('subtests', None)
        
        # Update basic fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update subtests if provided
        if subtest_ids is not None:
            instance.subtests.set(subtest_ids)
            # Calculate total duration
            total_duration = sum(
                Subtest.objects.filter(id__in=subtest_ids).values_list('duration_minutes', flat=True)
            )
            instance.total_duration_minutes = total_duration
            instance.save()
        
        # Update participants if provided
        if participant_ids is not None:
            instance.participants.set(participant_ids)
        
        return instance


class ExamStartSerializer(serializers.Serializer):
    """Serializer untuk memulai ujian"""
    exam_id = serializers.IntegerField()
    
    def validate_exam_id(self, value):
        try:
            exam = Exam.objects.get(id=value)
            if not exam.is_active:
                raise serializers.ValidationError('Ujian tidak aktif')
            return value
        except Exam.DoesNotExist:
            raise serializers.ValidationError('Ujian tidak ditemukan')

