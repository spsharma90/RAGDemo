from django import forms

class KnowledgeUploadForm(forms.Form):
    file = forms.FileField()
    replace = forms.BooleanField(required=False)


class QuestionForm(forms.Form):
    question = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 3}),
        label="Ask a question"
    )
