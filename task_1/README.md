## Установка зависимостей

Если виртуальное окружение еще не создано:

```powershell
python3.13 -m venv venv
```

Активация окружения:

```powershell
venv\bin\activate
```

Установка зависимостей:

```powershell
pip install -r requirements.txt
```

## Настройка подключения к БД

В проекте используется файл `.env`.

1. Скопируйте `.env.example` в `.env`
2. Укажите свои параметры подключения


## Запуск проекта

Запуск выполняется без аргументов:

```powershell
python main.py
```