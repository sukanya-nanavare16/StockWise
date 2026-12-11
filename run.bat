@echo off
cd /d D:\FinalYearProjects\StockWise
call venv\Scripts\activate.bat
start http://127.0.0.1:8000/admin/
python manage.py runserver