# Hướng dẫn bảo mật mật khẩu và user

## Vấn đề
Nếu công khai `.env` trong repo, toàn bộ credentials (username, password) sẽ bị lộ.

## Giải pháp

### 1. Thêm `.env` vào `.gitignore`
Đã hoàn thành ✅

### 2. Tạo `.env.example` để người dùng copy
Đã hoàn thành ✅ - File này chứa placeholder thay vì password thực.

### 3. Hướng dẫn cho người dùng mới

**Lần đầu tiên clone project:**

```bash
# Clone repo
git clone your-repo
cd your-project

# Copy example .env và sửa password của bạn
cp .env.example .env

# Sửa .env - thay các giá trị placeholder:
# POSTGRES_PASSWORD=your_secure_password
# AIRFLOW_DB_PASSWORD=your_airflow_password
nano .env  # hoặc mở file trong editor
```

### 4. Khởi động lần đầu tiên

```bash
# Khởi tạo database schema + user admin (nếu AIRFLOW_ADMIN_USER/PASSWORD được set)
docker compose --profile init up airflow-init

# Khởi động các service khác
docker compose up -d
```

### 5. Tạo user admin manually (an toàn hơn)

Nếu không muốn set AIRFLOW_ADMIN_USER/PASSWORD trong .env:

```bash
docker compose exec airflow-webserver airflow users create \
  --username admin \
  --password your_secure_password \
  --firstname Admin \
  --lastname User \
  --role Admin \
  --email admin@example.com
```

### 6. Lần sau chỉ cần:

```bash
docker compose up -d
```

Dữ liệu sẽ được lưu trong Docker volume, user admin vẫn có.

## File bảo mật

✅ `.gitignore` - ngăn `.env` được upload
✅ `.env.example` - template cho người dùng
✅ `docker/airflow-init.sh` - script khởi tạo an toàn (không hardcode password)
✅ `docker/postgres/init-airflow.sh` - init database PostgreSQL

## Các biến môi trường quan trọng

```env
# Không công khai những biến này
POSTGRES_PASSWORD=your_real_password
AIRFLOW_DB_PASSWORD=your_real_password
MINIO_ROOT_PASSWORD=your_real_password

# Tùy chọn: set khi chạy lần đầu
AIRFLOW_ADMIN_USER=admin
AIRFLOW_ADMIN_PASSWORD=your_admin_password
```

## Production

Để production:
- Sử dụng Docker secrets hoặc AWS Secrets Manager
- Không bao giờ hardcode password
- Rotate credentials định kỳ
- Sử dụng `--env-file` để load từ file secured
