from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from .models import Exam, ExamAttempt, ExamProgress, Question, Submission
import json

@login_required
def end_exam(request):
    """End an exam early (force end for all students)"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if request.user.role != 'Faculty':
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    try:
        data = json.loads(request.body)
        exam_id = data.get('exam_id')
        
        if not exam_id:
            return JsonResponse({'error': 'exam_id is required'}, status=400)
        
        exam = get_object_or_404(Exam, id=exam_id, created_by=request.user)
        
        current_time = timezone.now()
        if current_time < exam.date:
            return JsonResponse({'error': 'This exam has not started yet'}, status=400)

        # Students still writing the exam get a submission scored from their
        # last auto-saved answers, so their work is not lost.
        questions = list(Question.objects.filter(exam=exam))
        total = len(questions)
        submitted_ids = set(Submission.objects.filter(exam=exam).values_list('student_id', flat=True))
        submissions_created = 0
        for attempt in ExamAttempt.objects.filter(exam=exam, is_active=True).select_related('student'):
            if attempt.student_id not in submitted_ids:
                progress = ExamProgress.objects.filter(exam=exam, student=attempt.student).first()
                answers = progress.answers if progress else {}
                correct = sum(1 for q in questions if answers.get(str(q.id), '') == q.answer)
                Submission.objects.create(
                    exam=exam,
                    student=attempt.student,
                    score=(correct / total * 100) if total else 0,
                )
                submissions_created += 1
            attempt.is_active = False
            attempt.ended_at = current_time
            attempt.save()

        # Force end the exam: shift the start so that start + duration == now
        exam_duration = timezone.timedelta(minutes=exam.duration_minutes)
        exam.date = current_time - exam_duration
        exam.save()

        return JsonResponse({
            'success': True,
            'message': f'Exam "{exam.title}" has been ended',
            'exam_id': exam.id,
            'submissions_created': submissions_created,
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
