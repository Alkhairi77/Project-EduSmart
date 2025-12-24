"""
IRT Services untuk integrasi dengan Django models
"""

import math
from typing import List, Dict, Any, Optional
from django.db.models import QuerySet
from .models import IRT3PL, IRTItem, IRTResponse, IRTResult, IRTCalibration
from questions.models import Question, Choice
from results.models import StudentAnswer, ExamResult, IRTParameter
from exams.models import ExamParticipation
from accounts.models import User


class IRTScoringService:
    """
    Service untuk perhitungan skor IRT
    """
    
    def __init__(self):
        self.irt_model = IRT3PL()
        self.calibration = IRTCalibration()
    
    def calculate_exam_score(self, participation: ExamParticipation) -> Dict[str, Any]:
        """
        Hitung skor ujian menggunakan IRT
        
        Args:
            participation: Partisipasi ujian siswa
            
        Returns:
            Dictionary dengan hasil perhitungan
        """
        # Ambil jawaban siswa
        answers = StudentAnswer.objects.filter(participation=participation)
        
        if not answers.exists():
            return {
                'error': 'Tidak ada jawaban untuk dihitung'
            }
        
        # Konversi ke format IRT
        items, responses = self._convert_to_irt_format(answers)
        
        if not items:
            return {
                'error': 'Tidak ada item valid untuk perhitungan'
            }
        
        # Estimasi kemampuan
        result = self.irt_model.estimate_ability(items, responses)
        
        if not result.convergence:
            # Fallback ke perhitungan sederhana
            return self._calculate_simple_score(answers)
        
        # Hitung skor terkonversi
        scaled_score = self.irt_model.scale_score(result.theta)
        
        # Hitung persentil (simplified)
        percentile = self._calculate_percentile(result.theta, participation.exam)
        
        # Hitung statistik dasar
        total_questions = len(answers)
        correct_answers = sum(1 for answer in answers if answer.is_correct)
        wrong_answers = total_questions - correct_answers
        unanswered = 0  # Asumsi semua dijawab
        
        return {
            'theta': result.theta,
            'theta_se': result.theta_se,
            'scaled_score': scaled_score,
            'percentile': percentile,
            'total_questions': total_questions,
            'correct_answers': correct_answers,
            'wrong_answers': wrong_answers,
            'unanswered': unanswered,
            'raw_score': (correct_answers / total_questions * 100) if total_questions > 0 else 0,
            'convergence': result.convergence,
            'iterations': result.iterations,
            'log_likelihood': result.log_likelihood
        }
    
    def _convert_to_irt_format(self, answers: QuerySet) -> tuple[List[IRTItem], List[IRTResponse]]:
        """
        Konversi jawaban siswa ke format IRT
        
        Args:
            answers: QuerySet jawaban siswa
            
        Returns:
            Tuple (items, responses)
        """
        items = []
        responses = []
        
        for answer in answers:
            question = answer.question
            
            # Ambil parameter IRT dari tabel kalibrasi bila ada, jika tidak gunakan dari question
            try:
                irt_param = question.irt_parameters
                discrimination = irt_param.discrimination
                difficulty = irt_param.difficulty
                guessing = irt_param.guessing
            except IRTParameter.DoesNotExist:
                discrimination = question.discrimination
                difficulty = question.difficulty_irt
                guessing = question.guessing

            # Sanitasi nilai agar valid untuk IRTItem
            try:
                safe_discrimination = discrimination if discrimination is not None else 1.0
                # Pastikan > 0 (hindari 0 agar tidak raise)
                if safe_discrimination <= 0:
                    safe_discrimination = 1e-6

                safe_guessing = guessing if guessing is not None else 0.0
                # Clamp ke [0, 1]
                if safe_guessing < 0:
                    safe_guessing = 0.0
                elif safe_guessing > 1:
                    safe_guessing = 1.0

                safe_difficulty = difficulty if difficulty is not None else 0.0

                item = IRTItem(
                    item_id=question.id,
                    discrimination=safe_discrimination,
                    difficulty=safe_difficulty,
                    guessing=safe_guessing
                )
                items.append(item)
            except Exception:
                # Jika gagal membentuk item (mis. parameter invalid), skip item ini
                continue
            
            # Konversi respons
            response = IRTResponse(
                item_id=question.id,
                response=1 if answer.is_correct else 0,
                time_spent=answer.time_spent_seconds or 0.0
            )
            responses.append(response)
        
        return items, responses
    
    def _calculate_simple_score(self, answers: QuerySet) -> Dict[str, Any]:
        """
        Perhitungan skor sederhana sebagai fallback
        
        Args:
            answers: QuerySet jawaban siswa
            
        Returns:
            Dictionary dengan hasil perhitungan sederhana
        """
        total_questions = len(answers)
        correct_answers = sum(1 for answer in answers if answer.is_correct)
        wrong_answers = total_questions - correct_answers
        
        raw_score = (correct_answers / total_questions * 100) if total_questions > 0 else 0
        scaled_score = raw_score * 10  # Skala 0-1000
        
        return {
            'theta': 0.0,
            'theta_se': 0.0,
            'scaled_score': scaled_score,
            'percentile': 50.0,
            'total_questions': total_questions,
            'correct_answers': correct_answers,
            'wrong_answers': wrong_answers,
            'unanswered': 0,
            'raw_score': raw_score,
            'convergence': False,
            'iterations': 0,
            'log_likelihood': 0.0
        }
    
    def _calculate_percentile(self, theta: float, exam: 'Exam') -> float:
        """
        Hitung persentil berdasarkan distribusi skor ujian
        
        Args:
            theta: Kemampuan siswa
            exam: Ujian yang diikuti
            
        Returns:
            Persentil (0-100)
        """
        # Ambil semua hasil ujian untuk perhitungan persentil
        exam_results = ExamResult.objects.filter(
            participation__exam=exam,
            is_final=True
        ).exclude(theta_score__isnull=True)
        
        if not exam_results.exists():
            return 50.0
        
        # Ambil theta scores
        theta_scores = [result.theta_score for result in exam_results]
        
        # Hitung persentil
        sorted_scores = sorted(theta_scores)
        rank = sum(1 for score in sorted_scores if score <= theta)
        percentile = (rank / len(sorted_scores)) * 100
        
        return percentile
    
    def calibrate_question_parameters(self, question: Question) -> Dict[str, Any]:
        """
        Kalibrasi parameter IRT untuk soal tertentu
        
        Args:
            question: Soal yang akan dikalibrasi
            
        Returns:
            Dictionary dengan parameter terkalibrasi
        """
        # Ambil semua jawaban untuk soal ini
        answers = StudentAnswer.objects.filter(question=question)
        
        if not answers.exists():
            return {
                'error': 'Tidak ada data respons untuk kalibrasi'
            }
        
        # Hitung statistik dasar
        total_responses = len(answers)
        correct_responses = sum(1 for answer in answers if answer.is_correct)
        p_value = correct_responses / total_responses if total_responses > 0 else 0.5
        
        # Estimasi parameter sederhana
        discrimination = 1.0  # Default
        difficulty = -math.log(p_value / (1 - p_value)) if 0 < p_value < 1 else 0.0
        guessing = 0.0  # Default untuk UTBK
        
        # Simpan parameter
        irt_param, created = IRTParameter.objects.get_or_create(
            question=question,
            defaults={
                'discrimination': discrimination,
                'difficulty': difficulty,
                'guessing': guessing,
                'sample_size': total_responses,
                'reliability': 0.8  # Default
            }
        )
        
        if not created:
            irt_param.discrimination = discrimination
            irt_param.difficulty = difficulty
            irt_param.guessing = guessing
            irt_param.sample_size = total_responses
            irt_param.save()
        
        return {
            'discrimination': discrimination,
            'difficulty': difficulty,
            'guessing': guessing,
            'sample_size': total_responses,
            'p_value': p_value
        }
    
    def batch_calibrate_questions(self, questions: List[Question]) -> Dict[str, Any]:
        """
        Kalibrasi batch untuk multiple questions
        
        Args:
            questions: List soal yang akan dikalibrasi
            
        Returns:
            Dictionary dengan hasil kalibrasi
        """
        results = []
        success_count = 0
        error_count = 0
        
        for question in questions:
            try:
                result = self.calibrate_question_parameters(question)
                if 'error' not in result:
                    success_count += 1
                else:
                    error_count += 1
                results.append({
                    'question_id': question.id,
                    'result': result
                })
            except Exception as e:
                error_count += 1
                results.append({
                    'question_id': question.id,
                    'error': str(e)
                })
        
        return {
            'total_questions': len(questions),
            'success_count': success_count,
            'error_count': error_count,
            'results': results
        }
    
    def calculate_test_information(self, exam: 'Exam', theta_range: List[float] = None) -> Dict[str, Any]:
        """
        Hitung test information function untuk ujian
        
        Args:
            exam: Ujian yang akan dianalisis
            theta_range: Range theta untuk perhitungan (default: -3 sampai 3)
            
        Returns:
            Dictionary dengan test information
        """
        if theta_range is None:
            theta_range = [i * 0.5 for i in range(-6, 7)]  # -3 sampai 3 dengan step 0.5
        
        # Ambil semua soal dalam ujian dari subtests yang dipilih
        questions = Question.objects.filter(
            subtest__in=exam.subtests.all()
        )
        
        # Konversi ke format IRT
        items = []
        for question in questions:
            try:
                irt_param = question.irt_parameters
                item = IRTItem(
                    item_id=question.id,
                    discrimination=irt_param.discrimination,
                    difficulty=irt_param.difficulty,
                    guessing=irt_param.guessing
                )
            except IRTParameter.DoesNotExist:
                item = IRTItem(
                    item_id=question.id,
                    discrimination=question.discrimination,
                    difficulty=question.difficulty_irt,
                    guessing=question.guessing
                )
            items.append(item)
        
        # Hitung test information untuk setiap theta
        information_data = []
        for theta in theta_range:
            information = self.irt_model.calculate_test_information(theta, items)
            information_data.append({
                'theta': theta,
                'information': information
            })
        
        return {
            'exam_id': exam.id,
            'exam_name': exam.name,
            'total_items': len(items),
            'information_data': information_data
        }
