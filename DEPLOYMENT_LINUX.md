# 🚀 Развертывание на Linux сервере с автозапуском

Подробная инструкция по переносу и запуску University Career Guidance System на Linux сервер с автоматическим запуском на порту **9989**.

## 📋 Требования

- Linux сервер (Ubuntu 20.04+, Debian 11+, CentOS 8+)
- Python 3.11+
- MongoDB 6.0+ (локальный или MongoDB Atlas)
- Root/sudo доступ
- 1GB+ RAM, 10GB+ диск

---

## 🔧 Шаг 1: Подготовка сервера

### 1.1 Обновление системы

```bash
sudo apt update && sudo apt upgrade -y  # Ubuntu/Debian
# или
sudo yum update -y  # CentOS/RHEL
```

### 1.2 Установка Python 3.11+

```bash
# Ubuntu/Debian
sudo apt install -y python3.11 python3.11-venv python3-pip

# CentOS/RHEL
sudo yum install -y python3.11 python3-pip
```

Проверка версии:
```bash
python3.11 --version  # Должно быть >= 3.11
```

### 1.3 Установка MongoDB (если используете локальный)

**Вариант A: Локальная MongoDB**

```bash
# Ubuntu/Debian
wget -qO - https://www.mongodb.org/static/pgp/server-7.0.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt update
sudo apt install -y mongodb-org

# Запуск MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod  # Автозапуск при загрузке
sudo systemctl status mongod  # Проверка статуса
```

**Вариант B: MongoDB Atlas (облачная БД)**

Пропустите установку MongoDB, используйте connection string из Atlas (см. Шаг 4).

### 1.4 Установка дополнительных пакетов

```bash
sudo apt install -y git curl nginx  # Nginx опционально для reverse proxy
```

---

## 📦 Шаг 2: Перенос проекта на сервер

### 2.1 Создание директории для проекта

```bash
sudo mkdir -p /opt/proftest
sudo chown $USER:$USER /opt/proftest
cd /opt/proftest
```

### 2.2 Перенос файлов

**Способ 1: Через Git (рекомендуется)**

```bash
cd /opt/proftest
git clone https://your-repo-url.git .
```

**Способ 2: Через SCP (с локальной машины)**

```bash
# На вашей Windows машине (в PowerShell или Git Bash)
scp -r D:\prof-test/* user@your-server-ip:/opt/proftest/
```

**Способ 3: Через rsync (более эффективно)**

```bash
# На вашей локальной машине
rsync -avz --exclude='.venv' --exclude='__pycache__' --exclude='.git' \
  D:/prof-test/ user@your-server-ip:/opt/proftest/
```

### 2.3 Проверка структуры

```bash
cd /opt/proftest
ls -la
# Должны увидеть: app/, scripts/, requirements.txt, .env.example и т.д.
```

---

## 🐍 Шаг 3: Настройка Python окружения

### 3.1 Создание виртуального окружения

```bash
cd /opt/proftest
python3.11 -m venv venv
source venv/bin/activate  # Активация
```

### 3.2 Установка зависимостей

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Проверка установки:
```bash
pip list | grep fastapi
pip list | grep beanie
```

---

## ⚙️ Шаг 4: Настройка конфигурации

### 4.1 Создание .env файла

```bash
cd /opt/proftest
cp .env.example .env
nano .env  # или vim .env
```

### 4.2 Редактирование .env для продакшена

```bash
# Основные настройки
PROJECT_NAME="University Career Guidance System"
VERSION="1.0.0"
API_V1_STR="/api/v1"

# MongoDB - ВЫБЕРИТЕ ОДИН ВАРИАНТ:

# Вариант A: Локальная MongoDB
MONGODB_URL=mongodb://localhost:27017

# Вариант B: MongoDB Atlas (облачная)
# MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority

MONGODB_DB_NAME=proftest_db

# CORS - укажите ваш фронтенд домен
CORS_ORIGINS=["http://your-domain.com","http://your-server-ip:9989"]

# Режим production
DEBUG=False

# JWT Аутентификация - ОБЯЗАТЕЛЬНО ИЗМЕНИТЕ!
SECRET_KEY=ваш-очень-длинный-и-случайный-секретный-ключ-минимум-32-символа
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Учетные данные администратора - ОБЯЗАТЕЛЬНО ИЗМЕНИТЕ!
ADMIN_USERNAME=administrator
ADMIN_PASSWORD=ВашСложныйПароль123!@#
```

**Генерация безопасного SECRET_KEY:**

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
# Скопируйте результат в SECRET_KEY
```

Сохраните файл: `Ctrl+O`, `Enter`, `Ctrl+X` (для nano)

### 4.3 Защита .env файла

```bash
chmod 600 .env  # Только владелец может читать/писать
```

---

## 💾 Шаг 5: Инициализация базы данных

### 5.1 Проверка подключения к MongoDB

```bash
# Если локальная MongoDB:
mongosh  # Подключение к MongoDB
> show dbs
> exit

