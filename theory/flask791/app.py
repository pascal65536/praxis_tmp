from flask import Flask, render_template, redirect, url_for, request, flash
from form import DemoForm
import os


app = Flask(__name__)
app.config["SECRET_KEY"] = os.urandom(256)


@app.route("/", methods=["GET", "POST"])
def root():
    form = DemoForm()
    if request.method == "POST":
        if form.validate_on_submit():
            flash("Форма успешно отправлена!", "success")
            return redirect(url_for("root"))
        else:
            flash("Проверьте корректность введённых данных.", "error")
    return render_template("index.html", form=form)


if __name__ == "__main__":
    app.run(debug=True)
