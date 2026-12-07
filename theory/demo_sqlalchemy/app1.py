from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import select

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

book_authors = db.Table('book_authors',
    db.Column('book_id', db.Integer, db.ForeignKey('books.id'), primary_key=True),
    db.Column('author_id', db.Integer, db.ForeignKey('authors.id'), primary_key=True)
)

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    authors = db.relationship('Author', secondary=book_authors, backref='books')

class Author(db.Model):
    __tablename__ = 'authors'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)


def seed_database():
    existing = db.session.execute(select(Author).limit(1)).scalar_one_or_none()
    if existing is not None:
        print("[seed] БД уже содержит данные, пропуск.")
        return

    author1 = Author(name="Михаил Булгаков")
    author2 = Author(name="Илья Ильф")
    author3 = Author(name="Евгений Петров")
    author4 = Author(name="Аркадий Стругацкий")
    author5 = Author(name="Борис Стругацкий")
    
    db.session.add_all([author1, author2, author3, author4, author5])
    db.session.flush()  

    book1 = Book(title="Мастер и Маргарита")
    book1.authors.append(author1)

    book2 = Book(title="Двенадцать стульев")
    book2.authors.extend([author2, author3])  # <-- ИСПРАВЛЕНО

    book3 = Book(title="Понедельник начинается в субботу")
    book3.authors.extend([author4, author5])  # <-- ИСПРАВЛЕНО

    db.session.add_all([book1, book2, book3])
    db.session.commit()
    print("[seed] Тестовые данные успешно загружены в БД.")


with app.app_context():
    db.create_all()       
    seed_database()        

    print()
    print("Проверка связи: Книга -> Авторы")
    stmt_book = select(Book).filter_by(title="Мастер и Маргарита")
    book = db.session.execute(stmt_book).scalar_one_or_none()
    
    if book:
        print(f"Книга: '{book.title}'")
        print(f"Авторы: {', '.join([a.name for a in book.authors])}")

    print()
    print("Проверка обратной связи (backref): Автор -> Книги")
    stmt_authors = select(Author)
    authors = db.session.execute(stmt_authors).scalars().all()
    
    for author in authors:
        book_titles = [b.title for b in author.books]
        print(f"{author.name} написал: {', '.join(book_titles)}")