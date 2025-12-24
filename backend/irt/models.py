"""
IRT (Item Response Theory) Models

Implementasi model 3-Parameter Logistic (3PL) untuk penilaian UTBK
"""

import math
import numpy as np
from typing import List, Tuple, Dict, Any
from dataclasses import dataclass


@dataclass
class IRTItem:
    """Model untuk item soal dengan parameter IRT"""
    item_id: int
    discrimination: float  # Parameter a (diskriminasi)
    difficulty: float      # Parameter b (kesulitan)
    guessing: float        # Parameter c (tebakan)
    
    def __post_init__(self):
        # Validasi parameter
        if self.discrimination <= 0:
            raise ValueError("Parameter discrimination harus > 0")
        if self.guessing < 0 or self.guessing > 1:
            raise ValueError("Parameter guessing harus antara 0 dan 1")


@dataclass
class IRTResponse:
    """Model untuk respons siswa"""
    item_id: int
    response: int  # 0 = salah, 1 = benar
    time_spent: float = 0.0  # Waktu yang dihabiskan (detik)


@dataclass
class IRTResult:
    """Hasil perhitungan IRT"""
    theta: float           # Kemampuan siswa (theta)
    theta_se: float        # Standard error
    log_likelihood: float  # Log likelihood
    convergence: bool      # Apakah konvergen
    iterations: int        # Jumlah iterasi


class IRT3PL:
    """
    Implementasi model 3-Parameter Logistic (3PL) untuk IRT
    
    P(θ) = c + (1 - c) * (1 / (1 + exp(-a(θ - b))))
    
    Dimana:
    - P(θ) = Probabilitas menjawab benar pada kemampuan θ
    - a = parameter diskriminasi
    - b = parameter kesulitan  
    - c = parameter tebakan
    - θ = kemampuan siswa
    """
    
    def __init__(self, max_iterations: int = 50, tolerance: float = 1e-6):
        self.max_iterations = max_iterations
        self.tolerance = tolerance
    
    def probability(self, theta: float, item: IRTItem) -> float:
        """
        Hitung probabilitas menjawab benar untuk item tertentu
        
        Args:
            theta: Kemampuan siswa
            item: Item soal dengan parameter IRT
            
        Returns:
            Probabilitas menjawab benar (0-1)
        """
        if item.discrimination == 0:
            return item.guessing
        
        exponent = -item.discrimination * (theta - item.difficulty)
        return item.guessing + (1 - item.guessing) / (1 + math.exp(exponent))
    
    def log_likelihood(self, theta: float, items: List[IRTItem], responses: List[IRTResponse]) -> float:
        """
        Hitung log likelihood untuk kemampuan tertentu
        
        Args:
            theta: Kemampuan siswa
            items: List item soal
            responses: List respons siswa
            
        Returns:
            Log likelihood
        """
        ll = 0.0
        item_dict = {item.item_id: item for item in items}
        
        for response in responses:
            if response.item_id in item_dict:
                item = item_dict[response.item_id]
                p = self.probability(theta, item)
                
                # Hindari log(0) dan log(1)
                p = max(min(p, 0.999999), 0.000001)
                
                if response.response == 1:
                    ll += math.log(p)
                else:
                    ll += math.log(1 - p)
        
        return ll
    
    def first_derivative(self, theta: float, items: List[IRTItem], responses: List[IRTResponse]) -> float:
        """
        Hitung turunan pertama log likelihood
        
        Args:
            theta: Kemampuan siswa
            items: List item soal
            responses: List respons siswa
            
        Returns:
            Turunan pertama
        """
        derivative = 0.0
        item_dict = {item.item_id: item for item in items}
        
        for response in responses:
            if response.item_id in item_dict:
                item = item_dict[response.item_id]
                p = self.probability(theta, item)
                
                # Hindari pembagian dengan 0
                if p <= 0 or p >= 1:
                    continue
                
                # Turunan dari 3PL model
                if item.discrimination != 0:
                    exp_term = math.exp(-item.discrimination * (theta - item.difficulty))
                    numerator = item.discrimination * (1 - item.guessing) * exp_term
                    denominator = (1 + exp_term) ** 2
                    
                    if response.response == 1:
                        derivative += numerator / (p * denominator)
                    else:
                        derivative -= numerator / ((1 - p) * denominator)
        
        return derivative
    
    def second_derivative(self, theta: float, items: List[IRTItem], responses: List[IRTResponse]) -> float:
        """
        Hitung turunan kedua log likelihood (Fisher Information)
        
        Args:
            theta: Kemampuan siswa
            items: List item soal
            responses: List respons siswa
            
        Returns:
            Turunan kedua (negatif Fisher Information)
        """
        fisher_info = 0.0
        item_dict = {item.item_id: item for item in items}
        
        for response in responses:
            if response.item_id in item_dict:
                item = item_dict[response.item_id]
                p = self.probability(theta, item)
                
                if item.discrimination != 0:
                    exp_term = math.exp(-item.discrimination * (theta - item.difficulty))
                    numerator = (item.discrimination ** 2) * (1 - item.guessing) * exp_term
                    denominator = (1 + exp_term) ** 2
                    
                    fisher_info += numerator / denominator
        
        return -fisher_info
    
    def estimate_ability(self, items: List[IRTItem], responses: List[IRTResponse], 
                        initial_theta: float = 0.0) -> IRTResult:
        """
        Estimasi kemampuan siswa menggunakan Maximum Likelihood Estimation (MLE)
        
        Args:
            items: List item soal
            responses: List respons siswa
            initial_theta: Nilai awal theta
            
        Returns:
            Hasil estimasi kemampuan
        """
        theta = initial_theta
        convergence = False
        iterations = 0
        
        for i in range(self.max_iterations):
            iterations = i + 1
            
            # Hitung turunan pertama dan kedua
            first_deriv = self.first_derivative(theta, items, responses)
            second_deriv = self.second_derivative(theta, items, responses)
            
            # Newton-Raphson update
            if abs(second_deriv) < 1e-10:  # Hindari pembagian dengan 0
                break
                
            new_theta = theta - first_deriv / second_deriv
            
            # Cek konvergensi
            if abs(new_theta - theta) < self.tolerance:
                convergence = True
                break
            
            theta = new_theta
            
            # Batasi theta dalam range yang wajar
            theta = max(min(theta, 4.0), -4.0)
        
        # Hitung standard error
        fisher_info = -self.second_derivative(theta, items, responses)
        theta_se = 1.0 / math.sqrt(fisher_info) if fisher_info > 0 else float('inf')
        
        # Hitung log likelihood
        log_likelihood = self.log_likelihood(theta, items, responses)
        
        return IRTResult(
            theta=theta,
            theta_se=theta_se,
            log_likelihood=log_likelihood,
            convergence=convergence,
            iterations=iterations
        )
    
    def calculate_test_information(self, theta: float, items: List[IRTItem]) -> float:
        """
        Hitung test information function
        
        Args:
            theta: Kemampuan siswa
            items: List item soal
            
        Returns:
            Test information
        """
        information = 0.0
        
        for item in items:
            p = self.probability(theta, item)
            
            if item.discrimination != 0:
                exp_term = math.exp(-item.discrimination * (theta - item.difficulty))
                numerator = (item.discrimination ** 2) * (1 - item.guessing) * exp_term
                denominator = (1 + exp_term) ** 2
                
                information += numerator / denominator
        
        return information
    
    def scale_score(self, theta: float, mean: float = 500, std: float = 100) -> float:
        """
        Konversi theta ke skor terkonversi
        
        Args:
            theta: Kemampuan siswa
            mean: Mean skor terkonversi
            std: Standard deviation skor terkonversi
            
        Returns:
            Skor terkonversi
        """
        return mean + std * theta
    
    def calculate_percentile(self, theta: float, reference_theta: List[float]) -> float:
        """
        Hitung persentil berdasarkan distribusi referensi
        
        Args:
            theta: Kemampuan siswa
            reference_theta: List kemampuan referensi
            
        Returns:
            Persentil (0-100)
        """
        if not reference_theta:
            return 50.0
        
        sorted_theta = sorted(reference_theta)
        rank = sum(1 for t in sorted_theta if t <= theta)
        percentile = (rank / len(sorted_theta)) * 100
        
        return percentile


