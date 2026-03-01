http://127.0.0.1:8000/admin/ - админка (работает)

http://127.0.0.1:8000/login/ - страница входа

http://127.0.0.1:8000/ - главная страница (список задач)

# Перейдите в папку проекта
cd C:\Energo

# Примените миграции
python manage.py migrate

# Создайте суперпользователя (если еще нет)
python manage.py createsuperuser

# Запустите сервер
python manage.py runserver
