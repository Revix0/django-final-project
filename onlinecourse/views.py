from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .models import Choice, Course, Enrollment, Question, Submission


def course_details(request, course_id):
    course = get_object_or_404(
        Course.objects.select_related("instructor__user").prefetch_related("lessons__questions"),
        pk=course_id,
    )
    return render(request, "onlinecourse/course_details_bootstrap.html", {"course": course})


@login_required
def submit(request, course_id):
    if request.method != "POST":
        return HttpResponseBadRequest("Exam submissions must use POST.")

    course = get_object_or_404(Course, pk=course_id)
    enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
    questions = list(Question.objects.filter(course=course).prefetch_related("choice_set"))

    selected_choices = []
    for key, values in request.POST.lists():
        if key.startswith("choice"):
            for value in values:
                if value.isdigit():
                    selected_choices.append(int(value))

    valid_choices = list(
        Choice.objects.filter(pk__in=selected_choices, question__course=course)
        .select_related("question")
    )
    if len(valid_choices) != len(set(selected_choices)):
        messages.error(request, "One or more selected answers are invalid.")
        return redirect("course_details", course_id=course.id)

    submission = Submission.objects.create(enrollment=enrollment)
    submission.choices.set(valid_choices)

    return redirect(
        "show_exam_result",
        course_id=course.id,
        submission_id=submission.id,
    )


@login_required
def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(
        Submission,
        pk=submission_id,
        enrollment__user=request.user,
        enrollment__course=course,
    )

    selected_choices = list(submission.choices.select_related("question"))
    selected_ids = [choice.id for choice in selected_choices]
    total_grade = sum(question.grade for question in Question.objects.filter(course=course))
    total_score = 0
    question_results = []

    for question in Question.objects.filter(course=course).prefetch_related("choice_set"):
        selected_for_question = [
            choice.id for choice in selected_choices if choice.question_id == question.id
        ]
        correct = question.is_get_score(selected_for_question)
        if correct:
            total_score += question.grade
        question_results.append({
            "question": question,
            "selected_choices": [
                choice for choice in question.choice_set.all() if choice.id in selected_ids
            ],
            "correct": correct,
        })

    grade = round((total_score / total_grade) * 100) if total_grade else 0
    context = {
        "course": course,
        "submission": submission,
        "selected_ids": selected_ids,
        "choices": submission.choices.all(),
        "selected_choices": selected_choices,
        "grade": grade,
        "total_score": total_score,
        "total_grade": total_grade,
        "question_results": question_results,
        "passed": grade >= 70,
    }
    return render(request, "onlinecourse/exam_result_bootstrap.html", context)
