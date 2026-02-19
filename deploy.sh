#!/bin/bash

###############################################################################
# Скрипт автоматического развертывания University Career Guidance System
# на Linux сервер с автозапуском на порту 9989
###############################################################################

set -e  # Остановка при ошибке

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Конфигурация
APP_DIR="/opt/proftest"
APP_PORT=9989
SERVICE_NAME="proftest"
PYTHON_VERSION="python3.11"

echo -e "${GREEN}╔═══════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  University Career Guidance System - Deployment Script   ║${NC}"
echo -e "${GREEN}║  Автоматическое развертывание на порту $APP_PORT               ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════════════════════╝${NC}"
echo ""

###############################################################################
# Функция: Проверка root прав
###############################################################################
check_root() {
    if [ "$EUID" -eq 0 ]; then
        echo -e "${RED}❌ Не запускайте этот скрипт от root!${NC}"
        echo -e "${YELLOW}Используйте: ./deploy.sh${NC}"
        echo -e "${YELLOW}Скрипт сам запросит sudo когда нужно${NC}"
        exit 1
    fi
}

###############################################################################
# Функция: Проверка Python версии
###############################################################################
check_python() {
    echo -e "${YELLOW}🔍 Проверка Python...${NC}"
    if ! command -v $PYTHON_VERSION &> /dev/null; then
        echo -e "${RED}❌ Python 3.11+ не найден!${NC}"
        echo -e "${YELLOW}Установите: sudo apt install python3.11 python3.11-venv${NC}"
        exit 1
    fi
    echo -e "${GREEN}✅ Python установлен${NC}"
}

###############################################################################
# Функция: Проверка MongoDB
###############################################################################
check_mongodb() {
    echo -e "${YELLOW}🔍 Проверка MongoDB...${NC}"

    read -p "Используете MongoDB Atlas (облачная БД)? [y/N]: " use_atlas
    if [[ $use_atlas =~ ^[Yy]$ ]]; then
        echo -e "${GREEN}✅ Будет использоваться MongoDB Atlas${NC}"
        read -p "Введите MongoDB Atlas connection string: " MONGODB_URL
        return
    fi

    if ! command -v mongod &> /dev/null; then
        echo -e "${YELLOW}⚠️  MongoDB не установлена локально${NC}"
        read -p "Установить MongoDB сейчас? [y/N]: " install_mongo
        if [[ $install_mongo =~ ^[Yy]$ ]]; then
            install_mongodb
        else
            echo -e "${RED}❌ MongoDB требуется для работы приложения${NC}"
            exit 1
        fi
    else
        echo -e "${GREEN}✅ MongoDB установлена${NC}"
        sudo systemctl start mongod || true
        sudo systemctl enable mongod || true
    fi
}

###############################################################################
# Функция: Установка MongoDB
###############################################################################
install_mongodb() {
    echo -e "${YELLOW}📦 Установка MongoDB...${NC}"

    # Определение дистрибутива
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        OS=$ID
    fi

    if [[ "$OS" == "ubuntu" ]] || [[ "$OS" == "debian" ]]; then
        curl -fsSL https://www.mongodb.org/static/pgp/server-7.0.asc | \
            sudo gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor

        echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | \
            sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list

        sudo apt update
        sudo apt install -y mongodb-org
        sudo systemctl start mongod
        sudo systemctl enable mongod
        echo -e "${GREEN}✅ MongoDB установлена${NC}"
    else
        echo -e "${RED}❌ Автоустановка поддерживается только для Ubuntu/Debian${NC}"
        echo -e "${YELLOW}Установите MongoDB вручную или используйте MongoDB Atlas${NC}"
        exit 1
    fi
}

###############################################################################
# Функция: Создание директории приложения
###############################################################################
setup_directory() {
    echo -e "${YELLOW}📁 Настройка директории приложения...${NC}"

    if [ ! -d "$APP_DIR" ]; then
        sudo mkdir -p $APP_DIR
        sudo chown $USER:$USER $APP_DIR
        echo -e "${GREEN}✅ Директория создана: $APP_DIR${NC}"
    else
        echo -e "${GREEN}✅ Директория уже существует: $APP_DIR${NC}"
    fi
}

