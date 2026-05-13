# Dockerfile-airflow
FROM apache/airflow:2.9.3

# ========================
# Switch to airflow user first
# ========================
USER airflow

# ========================
# Install dbt packages
# ========================
RUN pip install --no-cache-dir dbt-core dbt-snowflake


#cài trong airflow vì cần chạy dbt trong container airflow để kết nối với 
#snowflake và thực thi các lệnh dbt. Nếu cài dbt ở ngoài container, 
#sẽ không thể sử dụng dbt trong airflow để chạy các tác vụ liên quan đến snowflake.