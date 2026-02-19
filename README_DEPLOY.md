# 📦 Скрипт автоматического развертывания

Автоматизированное развертывание University Career Guidance System на Linux сервер с автозапуском на порту **9989**.

## 🎯 Что делает скрипт `deploy.sh`

✅ Проверяет наличие Python 3.11+
✅ Проверяет/устанавливает MongoDB
✅ Создает директорию `/opt/proftest`
✅ Копирует файлы приложения
✅ Создает виртуальное окружение Python
✅ Устанавливает зависимости
✅ Генерирует `.env` файл с безопасными ключами
✅ Инициализирует базу данных
✅ Создает systemd service для автозапуска
✅ Запускает приложение на порту 9989
✅ Настраивает firewall
✅ Выполняет тесты работоспособности

---

## 🚀 Быстрый старт

### 1. Перенос на сервер

**С Windows машины:**

```powershell
# PowerShell
scp -r D:\prof-test\* user@your-server-ip:/home/user/proftest/
```

**С Linux/Mac:**

```bash
rsync -avz --exclude='.venv' --exclude='__pycache__' \
  /path/to/prof-test/ user@your-server-ip:/home/user/proftest/
```

### 2. Запуск скрипта на сервере

```bash
ssh user@your-server-ip

cd /home/user/proftest
chmod +x deploy.sh
./deploy.sh
```

### 3. Следуйте инструкциям

Скрипт задаст вопросы:
- Использовать MongoDB Atlas или локальную?
- Имя администратора (по умолчанию: administrator)
- Пароль администратора
- Инициализировать базу данных?

### 4. Готово!

После завершения приложение будет доступно:
- `http://your-server-ip:9989` - API
- `http://your-server-ip:9989/docs` - Swagger UI
- `http://your-server-ip:9989/redoc` - ReDoc

---

## 📋 Требования

**Операционная система:**
- Ubuntu 20.04+ (LTS)
- Debian 11+
- CentOS 8+ / RHEL 8+

**Ресурсы сервера:**
- 1 CPU core (рекомендуется 2+)
- 1 GB RAM (рекомендуется 2 GB+)
- 10 GB свободного места на диске
- Подключение к интернету

**Права доступа:**
- Обычный пользователь с sudo доступом
- **НЕ запускайте от root!**

---

## 🔧 Параметры скрипта

### Настройки по умолчанию

Можно изменить в начале скрипта `deploy.sh`:

```bash
APP_DIR="/opt/proftest"          # Директория установки
APP_PORT=9989                     # Порт приложения
SERVICE_NAME="proftest"           # Имя systemd service
PYTHON_VERSION="python3.11"       # Версия Python
```

### Изменение порта

Отредактируйте `deploy.sh`:

```bash
nano deploy.sh

# Найдите и измените:
APP_PORT=9989  # Замените на нужный порт
```

---

## 📝 Интерактивные вопросы

Во время выполнения скрипт задаст следующие вопросы:

### 1. MongoDB

```
Используете MongoDB Atlas (облачная БД)? [y/N]:
```

- **y** - будет запрошен connection string для Atlas
- **N** - будет использована/установлена локальная MongoDB

### 2. Копирование файлов

```
Копировать файлы из текущей директории в /opt/proftest? [Y/n]:
```

- **Y** - скопировать файлы из текущей директории
- **n** - пропустить (файлы уже на месте)

### 3. Перезапись .env

Если `.env` уже существует:

```
Файл .env уже существует. Перезаписать? [y/N]:
```

- **y** - создать новый .env файл
- **N** - использовать существующий

### 4. Учетные данные

```
Введите имя администратора [administrator]:
Введите пароль администратора:
```

### 5. Инициализация БД

```
Запустить инициализацию БД (заполнение данными)? [Y/n]:
```

- **Y** - заполнить БД факультетами, вопросами и весами
- **n** - пропустить (БД уже заполнена)

---

## 🎯 Сценарии использования

### Сценарий 1: Первое развертывание на новом сервере

```bash
# 1. Перенести файлы
scp -r * user@new-server:/tmp/proftest/

# 2. На сервере
ssh user@new-server
cd /tmp/proftest
./deploy.sh

# Ответить:
# - MongoDB Atlas? → N (установить локальную)
# - Копировать файлы? → Y
# - Имя админа → administrator
# - Пароль → (ваш пароль)
# - Инициализировать БД? → Y
```

### Сценарий 2: Обновление уже работающего приложения

```bash
# 1. Остановить сервис
sudo systemctl stop proftest

# 2. Обновить код
cd /opt/proftest
git pull
# или rsync новых файлов

# 3. Обновить зависимости
source venv/bin/activate
pip install -r requirements.txt

# 4. Запустить
sudo systemctl start proftest
```

### Сценарий 3: Развертывание с MongoDB Atlas

```bash
./deploy.sh

# Ответить:
# - MongoDB Atlas? → y
# - Connection string → mongodb+srv://user:pass@cluster.mongodb.net/...
# - Копировать файлы? → Y
# - Инициализировать БД? → Y
```

### Сценарий 4: Переустановка

