#!/bin/bash

# --- НАСТРОЙКИ ---
# ВАЖНО: Замените этот путь на фактический путь к корневой папке вашего Django-проекта (где лежит manage.py)
PROJECT_DIR="/home/roman/Рабочий стол/python/bot/bot_django/bot_project"
VENV_PATH="$PROJECT_DIR/../venv/bin/activate"

# Проверяем, существует ли папка проекта
if [ ! -d "$PROJECT_DIR" ]; then
    echo "Ошибка: Директория проекта не найдена: $PROJECT_DIR"
    exit 1
fi

# 1. АКТИВАЦИЯ ВИРТУАЛЬНОГО ОКРУЖЕНИЯ
if [ -f "$VENV_PATH" ]; then
    echo "Активация виртуального окружения..."
    # Используем source для активации в текущей оболочке
    source "$VENV_PATH"
else
    echo "Внимание: Виртуальное окружение не найдено по пути $VENV_PATH. Запуск без него."
fi

# Проверяем, существует ли папка проекта
if [ ! -d "$PROJECT_DIR" ]; then
    echo "Ошибка: Директория проекта не найдена: $PROJECT_DIR"
    exit 1
fi

cd "$PROJECT_DIR"

echo "========================================"
echo "      ЗАПУСК ПРОЦЕССОВ (Django + Bot)   "
echo "========================================"

# --- ЗАПУСК ---

# 1. Запуск Django Web-сервера в фоновом режиме (порт 8000)
echo "Запуск Django runserver..."
python manage.py runserver 0.0.0.0:8000 &
SERVER_PID=$! # Сохраняем ID процесса сервера

# 2. Запуск Telegram Bot в фоновом режиме
echo "Запуск Telegram Bot runbot..."
python manage.py runbot &
BOT_PID=$! # Сохраняем ID процесса бота

echo "Оба процесса запущены. Нажмите Ctrl+C, чтобы остановить оба."
echo "========================================"

# --- ОБРАБОТЧИК ЗАВЕРШЕНИЯ ---
# Функция, которая будет вызвана при получении сигнала прерывания (Ctrl+C)
cleanup() {
    echo -e "\nПолучен сигнал прерывания (Ctrl+C). Останавливаем процессы..."

    # Убиваем процесс сервера
    if kill -0 "$SERVER_PID" 2>/dev/null; then
        kill "$SERVER_PID"
        echo "Django Web-сервер (PID $SERVER_PID) остановлен."
    fi

    # Убиваем процесс бота
    if kill -0 "$BOT_PID" 2>/dev/null; then
        kill "$BOT_PID"
        echo "Telegram Bot (PID $BOT_PID) остановлен."
    fi

    # Деактивация виртуального окружения (если активировано)
    if [ -n "$VIRTUAL_ENV" ]; then
        deactivate
        echo "Виртуальное окружение деактивировано."
    fi

    exit 0
}

# Связываем функцию cleanup с сигналом прерывания (INT)
trap cleanup INT

# Ожидаем завершения одного из фоновых процессов
wait -n

# Если один из процессов упал, вызовем очистку для завершения второго.
cleanup
