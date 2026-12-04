from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from .models import Choice, Course, Question, Submission


def course_details(request, course_id):
    course = get_object_or_404(
        Course.objects.select_related("instructor__user").prefetch_related("lessons__questions"),
        pk=course_id,
    )
    return render(request, "onlinecourse/course_details_bootstrap.html", {"course": course})


@login_required
def submit(request, course_id):
    """Display and process one exam containing every question in a course."""
    course = get_object_or_404(Course, pk=course_id)
    questions = list(
        Question.objects.filter(lesson__course=course).prefetch_related("choices").order_by("lesson__order", "id")
    )

    if not questions:
        messages.warning(request, "This course does not have any exam questions yet.")
        return redirect("course_details", course_id=course.pk)

    if request.method == "POST":
        selected_choices = []
        errors = []

        for question in questions:
            choice_id = request.POST.get(f"question_{question.pk}")
            if not choice_id:
                errors.append(f"Please answer: {question.question_text}")
                continue

            try:
                choice = question.choices.get(pk=choice_id)
            except (Choice.DoesNotExist, ValueError, TypeError):
                errors.append(f"Select a valid answer for: {question.question_text}")
                continue

            selected_choices.append((question, choice))

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, "onlinecourse/submit.html", {"course": course, "questions": questions})

        # Save all answers together so an exam cannot be partially recorded.
        with transaction.atomic():
            submissions = [
                Submission.objects.create(learner=request.user, question=question, choice=choice)
                for question, choice in selected_choices
            ]

        # Keep this attempt's submissions separate from previous attempts.
        request.session[f"exam_submission_ids_{course.pk}"] = [item.pk for item in submissions]
        messages.success(request, "Your exam has been submitted.")
        return redirect("show_exam_result", course_id=course.pk)

    return render(request, "onlinecourse/submit.html", {"course": course, "questions": questions})


@login_required
def show_exam_result(request, course_id):
    """Calculate the current learner's score for the most recently submitted course exam."""
    course = get_object_or_404(Course, pk=course_id)
    submission_ids = request.session.get(f"exam_submission_ids_{course.pk}", [])

    submissions = list(
        Submission.objects.filter(
            pk__in=submission_ids,
            learner=request.user,
            question__lesson__course=course,
        ).select_related("question", "choice").order_by("question__lesson__order", "question_id")
    )

    if not submissions:
        messages.info(request, "Submit the course exam before viewing its result.")
        return redirect("submit", course_id=course.pk)

    total_marks = sum(item.question.points for item in submissions)
    earned_marks = sum(item.question.points for item in submissions if item.is_correct)
    percentage = round((earned_marks / total_marks) * 100, 2) if total_marks else 0

    context = {
        "course": course,
        "submissions": submissions,
        "total_marks": total_marks,
        "earned_marks": earned_marks,
        "percentage": percentage,
        "passed": percentage >= 50,
    }
    return render(request, "onlinecourse/exam_result.html", context)
