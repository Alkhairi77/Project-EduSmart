#!/usr/bin/env python
import os
import django
import json
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
django.setup()

from rest_framework.test import APIClient
from accounts.models import User

# Create test client
client = APIClient()

# Get or create a test user
user, created = User.objects.get_or_create(username='testuser', defaults={'email': 'test@example.com'})
if created:
    user.set_password('testpass123')
    user.save()

# Authenticate
client.force_authenticate(user=user)

# Test active exams endpoint
print("\n" + "="*80)
print("TESTING /api/exams/exams/active/ ENDPOINT")
print("="*80 + "\n")

response = client.get('/api/exams/exams/active/')
print(f"Response Status: {response.status_code}")
print(f"Content-Type: {response.get('Content-Type')}")

if response.status_code == 200:
    data = response.json()
    print(f"\n✅ API Response Success!")
    print(f"Total Exams Returned: {len(data) if isinstance(data, list) else 'N/A'}")
    
    if isinstance(data, list) and len(data) > 0:
        print(f"\n📋 First Exam Details:")
        first_exam = data[0]
        print(json.dumps(first_exam, indent=2, default=str))
        
        # Show all exams summary
        print(f"\n📊 All Exams Summary:")
        for exam in data:
            now = datetime.now(exam.get('start_time') and datetime.fromisoformat(exam['start_time']).tzinfo or None) if exam.get('start_time') else datetime.now()
            start = datetime.fromisoformat(exam['start_time'].replace('Z', '+00:00')) if exam.get('start_time') else None
            end = datetime.fromisoformat(exam['end_time'].replace('Z', '+00:00')) if exam.get('end_time') else None
            
            if start and end:
                if now < start:
                    status_label = "📅 Akan Datang"
                elif now > end:
                    status_label = "✅ Selesai"
                else:
                    status_label = "⚡ Sedang Berlangsung"
            else:
                status_label = "❓ Status Tidak Jelas"
            
            print(f"  • {exam.get('id')} | {exam.get('name')} | {status_label} | Peserta: {exam.get('participant_count', 0)}")
    else:
        print("\n⚠️ No exams returned!")
        print(f"Response: {json.dumps(data, indent=2)}")
else:
    print(f"\n❌ API Error!")
    print(f"Response: {response.json()}")

print("\n" + "="*80)
