from flask import Flask, render_template
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Инициализация Flask
app = Flask(__name__)

# Настройка SQLAlchemy
DATABASE_URL = "sqlite:///news.db"
engine = create_engine(DATABASE_URL)
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()

# Модель News
class News(Base):
    __tablename__ = 'news'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    author = Column(String(50), default="Аноним")

# Создание таблиц
Base.metadata.create_all(engine)

# Добавление тестовых данных (если таблица пуста)
if not session.query(News).first():
    news1 = News(
        title="Хакеры атаковали крупного российского оператора связи",
        content="Специалисты по кибербезопасности зафиксировали масштабную DDoS-атаку на инфраструктуру одного из федеральных операторов связи. Атака длилась около шести часов, часть абонентов испытывала перебои с доступом в интернет. Компания оперативно перевела трафик на резервные мощности и локализовала инцидент. По предварительным данным, утечки персональных данных клиентов не произошло.",
        author="Иван Иванов"
    )

    news2 = News(
        title="Обнаружена критическая уязвимость в популярной библиотеке шифрования",
        content="Исследователи из лаборатории анализа кода сообщили об уязвимости класса «переполнение буфера» в широко используемой библиотеке для реализации протокола TLS. Проблема позволяет злоумышленнику удалённо выполнить произвольный код при определённых условиях конфигурации. Разработчики уже выпустили патч, и эксперты рекомендуют администраторам как можно скорее обновить системы, использующие данную библиотеку.",
        author="Петр Петров"
    )

    news3 = News(
        title="Роскомнадзор предупредил о новой схеме фишинга",
        content="Регулятор опубликовал предупреждение о волне фишинговых рассылок, имитирующих официальные уведомления от государственных порталов. Злоумышленники используют поддельные домены, похожие на адреса госуслуг, и требуют «подтвердить учётную запись», чтобы похитить логины и пароли. Специалисты советуют проверять адрес отправителя, не переходить по подозрительным ссылкам и включить двухфакторную аутентификацию.",
        author="Иван Иванов"
    )
    
    session.add_all([news1, news2, news3])
    session.commit()

# Маршрут для отображения новостей
@app.route('/')
def news_list():
    news_qs = session.query(News).order_by(News.id.desc()).all()
    print(news_qs)
    return render_template('index.html', news_qs=news_qs)

if __name__ == '__main__':
    app.run(debug=True)
