from django.conf import settings
from django.db import models
from django.utils import timezone


class Instructor(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Learner(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    occupation = models.CharField(max_length=120, blank=True)
    social_link = models.URLField(blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Course(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    instructor = models.ForeignKey(Instructor, on_delete=models.SET_NULL, null=True, related_name="courses")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    date_enrolled = models.DateField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "course"], name="unique_course_enrollment")
        ]

    def __str__(self):
        return f"{self.user} enrolled in {self.course}"


class Question(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="question_set")
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="questions")
    text = models.CharField(max_length=200, default="Question")
    grade = models.FloatField(default=1)
    # Compatibility fields retained for existing admin data and old links.
    question_text = models.TextField(blank=True)
    points = models.PositiveIntegerField(default=1)

    def save(self, *args, **kwargs):
        if self.lesson_id:
            self.course_id = self.lesson.course_id
        if self.text == "Question" and self.question_text:
            self.text = self.question_text[:200]
        if not self.question_text:
            self.question_text = self.text
        if self.grade == 1 and self.points != 1:
            self.grade = self.points
        super().save(*args, **kwargs)

    def is_get_score(self, selected):
        selected_ids = {
            item.pk if isinstance(item, Choice) else int(item)
            for item in selected
            if item is not None
        }
        correct_ids = set(self.choice_set.filter(is_correct=True).values_list("id", flat=True))
        return bool(correct_ids) and selected_ids == correct_ids

    def __str__(self):
        return self.text


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    text = models.CharField(max_length=200, default="Choice")
    choice_text = models.CharField(max_length=255, blank=True)
    is_correct = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.text == "Choice" and self.choice_text:
            self.text = self.choice_text[:200]
        if not self.choice_text:
            self.choice_text = self.text
        super().save(*args, **kwargs)

    def __str__(self):
        return self.text


class Submission(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE)
    choices = models.ManyToManyField(Choice, blank=True, related_name="exam_submissions")
    created_at = models.DateTimeField(auto_now_add=True)
    # Compatibility fields retained for previous submissions.
    learner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name="exam_submissions")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, null=True, blank=True, related_name="submissions")
    choice = models.ForeignKey(Choice, on_delete=models.SET_NULL, null=True, blank=True, related_name="legacy_submissions")
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Submission #{self.pk} by {self.enrollment.user}"
