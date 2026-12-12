from flask import Flask, render_template
from extensions import db, login_manager
from models import News, User, Category, Tag

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///news.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ECHO"] = True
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
    return render_template("index.html", news_qs=news_qs)


if __name__ == "__main__":
    app.run(debug=True)

"""
# Точное совпадение

# Первая новость с точным заголовком
news_exact = News.query.filter_by(title="Политическая новость").first()

# Аналог через filter
news_exact = News.query.filter(News.title == "Политическая новость").first()



# Частичное совпадение (LIKE / ilike)

# Содержит слово (регистрозависимо)
news = News.query.filter(News.title.like("%Политическая%")).all()

# Регистронезависимо (ilike; в SQLite LIKE и так регистронезависим для ASCII)
news = News.query.filter(News.title.ilike("%политическая%")).all()

# Начинается с
news = News.query.filter(News.title.startswith("Спорт")).all()

# Заканчивается на
news = News.query.filter(News.title.endswith("обзор")).all()


# Сортировка и лимит

# Последние 5 новостей
latest = News.query.order_by(News.created.desc()).limit(5).all()

# По id
latest = News.query.order_by(News.id.desc()).all()

# Пагинация
page = News.query.order_by(News.created.desc()).paginate(page=1, per_page=10, error_out=False)
page.items  # список новостей


# Фильтр по внешнему ключу (связь many-to-one)

# Новости конкретного пользователя (по username)
news = News.query.join(User).filter(User.username == "ivan123").all()

# То же через связь backref='author'
user = User.query.filter_by(username="ivan123").first()
news = user.news  # список новостей (lazy=True)

# Новости конкретной категории
news = News.query.join(Category).filter(Category.name == "Спорт").all()

# По id категории
news = News.query.filter_by(category_id=2).all()



# Связь many-to-many через tags
# У News есть tags = relationship("Tag", secondary="news_tags", ...).

# Новости с тегом "срочно"
news = News.query.join(News.tags).filter(Tag.name == "срочно").all()

# Новости, у которых есть ЛЮБОЙ из тегов
news = News.query.join(News.tags).filter(Tag.name.in_(["срочно", "обзор"])).all()

# Новости с ДВУМЯ тегами одновременно (AND)
from sqlalchemy import and_
news = (
    News.query
    .join(News.tags)
    .filter(Tag.name.in_(["срочно", "обзор"]))
    .group_by(News.id)
    .having(db.func.count(Tag.id) == 2)
    .all()
)

# Теги конкретной новости (обратная сторона)
news_item = News.query.get(1); tags = news_item.tags  # список Tag



tag = Tag.query.filter_by(name="новости").first(); news = tag.news.all()  # из-за lazy="dynamic"




# Комбинированные фильтры (and_, or_, not_)

from sqlalchemy import and_, or_, not_

# AND (цепочка filter — тоже AND)
news = News.query.filter(News.category_id == 1, News.user_id == 1).all()

# OR
news = News.query.filter(or_(User.username == "ivan123", User.username == "anna456")).join(User).all()

# NOT
news = News.query.filter(not_(News.title.like("%Спорт%"))).all()


# Фильтры по датам

from datetime import datetime, timedelta

# Новости за последние 7 дней
week_ago = datetime.utcnow() - timedelta(days=7)
news = News.query.filter(News.created >= week_ago).all()

# Новости за конкретный день
news = News.query.filter(
    db.func.date(News.created) == "2024-01-01"
).all()

# Неудалённые 
active_news = News.query.filter(News.deleted.is_(None)).all()


# Агрегаты и группировка
from sqlalchemy import func

# Количество новостей в каждой категории
stats = (
    db.session.query(Category.name, func.count(News.id))
    .join(News, News.category_id == Category.id)
    .group_by(Category.name)
    .all()
)  # [('Политика', 1), ('Спорт', 1), ('Технологии', 1)]

# Топ-3 тега по числу новостей
top_tags = (
    db.session.query(Tag.name, func.count(News.id).label("cnt"))
    .join(Tag.news)
    .group_by(Tag.name)
    .order_by(func.count(News.id).desc())
    .limit(3)
    .all()
)

# Общее число новостей
total = News.query.count()



# first_or_404 / get_or_404 (для роутов Flask)

news_item = News.query.get_or_404(1)
user = User.query.filter_by(username="ivan123").first_or_404()

# Жадная загрузка (избегаем N+1)
# Когда выводите список новостей и в шаблоне обращаетесь 
# к news.author.username, news.category.name, news.tags — это даёт N+1 запросов. 
# Решается joinedload / selectinload:

from sqlalchemy.orm import joinedload, selectinload

news_qs = (
    News.query
    .options(
        joinedload(News.author),      # many-to-one -> JOIN
        joinedload(News.category),    # many-to-one -> JOIN
        selectinload(News.tags),      # many-to-many-> отдельный SELECT IN
    )
    .order_by(News.id.desc())
    .all()
)



# Как посмотреть SQL любого из этих запросов

q = News.query.join(News.tags).filter(Tag.name == "срочно")
print(q)  # SQL с плейсхолдерами
print(q.statement.compile(compile_kwargs={"literal_binds": True}))  # с подставленными значениями



"""

