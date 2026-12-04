from django.urls import path
from . import views

urlpatterns = [
    path("courses/<int:course_id>/", views.course_details, name="course_details"),
    path("submit/<int:course_id>/", views.submit, name="submit"),
    path(
        "show_exam_result/<int:course_id>/<int:submission_id>/",
        views.show_exam_result,
        name="show_exam_result",
    ),
]
