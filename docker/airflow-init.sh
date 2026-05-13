#!/bin/bash
set -e

# Khởi tạo database schema
airflow db migrate

# Tạo user admin từ environment variable nếu có, nếu không sẽ báo lỗi
if [ -z "$AIRFLOW_ADMIN_USER" ] || [ -z "$AIRFLOW_ADMIN_PASSWORD" ]; then
    echo "WARNING: AIRFLOW_ADMIN_USER hoặc AIRFLOW_ADMIN_PASSWORD chưa được set"
    echo "Vui lòng chạy sau: docker compose exec airflow-webserver airflow users create --username admin --password yourpass --firstname Admin --lastname User --role Admin --email admin@example.com"
else
    airflow users create \
        --username "$AIRFLOW_ADMIN_USER" \
        --password "$AIRFLOW_ADMIN_PASSWORD" \
        --firstname Admin \
        --lastname User \
        --role Admin \
        --email admin@example.com || true
fi
