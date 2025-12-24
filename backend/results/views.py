from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.http import HttpResponse
from django.db.models import Q, Count, Avg
from django.utils import timezone
from .models import StudentAnswer, ExamResult, SubtestResult, Ranking, IRTParameter
from .serializers import (
    StudentAnswerSerializer, ExamResultSerializer, SubtestResultSerializer,
    RankingSerializer, IRTParameterSerializer, AnswerSubmissionSerializer,
    IRTCalculationSerializer
)
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


class StudentAnswerListCreateView(generics.ListCreateAPIView):
    """View untuk list dan create student answer"""
    queryset = StudentAnswer.objects.select_related('participation', 'question', 'selected_choice')
    serializer_class = StudentAnswerSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Jika siswa, hanya tampilkan jawaban mereka
        if user.is_student:
            queryset = queryset.filter(participation__student=user)
        
        return queryset


class StudentAnswerDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View untuk detail student answer"""
    queryset = StudentAnswer.objects.select_related('participation', 'question', 'selected_choice')
    serializer_class = StudentAnswerSerializer
    permission_classes = [permissions.IsAuthenticated]


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_answer(request):
    """API endpoint untuk submit jawaban"""
    if not request.user.is_student:
        return Response({'error': 'Hanya siswa yang bisa submit jawaban'}, status=status.HTTP_403_FORBIDDEN)
    
    serializer = AnswerSubmissionSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    data = serializer.validated_data
    question_id = data['question_id']
    selected_choice_id = data.get('selected_choice_id')
    essay_answer = data.get('essay_answer', '')
    time_spent_seconds = data.get('time_spent_seconds', 0)
    
    try:
        from questions.models import Question, Choice
        from exams.models import ExamParticipation
        
        question = Question.objects.get(id=question_id)
        
        # Cari participation yang sedang aktif
        participation = ExamParticipation.objects.filter(
            student=request.user,
            status='started'
        ).first()
        
        if not participation:
            return Response({'error': 'Tidak ada ujian yang sedang aktif'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Cek apakah jawaban sudah ada
        answer, created = StudentAnswer.objects.get_or_create(
            participation=participation,
            question=question,
            defaults={
                'time_spent_seconds': time_spent_seconds
            }
        )
        
        if not created:
            return Response({'error': 'Jawaban sudah ada'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Set jawaban
        if selected_choice_id:
            try:
                choice = Choice.objects.get(id=selected_choice_id, question=question)
                answer.selected_choice = choice
                answer.is_correct = choice.is_correct
            except Choice.DoesNotExist:
                return Response({'error': 'Pilihan jawaban tidak ditemukan'}, status=status.HTTP_400_BAD_REQUEST)
        
        if essay_answer:
            answer.essay_answer = essay_answer
            # Untuk esai, kita akan set is_correct berdasarkan penilaian manual nanti
        
        answer.time_spent_seconds = time_spent_seconds
        answer.save()
        
        return Response(StudentAnswerSerializer(answer).data, status=status.HTTP_201_CREATED)
        
    except Question.DoesNotExist:
        return Response({'error': 'Soal tidak ditemukan'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ExamResultListCreateView(generics.ListCreateAPIView):
    """View untuk list dan create exam result"""
    queryset = ExamResult.objects.select_related('participation__student', 'participation__exam')
    serializer_class = ExamResultSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Jika siswa, hanya tampilkan hasil mereka
        if user.is_student:
            queryset = queryset.filter(participation__student=user)
        
        return queryset


class ExamResultDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View untuk detail exam result"""
    queryset = ExamResult.objects.select_related('participation__student', 'participation__exam')
    serializer_class = ExamResultSerializer
    permission_classes = [permissions.IsAuthenticated]


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def recent_results_list(request):
    """API endpoint untuk list hasil terbaru"""
    if not request.user.is_student:
        return Response({'error': 'Akses ditolak'}, status=status.HTTP_403_FORBIDDEN)
    
    results = ExamResult.objects.filter(
        participation__student=request.user,
        is_final=True
    ).select_related('participation__exam').order_by('-calculated_at')[:5]
    
    serializer = ExamResultSerializer(results, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def calculate_result(request, participation_id):
    """API endpoint untuk kalkulasi hasil ujian menggunakan IRT"""
    if not request.user.is_admin:
        return Response({'error': 'Akses ditolak'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        from exams.models import ExamParticipation
        from irt.services import IRTScoringService
        
        participation = ExamParticipation.objects.get(id=participation_id)
    except ExamParticipation.DoesNotExist:
        return Response({'error': 'Partisipasi tidak ditemukan'}, status=status.HTTP_404_NOT_FOUND)
    
    # Gunakan IRT scoring service
    irt_service = IRTScoringService()
    try:
        irt_result = irt_service.calculate_exam_score(participation)
    except Exception as e:
        # Tangkap error tidak terduga agar tidak 500 tanpa pesan
        return Response({'error': 'Gagal menghitung skor', 'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    if 'error' in irt_result:
        return Response({'error': irt_result['error']}, status=status.HTTP_400_BAD_REQUEST)
    
    # Buat atau update result
    result, created = ExamResult.objects.get_or_create(
        participation=participation,
        defaults={
            'total_questions': irt_result['total_questions'],
            'correct_answers': irt_result['correct_answers'],
            'wrong_answers': irt_result['wrong_answers'],
            'unanswered': irt_result['unanswered'],
            'theta_score': irt_result['theta'],
            'theta_se': irt_result['theta_se'],
            'raw_score': irt_result['raw_score'],
            'scaled_score': irt_result['scaled_score'],
            'percentile': irt_result['percentile'],
            'is_final': True
        }
    )
    
    if not created:
        result.total_questions = irt_result['total_questions']
        result.correct_answers = irt_result['correct_answers']
        result.wrong_answers = irt_result['wrong_answers']
        result.unanswered = irt_result['unanswered']
        result.theta_score = irt_result['theta']
        result.theta_se = irt_result['theta_se']
        result.raw_score = irt_result['raw_score']
        result.scaled_score = irt_result['scaled_score']
        result.percentile = irt_result['percentile']
        result.is_final = True
        result.save()
    
    # Tambahkan informasi IRT ke response
    response_data = ExamResultSerializer(result).data
    response_data['irt_info'] = {
        'convergence': irt_result['convergence'],
        'iterations': irt_result['iterations'],
        'log_likelihood': irt_result['log_likelihood']
    }
    
    return Response(response_data, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def exam_summary(request, participation_id):
    """Ringkasan hasil ujian: total, benar, salah, tidak dijawab (tanpa IRT)."""
    if not request.user.is_admin:
        return Response({'error': 'Akses ditolak'}, status=status.HTTP_403_FORBIDDEN)

    try:
        from exams.models import ExamParticipation
        participation = ExamParticipation.objects.get(id=participation_id)
    except Exception:
        return Response({'error': 'Partisipasi tidak ditemukan'}, status=status.HTTP_404_NOT_FOUND)

    answers = StudentAnswer.objects.filter(participation=participation)
    correct_answers = answers.filter(is_correct=True).count()
    wrong_answers = answers.filter(is_correct=False).count()

    # Hitung total soal dari subtest ujian, tidak hanya jawaban yang ada
    from questions.models import Question
    question_qs = Question.objects.filter(subtest__in=participation.exam.subtests.all())
    total_questions = question_qs.count()
    unanswered = max(total_questions - answers.count(), 0)

    student_name = None
    if hasattr(participation.student, 'get_full_name'):
        try:
            student_name = participation.student.get_full_name()
        except Exception:
            student_name = str(participation.student)
    else:
        student_name = str(participation.student)

    data = {
        'participation_id': participation_id,
        'student_name': student_name,
        'exam_name': participation.exam.name,
        'total_questions': total_questions,
        'correct_answers': correct_answers,
        'wrong_answers': wrong_answers,
        'unanswered': unanswered,
        'accuracy_percentage': (correct_answers / total_questions * 100.0) if total_questions > 0 else 0.0,
    }

    return Response(data, status=status.HTTP_200_OK)


class RankingListCreateView(generics.ListCreateAPIView):
    """View untuk list dan create ranking"""
    queryset = Ranking.objects.select_related('exam', 'student')
    serializer_class = RankingSerializer
    permission_classes = [permissions.IsAuthenticated]


class RankingDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View untuk detail ranking"""
    queryset = Ranking.objects.select_related('exam', 'student')
    serializer_class = RankingSerializer
    permission_classes = [permissions.IsAuthenticated]


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def exam_rankings(request, exam_id):
    """API endpoint untuk ranking ujian tertentu"""
    rankings = Ranking.objects.filter(exam_id=exam_id).select_related('student').order_by('rank')
    serializer = RankingSerializer(rankings, many=True)
    return Response(serializer.data)


class IRTParameterListCreateView(generics.ListCreateAPIView):
    """View untuk list dan create IRT parameter"""
    queryset = IRTParameter.objects.select_related('question', 'calibrated_by')
    serializer_class = IRTParameterSerializer
    permission_classes = [permissions.IsAuthenticated]


class IRTParameterDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View untuk detail IRT parameter"""
    queryset = IRTParameter.objects.select_related('question', 'calibrated_by')
    serializer_class = IRTParameterSerializer
    permission_classes = [permissions.IsAuthenticated]


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def calibrate_irt_parameters(request):
    """API endpoint untuk kalibrasi parameter IRT"""
    if not request.user.is_admin:
        return Response({'error': 'Akses ditolak'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        from irt.services import IRTScoringService
        from questions.models import Question
        
        irt_service = IRTScoringService()
        
        # Ambil semua soal yang akan dikalibrasi
        questions = Question.objects.filter(is_active=True)
        
        if not questions.exists():
            return Response({'error': 'Tidak ada soal aktif untuk dikalibrasi'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Lakukan kalibrasi batch
        result = irt_service.batch_calibrate_questions(list(questions))
        
        return Response({
            'message': 'Kalibrasi IRT selesai',
            'total_questions': result['total_questions'],
            'success_count': result['success_count'],
            'error_count': result['error_count'],
            'results': result['results']
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({'error': f'Error dalam kalibrasi: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def invalid_irt_parameters(request):
    """List soal yang memiliki parameter IRT tidak valid (a<=0 atau c di luar [0,1])."""
    if not request.user.is_admin:
        return Response({'error': 'Akses ditolak'}, status=status.HTTP_403_FORBIDDEN)

    from questions.models import Question

    invalid = []
    questions = Question.objects.select_related('subtest').all()
    for q in questions:
        # Ambil parameter dari tabel IRTParameter jika ada, else fallback ke field di question
        try:
            params = q.irt_parameters
            a = params.discrimination
            b = params.difficulty
            c = params.guessing
            source = 'irt_parameters'
        except IRTParameter.DoesNotExist:
            a = q.discrimination
            b = q.difficulty_irt
            c = q.guessing
            source = 'question_fields'

        issues = []
        if a is None or a <= 0:
            issues.append('discrimination <= 0')
        if c is None or c < 0 or c > 1:
            issues.append('guessing not in [0,1]')

        if issues:
            invalid.append({
                'question_id': q.id,
                'subtest': q.subtest.name,
                'issues': issues,
                'source': source,
                'discrimination': a,
                'difficulty': b,
                'guessing': c,
            })

    return Response({'count': len(invalid), 'results': invalid}, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def download_result_pdf(request, result_id):
    """Generate dan download laporan hasil ujian dalam format PDF (Admin only)"""
    # Check admin permission
    if not request.user.is_admin:
        return Response({'error': 'Akses ditolak. Hanya admin yang dapat mengunduh laporan PDF.'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        result = ExamResult.objects.select_related(
            'participation__student',
            'participation__exam'
        ).prefetch_related('subtest_results__subtest').get(id=result_id)
        
    except ExamResult.DoesNotExist:
        return Response({'error': 'Hasil ujian tidak ditemukan'}, status=status.HTTP_404_NOT_FOUND)
    
    # Create PDF in memory
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    # Container for PDF elements
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#34495e'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#2c3e50')
    )
    
    # Title
    elements.append(Paragraph('LAPORAN HASIL UJIAN', title_style))
    elements.append(Paragraph('Simulasi UTBK', styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Student Info
    student = result.participation.student
    student_name = student.get_full_name() if hasattr(student, 'get_full_name') else str(student)
    
    info_data = [
        ['Nama Siswa', ':', student_name],
        ['Ujian', ':', result.participation.exam.name],
        ['Tanggal Ujian', ':', result.calculated_at.strftime('%d %B %Y, %H:%M WIB')],
        ['Status', ':', 'Final' if result.is_final else 'Draft'],
    ]
    
    info_table = Table(info_data, colWidths=[2*inch, 0.3*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
        ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2c3e50')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
    ]))
    
    elements.append(info_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Overall Score Section
    elements.append(Paragraph('SKOR KESELURUHAN', heading_style))
    
    score_data = [
        ['Metrik', 'Nilai'],
        ['Skor IRT (Theta)', f'{result.theta_score:.3f}'],
        ['Skor Terkonversi', f'{result.scaled_score:.0f}'],
        ['Persentil', f'{result.percentile:.1f}%'],
        ['Akurasi', f'{result.accuracy_percentage:.1f}%'],
    ]
    
    score_table = Table(score_data, colWidths=[3*inch, 3*inch])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 11),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(score_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Summary Statistics
    elements.append(Paragraph('RINGKASAN JAWABAN', heading_style))
    
    summary_data = [
        ['Total Soal', 'Benar', 'Salah', 'Tidak Dijawab'],
        [
            str(result.total_questions),
            str(result.correct_answers),
            str(result.wrong_answers),
            str(result.unanswered)
        ],
    ]
    
    summary_table = Table(summary_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 11),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Subtest Results
    subtest_results = result.subtest_results.all()
    if subtest_results:
        elements.append(Paragraph('HASIL PER SUBTEST', heading_style))
        
        subtest_data = [['Subtest', 'Total Soal', 'Benar', 'Skor Theta', 'Skor Konversi']]
        
        for subtest_result in subtest_results:
            subtest_data.append([
                subtest_result.subtest.name,
                str(subtest_result.total_questions),
                str(subtest_result.correct_answers),
                f'{subtest_result.theta_score:.3f}',
                f'{subtest_result.scaled_score:.0f}'
            ])
        
        subtest_table = Table(subtest_data, colWidths=[2*inch, 1*inch, 1*inch, 1.2*inch, 1.3*inch])
        subtest_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
            ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(subtest_table)
        elements.append(Spacer(1, 0.2*inch))
    
    # Footer
    elements.append(Spacer(1, 0.3*inch))
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.grey,
        alignment=TA_CENTER
    )
    elements.append(Paragraph(f'Dicetak pada: {timezone.now().strftime("%d %B %Y, %H:%M WIB")}', footer_style))
    elements.append(Paragraph('Simulasi UTBK - Sistem Ujian Online', footer_style))
    
    # Build PDF
    doc.build(elements)
    
    # Get PDF from buffer
    pdf = buffer.getvalue()
    buffer.close()
    
    # Create response
    response = HttpResponse(pdf, content_type='application/pdf')
    filename = f'Laporan_Hasil_{student_name.replace(" ", "_")}_{result.participation.exam.name.replace(" ", "_")}.pdf'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def download_results_summary_pdf(request):
    """Generate PDF ringkasan hasil seluruh siswa (Admin only). Opsional filter exam_id."""
    if not request.user.is_admin:
        return Response({'error': 'Akses ditolak. Hanya admin yang dapat mengunduh laporan.'}, status=status.HTTP_403_FORBIDDEN)

    exam_id = request.query_params.get('exam_id')

    qs = ExamResult.objects.select_related(
        'participation__student',
        'participation__exam'
    ).prefetch_related('subtest_results__subtest').order_by('-calculated_at')

    if exam_id:
        qs = qs.filter(participation__exam_id=exam_id)

    results = list(qs)

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)

    elements = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'SummaryTitle', parent=styles['Heading1'], fontSize=16, alignment=TA_CENTER,
        textColor=colors.HexColor('#2c3e50'), spaceAfter=20, fontName='Helvetica-Bold'
    )

    subtitle_style = ParagraphStyle(
        'SummarySub', parent=styles['Normal'], fontSize=10, alignment=TA_CENTER,
        textColor=colors.HexColor('#34495e'), spaceAfter=12
    )

    elements.append(Paragraph('LAPORAN RINGKAS HASIL UJIAN', title_style))
    elements.append(Paragraph('Simulasi UTBK - Rekap Semua Siswa', subtitle_style))

    if exam_id and results:
        exam_name = results[0].participation.exam.name
        elements.append(Paragraph(f'Ujian: {exam_name}', styles['Normal']))
        elements.append(Spacer(1, 0.15*inch))

    # Metadata
    elements.append(Paragraph(f'Total hasil: {len(results)}', styles['Normal']))
    elements.append(Paragraph(f'Dicetak: {timezone.now().strftime("%d %B %Y, %H:%M WIB")}', styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))

    # Table data
    data = [['Siswa', 'Ujian', 'Skor', 'Akurasi', 'Benar/Total', 'Peringkat', 'Status', 'Tanggal']]

    for res in results:
        student = res.participation.student
        student_name = student.get_full_name() if hasattr(student, 'get_full_name') else str(student)
        exam_name = res.participation.exam.name
        score = f"{res.scaled_score:.0f}" if res.scaled_score else 'Belum'
        accuracy = f"{res.accuracy_percentage:.1f}%"
        correct = f"{res.correct_answers}/{res.total_questions}"
        rank = res.rank if hasattr(res, 'rank') else '-'
        status_text = 'Final' if res.is_final else 'Draft'
        date_text = res.calculated_at.strftime('%d %b %Y') if res.calculated_at else '-'

        data.append([
            student_name,
            exam_name,
            score,
            accuracy,
            correct,
            rank,
            status_text,
            date_text
        ])

    table = Table(data, colWidths=[1.6*inch, 1.6*inch, 0.7*inch, 0.8*inch, 0.9*inch, 0.7*inch, 0.7*inch, 0.9*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
        ('FONT', (0, 1), (-1, -1), 'Helvetica', 9),
        ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))

    elements.append(table)

    doc.build(elements)

    pdf = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf, content_type='application/pdf')
    filename = 'Laporan_Ringkas_Hasil_Ujian.pdf' if not exam_id else f'Laporan_Ringkas_Ujian_{exam_id}.pdf'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response