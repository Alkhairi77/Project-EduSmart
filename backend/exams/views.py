from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q
from .models import Subtest, Exam, ExamParticipation
from .serializers import (
    SubtestSerializer, ExamSerializer, ExamCreateSerializer,
    ExamParticipationSerializer, ExamStartSerializer
)


class SubtestListCreateView(generics.ListCreateAPIView):
    """View untuk list dan create subtest"""
    queryset = Subtest.objects.all()
    serializer_class = SubtestSerializer
    permission_classes = [permissions.IsAuthenticated]


class SubtestDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View untuk detail subtest"""
    queryset = Subtest.objects.all()
    serializer_class = SubtestSerializer
    permission_classes = [permissions.IsAuthenticated]


class ExamListCreateView(generics.ListCreateAPIView):
    """
    View untuk list dan create exam
    
    REVISI FITUR (2025-12-09):
    - Exam model mengelola jadwal ujian dengan:
      * Pilih subtest yang akan diujikan
      * Set waktu mulai dan selesai (ini adalah session time)
      * Opsional: Predefine participant list atau biarkan siswa join otomatis
    
    - Siswa bergabung exam via start_exam endpoint (otomatis tanpa pre-registration)
    """
    queryset = Exam.objects.select_related('created_by').prefetch_related('participants', 'subtests')
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ExamCreateSerializer
        return ExamSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # REVISI: Siswa bisa melihat semua ujian yang tersedia (tidak perlu sudah join)
        # Admin tetap melihat semua ujian
        return queryset


class ExamDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View untuk detail exam"""
    queryset = Exam.objects.select_related('created_by').prefetch_related('participants', 'subtests')
    serializer_class = ExamSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return ExamCreateSerializer
        return ExamSerializer


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def active_exams_list(request):
    """API endpoint untuk list ujian aktif dan akan datang"""
    # REVISI: Return semua ujian tanpa filter status, sehingga siswa bisa lihat:
    # - Ujian akan datang (scheduled)
    # - Ujian sedang berlangsung (active)
    # - Ujian selesai (completed)
    exams = Exam.objects.prefetch_related('subtests').order_by('-start_time')
    
    serializer = ExamSerializer(exams, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def start_exam(request, exam_id):
    """API endpoint untuk memulai ujian"""
    if not request.user.is_student:
        return Response({'error': 'Hanya siswa yang bisa mengikuti ujian'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        exam = Exam.objects.get(id=exam_id)
    except Exam.DoesNotExist:
        return Response({'error': 'Ujian tidak ditemukan'}, status=status.HTTP_404_NOT_FOUND)
    
    # Semua siswa boleh join ujian aktif (tanpa cek participants)
    
    # Cek apakah ujian aktif
    if not exam.is_active:
        return Response({'error': 'Ujian tidak aktif'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Cek percobaan maksimal
    # Hanya hitung percobaan yang benar-benar digunakan (started/completed/abandoned)
    used_attempts_qs = ExamParticipation.objects.filter(
        exam=exam,
        student=request.user
    ).exclude(status='registered')
    participation_count = used_attempts_qs.count()
    
    if participation_count >= exam.max_attempts:
        return Response({'error': 'Anda sudah mencapai batas percobaan maksimal'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Mulai atau lanjutkan partisipasi
    # Jika siswa sudah 'join' (registered), gunakan entri tersebut untuk memulai tanpa menambah attempt
    registered_participation = ExamParticipation.objects.filter(
        exam=exam,
        student=request.user,
        status='registered'
    ).order_by('created_at').first()

    if registered_participation:
        participation = registered_participation
        # Pastikan nomor attempt sesuai jumlah attempt yang sudah dipakai + 1
        desired_attempt_number = participation_count + 1
        participation.attempt_number = desired_attempt_number
        participation.status = 'started'
        participation.started_at = timezone.now()
        participation.save(update_fields=['attempt_number', 'status', 'started_at', 'updated_at'])
    else:
        # Tidak ada entri registered; buat attempt baru
        participation = ExamParticipation.objects.create(
            exam=exam,
            student=request.user,
            attempt_number=participation_count + 1,
            status='started',
            started_at=timezone.now()
        )
    
    serializer = ExamParticipationSerializer(participation)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_exam(request, exam_id):
    """API endpoint untuk submit ujian"""
    if not request.user.is_student:
        return Response({'error': 'Hanya siswa yang bisa submit ujian'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        # Cari participation yang started untuk user ini
        participation = ExamParticipation.objects.filter(
            exam_id=exam_id,
            student=request.user,
            status='started'
        ).order_by('-started_at').first()
        
        if not participation:
            # Log untuk debugging
            all_participations = ExamParticipation.objects.filter(
                exam_id=exam_id,
                student=request.user
            )
            statuses = [p.status for p in all_participations]
            return Response({
                'error': 'Partisipasi ujian tidak ditemukan atau belum dimulai',
                'debug': f'Found {len(statuses)} participations with statuses: {statuses}'
            }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': 'Terjadi kesalahan saat mencari partisipasi',
            'detail': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    try:
        # Update participation
        participation.status = 'completed'
        participation.completed_at = timezone.now()
        
        # Hitung waktu yang dihabiskan
        if participation.started_at:
            time_spent = participation.completed_at - participation.started_at
            participation.time_spent_minutes = int(time_spent.total_seconds() / 60)
        
        participation.save()
        
        serializer = ExamParticipationSerializer(participation)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': 'Terjadi kesalahan saat menyimpan hasil ujian',
            'detail': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class ExamParticipationListCreateView(generics.ListCreateAPIView):
    """View untuk list dan create exam participation"""
    queryset = ExamParticipation.objects.select_related('exam', 'student')
    serializer_class = ExamParticipationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Jika siswa, hanya tampilkan partisipasi mereka
        if user.is_student:
            queryset = queryset.filter(student=user)
        
        return queryset


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def join_exam(request, exam_id):
    """API endpoint untuk bergabung ke ujian"""
    if not request.user.is_student:
        return Response({'error': 'Hanya siswa yang bisa bergabung ke ujian'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        exam = Exam.objects.get(id=exam_id)
    except Exam.DoesNotExist:
        return Response({'error': 'Ujian tidak ditemukan'}, status=status.HTTP_404_NOT_FOUND)
    
    # Cek apakah ujian aktif
    if not exam.is_active:
        return Response({'error': 'Ujian tidak aktif'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Cek apakah siswa sudah bergabung
    if exam.participants.filter(id=request.user.id).exists():
        return Response({'error': 'Anda sudah bergabung ke ujian ini'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Tambahkan siswa ke ujian
    exam.participants.add(request.user)
    
    return Response({
        'message': 'Berhasil bergabung ke ujian',
        'exam': ExamSerializer(exam).data
    }, status=status.HTTP_200_OK)


class ExamParticipationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View untuk detail exam participation"""
    queryset = ExamParticipation.objects.select_related('exam', 'student')
    serializer_class = ExamParticipationSerializer
    permission_classes = [permissions.IsAuthenticated]