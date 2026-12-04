from django import forms
from .models import Choice, Submission

class ExamSubmissionForm(forms.Form):
    def __init__(self, *args, question, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["choice"] = forms.ModelChoiceField(
            queryset=Choice.objects.filter(question=question),
            widget=forms.RadioSelect,
            empty_label=None,
            label=question.question_text,
        )

    def save(self, learner, question):
        return Submission.objects.create(learner=learner, question=question, choice=self.cleaned_data["choice"])