###############################################################################
# Функция: Копирование файлов
###############################################################################
copy_files() {
    echo -e "${YELLOW}📋 Копирование файлов приложения...${NC}"

    CURRENT_DIR=$(pwd)

    if [ "$CURRENT_DIR" == "$APP_DIR" ]; then
        echo -e "${GREEN}✅ Уже в директории приложения${NC}"
        return
    fi

    echo "Текущая директория: $CURRENT_DIR"
    read -p "Копировать файлы из текущей директории в $APP_DIR? [Y/n]: " copy_confirm

    if [[ ! $copy_confirm =~ ^[Nn]$ ]]; then
        rsync -av --exclude='venv' --exclude='.venv' --exclude='__pycache__' \
            --exclude='.git' --exclude='.idea' "$CURRENT_DIR/" "$APP_DIR/"
        echo -e "${GREEN}✅ Файлы скопированы${NC}"
    fi
}

###############################################################################
# Функция: Создание виртуального окружения
###############################################################################
setup_venv() {
    echo -e "${YELLOW}🐍 Настройка Python окружения...${NC}"

    cd $APP_DIR

    if [ ! -d "venv" ]; then
        $PYTHON_VERSION -m venv venv
        echo -e "${GREEN}✅ Виртуальное окружение создано${NC}"
    fi

    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    echo -e "${GREEN}✅ Зависимости установлены${NC}"
}

###############################################################################
# Функция: Настройка .env файла
###############################################################################
setup_env() {
    echo -e "${YELLOW}⚙️  Настройка конфигурации (.env)...${NC}"

    cd $APP_DIR

    if [ -f ".env" ]; then
        echo -e "${YELLOW}⚠️  Файл .env уже существует${NC}"
        read -p "Перезаписать? [y/N]: " overwrite
        if [[ ! $overwrite =~ ^[Yy]$ ]]; then
            echo -e "${YELLOW}Пропускаем настройку .env${NC}"
            return
        fi
    fi

    # Генерация SECRET_KEY
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")

    # Запрос данных администратора
    read -p "Введите имя администратора [administrator]: " ADMIN_USER
    ADMIN_USER=${ADMIN_USER:-administrator}

    read -sp "Введите пароль администратора: " ADMIN_PASS
    echo ""

    if [ -z "$ADMIN_PASS" ]; then
        ADMIN_PASS="Polito!@#\$2024"
        echo -e "${YELLOW}⚠️  Используется пароль по умолчанию. Измените его!${NC}"
    fi

    # MongoDB URL
    if [ -z "$MONGODB_URL" ]; then
        MONGODB_URL="mongodb://localhost:27017"
    fi

    # Создание .env
    cat > .env <<EOF
# Основные настройки
PROJECT_NAME="University Career Guidance System"
VERSION="1.0.0"
API_V1_STR="/api/v1"

# MongoDB база данных
MONGODB_URL=$MONGODB_URL
MONGODB_DB_NAME=proftest_db

# CORS
CORS_ORIGINS=["http://localhost:3000","http://localhost:$APP_PORT"]

# Режим production
DEBUG=False

# JWT Аутентификация
SECRET_KEY=$SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Учетные данные администратора
ADMIN_USERNAME=$ADMIN_USER
ADMIN_PASSWORD=$ADMIN_PASS
EOF

    chmod 600 .env
    echo -e "${GREEN}✅ Файл .env создан и защищен${NC}"
}

###############################################################################
# Функция: Инициализация базы данных
###############################################################################
init_database() {
    echo -e "${YELLOW}💾 Инициализация базы данных...${NC}"

    cd $APP_DIR
    source venv/bin/activate

    read -p "Запустить инициализацию БД (заполнение данными)? [Y/n]: " init_db
    if [[ ! $init_db =~ ^[Nn]$ ]]; then
        python -m scripts.init_db
        echo -e "${GREEN}✅ База данных инициализирована${NC}"
    fi
}

###############################################################################
# Функция: Создание systemd service
###############################################################################
create_service() {
    echo -e "${YELLOW}🔄 Создание systemd service...${NC}"

    # Определение количества workers
    WORKERS=$(( $(nproc) + 1 ))

    sudo tee /etc/systemd/system/${SERVICE_NAME}.service > /dev/null <<EOF
[Unit]
Description=University Career Guidance System (ProfTest)
After=network.target mongod.service
Wants=mongod.service

[Service]
Type=simple
User=$USER
Group=$USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin"
ExecStart=$APP_DIR/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port $APP_PORT --workers $WORKERS

# Автоматический перезапуск при сбое
Restart=always
RestartSec=10

# Логирование
StandardOutput=journal
StandardError=journal
SyslogIdentifier=$SERVICE_NAME

# Ограничения безопасности
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF

    echo -e "${GREEN}✅ Systemd service создан${NC}"
}