```bash
# Удалить старую установку
sudo systemctl stop proftest
sudo systemctl disable proftest
sudo rm /etc/systemd/system/proftest.service
sudo rm -rf /opt/proftest

# Запустить скрипт заново
./deploy.sh
```

---

## 🐛 Решение проблем

### Проблема: Python 3.11 не найден

**Ubuntu/Debian:**

```bash
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update
sudo apt install python3.11 python3.11-venv
```

**CentOS/RHEL:**

```bash
sudo yum install python3.11
```

### Проблема: MongoDB не устанавливается

**Решение 1:** Используйте MongoDB Atlas (облачная БД)

**Решение 2:** Установите вручную:

```bash
# Следуйте официальной документации MongoDB:
# https://www.mongodb.com/docs/manual/installation/
```

### Проблема: Порт 9989 уже занят

```bash
# Найти процесс
sudo lsof -i :9989

# Убить процесс
sudo kill -9 PID

# Или изменить порт в deploy.sh
nano deploy.sh
# APP_PORT=9990  # Изменить на свободный порт
```

### Проблема: Нет прав sudo

**Решение:** Запустите скрипт от имени пользователя, который имеет sudo доступ:

```bash
# Добавить пользователя в группу sudo
sudo usermod -aG sudo username

# Перелогиниться
exit
ssh user@server
```

### Проблема: Скрипт завершился с ошибкой

```bash
# Просмотреть логи
sudo journalctl -u proftest -n 50

# Запустить приложение вручную для отладки
cd /opt/proftest
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 9989
```

---

## 📊 После развертывания

### Проверка работоспособности

```bash
# Health check
curl http://localhost:9989/health
# Ожидается: {"status":"ok"}

# Информация о сервисе
curl http://localhost:9989
# Ожидается: JSON с информацией о сервисе

# Swagger UI (откройте в браузере)
http://your-server-ip:9989/docs
```

### Управление сервисом

```bash
# Статус
sudo systemctl status proftest

# Перезапуск
sudo systemctl restart proftest

# Логи в реальном времени
sudo journalctl -u proftest -f

# Остановка
sudo systemctl stop proftest
```

### Тестирование API

```bash
# Логин (получить JWT token)
curl -X POST "http://localhost:9989/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"administrator","password":"ваш-пароль"}'

# Получить список факультетов
curl http://localhost:9989/api/v1/faculties/

# Начать тест
curl -X POST "http://localhost:9989/api/v1/test/start" \
  -H "Content-Type: application/json" \
  -d '{"course":2,"gender":"male","full_name":"Test User"}'
```

---

## 🔐 Безопасность

### Важно после развертывания!

1. **Изменить SECRET_KEY** (скрипт генерирует автоматически)
2. **Изменить ADMIN_PASSWORD** (или задать во время установки)
3. **Настроить CORS** в `.env`:
   ```bash
   CORS_ORIGINS=["https://your-frontend-domain.com"]
   ```
4. **Установить DEBUG=False** в `.env`
5. **Настроить SSL** (см. nginx.conf.example)
6. **Настроить firewall** для других портов:
   ```bash
   sudo ufw default deny incoming
   sudo ufw allow ssh
   sudo ufw allow 9989/tcp
   sudo ufw enable
   ```

---

## 📖 Дополнительная документация

- `DEPLOYMENT_LINUX.md` - подробная пошаговая инструкция
- `QUICK_DEPLOY.md` - краткая шпаргалка команд
- `nginx.conf.example` - пример конфигурации Nginx
- `CLAUDE.md` - общая документация проекта

---

## 🎓 Примеры

### Полный пример развертывания

```bash
# На локальной машине (Windows)
cd D:\prof-test
scp -r * user@192.168.1.100:/home/user/app/

# На сервере
ssh user@192.168.1.100

cd /home/user/app
chmod +x deploy.sh
./deploy.sh

# Следуйте инструкциям...

# После успешного развертывания
curl http://192.168.1.100:9989/health

# Открыть в браузере
http://192.168.1.100:9989/docs
```

---

## ❓ FAQ

**Q: Можно ли изменить порт после установки?**

A: Да, отредактируйте `/etc/systemd/system/proftest.service`:
```bash
sudo nano /etc/systemd/system/proftest.service
# Измените --port 9989 на нужный
sudo systemctl daemon-reload
sudo systemctl restart proftest
```

**Q: Как добавить SSL/HTTPS?**

A: Используйте Nginx как reverse proxy (см. `nginx.conf.example`):
```bash
sudo apt install nginx certbot python3-certbot-nginx
# Настроить Nginx
sudo certbot --nginx -d your-domain.com
```

**Q: Можно ли запустить несколько экземпляров?**

A: Да, измените `APP_PORT` и `SERVICE_NAME` в скрипте:
```bash
APP_PORT=9990
SERVICE_NAME="proftest2"
```

**Q: Как обновить приложение без переустановки?**

A: См. "Сценарий 2: Обновление" выше.

---

**💡 Совет:** После успешного развертывания сохраните параметры `.env` в безопасном месте!
