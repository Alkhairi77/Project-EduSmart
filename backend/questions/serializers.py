from rest_framework import serializers
from .models import Question, Choice, QuestionImage, QuestionImportLog
from exams.models import Subtest


class SubtestSerializer(serializers.ModelSerializer):
    """Serializer untuk Subtest model"""
    
    class Meta:
        model = Subtest
        fields = ['id', 'name', 'description', 'duration_minutes', 'created_at', 'updated_at']


class ChoiceSerializer(serializers.ModelSerializer):
    """Serializer untuk Choice model"""
    
    class Meta:
        model = Choice
        fields = ['id', 'choice_text', 'is_correct', 'order', 'image']


class QuestionImageSerializer(serializers.ModelSerializer):
    """Serializer untuk QuestionImage model"""
    
    class Meta:
        model = QuestionImage
        fields = ['id', 'image', 'caption', 'order']


class QuestionSerializer(serializers.ModelSerializer):
    """Serializer untuk Question model"""
    choices = ChoiceSerializer(many=True, read_only=True)
    images = QuestionImageSerializer(many=True, read_only=True)
    subtest_name = serializers.CharField(source='subtest.name', read_only=True)
    
    # Add simple choice fields for frontend compatibility
    choice_a = serializers.SerializerMethodField()
    choice_b = serializers.SerializerMethodField()
    choice_c = serializers.SerializerMethodField()
    choice_d = serializers.SerializerMethodField()
    choice_e = serializers.SerializerMethodField()
    correct_answer = serializers.SerializerMethodField()
    
    class Meta:
        model = Question
        fields = [
            'id', 'subtest', 'subtest_name', 'question_text', 'question_type',
            'difficulty', 'discrimination', 'difficulty_irt', 'guessing',
            'is_active', 'created_by', 'created_at', 'updated_at',
            'choices', 'images', 
            'choice_a', 'choice_b', 'choice_c', 'choice_d', 'choice_e', 'correct_answer'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
    
    def get_choice_a(self, obj):
        choice = obj.choices.filter(order=1).first()
        return choice.choice_text if choice else ''
    
    def get_choice_b(self, obj):
        choice = obj.choices.filter(order=2).first()
        return choice.choice_text if choice else ''
    
    def get_choice_c(self, obj):
        choice = obj.choices.filter(order=3).first()
        return choice.choice_text if choice else ''
    
    def get_choice_d(self, obj):
        choice = obj.choices.filter(order=4).first()
        return choice.choice_text if choice else ''
    
    def get_choice_e(self, obj):
        choice = obj.choices.filter(order=5).first()
        return choice.choice_text if choice else ''
    
    def get_correct_answer(self, obj):
        choice = obj.choices.filter(is_correct=True).first()
        if choice:
            order_to_letter = {1: 'A', 2: 'B', 3: 'C', 4: 'D', 5: 'E'}
            return order_to_letter.get(choice.order, '')
        return ''


class QuestionCreateSerializer(serializers.ModelSerializer):
    """Serializer untuk membuat soal baru"""
    choices = ChoiceSerializer(many=True, required=False, read_only=True)
    images = QuestionImageSerializer(many=True, required=False, read_only=True)
    subtest_name = serializers.CharField(source='subtest.name', read_only=True)
    
    # Simple choice fields for response (read-only)
    choice_a_read = serializers.SerializerMethodField()
    choice_b_read = serializers.SerializerMethodField()
    choice_c_read = serializers.SerializerMethodField()
    choice_d_read = serializers.SerializerMethodField()
    choice_e_read = serializers.SerializerMethodField()
    correct_answer_read = serializers.SerializerMethodField()
    
    # Simple choice fields (write-only - for input)
    choice_a = serializers.CharField(required=False, allow_blank=True, write_only=True)
    choice_b = serializers.CharField(required=False, allow_blank=True, write_only=True)
    choice_c = serializers.CharField(required=False, allow_blank=True, write_only=True)
    choice_d = serializers.CharField(required=False, allow_blank=True, write_only=True)
    choice_e = serializers.CharField(required=False, allow_blank=True, write_only=True)
    correct_answer = serializers.CharField(required=False, allow_blank=True, write_only=True)

    # Image uploads (write-only)
    question_images = serializers.ListField(
        child=serializers.ImageField(allow_empty_file=False, use_url=False),
        required=False,
        write_only=True
    )
    choice_a_image = serializers.ImageField(required=False, allow_null=True, write_only=True)
    choice_b_image = serializers.ImageField(required=False, allow_null=True, write_only=True)
    choice_c_image = serializers.ImageField(required=False, allow_null=True, write_only=True)
    choice_d_image = serializers.ImageField(required=False, allow_null=True, write_only=True)
    choice_e_image = serializers.ImageField(required=False, allow_null=True, write_only=True)
    
    class Meta:
        model = Question
        fields = [
            'id', 'subtest', 'subtest_name', 'question_text', 'question_type', 'difficulty',
            'discrimination', 'difficulty_irt', 'guessing', 'is_active',
            'choice_a', 'choice_b', 'choice_c', 'choice_d', 'choice_e', 'correct_answer',
            'choice_a_read', 'choice_b_read', 'choice_c_read', 'choice_d_read', 'choice_e_read', 'correct_answer_read',
            'choice_a_image', 'choice_b_image', 'choice_c_image', 'choice_d_image', 'choice_e_image',
            'question_images', 'choices', 'images', 'created_by', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at', 'choices', 'images', 'subtest_name']
    
    def get_choice_a_read(self, obj):
        choice = obj.choices.filter(order=1).first()
        return choice.choice_text if choice else ''
    
    def get_choice_b_read(self, obj):
        choice = obj.choices.filter(order=2).first()
        return choice.choice_text if choice else ''
    
    def get_choice_c_read(self, obj):
        choice = obj.choices.filter(order=3).first()
        return choice.choice_text if choice else ''
    
    def get_choice_d_read(self, obj):
        choice = obj.choices.filter(order=4).first()
        return choice.choice_text if choice else ''
    
    def get_choice_e_read(self, obj):
        choice = obj.choices.filter(order=5).first()
        return choice.choice_text if choice else ''
    
    def get_correct_answer_read(self, obj):
        choice = obj.choices.filter(is_correct=True).first()
        if choice:
            order_to_letter = {1: 'A', 2: 'B', 3: 'C', 4: 'D', 5: 'E'}
            return order_to_letter.get(choice.order, '')
        return ''
    
    def create(self, validated_data):
        choices_data = validated_data.pop('choices', [])
        images_data = validated_data.pop('images', [])
        uploaded_question_images = validated_data.pop('question_images', [])
        
        # Extract simple choice fields
        choice_a = validated_data.pop('choice_a', '')
        choice_b = validated_data.pop('choice_b', '')
        choice_c = validated_data.pop('choice_c', '')
        choice_d = validated_data.pop('choice_d', '')
        choice_e = validated_data.pop('choice_e', '')
        correct_answer = validated_data.pop('correct_answer', '').upper()
        choice_a_image = validated_data.pop('choice_a_image', None)
        choice_b_image = validated_data.pop('choice_b_image', None)
        choice_c_image = validated_data.pop('choice_c_image', None)
        choice_d_image = validated_data.pop('choice_d_image', None)
        choice_e_image = validated_data.pop('choice_e_image', None)
        
        # Auto set created_by dari request user
        validated_data['created_by'] = self.context['request'].user
        
        question = Question.objects.create(**validated_data)
        
        # Create choices from array (if provided)
        if choices_data:
            for choice_data in choices_data:
                Choice.objects.create(question=question, **choice_data)
        # Or create from simple fields
        else:
            choices = [
                (choice_a, choice_a_image, 1, 'A'),
                (choice_b, choice_b_image, 2, 'B'),
                (choice_c, choice_c_image, 3, 'C'),
                (choice_d, choice_d_image, 4, 'D'),
                (choice_e, choice_e_image, 5, 'E')
            ]
            for choice_text, choice_image, order, letter in choices:
                if choice_text:
                    Choice.objects.create(
                        question=question,
                        choice_text=choice_text,
                        order=order,
                        is_correct=(letter == correct_answer),
                        image=choice_image
                    )
        
        # Create images
        for image_data in images_data:
            QuestionImage.objects.create(question=question, **image_data)

        # Create uploaded question images
        for idx, img in enumerate(uploaded_question_images, start=1):
            QuestionImage.objects.create(question=question, image=img, order=idx)
        
        return question
    
    def update(self, instance, validated_data):
        choices_data = validated_data.pop('choices', [])
        images_data = validated_data.pop('images', [])
        uploaded_question_images = validated_data.pop('question_images', [])
        
        # Extract simple choice fields
        choice_a = validated_data.pop('choice_a', None)
        choice_b = validated_data.pop('choice_b', None)
        choice_c = validated_data.pop('choice_c', None)
        choice_d = validated_data.pop('choice_d', None)
        choice_e = validated_data.pop('choice_e', None)
        correct_answer = validated_data.pop('correct_answer', '').upper()
        choice_a_image = validated_data.pop('choice_a_image', None)
        choice_b_image = validated_data.pop('choice_b_image', None)
        choice_c_image = validated_data.pop('choice_c_image', None)
        choice_d_image = validated_data.pop('choice_d_image', None)
        choice_e_image = validated_data.pop('choice_e_image', None)
        
        # Update question fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update choices if simple fields provided
        if choice_a is not None or choice_b is not None:
            # Clear existing choices
            instance.choices.all().delete()
            
            choices = [
                (choice_a, choice_a_image, 1, 'A'),
                (choice_b, choice_b_image, 2, 'B'),
                (choice_c, choice_c_image, 3, 'C'),
                (choice_d, choice_d_image, 4, 'D'),
                (choice_e, choice_e_image, 5, 'E')
            ]
            for choice_text, choice_image, order, letter in choices:
                if choice_text:
                    Choice.objects.create(
                        question=instance,
                        choice_text=choice_text,
                        order=order,
                        is_correct=(letter == correct_answer),
                        image=choice_image
                    )

        # Append uploaded question images if provided
        for idx, img in enumerate(uploaded_question_images, start=instance.images.count() + 1):
            QuestionImage.objects.create(question=instance, image=img, order=idx)
        
        return instance


class QuestionImportLogSerializer(serializers.ModelSerializer):
    """Serializer untuk QuestionImportLog model"""
    imported_by_name = serializers.CharField(source='imported_by.get_full_name', read_only=True)
    
    class Meta:
        model = QuestionImportLog
        fields = [
            'id', 'file_name', 'status', 'total_rows', 'success_count',
            'error_count', 'error_log', 'imported_by', 'imported_by_name',
            'created_at', 'completed_at'
        ]
        read_only_fields = [
            'id', 'file_name', 'file_path', 'total_rows', 'success_count',
            'error_count', 'error_log', 'imported_by', 'created_at', 'completed_at'
        ]


class ExcelImportSerializer(serializers.Serializer):
    """Serializer untuk import Excel"""
    file = serializers.FileField()
    subtest_id = serializers.IntegerField()
    
    def validate_file(self, value):
        if not value.name.endswith(('.xlsx', '.xls')):
            raise serializers.ValidationError('File harus berupa Excel (.xlsx atau .xls)')
        return value

