#!/usr/bin/env python
"""
Script untuk memverifikasi semua perbaikan soal sudah bekerja dengan benar
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'utbk_simulation.settings')
django.setup()

from accounts.models import User
from exams.models import Subtest
from questions.models import Question, Choice
from rest_framework.test import APIRequestFactory
from rest_framework_simplejwt.tokens import RefreshToken
from questions.views import QuestionListCreateView, QuestionDetailView

# Get admin user
admin = User.objects.get(username='admin')
refresh = RefreshToken.for_user(admin)
access_token = str(refresh.access_token)

# Get subtest
subtest = Subtest.objects.get(name='Matematika')

print("\n" + "="*80)
print("VERIFIKASI PERBAIKAN SOAL - CHECKLIST")
print("="*80 + "\n")

tests_passed = 0
tests_failed = 0

# TEST 1: Verify questions exist
print("✓ TEST 1: Questions dibuat dari Excel import")
questions = Question.objects.filter(subtest=subtest)
if questions.count() >= 3:
    print(f"  ✅ PASS: {questions.count()} questions ditemukan")
    tests_passed += 1
else:
    print(f"  ❌ FAIL: Hanya {questions.count()} questions ditemukan (diharapkan ≥3)")
    tests_failed += 1

# TEST 2: Verify choices created
print("\n✓ TEST 2: Pilihan jawaban dibuat dengan benar")
first_question = questions.first()
if first_question and first_question.choices.count() == 5:
    print(f"  ✅ PASS: Question '{first_question.question_text[:30]}...' memiliki 5 pilihan")
    tests_passed += 1
else:
    print(f"  ❌ FAIL: Question tidak memiliki 5 pilihan")
    tests_failed += 1

# TEST 3: Verify correct answer is marked
print("\n✓ TEST 3: Jawaban benar ditandai dengan benar")
correct_choice = first_question.choices.filter(is_correct=True).first()
if correct_choice:
    order_to_letter = {1: 'A', 2: 'B', 3: 'C', 4: 'D', 5: 'E'}
    correct_letter = order_to_letter.get(correct_choice.order)
    print(f"  ✅ PASS: Jawaban benar adalah '{correct_letter}' - '{correct_choice.choice_text}'")
    tests_passed += 1
else:
    print(f"  ❌ FAIL: Tidak ada jawaban yang ditandai sebagai benar")
    tests_failed += 1

# TEST 4: Test API GET questions with serializer
print("\n✓ TEST 4: API GET questions mengembalikan format yang benar")
factory = APIRequestFactory()
request = factory.get(
    f'/api/questions/questions/?subtest_id={subtest.id}',
    HTTP_AUTHORIZATION=f'Bearer {access_token}'
)
request.user = admin

view = QuestionListCreateView.as_view()
response = view(request)

if response.status_code == 200:
    data = response.data
    results = data.get('results', []) if isinstance(data, dict) else data
    
    if results and len(results) > 0:
        first_result = results[0]
        
        # Check for simple choice fields
        has_choices = all(k in first_result for k in ['choice_a', 'choice_b', 'choice_c', 'choice_d', 'choice_e'])
        has_correct = 'correct_answer' in first_result
        has_choices_array = 'choices' in first_result and isinstance(first_result['choices'], list)
        has_irt = all(k in first_result for k in ['discrimination', 'difficulty_irt', 'guessing'])
        
        if has_choices and has_correct and has_choices_array and has_irt:
            print(f"  ✅ PASS: Response berisi semua field yang diperlukan")
            print(f"     - Simple choices (A,B,C,D,E): ✅")
            print(f"     - Correct answer: ✅")
            print(f"     - Choices array: ✅")
            print(f"     - IRT parameters: ✅")
            tests_passed += 1
        else:
            print(f"  ❌ FAIL: Response missing fields")
            print(f"     - Simple choices: {'✅' if has_choices else '❌'}")
            print(f"     - Correct answer: {'✅' if has_correct else '❌'}")
            print(f"     - Choices array: {'✅' if has_choices_array else '❌'}")
            print(f"     - IRT parameters: {'✅' if has_irt else '❌'}")
            tests_failed += 1
    else:
        print(f"  ❌ FAIL: Tidak ada results dalam response")
        tests_failed += 1
else:
    print(f"  ❌ FAIL: API response status {response.status_code}")
    tests_failed += 1

# TEST 5: Test API POST create question
print("\n✓ TEST 5: API POST question dengan format baru")
new_question_data = {
    'subtest': subtest.id,
    'question_text': 'Test soal dari API',
    'question_type': 'multiple_choice',
    'difficulty': 'easy',
    'choice_a': 'Jawaban A',
    'choice_b': 'Jawaban B',
    'choice_c': 'Jawaban C',
    'choice_d': 'Jawaban D',
    'choice_e': 'Jawaban E',
    'correct_answer': 'C',
    'discrimination': 1.0,
    'difficulty_irt': 0.0,
    'guessing': 0.2,
    'is_active': True
}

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

if response.status_code in [200, 201]:
    new_q_data = response.data
    if isinstance(new_q_data, dict) and 'id' in new_q_data:
        # Verify choices were created
        new_q = Question.objects.get(id=new_q_data['id'])
        if new_q.choices.count() == 5:
            print(f"  ✅ PASS: Question dibuat dengan 5 pilihan jawaban")
            tests_passed += 1
        else:
            print(f"  ❌ FAIL: Question dibuat tapi hanya {new_q.choices.count()} pilihan")
            tests_failed += 1
    else:
        print(f"  ❌ FAIL: Response tidak memiliki ID")
        tests_failed += 1
else:
    print(f"  ❌ FAIL: API response status {response.status_code}")
    print(f"     Error: {response.data}")
    tests_failed += 1

# TEST 6: Test API PUT update question
print("\n✓ TEST 6: API PUT update question")
test_q = Question.objects.filter(question_text='Test soal dari API').first()
if test_q:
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
    
    if response.status_code in [200, 204]:
        # Verify update
        updated_q = Question.objects.get(id=test_q.id)
        if updated_q.question_text == update_data['question_text']:
            # Check if choices were updated
            correct_choice = updated_q.choices.filter(is_correct=True).first()
            if correct_choice and correct_choice.order == 2:  # B = 2
                print(f"  ✅ PASS: Question diupdate dengan benar")
                tests_passed += 1
            else:
                print(f"  ❌ FAIL: Jawaban benar tidak terupdate")
                tests_failed += 1
        else:
            print(f"  ❌ FAIL: Teks question tidak terupdate")
            tests_failed += 1
    else:
        print(f"  ❌ FAIL: API response status {response.status_code}")
        tests_failed += 1
else:
    print(f"  ⚠️  SKIP: Test question tidak ditemukan")

# Summary
print("\n" + "="*80)
print("HASIL VERIFIKASI")
print("="*80)
print(f"\n✅ PASS: {tests_passed}")
print(f"❌ FAIL: {tests_failed}")

if tests_failed == 0:
    print("\n🎉 SEMUA TEST PASSED! Perbaikan soal sudah bekerja dengan benar.")
else:
    print(f"\n⚠️  Ada {tests_failed} test yang gagal. Silakan periksa error di atas.")

print("\n" + "="*80 + "\n")
