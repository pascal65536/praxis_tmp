import os
from datetime import datetime, timezone

from flask import Flask, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user, login_user, logout_user

from extensions import db, login_manager, csrf
from models import News, User, Category, Tag
from forms import NewsForm, CategoryForm, TagForm, LoginForm

app = Flask(__name__)
app.config["SECRET_KEY"] = os.urandom(24)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
login_manager.init_app(app)
csrf.init_app(app) 

login_manager.login_message = "Пожалуйста, войдите в систему."
login_manager.login_message_category = "warning"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.context_processor
def inject_categories():
    return {"categories": Category.query.all()}


@app.route("/login", methods=["POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            user.last_access = datetime.now(timezone.utc)
            db.session.commit()
            flash("Вы вошли в систему", "success")
            return redirect(request.referrer or url_for("index"))
    flash("Неверный логин или пароль", "danger")
    return redirect(request.referrer or url_for("index"))


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Вы вышли из системы", "info")
    return redirect(url_for("index"))


@app.route("/")
@app.route("/category/<int:category_id>")
def index(category_id=None):
    tag_name = request.args.get("tag")
    query = News.query

    if category_id is not None:
        query = query.filter_by(category_id=category_id)

    if tag_name:
        tag = Tag.query.filter_by(name=tag_name).first()
        if tag:
            query = query.filter(News.tags.any(id=tag.id))
        else:
            query = query.filter(False)

    news_list = query.order_by(News.created.desc()).all()
    tags = Tag.query.all()

    return render_template(
        "index.html",
        news_list=news_list,
        tags=tags,
        selected_category=category_id,
        selected_tag=tag_name,
    )


@app.route("/news/<int:id>")
def view_news(id):
    news = News.query.get_or_404(id)
    return render_template("news_detail.html", news=news)


@app.route("/news/add", methods=["GET", "POST"])
@login_required
def add_news():
    form = NewsForm()
    form.category.choices = [(c.id, c.name) for c in Category.query.all()]

    if form.validate_on_submit():
        news = News(
            title=form.title.data,
            content=form.content.data,
            user_id=current_user.id,
            category_id=form.category.data,
            created=datetime.now(timezone.utc),
        )

        tag_names = [t.strip() for t in form.tags.data.split(",") if t.strip()]
        tags = []
        for tag_name in tag_names:
            tag = Tag.query.filter_by(name=tag_name).first()
            if not tag:
                tag = Tag(name=tag_name)
                db.session.add(tag)
            tags.append(tag)
        news.tags = tags

        db.session.add(news)
        db.session.commit()
        flash("Новость успешно добавлена", "success")
        return redirect(url_for("index"))

    return render_template("news_form.html", form=form, title="Добавить новость")


@app.route("/news/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_news(id):
    news = News.query.get_or_404(id)
    form = NewsForm(obj=news)
    form.category.choices = [(c.id, c.name) for c in Category.query.all()]

    if request.method == "GET":
        form.tags.data = ", ".join([tag.name for tag in news.tags])

    if request.method == "POST" and form.validate_on_submit():
        news.title = form.title.data
        news.content = form.content.data
        news.category_id = form.category.data

        tag_names = [t.strip() for t in form.tags.data.split(",") if t.strip()]
        tags = []
        for tag_name in tag_names:
            tag = Tag.query.filter_by(name=tag_name).first()
            if not tag:
                tag = Tag(name=tag_name)
                db.session.add(tag)
            tags.append(tag)
        news.tags = tags

        db.session.commit()
        flash("Новость успешно обновлена", "success")
        return redirect(url_for("index"))

    return render_template("news_form.html", form=form, title="Редактировать новость")


@app.route("/categories")
def categories():
    return render_template("categories.html", categories=Category.query.all())


@app.route("/category/add", methods=["GET", "POST"])
@login_required
def add_category():
    form = CategoryForm()
    if form.validate_on_submit():
        db.session.add(Category(name=form.name.data))
        db.session.commit()
        flash("Категория успешно добавлена", "success")
        return redirect(url_for("categories"))
    return render_template("category_form.html", form=form, title="Добавить категорию")


@app.route("/category/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_category(id):
    category = Category.query.get_or_404(id)
    form = CategoryForm(obj=category)
    if form.validate_on_submit():
        form.populate_obj(category)
        db.session.commit()
        flash("Категория успешно обновлена", "success")
        return redirect(url_for("categories"))
    return render_template("category_form.html", form=form, title="Редактировать категорию")



@app.route("/tags")
def tags():
    return render_template("tags.html", tags=Tag.query.all())


@app.route("/tag/add", methods=["GET", "POST"])
@login_required
def add_tag():
    form = TagForm()
    if form.validate_on_submit():
        db.session.add(Tag(name=form.name.data))
        db.session.commit()
        flash("Тег успешно добавлен", "success")
        return redirect(url_for("tags"))
    return render_template("tag_form.html", form=form, title="Добавить тег")


@app.route("/tag/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_tag(id):
    tag = Tag.query.get_or_404(id)
    form = TagForm(obj=tag)
    if form.validate_on_submit():
        form.populate_obj(tag)
        db.session.commit()
        flash("Тег успешно обновлён", "success")
        return redirect(url_for("tags"))
    return render_template("tag_form.html", form=form, title="Редактировать тег")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)