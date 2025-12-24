#!/usr/bin/env python
import os
import django
import json
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
django.setup()

from rest_framework.test import APIRequestFactory
from rest_framework_simplejwt.tokens import RefreshToken
from exams.views import active_exams_list
from accounts.models import User

# Get or create test user
user, created = User.objects.get_or_create(username='testuser', defaults={'email': 'test@example.com'})

# Create tokens
refresh = RefreshToken.for_user(user)
access_token = str(refresh.access_token)

# Create factory
factory = APIRequestFactory()

# Create a request with auth header
request = factory.get('/api/exams/exams/active/', HTTP_AUTHORIZATION=f'Bearer {access_token}')
request.user = user

# Call the view
response = active_exams_list(request)

print("\n" + "="*80)
print("TESTING active_exams_list VIEW")
print("="*80 + "\n")
print(f"Response Status: {response.status_code}")

if response.status_code == 200:
    print(f"✅ API Response Success!")
    data = response.data
    print(f"Total Exams Returned: {len(data) if isinstance(data, list) else 'N/A'}")
    
    if isinstance(data, list) and len(data) > 0:
        print(f"\n📊 All Exams Summary:")
        upcomming = 0
        ongoing = 0
        completed = 0
        
        for exam in data:
            start = datetime.fromisoformat(str(exam.get('start_time')).replace('Z', '+00:00'))
            end = datetime.fromisoformat(str(exam.get('end_time')).replace('Z', '+00:00'))
            now = datetime.now(start.tzinfo)
            
            if now < start:
                status = "📅 Akan Datang"
                upcomming += 1
            elif now > end:
                status = "✅ Selesai"
                completed += 1
            else:
                status = "⚡ Sedang Berlangsung"
                ongoing += 1
                
            print(f"  • ID: {exam.get('id')} | {exam.get('name')} | {status}")
            print(f"    Peserta: {exam.get('participant_count')} | Durasi: {exam.get('total_duration_minutes')} menit")
        
        print(f"\n📊 Statistik:")
        print(f"  • Akan Datang: {upcomming}")
        print(f"  • Sedang Berlangsung: {ongoing}")
        print(f"  • Selesai: {completed}")
        print(f"  • Total: {len(data)}")
    else:
        print("\n⚠️ No exams returned!")
else:
    print(f"❌ Error: {response.status_code}")
    print(f"Data: {response.data}")

print("\n" + "="*80 + "\n")
