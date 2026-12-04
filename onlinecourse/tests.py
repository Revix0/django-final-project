from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Choice, Course, Enrollment, Instructor, Lesson, Question, Submission

User = get_user_model()


class OnlineCourseFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="learner", password="test-password-123")
        self.teacher = User.objects.create_user(username="teacher", password="test-password-123")
        self.instructor = Instructor.objects.create(user=self.teacher)
        self.course = Course.objects.create(name="Python Foundations", description="Learn Python basics.", instructor=self.instructor)
        self.lesson = Lesson.objects.create(course=self.course, title="Variables", content="A variable stores a value.")
        self.question = Question.objects.create(lesson=self.lesson, course=self.course, text="Which keyword defines a function?", grade=2)
        self.correct = Choice.objects.create(question=self.question, text="def", is_correct=True)
        self.incorrect = Choice.objects.create(question=self.question, text="class", is_correct=False)
        self.second_question = Question.objects.create(lesson=self.lesson, course=self.course, text="Which type stores whole numbers?", grade=3)
        self.second_correct = Choice.objects.create(question=self.second_question, text="int", is_correct=True)
        self.second_incorrect = Choice.objects.create(question=self.second_question, text="str", is_correct=False)

    def test_course_page_contains_exam_form(self):
        response = self.client.get(reverse("course_details", args=[self.course.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Submit exam")

    def test_submit_requires_login(self):
        response = self.client.post(reverse("submit", args=[self.course.pk]))
        self.assertEqual(response.status_code, 302)

    def test_submission_uses_enrollment_and_many_to_many_choices(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("submit", args=[self.course.pk]),
            {
                f"choice_{self.question.pk}": str(self.correct.pk),
                f"choice_{self.second_question.pk}": str(self.second_incorrect.pk),
            },
        )
        submission = Submission.objects.get()
        self.assertRedirects(
            response,
            reverse("show_exam_result", args=[self.course.pk, submission.pk]),
        )
        self.assertEqual(submission.enrollment, Enrollment.objects.get(user=self.user, course=self.course))
        self.assertSetEqual(set(submission.choices.all()), {self.correct, self.second_incorrect})

    def test_result_calculates_grade_and_context(self):
        self.client.force_login(self.user)
        self.client.post(
            reverse("submit", args=[self.course.pk]),
            {
                f"choice_{self.question.pk}": str(self.correct.pk),
                f"choice_{self.second_question.pk}": str(self.second_incorrect.pk),
            },
        )
        submission = Submission.objects.get()
        response = self.client.get(reverse("show_exam_result", args=[self.course.pk, submission.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_score"], 2)
        self.assertEqual(response.context["total_grade"], 5)
        self.assertEqual(response.context["grade"], 40)
        self.assertContains(response, "40%")

    def test_question_score_requires_exact_correct_choice_set(self):
        self.assertTrue(self.question.is_get_score([self.correct.pk]))
        self.assertFalse(self.question.is_get_score([self.incorrect.pk]))
        self.assertFalse(self.question.is_get_score([self.correct.pk, self.incorrect.pk]))

    def test_submission_rejects_choice_from_another_course(self):
        other_course = Course.objects.create(name="Other course", description="Other")
        other_lesson = Lesson.objects.create(course=other_course, title="Other lesson")
        other_question = Question.objects.create(course=other_course, lesson=other_lesson, text="Other?")
        foreign_choice = Choice.objects.create(question=other_question, text="Foreign")
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("submit", args=[self.course.pk]),
            {f"choice_{self.question.pk}": str(foreign_choice.pk)},
        )
        self.assertRedirects(response, reverse("course_details", args=[self.course.pk]))
        self.assertEqual(Submission.objects.count(), 0)
