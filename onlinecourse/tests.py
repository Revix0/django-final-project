from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Choice, Course, Instructor, Lesson, Question, Submission

User = get_user_model()


class OnlineCourseFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="learner", password="test-password-123")
        self.instructor_user = User.objects.create_user(username="teacher", password="test-password-123")
        self.instructor = Instructor.objects.create(user=self.instructor_user)
        self.course = Course.objects.create(name="Python Foundations", description="Learn Python basics.", instructor=self.instructor)
        self.lesson = Lesson.objects.create(course=self.course, title="Variables", content="A variable stores a value.", order=1)
        self.question = Question.objects.create(lesson=self.lesson, question_text="Which keyword defines a function?", points=2)
        self.correct = Choice.objects.create(question=self.question, choice_text="def", is_correct=True)
        self.incorrect = Choice.objects.create(question=self.question, choice_text="class", is_correct=False)
        self.second_question = Question.objects.create(lesson=self.lesson, question_text="Which type stores whole numbers?", points=3)
        self.second_correct = Choice.objects.create(question=self.second_question, choice_text="int", is_correct=True)
        self.second_incorrect = Choice.objects.create(question=self.second_question, choice_text="str", is_correct=False)

    def test_course_details_displays_course_and_exam_link(self):
        response = self.client.get(reverse("course_details", args=[self.course.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Foundations")
        self.assertContains(response, "Variables")
        self.assertContains(response, "Start course exam")

    def test_submit_requires_login(self):
        response = self.client.get(reverse("submit", args=[self.course.pk]))
        self.assertEqual(response.status_code, 302)

    def test_exam_submission_calculates_course_grade(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("submit", args=[self.course.pk]),
            {
                f"question_{self.question.pk}": self.correct.pk,
                f"question_{self.second_question.pk}": self.second_incorrect.pk,
            },
        )
        result_url = reverse("show_exam_result", args=[self.course.pk])
        self.assertRedirects(response, result_url)
        self.assertEqual(Submission.objects.count(), 2)

        result = self.client.get(result_url)
        self.assertEqual(result.status_code, 200)
        self.assertContains(result, "2 / 5")
        self.assertContains(result, "40.0%")
        self.assertContains(result, "Answer review")

    def test_perfect_exam_grade(self):
        self.client.force_login(self.user)
        self.client.post(
            reverse("submit", args=[self.course.pk]),
            {
                f"question_{self.question.pk}": self.correct.pk,
                f"question_{self.second_question.pk}": self.second_correct.pk,
            },
        )
        result = self.client.get(reverse("show_exam_result", args=[self.course.pk]))
        self.assertContains(result, "5 / 5")
        self.assertContains(result, "100.0%")
        self.assertContains(result, "Congratulations!")

    def test_exam_requires_an_answer_for_every_question(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("submit", args=[self.course.pk]),
            {f"question_{self.question.pk}": self.correct.pk},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Submission.objects.count(), 0)
        self.assertContains(response, "Please answer")

    def test_result_requires_a_submitted_exam(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("show_exam_result", args=[self.course.pk]))
        self.assertRedirects(response, reverse("submit", args=[self.course.pk]))

    def test_exam_rejects_a_choice_from_another_question(self):
        other_question = Question.objects.create(lesson=self.lesson, question_text="Other question")
        foreign_choice = Choice.objects.create(question=other_question, choice_text="Other")
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("submit", args=[self.course.pk]),
            {
                f"question_{self.question.pk}": foreign_choice.pk,
                f"question_{self.second_question.pk}": self.second_correct.pk,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Submission.objects.count(), 0)
        self.assertContains(response, "Select a valid answer")