###############################################################################
# Функция: Запуск сервиса
###############################################################################
start_service() {
    echo -e "${YELLOW}🚀 Запуск сервиса...${NC}"

    sudo systemctl daemon-reload
    sudo systemctl enable $SERVICE_NAME
    sudo systemctl start $SERVICE_NAME

    sleep 3

    if sudo systemctl is-active --quiet $SERVICE_NAME; then
        echo -e "${GREEN}✅ Сервис запущен успешно!${NC}"
    else
        echo -e "${RED}❌ Ошибка запуска сервиса${NC}"
        echo -e "${YELLOW}Логи:${NC}"
        sudo journalctl -u $SERVICE_NAME -n 20 --no-pager
        exit 1
    fi
}

###############################################################################
# Функция: Настройка firewall
###############################################################################
setup_firewall() {
    echo -e "${YELLOW}🔥 Настройка firewall...${NC}"

    if command -v ufw &> /dev/null; then
        sudo ufw allow $APP_PORT/tcp
        echo -e "${GREEN}✅ Порт $APP_PORT открыт (UFW)${NC}"
    elif command -v firewall-cmd &> /dev/null; then
        sudo firewall-cmd --permanent --add-port=$APP_PORT/tcp
        sudo firewall-cmd --reload
        echo -e "${GREEN}✅ Порт $APP_PORT открыт (firewalld)${NC}"
    else
        echo -e "${YELLOW}⚠️  Firewall не обнаружен. Настройте вручную.${NC}"
    fi
}

###############################################################################
# Функция: Проверка работоспособности
###############################################################################
test_application() {
    echo -e "${YELLOW}🧪 Проверка работоспособности...${NC}"

    sleep 2

    # Проверка health endpoint
    if curl -s http://localhost:$APP_PORT/health | grep -q "ok"; then
        echo -e "${GREEN}✅ Health check пройден${NC}"
    else
        echo -e "${RED}❌ Health check не пройден${NC}"
        return 1
    fi

    # Получение IP адреса сервера
    SERVER_IP=$(hostname -I | awk '{print $1}')

    echo ""
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║           🎉 РАЗВЕРТЫВАНИЕ ЗАВЕРШЕНО УСПЕШНО! 🎉          ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${GREEN}📍 Приложение доступно по адресам:${NC}"
    echo -e "   ${YELLOW}Локально:${NC}       http://localhost:$APP_PORT"
    echo -e "   ${YELLOW}Внешний IP:${NC}     http://$SERVER_IP:$APP_PORT"
    echo ""
    echo -e "${GREEN}📚 Документация API:${NC}"
    echo -e "   ${YELLOW}Swagger UI:${NC}     http://$SERVER_IP:$APP_PORT/docs"
    echo -e "   ${YELLOW}ReDoc:${NC}          http://$SERVER_IP:$APP_PORT/redoc"
    echo ""
    echo -e "${GREEN}🔐 Учетные данные администратора:${NC}"
    echo -e "   ${YELLOW}Имя:${NC}            $ADMIN_USER"
    echo -e "   ${YELLOW}Пароль:${NC}         (смотрите в $APP_DIR/.env)"
    echo ""
    echo -e "${GREEN}📊 Управление сервисом:${NC}"
    echo -e "   ${YELLOW}Статус:${NC}         sudo systemctl status $SERVICE_NAME"
    echo -e "   ${YELLOW}Перезапуск:${NC}     sudo systemctl restart $SERVICE_NAME"
    echo -e "   ${YELLOW}Логи:${NC}           sudo journalctl -u $SERVICE_NAME -f"
    echo -e "   ${YELLOW}Остановка:${NC}      sudo systemctl stop $SERVICE_NAME"
    echo ""
    echo -e "${GREEN}📖 Полная документация: $APP_DIR/DEPLOYMENT_LINUX.md${NC}"
    echo ""
}

###############################################################################
# ГЛАВНАЯ ФУНКЦИЯ
###############################################################################
main() {
    check_root
    check_python
    check_mongodb
    setup_directory
    copy_files
    setup_venv
    setup_env
    init_database
    create_service
    start_service
    setup_firewall
    test_application
}

# Запуск
main
