# ⚡ Быстрое развертывание на Linux

Краткая инструкция для опытных пользователей.

## 🚀 Автоматическое развертывание (рекомендуется)

```bash
# 1. Перенести файлы на сервер
scp -r D:\prof-test/* user@server-ip:/opt/proftest/

# 2. На сервере запустить скрипт развертывания
cd /opt/proftest
chmod +x deploy.sh
./deploy.sh
```

Скрипт автоматически:
- ✅ Проверит Python и MongoDB
- ✅ Установит зависимости
- ✅ Создаст .env файл
- ✅ Инициализирует БД
- ✅ Настроит systemd service на порту 9989
- ✅ Запустит приложение с автозапуском

---

## 🔧 Ручное развертывание

### Шаг 1: Подготовка

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка зависимостей
sudo apt install -y python3.11 python3.11-venv python3-pip mongodb-org

# Запуск MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod
```

### Шаг 2: Настройка приложения

```bash
# Создание директории
sudo mkdir -p /opt/proftest
sudo chown $USER:$USER /opt/proftest
cd /opt/proftest

# Создание виртуального окружения
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Настройка .env
cp .env.example .env
nano .env  # Отредактировать: SECRET_KEY, ADMIN_PASSWORD, MONGODB_URL

# Инициализация БД
python -m scripts.init_db
```

### Шаг 3: Создание systemd service

```bash
sudo nano /etc/systemd/system/proftest.service
```

Вставить:

```ini
[Unit]
Description=University Career Guidance System
After=network.target mongod.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/proftest
Environment="PATH=/opt/proftest/venv/bin"
ExecStart=/opt/proftest/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 9989 --workers 4
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

Сохранить и запустить:

```bash
sudo systemctl daemon-reload
sudo systemctl enable proftest
sudo systemctl start proftest
```

### Шаг 4: Открыть порт

```bash
sudo ufw allow 9989/tcp
```

---

## 📊 Управление сервисом

```bash
# Статус
sudo systemctl status proftest

# Запуск
sudo systemctl start proftest

# Остановка
sudo systemctl stop proftest

# Перезапуск
sudo systemctl restart proftest

# Логи в реальном времени
sudo journalctl -u proftest -f

# Последние 100 строк логов
sudo journalctl -u proftest -n 100
```

---

## 🔍 Проверка работоспособности

```bash
# Health check
curl http://localhost:9989/health

# Проверка БД
curl http://localhost:9989/health/db

# Информация о сервисе
curl http://localhost:9989

# Swagger UI
curl http://localhost:9989/docs
```

---

## 🔄 Обновление приложения

```bash
cd /opt/proftest

# Остановить сервис
sudo systemctl stop proftest

# Обновить код (git или rsync)
git pull
# или
rsync -av user@dev-machine:/path/to/code/ /opt/proftest/

# Обновить зависимости
source venv/bin/activate
pip install -r requirements.txt

# Запустить сервис
sudo systemctl start proftest

# Проверить статус
sudo systemctl status proftest
```

---

## 🛡️ Безопасность (Обязательно!)

```bash
# 1. Изменить SECRET_KEY в .env
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
# Вставить результат в .env: SECRET_KEY=...

# 2. Изменить ADMIN_PASSWORD в .env
nano /opt/proftest/.env

# 3. Защитить .env файл
chmod 600 /opt/proftest/.env

# 4. Установить DEBUG=False в .env
```

---

## 🌐 Nginx Reverse Proxy (опционально)

```bash
sudo apt install -y nginx certbot python3-certbot-nginx

sudo nano /etc/nginx/sites-available/proftest
```

Конфигурация:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:9989;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Активация:

```bash
sudo ln -s /etc/nginx/sites-available/proftest /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# SSL сертификат
sudo certbot --nginx -d your-domain.com
```

---

## 🐛 Решение проблем

### Сервис не запускается

```bash
# Проверить логи
sudo journalctl -u proftest -n 50 --no-pager

# Запустить вручную для отладки
cd /opt/proftest
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 9989
```

### Порт занят

```bash
# Найти процесс
sudo lsof -i :9989

# Убить процесс
sudo kill -9 PID
```

### MongoDB не подключается

```bash
# Проверить статус
sudo systemctl status mongod

# Проверить подключение
mongosh --eval "db.adminCommand('ping')"
```

---

## 📝 Важные файлы

- `/opt/proftest/.env` - конфигурация
- `/etc/systemd/system/proftest.service` - systemd service
- `/opt/proftest/venv/` - виртуальное окружение
- Логи: `sudo journalctl -u proftest`

---

## ✅ Checklist успешного развертывания

- [ ] Python 3.11+ установлен
- [ ] MongoDB запущена
- [ ] .env файл настроен
- [ ] SECRET_KEY изменен
- [ ] ADMIN_PASSWORD изменен
- [ ] База данных инициализирована
- [ ] Systemd service создан и активен
- [ ] Порт 9989 открыт в firewall
- [ ] `curl http://localhost:9989/health` возвращает `{"status":"ok"}`
- [ ] Приложение доступно извне: `http://server-ip:9989`
- [ ] После перезагрузки сервера приложение запускается автоматически

---

📖 **Полная документация**: см. `DEPLOYMENT_LINUX.md`

🎉 **Приложение развернуто на порту 9989!**
