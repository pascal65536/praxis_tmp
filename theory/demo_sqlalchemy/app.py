import csv
import io
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import select

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///students.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ECHO"] = True

db = SQLAlchemy(app)

CSV_DATA = """id,name,phone,group,group_curator
1,Иванов,+79001112233,ИБ-1,Петрова
2,Сидорова,+79004445566,ИБ-1,Петрова
3,Кузнецов,+79007778899,ИБ-2,Смирнов
"""


class Group(db.Model):
    __tablename__ = "groups"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)
    curator = db.Column(db.String(100))
    students = db.relationship("Student", backref="group", lazy=True)


class Student(db.Model):
    __tablename__ = "students"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    group_id = db.Column(db.Integer, db.ForeignKey("groups.id"), nullable=False)


def seed_database():
    existing = db.session.execute(select(Student)).scalars().first()
    if existing is not None:
        print("[seed] БД уже содержит данные, пропуск.")
        return

    reader = csv.DictReader(io.StringIO(CSV_DATA.strip()))
    for row in reader:
        group = db.session.execute(select(Group).filter_by(name=row["group"])).scalar_one_or_none()

        if group is None:
            group = Group(name=row["group"], curator=row["group_curator"])
            db.session.add(group)
            db.session.flush()

        student = Student(name=row["name"], phone=row["phone"], group_id=group.id)
        db.session.add(student)

    db.session.commit()
    print("[seed] Данные успешно загружены в БД.")


with app.app_context():
    db.create_all()
    seed_database()

    stmt = select(Student).join(Group).filter(Group.name == "ИБ-1")
    students = db.session.execute(stmt).scalars().all()

    print("\nСтуденты группы ИБ-1:")
    for s in students:
        print(f"{s.name} ({s.phone}), куратор: {s.group.curator}")
