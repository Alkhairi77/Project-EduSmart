#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
django.setup()

from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import User
from exams.models import Subtest
from rest_framework.test import APIRequestFactory
from rest_framework_simplejwt.tokens import RefreshToken
from questions.views import import_questions_excel

# Get or create admin user
admin, created = User.objects.get_or_create(
    username='admin',
    defaults={
        'email': 'admin@example.com',
        'is_admin': True,
        'is_staff': True
    }
)

# Get or create subtest
subtest, created = Subtest.objects.get_or_create(
    name='Matematika',
    defaults={
        'description': 'Subtest Matematika',
        'duration_minutes': 60
    }
)

print(f"\n✅ Admin user: {admin.username} (is_admin: {admin.is_admin})")
print(f"✅ Subtest: {subtest.name} (ID: {subtest.id})")

# Get JWT token
refresh = RefreshToken.for_user(admin)
access_token = str(refresh.access_token)

# Read the template file
with open('template_soal_utbk.xlsx', 'rb') as f:
    file_content = f.read()

# Create uploaded file
uploaded_file = SimpleUploadedFile(
    'template_soal_utbk.xlsx',
    file_content,
    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
)

# Create request with auth header
factory = APIRequestFactory()
request = factory.post(
    '/api/questions/import-excel/',
    {
        'file': uploaded_file,
        'subtest_id': subtest.id
    },
    format='multipart',
    HTTP_AUTHORIZATION=f'Bearer {access_token}'
)
request.user = admin

# Call the view
print("\n" + "="*80)
print("TESTING EXCEL IMPORT")
print("="*80 + "\n")

response = import_questions_excel(request)

print(f"Response Status: {response.status_code}")
print(f"Response Data: {response.data}")

if response.status_code == 200:
    print("\n✅ Import berhasil!")
    import_log = response.data.get('import_log', {})
    print(f"Total rows: {import_log.get('total_rows')}")
    print(f"Success count: {import_log.get('success_count')}")
    print(f"Error count: {import_log.get('error_count')}")
    print(f"Status: {import_log.get('status')}")
    if import_log.get('error_log'):
        print(f"Error log:\n{import_log.get('error_log')}")
else:
    print("\n❌ Import gagal!")
    print(f"Error: {response.data}")

print("\n" + "="*80)
