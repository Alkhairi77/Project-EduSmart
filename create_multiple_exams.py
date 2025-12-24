#!/usr/bin/env python
"""Create multiple test exams for better testing"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
sys.path.insert(0, 'e:\\PROYEK2\\backend')
django.setup()

from exams.models import Subtest, Exam
from datetime import timedelta
from django.utils import timezone

# Get existing subtests
subtests = list(Subtest.objects.all()[:3])
if len(subtests) < 2:
    print("❌ Not enough subtests. Please create subtests first.")
    sys.exit(1)

now = timezone.now()

# Create multiple exams with different statuses
exams_data = [
    {
        'name': 'UTBK Simulasi Batch 1 - Aktif',
        'description': 'Simulasi UTBK sesi pertama (sedang berlangsung)',
        'status': 'active',
        'start_time': now - timedelta(minutes=30),
        'end_time': now + timedelta(hours=2),
    },
    {
        'name': 'UTBK Simulasi Batch 2 - Akan Datang',
        'description': 'Simulasi UTBK sesi kedua (akan datang)',
        'status': 'scheduled',
        'start_time': now + timedelta(hours=4),
        'end_time': now + timedelta(hours=6),
    },
    {
        'name': 'UTBK Simulasi Batch 3 - Aktif',
        'description': 'Simulasi UTBK sesi ketiga (sedang berlangsung)',
        'status': 'active',
        'start_time': now - timedelta(hours=1),
        'end_time': now + timedelta(hours=1, minutes=30),
    },
]

print("Creating test exams...")
for exam_data in exams_data:
    exam, created = Exam.objects.update_or_create(
        name=exam_data['name'],
        defaults={
            'description': exam_data['description'],
            'status': exam_data['status'],
            'start_time': exam_data['start_time'],
            'end_time': exam_data['end_time'],
            'max_attempts': 2,
            'is_randomized': True,
            'show_correct_answer': False,
        }
    )
    
    # Add subtests
    exam.subtests.set(subtests[:2])
    exam.recalculate_total_duration()
    
    status_icon = "✅" if created else "🔄"
    print(f"{status_icon} {exam.name} - Status: {exam.status}, Active: {exam.is_active}")

# Count active exams
active_count = Exam.objects.filter(
    status='active',
    start_time__lte=now,
    end_time__gte=now
).count()

print(f"\n📊 Summary:")
print(f"  Total Exams: {Exam.objects.count()}")
print(f"  Active Now: {active_count}")
print(f"  Total Subtests: {Subtest.objects.count()}")
print("\n✅ Test data ready!")
