#!/usr/bin/env python
"""Test script untuk API ujian"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
sys.path.insert(0, 'e:\\PROYEK2\\backend')
django.setup()

from exams.models import Subtest, Exam
from exams.serializers import ExamSerializer, SubtestSerializer
from datetime import datetime, timedelta
from django.utils import timezone

# Create test subtest
subtest, created = Subtest.objects.get_or_create(
    name='Test Subtest',
    defaults={
        'description': 'Test Description',
        'duration_minutes': 60,
        'is_active': True
    }
)
print(f"✓ Subtest created: {subtest.name} (ID: {subtest.id})")

# Create test exam
exam, created = Exam.objects.get_or_create(
    name='Test Exam',
    defaults={
        'description': 'Test Exam Description',
        'status': 'draft',
        'start_time': timezone.now() + timedelta(hours=1),
        'end_time': timezone.now() + timedelta(hours=2),
        'max_attempts': 1,
        'is_randomized': True,
        'show_correct_answer': False,
        'total_duration_minutes': 60
    }
)
exam.subtests.add(subtest)
print(f"✓ Exam created: {exam.name} (ID: {exam.id})")

# Serialize the exam
serializer = ExamSerializer(exam)
print("\n✓ Serialized Exam:")
import json
print(json.dumps(serializer.data, indent=2, default=str))

print("\n✅ API test passed!")
