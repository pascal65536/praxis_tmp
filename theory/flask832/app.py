from flask import Flask, render_template
from extensions import db, login_manager
from models import News, User, Category, Tag

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///news.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "secret"

db.init_app(app)
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()

    if User.query.count() == 0:
        user1 = User(username="ivan123", first_name="Иван", last_name="Иванов", email="ivan@example.com")
        user1.set_password("password1")
        user2 = User(username="anna456", first_name="Анна", last_name="Петрова", email="anna@example.com")
        user2.set_password("password2")
        db.session.add_all([user1, user2])
        db.session.commit()

    if Category.query.count() == 0:
        db.session.add_all([
            Category(name="Политика"),
            Category(name="Спорт"),
            Category(name="Технологии"),
        ])
        db.session.commit()

    if Tag.query.count() == 0:
        db.session.add_all([
            Tag(name="политика"),
            Tag(name="спорт"),
            Tag(name="технологии"),
            Tag(name="новости"),
            Tag(name="срочно"),
            Tag(name="обзор"),
            Tag(name="аналитика"),
            Tag(name="интервью"),
        ])
        db.session.commit()

    if News.query.count() == 0:
        user1 = User.query.filter_by(username="ivan123").first()
        user2 = User.query.filter_by(username="anna456").first()
        cat1 = Category.query.filter_by(name="Политика").first()
        cat2 = Category.query.filter_by(name="Спорт").first()
        cat3 = Category.query.filter_by(name="Технологии").first()
        
        tag_pol = Tag.query.filter_by(name="политика").first()
        tag_sport = Tag.query.filter_by(name="спорт").first()
        tag_tech = Tag.query.filter_by(name="технологии").first()
        tag_news = Tag.query.filter_by(name="новости").first()
        tag_urgent = Tag.query.filter_by(name="срочно").first()
        tag_review = Tag.query.filter_by(name="обзор").first()

        news1 = News(title="Политическая новость", content="Политическая новость.", user_id=user1.id, category_id=cat1.id)
        news2 = News(title="Спортивное событие", content="Спортивная новость.", user_id=user2.id, category_id=cat2.id)
        news3 = News(title="Технический обзор", content="Технический обзор.", user_id=user1.id, category_id=cat3.id)

        db.session.add_all([news1, news2, news3])
        db.session.flush()

        news1.tags.append(tag_pol)
        news1.tags.append(tag_news)
        news1.tags.append(tag_urgent)

        news2.tags.append(tag_sport)
        news2.tags.append(tag_news)
        news2.tags.append(tag_review)

        news3.tags.append(tag_tech)
        news3.tags.append(tag_review)
        news3.tags.append(tag_news)

        db.session.commit()


@app.route("/")
def news_list():
    news_qs = News.query.order_by(News.id.desc()).all()
    return render_template("news.html", news_qs=news_qs)


if __name__ == "__main__":
    app.run(debug=True)

"""
# По ID категории
news_politics = News.query.filter_by(category_id=1).all()

# По имени категории (через join)
from sqlalchemy import and_
news_sport = News.query.join(Category).filter(Category.name == "Спорт").all()

# Только новости определённой категории
@app.route("/category/<int:cat_id>")
def news_by_category(cat_id):
    news_qs = News.query.filter_by(category_id=cat_id).all()
    return render_template("news.html", news_qs=news_qs)

# Точное совпадение
news_exact = News.query.filter_by(title="Первая новость").first()

# Частичное совпадение (LIKE)
news_python = News.query.filter(News.title.ilike("%техно%")).all()

# Поиск в начале/конце
news_start = News.query.filter(News.title.startswith("Полит")).all()

from datetime import datetime, timedelta

# Новости за сегодня
today = datetime.utcnow().date()
news_today = News.query.filter(News.created >= today, News.created < today + timedelta(days=1)).all()

# За последнюю неделю
week_ago = datetime.utcnow() - timedelta(days=7)
news_week = News.query.filter(News.created >= week_ago).all()

# По году/месяцу
news_2026 = News.query.filter(func.extract('year', News.created) == 2026).all()

# По ID пользователя
news_ivan = News.query.filter_by(user_id=1).all()

# По username пользователя (через join)
news_anna = News.query.join(User).filter(User.username == "anna456").all()

# Новости текущего пользователя
news_mine = News.query.filter_by(user_id=current_user.id).all()

# По категории + дате + автору
news_filtered = News.query.filter(News.category_id == 1, News.user_id == 1, News.created >= week_ago).order_by(News.created.desc()).all()

# С пагинацией
from flask_sqlalchemy import Pagination
page = News.query.filter(News.category_id == 1).paginate(page=1, per_page=10)

# Новости с конкретным тегом
news_tagged = News.query.join(Tag).filter(Tag.name == "политика").all()

# Новости с несколькими тегами
news_multi = News.query.join(news_tags).join(Tag).filter(Tag.name.in_(["спорт", "новости"])).all()

"""