# Если MongoDB Atlas - пропустите этот шаг
```

### 5.2 Заполнение начальными данными

```bash
cd /opt/proftest
source venv/bin/activate  # Убедитесь, что venv активен
python -m scripts.init_db
```

Вы должны увидеть:
```
✅ Подключено к MongoDB: proftest_db
✅ Факультеты созданы
✅ Вопросы созданы
✅ Веса настроены
```

---

## 🚀 Шаг 6: Тестовый запуск

### 6.1 Ручной запуск на порту 9989

```bash
cd /opt/proftest
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 9989
```

### 6.2 Проверка работоспособности

Откройте в браузере:
- `http://your-server-ip:9989` - должна отобразиться информация о сервисе
- `http://your-server-ip:9989/docs` - Swagger UI
- `http://your-server-ip:9989/health` - проверка здоровья

Проверка через curl:
```bash
curl http://localhost:9989/health
# Ответ: {"status":"ok","database":"connected"}
```

Если работает - остановите: `Ctrl+C`

---

## 🔄 Шаг 7: Настройка автозапуска (systemd)

### 7.1 Создание systemd service файла

```bash
sudo nano /etc/systemd/system/proftest.service
```

Вставьте следующую конфигурацию:

```ini
[Unit]
Description=University Career Guidance System (ProfTest)
After=network.target mongod.service
Wants=mongod.service

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/proftest
Environment="PATH=/opt/proftest/venv/bin"
ExecStart=/opt/proftest/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 9989 --workers 4

# Автоматический перезапуск при сбое
Restart=always
RestartSec=10

# Логирование
StandardOutput=journal
StandardError=journal
SyslogIdentifier=proftest

# Ограничения безопасности
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

**Примечания:**
- `--workers 4` - количество worker процессов (настройте по CPU вашего сервера)
- `User=www-data` - замените на вашего пользователя, если нужно

Сохраните: `Ctrl+O`, `Enter`, `Ctrl+X`

### 7.2 Настройка прав доступа

```bash
# Создать пользователя www-data, если его нет
sudo useradd -r -s /bin/false www-data || true

# Установить владельца проекта
sudo chown -R www-data:www-data /opt/proftest
```

### 7.3 Перезагрузка systemd и запуск сервиса

```bash
# Перезагрузить конфигурацию systemd
sudo systemctl daemon-reload

# Включить автозапуск при загрузке системы
sudo systemctl enable proftest

# Запустить сервис
sudo systemctl start proftest

# Проверить статус
sudo systemctl status proftest
```

Вы должны увидеть:
```
● proftest.service - University Career Guidance System (ProfTest)
   Loaded: loaded (/etc/systemd/system/proftest.service; enabled)
   Active: active (running) since ...
```

### 7.4 Проверка логов

```bash
# Просмотр логов в реальном времени
sudo journalctl -u proftest -f

# Последние 100 строк логов
sudo journalctl -u proftest -n 100

# Логи за сегодня
sudo journalctl -u proftest --since today
```

---

## 🔥 Шаг 8: Настройка Firewall

### 8.1 Открытие порта 9989

```bash
# UFW (Ubuntu/Debian)
sudo ufw allow 9989/tcp
sudo ufw status

# firewalld (CentOS/RHEL)
sudo firewall-cmd --permanent --add-port=9989/tcp
sudo firewall-cmd --reload
```

### 8.2 Проверка доступности

С другого компьютера:
```bash
curl http://your-server-ip:9989/health
```

---

## 🌐 Шаг 9: Настройка Nginx Reverse Proxy (опционально)

Если хотите использовать Nginx для SSL и доменное имя:

### 9.1 Создание Nginx конфигурации

```bash
sudo nano /etc/nginx/sites-available/proftest
```

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:9989;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }

    # Увеличение таймаутов
    proxy_connect_timeout 600;
    proxy_send_timeout 600;
    proxy_read_timeout 600;
    send_timeout 600;
}
```

### 9.2 Активация конфигурации

```bash
sudo ln -s /etc/nginx/sites-available/proftest /etc/nginx/sites-enabled/
sudo nginx -t  # Проверка конфигурации
sudo systemctl restart nginx
```

### 9.3 Настройка SSL с Certbot (HTTPS)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

---

## 📊 Управление сервисом

### Основные команды

```bash
# Запуск
sudo systemctl start proftest

# Остановка
sudo systemctl stop proftest

# Перезапуск
sudo systemctl restart proftest

# Статус
sudo systemctl status proftest

# Просмотр логов
sudo journalctl -u proftest -f

# Отключить автозапуск
sudo systemctl disable proftest

# Включить автозапуск
sudo systemctl enable proftest
```

### После изменения кода

