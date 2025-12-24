from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db import transaction
from django.utils import timezone
from django.http import FileResponse, Http404
from django.conf import settings
import pandas as pd
import math
from .models import Question, QuestionImportLog
from .serializers import (
    SubtestSerializer, QuestionSerializer, QuestionCreateSerializer,
    QuestionImportLogSerializer, ExcelImportSerializer
)
from exams.models import Subtest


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


class QuestionListCreateView(generics.ListCreateAPIView):
    """View untuk list dan create question"""
    queryset = Question.objects.select_related('subtest').prefetch_related('choices', 'images')
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser, JSONParser)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return QuestionCreateSerializer
        return QuestionSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by subtest
        subtest_id = self.request.query_params.get('subtest_id')
        if subtest_id:
            queryset = queryset.filter(subtest_id=subtest_id)
        
        # Filter by difficulty
        difficulty = self.request.query_params.get('difficulty')
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active_bool = is_active.lower() in ['true', '1', 'yes']
            queryset = queryset.filter(is_active=is_active_bool)
        
        # Search in question text
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(question_text__icontains=search)
        
        return queryset.order_by('-created_at')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class QuestionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """View untuk detail question"""
    queryset = Question.objects.select_related('subtest').prefetch_related('choices', 'images')
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser, JSONParser)
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return QuestionCreateSerializer
        return QuestionSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def import_questions_excel(request):
    """API endpoint untuk import soal dari Excel"""
    print(f"Import request from user: {request.user}, is_admin: {request.user.is_admin}")
    
    if not request.user.is_admin:
        return Response({'error': 'Akses ditolak'}, status=status.HTTP_403_FORBIDDEN)
    
    serializer = ExcelImportSerializer(data=request.data)
    if not serializer.is_valid():
        print(f"Serializer errors: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    file = serializer.validated_data['file']
    subtest_id = serializer.validated_data['subtest_id']
    print(f"File: {file.name}, Subtest ID: {subtest_id}")
    
    try:
        subtest = Subtest.objects.get(id=subtest_id)
    except Subtest.DoesNotExist:
        return Response({'error': 'Subtest tidak ditemukan'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Buat log import
    import_log = QuestionImportLog.objects.create(
        file_name=file.name,
        file_path=str(file),  # Convert to string instead of file.path
        status='processing',
        imported_by=request.user
    )
    
    try:
        # Baca Excel file
        print(f"Reading Excel file: {file.name}")
        
        # Determine engine based on file extension
        if file.name.endswith('.xlsx'):
            engine = 'openpyxl'
        elif file.name.endswith('.xls'):
            engine = 'xlrd'
        else:
            raise ValueError("File harus berupa Excel (.xlsx atau .xls)")
        
        # Try to read with specified engine
        try:
            df = pd.read_excel(file, engine=engine)
        except Exception as e:
            print(f"Error with engine {engine}: {e}")
            # Fallback: try without specifying engine
            try:
                df = pd.read_excel(file)
            except Exception as e2:
                print(f"Error without engine: {e2}")
                raise ValueError(f"Tidak bisa membaca file Excel: {str(e2)}")
        print(f"Excel file read successfully. Shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        total_rows = len(df)
        import_log.total_rows = total_rows
        
        # Validasi kolom yang diperlukan
        required_columns = ['question_text']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"Kolom yang diperlukan tidak ditemukan: {', '.join(missing_columns)}")
        
        success_count = 0
        error_count = 0
        errors = []
        
        with transaction.atomic():
            for index, row in df.iterrows():
                try:
                    # Validasi data baris
                    question_text = str(row.get('question_text', '')).strip()
                    if not question_text:
                        raise ValueError("question_text tidak boleh kosong")
                    
                    # Buat soal baru
                    question = Question.objects.create(
                        subtest=subtest,
                        question_text=question_text,
                        question_type=row.get('question_type', 'multiple_choice'),
                        difficulty=row.get('difficulty', 'medium'),
                        discrimination=float(row.get('discrimination', 1.0)),
                        difficulty_irt=float(row.get('difficulty_irt', 0.0)),
                        guessing=float(row.get('guessing', 0.0)),
                        is_active=bool(row.get('is_active', True)),
                        created_by=request.user
                    )
                    
                    # Buat pilihan jawaban jika ada
                    choices_data = [
                        ('choice_a', 1, 'A'),
                        ('choice_b', 2, 'B'),
                        ('choice_c', 3, 'C'),
                        ('choice_d', 4, 'D'),
                        ('choice_e', 5, 'E')
                    ]
                    
                    for choice_col, order, letter in choices_data:
                        if choice_col in row and pd.notna(row[choice_col]) and str(row[choice_col]).strip():
                            question.choices.create(
                                choice_text=str(row[choice_col]).strip(),
                                is_correct=str(row.get('correct_answer', '')).upper() == letter,
                                order=order
                            )
                    
                    success_count += 1
                    
                except Exception as e:
                    error_count += 1
                    errors.append(f"Baris {index + 2}: {str(e)}")  # +2 karena Excel mulai dari baris 1 dan ada header
            
            # Update log
            import_log.success_count = success_count
            import_log.error_count = error_count
            import_log.error_log = '\n'.join(errors) if errors else None
            import_log.status = 'success' if error_count == 0 else 'partial' if success_count > 0 else 'failed'
            import_log.completed_at = timezone.now()
            import_log.save()
        
        return Response({
            'message': f'Import selesai. Berhasil: {success_count}, Error: {error_count}',
            'import_log': QuestionImportLogSerializer(import_log).data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        import_log.status = 'failed'
        import_log.error_log = str(e)
        import_log.completed_at = timezone.now()
        import_log.save()
        return Response({
            'error': f'Error membaca file: {str(e)}',
            'import_log': QuestionImportLogSerializer(import_log).data
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def import_logs_list(request):
    """API endpoint untuk list import logs"""
    if not request.user.is_admin:
        return Response({'error': 'Akses ditolak'}, status=status.HTTP_403_FORBIDDEN)
    
    logs = QuestionImportLog.objects.all().order_by('-created_at')
    serializer = QuestionImportLogSerializer(logs, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def download_import_template(request):
    """Mengirimkan file template Excel untuk import soal."""
    if not request.user.is_admin:
        return Response({'error': 'Akses ditolak'}, status=status.HTTP_403_FORBIDDEN)

    template_path = settings.BASE_DIR / 'template_soal_utbk.xlsx'
    if not template_path.exists():
        raise Http404("Template tidak ditemukan")

    return FileResponse(
        template_path.open('rb'),
        as_attachment=True,
        filename='template_soal_utbk.xlsx',
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )