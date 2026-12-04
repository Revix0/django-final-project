import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("onlinecourse", "0002_course_exam_submission"),
    ]

    operations = [
        migrations.AlterField(
            model_name="submission",
            name="choices",
            field=models.ManyToManyField(blank=True, related_name="exam_submissions", to="onlinecourse.choice"),
        ),
        migrations.AlterField(
            model_name="submission",
            name="choice",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="legacy_submissions", to="onlinecourse.choice"),
        ),
    ]
