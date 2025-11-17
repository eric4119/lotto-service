FROM python:3.10-slim

WORKDIR /app

# 필요한 Linux 패키지
RUN apt-get update && apt-get install -y \
    libpq-dev gcc && \
    rm -rf /var/lib/apt/lists/*

# 파이썬 패키지 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 전체 프로젝트 복사
COPY . .

# Django static 파일
RUN python manage.py collectstatic --noinput || true

# gunicorn 실행
CMD ["gunicorn", "lotto_site.wsgi:application", "--bind", "0.0.0.0:8000"]
