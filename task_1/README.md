## Установка зависимостей

Если виртуальное окружение еще не создано:

```bash
python -m venv venv
```

Активируйте его:

**Windows:**
```powershell
venv\Scripts\Activate.ps1
```

Или

```cmd
venv\Scripts\activate.bat
```

**Linux / macOS:**
```bash
source venv/bin/activate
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
python3.13 main.py
```