```bash
cd /opt/proftest
source venv/bin/activate

# Обновить зависимости (если изменились)
pip install -r requirements.txt

# Перезапустить сервис
sudo systemctl restart proftest

# Проверить статус
sudo systemctl status proftest
```

### После изменения .env файла

```bash
sudo systemctl restart proftest
```

---

## 🔍 Мониторинг и Логирование

### Проверка работоспособности

```bash
# Health check
curl http://localhost:9989/health

# Проверка БД
curl http://localhost:9989/health/db
```

### Настройка ротации логов

```bash
sudo nano /etc/logrotate.d/proftest
```

```
/var/log/proftest/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        systemctl reload proftest > /dev/null 2>&1 || true
    endscript
}
```

---

## 🛡️ Безопасность

### Checklist безопасности

- ✅ Изменен `SECRET_KEY` в `.env`
- ✅ Изменен `ADMIN_PASSWORD` в `.env`
- ✅ Права на `.env` установлены: `chmod 600`
- ✅ Firewall настроен (только нужные порты открыты)
- ✅ MongoDB защищена (не открыта наружу или использует аутентификацию)
- ✅ CORS настроен правильно (только доверенные домены)
- ✅ DEBUG=False в продакшене
- ✅ SSL сертификат установлен (если используется Nginx)

### Настройка MongoDB аутентификации (рекомендуется)

```bash
mongosh
> use admin
> db.createUser({
    user: "proftest_admin",
    pwd: "сложный_пароль",
    roles: [{role: "readWrite", db: "proftest_db"}]
  })
> exit
```

Обновите `.env`:
```
MONGODB_URL=mongodb://proftest_admin:сложный_пароль@localhost:27017/proftest_db?authSource=admin
```

---

## 🔧 Решение проблем

### Сервис не запускается

```bash
# Проверка логов
sudo journalctl -u proftest -n 50 --no-pager

# Проверка портов
sudo netstat -tulpn | grep 9989

# Ручной запуск для отладки
cd /opt/proftest
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 9989
```

### Ошибка подключения к MongoDB

```bash
# Проверка статуса MongoDB
sudo systemctl status mongod

# Проверка подключения
mongosh --eval "db.adminCommand('ping')"

# Проверка .env файла
cat /opt/proftest/.env | grep MONGODB
```

### Порт 9989 уже занят

```bash
# Найти процесс, использующий порт
sudo lsof -i :9989

# Убить процесс
sudo kill -9 PID
```

### Ошибка прав доступа

```bash
# Установить правильные права
sudo chown -R www-data:www-data /opt/proftest
sudo chmod -R 755 /opt/proftest
sudo chmod 600 /opt/proftest/.env
```

---

## 📈 Производительность

### Настройка количества workers

В `/etc/systemd/system/proftest.service`:

```ini
# Формула: (2 × CPU cores) + 1
# Для 2 cores: --workers 5
# Для 4 cores: --workers 9
ExecStart=/opt/proftest/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 9989 --workers 4
```

После изменений:
```bash
sudo systemctl daemon-reload
sudo systemctl restart proftest
```

---

## 📝 Бэкапы

### Бэкап MongoDB

```bash
# Создание бэкапа
mongodump --db proftest_db --out /backup/mongodb/$(date +%Y%m%d)

# Восстановление
mongorestore --db proftest_db /backup/mongodb/20240218/proftest_db
```

### Автоматический бэкап (cron)

```bash
crontab -e
```

Добавить:
```bash
# Бэкап MongoDB каждый день в 2 AM
0 2 * * * mongodump --db proftest_db --out /backup/mongodb/$(date +\%Y\%m\%d) && find /backup/mongodb -type d -mtime +30 -exec rm -rf {} \;
```

---

## ✅ Проверка успешного развертывания

Чек-лист:

1. ✅ `curl http://localhost:9989` - работает
2. ✅ `curl http://localhost:9989/health` - возвращает `{"status":"ok"}`
3. ✅ `curl http://localhost:9989/docs` - открывается Swagger UI
4. ✅ `sudo systemctl status proftest` - статус `active (running)`
5. ✅ `sudo systemctl is-enabled proftest` - возвращает `enabled`
6. ✅ MongoDB подключена (проверка через `/health/db`)
7. ✅ После перезагрузки сервера приложение запускается автоматически

---

## 📞 Поддержка

Если возникли проблемы:

1. Проверьте логи: `sudo journalctl -u proftest -n 100`
2. Проверьте статус: `sudo systemctl status proftest`
3. Проверьте права доступа: `ls -la /opt/proftest`
4. Проверьте .env файл: `cat /opt/proftest/.env`

---

**🎉 Готово! Ваше приложение запущено на порту 9989 с автозапуском!**

Доступ к API:
- `http://your-server-ip:9989/docs` - Swagger UI
- `http://your-server-ip:9989/api/v1/` - API endpoints
