from django.contrib import admin
from .models import Choice, Course, Enrollment, Instructor, Learner, Lesson, Question, Submission


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2
    fields = ("text", "is_correct")


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    fields = ("text", "grade")
    show_change_link = True


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "course", "grade")
    list_filter = ("course",)
    search_fields = ("text",)
    inlines = [ChoiceInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "order")
    list_filter = ("course",)
    search_fields = ("title",)
    inlines = [QuestionInline]


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "instructor", "created_at")
    search_fields = ("name",)
    inlines = [LessonInline]


admin.site.register(Instructor)
admin.site.register(Learner)
admin.site.register(Enrollment)
admin.site.register(Choice)
admin.site.register(Submission)
admin.site.site_header = "OnlineCourse Administration"
admin.site.site_title = "OnlineCourse Admin"
admin.site.index_title = "Course and Examination Management"
