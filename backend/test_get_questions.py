#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
django.setup()

from accounts.models import User
from exams.models import Subtest
from questions.models import Question
from rest_framework.test import APIRequestFactory
from rest_framework_simplejwt.tokens import RefreshToken
from questions.views import QuestionListCreateView

# Get admin user
admin = User.objects.get(username='admin')

# Get subtest
subtest = Subtest.objects.get(name='Matematika')

# Get JWT token
refresh = RefreshToken.for_user(admin)
access_token = str(refresh.access_token)

print("\n" + "="*80)
print("TESTING GET QUESTIONS API")
print("="*80 + "\n")

# Create request with subtest filter
factory = APIRequestFactory()
request = factory.get(
    f'/api/questions/questions/?subtest_id={subtest.id}',
    HTTP_AUTHORIZATION=f'Bearer {access_token}'
)
request.user = admin

# Create view instance
view = QuestionListCreateView.as_view()
response = view(request)

print(f"Response Status: {response.status_code}")
print(f"Response Data Type: {type(response.data)}")
print(f"Response Data: {response.data}\n")

if response.status_code == 200:
    print("✅ API Response Success!")
    
    # Handle different response types
    if isinstance(response.data, list):
        data = response.data
    elif isinstance(response.data, dict) and 'results' in response.data:
        data = response.data['results']
    else:
        data = [response.data] if response.data else []
    
    print(f"Total questions: {len(data)}\n")
    
    for i, question in enumerate(data, 1):
        print(f"\n📋 Question {i}:")
        print(f"  ID: {question.get('id')}")
        print(f"  Text: {question.get('question_text')}")
        print(f"  Type: {question.get('question_type')}")
        print(f"  Difficulty: {question.get('difficulty')}")
        
        # Show choices in simple format
        print(f"  Choices:")
        print(f"    A) {question.get('choice_a')}")
        print(f"    B) {question.get('choice_b')}")
        print(f"    C) {question.get('choice_c')}")
        print(f"    D) {question.get('choice_d')}")
        print(f"    E) {question.get('choice_e')}")
        print(f"  Correct Answer: {question.get('correct_answer')}")
        
        # Show IRT parameters
        print(f"  IRT Parameters:")
        print(f"    Discrimination: {question.get('discrimination')}")
        print(f"    Difficulty (b): {question.get('difficulty_irt')}")
        print(f"    Guessing: {question.get('guessing')}")
        
        # Show choices array structure
        if question.get('choices'):
            print(f"  Choices Array: {len(question.get('choices', []))} pilihan")
else:
    print("❌ Error!")
    print(f"Response: {response.data}")

print("\n" + "="*80 + "\n")
