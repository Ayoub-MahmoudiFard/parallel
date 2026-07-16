# استفاده از نسخه سبک پایتون
FROM python:3.11-slim

# تعیین دایرکتوری کاری در کانتینر
WORKDIR /code

# کپی کردن فایل نیازمندی‌ها و نصب آن‌ها
COPY ./app/requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# کپی کردن کل محتویات پوشه app به کانتینر
COPY ./app /code/app

# دستور اجرای برنامه (با فرض اینکه FastAPI است)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "80"]
