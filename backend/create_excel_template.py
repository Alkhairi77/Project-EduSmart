#!/usr/bin/env python
"""
Script untuk membuat file Excel template untuk import soal UTBK
"""
import pandas as pd
import os

# Create sample data
data = {
    'question_text': [
        'Berapakah hasil dari 2 + 2?',
        'Apa ibu kota Indonesia?',
        'Siapa presiden pertama Indonesia?',
    ],
    'question_type': [
        'multiple_choice',
        'multiple_choice',
        'multiple_choice',
    ],
    'difficulty': [
        'easy',
        'easy',
        'medium',
    ],
    'choice_a': [
        '3',
        'Bandung',
        'Soeharto',
    ],
    'choice_b': [
        '4',
        'Jakarta',
        'Soekarno',
    ],
    'choice_c': [
        '5',
        'Surabaya',
        'Habibie',
    ],
    'choice_d': [
        '6',
        'Medan',
        'Megawati',
    ],
    'choice_e': [
        '7',
        'Yogyakarta',
        'Jokowi',
    ],
    'correct_answer': [
        'B',
        'B',
        'B',
    ],
    'discrimination': [
        1.0,
        1.2,
        1.5,
    ],
    'difficulty_irt': [
        -0.5,
        0.0,
        0.5,
    ],
    'guessing': [
        0.2,
        0.2,
        0.25,
    ],
    'is_active': [
        True,
        True,
        True,
    ]
}

# Create DataFrame
df = pd.DataFrame(data)

# Save to Excel
output_path = 'template_soal_utbk.xlsx'
df.to_excel(output_path, index=False, engine='openpyxl')

print(f"✅ Template Excel berhasil dibuat: {output_path}")
print(f"\n📋 Format Kolom:")
print("=" * 80)
for col in df.columns:
    print(f"  • {col}")
print("\n" + "=" * 80)
print("\n📝 Petunjuk Penggunaan:")
print("  1. Buka file template_soal_utbk.xlsx")
print("  2. Isi data soal sesuai format kolom")
print("  3. Pastikan kolom 'correct_answer' diisi dengan huruf A, B, C, D, atau E")
print("  4. Kolom 'question_type' bisa diisi: 'multiple_choice' atau 'essay'")
print("  5. Kolom 'difficulty' bisa diisi: 'easy', 'medium', atau 'hard'")
print("  6. Upload file Excel di halaman admin -> Manajemen Soal -> Import Excel")
print("\n✨ Kolom Opsional (bisa dikosongkan):")
print("  • discrimination (default: 1.0)")
print("  • difficulty_irt (default: 0.0)")
print("  • guessing (default: 0.0)")
print("  • is_active (default: True)")
