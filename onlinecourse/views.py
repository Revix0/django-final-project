from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ExamSubmissionForm
from .models import Course, Lesson, Question, Submission


def course_details(request, course_id):
    course = get_object_or_404(Course.objects.select_related("instructor__user").prefetch_related("lessons"), pk=course_id)
    return render(request, "onlinecourse/course_details_bootstrap.html", {"course": course})


@login_required
def submit(request, question_id):
    question = get_object_or_404(Question.objects.prefetch_related("choices"), pk=question_id)
    if request.method == "POST":
        form = ExamSubmissionForm(request.POST, question=question)
        if form.is_valid():
            submission = form.save(request.user, question)
            messages.success(request, "Your answer has been submitted.")
            return redirect("show_exam_result", submission_id=submission.pk)
    else:
        form = ExamSubmissionForm(question=question)
    return render(request, "onlinecourse/submit.html", {"question": question, "form": form})


@login_required
def show_exam_result(request, submission_id):
    submission = get_object_or_404(Submission.objects.select_related("question", "choice", "learner"), pk=submission_id, learner=request.user)
    return render(request, "onlinecourse/exam_result.html", {"submission": submission})
