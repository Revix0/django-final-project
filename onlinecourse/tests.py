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

    def test_course_details_displays_course_and_lesson(self):
        response = self.client.get(reverse("course_details", args=[self.course.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Foundations")
        self.assertContains(response, "Variables")

    def test_submit_requires_login(self):
        response = self.client.get(reverse("submit", args=[self.question.pk]))
        self.assertEqual(response.status_code, 302)

    def test_correct_submission_and_result(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("submit", args=[self.question.pk]), {"choice": self.correct.pk})
        self.assertRedirects(response, reverse("show_exam_result", args=[1]))
        submission = Submission.objects.get()
        self.assertTrue(submission.is_correct)
        result = self.client.get(reverse("show_exam_result", args=[submission.pk]))
        self.assertContains(result, "Congratulations!")
        self.assertContains(result, "2 / 2")

    def test_incorrect_submission_is_scored_zero(self):
        self.client.force_login(self.user)
        self.client.post(reverse("submit", args=[self.question.pk]), {"choice": self.incorrect.pk})
        submission = Submission.objects.get()
        self.assertFalse(submission.is_correct)

    def test_question_rejects_choice_from_another_question(self):
        other_question = Question.objects.create(lesson=self.lesson, question_text="Other question")
        foreign_choice = Choice.objects.create(question=other_question, choice_text="Other")
        self.client.force_login(self.user)
        response = self.client.post(reverse("submit", args=[self.question.pk]), {"choice": foreign_choice.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Submission.objects.count(), 0)
