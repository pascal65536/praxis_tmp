from wtforms import Form, StringField, SubmitField
from wtforms.validators import DataRequired, Email


class MyForm(Form):
    name = StringField("Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    submit = SubmitField("Submit")


category_lst = [
    {"name": "Иван", "email": "ivan@example.com"},
    {"name": "Иван", "email": "ivan.example.com"},
    {"name": "", "email": "ivan@example.com"},
]

for category in category_lst:
    form = MyForm(data=category)

    if form.validate():
        print("OK", category)
    else:
        print("Error", form.errors)
