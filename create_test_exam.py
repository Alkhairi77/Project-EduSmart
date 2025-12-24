#!/usr/bin/env python
"""Create active exam for testing"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
sys.path.insert(0, 'e:\\PROYEK2\\backend')
django.setup()

from exams.models import Subtest, Exam
from exams.serializers import ExamSerializer
from datetime import timedelta
from django.utils import timezone

# Create or get subtest
subtest, created = Subtest.objects.get_or_create(
    name='Penalaran Matematika',
    defaults={
        'description': 'Subtest untuk menguji kemampuan penalaran matematika',
        'duration_minutes': 60,
        'is_active': True
    }
)
print(f"✓ Subtest: {subtest.name} (ID: {subtest.id})")

subtest2, created = Subtest.objects.get_or_create(
    name='Literasi Bahasa Indonesia',
    defaults={
        'description': 'Subtest untuk menguji kemampuan literasi bahasa',
        'duration_minutes': 45,
        'is_active': True
    }
)
print(f"✓ Subtest: {subtest2.name} (ID: {subtest2.id})")

# Create active exam
now = timezone.now()
exam, created = Exam.objects.update_or_create(
    name='UTBK Simulasi Batch 1',
    defaults={
        'description': 'Simulasi UTBK pertama untuk tahun 2025',
        'status': 'active',  # Set to active
        'start_time': now - timedelta(minutes=30),  # Started 30 min ago
        'end_time': now + timedelta(hours=2),  # Ends in 2 hours
        'max_attempts': 2,
        'is_randomized': True,
        'show_correct_answer': False,
        'total_duration_minutes': 105
    }
)

if created:
    exam.subtests.add(subtest, subtest2)
    exam.save()
    print(f"✅ Created new active exam: {exam.name} (ID: {exam.id})")
else:
    exam.subtests.set([subtest, subtest2])
    exam.save()
    print(f"✅ Updated exam: {exam.name} (ID: {exam.id})")

# Test serialization
serializer = ExamSerializer(exam)
print("\n📊 Exam Status Check:")
print(f"  - Status: {exam.status}")
print(f"  - Start: {exam.start_time}")
print(f"  - End: {exam.end_time}")
print(f"  - Is Active: {exam.is_active}")
print(f"  - Subtests: {exam.subtests.count()}")

print("\n✅ Test data created successfully!")
print(f"API Endpoint: http://localhost:8000/api/exams/exams/active/")
