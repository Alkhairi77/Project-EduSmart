from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Extended User model for UTBK simulation"""
    
    USER_TYPE_CHOICES = [
        ('admin', 'Admin'),
        ('student', 'Siswa'),
    ]
    
    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES,
        default='student',
        help_text='Tipe pengguna: admin atau siswa'
    )
    
    student_id = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        unique=True,
        help_text='Nomor induk siswa (NIS)'
    )
    
    class_name = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text='Nama kelas siswa'
    )
    
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        help_text='Nomor telepon'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Pengguna'
        verbose_name_plural = 'Pengguna'
        ordering = ['-created_at']
    
    def __str__(self):
        if self.user_type == 'student':
            return f"{self.get_full_name()} ({self.student_id})"
        return f"{self.get_full_name()} (Admin)"
    
    @property
    def is_student(self):
        return self.user_type == 'student'
    
    @property
    def is_admin(self):
        return self.user_type == 'admin'