class IRTCalibration:
    """
    Kalibrasi parameter IRT menggunakan data respons
    """
    
    def __init__(self, max_iterations: int = 100, tolerance: float = 1e-4):
        self.max_iterations = max_iterations
        self.tolerance = tolerance
    
    def calibrate_items(self, responses_data: List[Dict[str, Any]]) -> List[IRTItem]:
        """
        Kalibrasi parameter item menggunakan data respons
        
        Args:
            responses_data: Data respons dalam format:
                [{'item_id': 1, 'responses': [{'student_id': 1, 'response': 1}, ...]}, ...]
        
        Returns:
            List item dengan parameter terkalibrasi
        """
        # Implementasi kalibrasi item (simplified)
        # Dalam implementasi nyata, ini akan menggunakan algoritma yang lebih kompleks
        # seperti BILOG, PARSCALE, atau MIRT
        
        calibrated_items = []
        
        for item_data in responses_data:
            item_id = item_data['item_id']
            responses = item_data['responses']
            
            # Hitung statistik dasar
            total_responses = len(responses)
            correct_responses = sum(1 for r in responses if r['response'] == 1)
            p_value = correct_responses / total_responses if total_responses > 0 else 0.5
            
            # Estimasi parameter sederhana
            discrimination = 1.0  # Default
            difficulty = -math.log(p_value / (1 - p_value)) if 0 < p_value < 1 else 0.0
            guessing = 0.0  # Default untuk UTBK
            
            calibrated_items.append(IRTItem(
                item_id=item_id,
                discrimination=discrimination,
                difficulty=difficulty,
                guessing=guessing
            ))
        
        return calibrated_items
