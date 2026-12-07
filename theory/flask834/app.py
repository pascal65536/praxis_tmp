from flask import Flask, render_template, request, flash, redirect, url_for
from extensions import db, login_manager
from datetime import datetime
from models import News, User, Category, Tag
import os
from forms import NewsForm, CategoryForm, TagForm


app = Flask(__name__)
app.config["SECRET_KEY"] = os.urandom(24)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route("/")
def index(): 
    with app.app_context():
        news_list = News.query.all()
        return render_template("index.html", news_list=news_list)


@app.route('/categories')
def categories():
    categories = Category.query.all()
    return render_template('categories.html', categories=categories)


@app.route('/category/add', methods=['GET', 'POST'])
def add_category():
    form = CategoryForm()
    if request.method == "POST" and form.validate_on_submit():
        category = Category(name=form.name.data)
        db.session.add(category)
        db.session.commit()
        flash('Категория успешно добавлена', 'success')
        return redirect(url_for('categories'))
    return render_template('category_form.html', form=form, title='Добавить категорию')


@app.route('/category/edit/<int:id>', methods=['GET', 'POST'])
def edit_category(id):
    category = Category.query.get_or_404(id)
    form = CategoryForm(obj=category)
    if request.method == "POST" and form.validate_on_submit():
        form.populate_obj(category)
        db.session.commit()
        flash('Категория успешно обновлена', 'success')
        return redirect(url_for('categories'))
    return render_template('category_form.html', form=form, title='Редактировать категорию')


@app.route('/tags')
def tags():
    tags = Tag.query.all()
    return render_template('tags.html', tags=tags)


@app.route('/tag/add', methods=['GET', 'POST'])
def add_tag():
    form = TagForm()
    if request.method == "POST" and form.validate_on_submit():
        tag = Tag(name=form.name.data)
        db.session.add(tag)
        db.session.commit()
        flash('Тег успешно добавлен', 'success')
        return redirect(url_for('tags'))
    return render_template('tag_form.html', form=form, title='Добавить тег')


@app.route('/tag/edit/<int:id>', methods=['GET', 'POST'])
def edit_tag(id):
    tag = Tag.query.get_or_404(id)
    form = TagForm(obj=tag)
    if request.method == "POST" and form.validate_on_submit():
        form.populate_obj(tag)
        db.session.commit()
        flash('Тег успешно обновлен', 'success')
        return redirect(url_for('tags'))
    return render_template('tag_form.html', form=form, title='Редактировать тег')


if __name__ == "__main__":
    app.run(debug=True)