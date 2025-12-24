#!/usr/bin/env python
import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
django.setup()

from accounts.models import User
from questions.models import Question
from rest_framework.test import APIRequestFactory
from rest_framework_simplejwt.tokens import RefreshToken
from questions.views import QuestionDetailView

# Get admin user
admin = User.objects.get(username='admin')
refresh = RefreshToken.for_user(admin)
access_token = str(refresh.access_token)

# Get a question to update
test_q = Question.objects.filter(question_text__startswith='Test soal dari API').first()

if not test_q:
    print("No test question found")
    exit(1)

print("\n" + "="*80)
print(f"DEBUG: PUT Update Question {test_q.id}")
print("="*80 + "\n")

update_data = {
    'subtest': test_q.subtest.id,
    'question_text': 'Test soal dari API - UPDATED',
    'choice_a': 'Jawaban A - Updated',
    'choice_b': 'Jawaban B - Updated',
    'choice_c': 'Jawaban C - Updated',
    'choice_d': 'Jawaban D - Updated',
    'choice_e': 'Jawaban E - Updated',
    'correct_answer': 'B'
}

print(f"Update Data: {update_data}")

factory = APIRequestFactory()
request = factory.put(
    f'/api/questions/questions/{test_q.id}/',
    update_data,
    format='json',
    HTTP_AUTHORIZATION=f'Bearer {access_token}'
)
request.user = admin

view = QuestionDetailView.as_view()
response = view(request, pk=test_q.id)

print(f"\nResponse Status: {response.status_code}")
print(f"Response Data: {response.data}")

print("\n" + "="*80 + "\n")
