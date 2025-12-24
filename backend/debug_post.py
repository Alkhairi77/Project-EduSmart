#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
django.setup()

from accounts.models import User
from exams.models import Subtest
from rest_framework.test import APIRequestFactory
from rest_framework_simplejwt.tokens import RefreshToken
from questions.views import QuestionListCreateView

# Get admin user
admin = User.objects.get(username='admin')
refresh = RefreshToken.for_user(admin)
access_token = str(refresh.access_token)

# Get subtest
subtest = Subtest.objects.get(name='Matematika')

print("\n" + "="*80)
print("DEBUG: POST Create Question")
print("="*80 + "\n")

new_question_data = {
    'subtest': subtest.id,
    'question_text': 'Test soal API',
    'question_type': 'multiple_choice',
    'difficulty': 'easy',
    'choice_a': 'Jawaban A',
    'choice_b': 'Jawaban B',
    'choice_c': 'Jawaban C',
    'choice_d': 'Jawaban D',
    'choice_e': 'Jawaban E',
    'correct_answer': 'A',
    'discrimination': 1.0,
    'difficulty_irt': 0.0,
    'guessing': 0.2,
    'is_active': True
}

print(f"Request Data: {new_question_data}")

factory = APIRequestFactory()
request = factory.post(
    '/api/questions/questions/',
    new_question_data,
    format='json',
    HTTP_AUTHORIZATION=f'Bearer {access_token}'
)
request.user = admin

view = QuestionListCreateView.as_view()
response = view(request)

print(f"\nResponse Status: {response.status_code}")
print(f"Response Data Type: {type(response.data)}")
print(f"Response Data: {response.data}")

print("\n" + "="*80 + "\n")
