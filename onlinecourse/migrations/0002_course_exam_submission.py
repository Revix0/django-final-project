import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def copy_legacy_assessment_data(apps, schema_editor):
    Course = apps.get_model("onlinecourse", "Course")
    Enrollment = apps.get_model("onlinecourse", "Enrollment")
    Question = apps.get_model("onlinecourse", "Question")
    Choice = apps.get_model("onlinecourse", "Choice")
    Submission = apps.get_model("onlinecourse", "Submission")
    db = schema_editor.connection.alias

    for question in Question.objects.using(db).select_related("lesson").all():
        question.course_id = question.lesson.course_id
        question.text = (question.question_text or "Question")[:200]
        question.grade = question.points
        question.save(using=db, update_fields=["course", "text", "grade"])

    for choice in Choice.objects.using(db).all():
        choice.text = (choice.choice_text or "Choice")[:200]
        choice.save(using=db, update_fields=["text"])

    for submission in Submission.objects.using(db).select_related("learner", "question__lesson").all():
        enrollment, _ = Enrollment.objects.using(db).get_or_create(
            user_id=submission.learner_id,
            course_id=submission.question.lesson.course_id,
        )
        submission.enrollment_id = enrollment.pk
        submission.save(using=db, update_fields=["enrollment"])
        if submission.choice_id:
            submission.choices.add(submission.choice_id)


class Migration(migrations.Migration):
    dependencies = [
        ("onlinecourse", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Enrollment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date_enrolled", models.DateField(auto_now_add=True)),
                ("course", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="onlinecourse.course")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(fields=("user", "course"), name="unique_course_enrollment")
                ]
            },
        ),
        migrations.AddField(
            model_name="question",
            name="course",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, related_name="question_set", to="onlinecourse.course"),
        ),
        migrations.AddField(
            model_name="question",
            name="text",
            field=models.CharField(default="Question", max_length=200),
        ),
        migrations.AddField(
            model_name="question",
            name="grade",
            field=models.FloatField(default=1),
        ),
        migrations.AddField(
            model_name="choice",
            name="text",
            field=models.CharField(default="Choice", max_length=200),
        ),
        migrations.AddField(
            model_name="submission",
            name="enrollment",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.CASCADE, to="onlinecourse.enrollment"),
        ),
        migrations.AddField(
            model_name="submission",
            name="choices",
            field=models.ManyToManyField(blank=True, to="onlinecourse.choice"),
        ),
        migrations.AddField(
            model_name="submission",
            name="created_at",
            field=models.DateTimeField(auto_now_add=True, null=True),
        ),
        migrations.RunPython(copy_legacy_assessment_data, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="question",
            name="course",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="question_set", to="onlinecourse.course"),
        ),
        migrations.AlterField(
            model_name="submission",
            name="enrollment",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="onlinecourse.enrollment"),
        ),
        migrations.AlterField(
            model_name="submission",
            name="created_at",
            field=models.DateTimeField(auto_now_add=True),
        ),
    ]
