import os
import json
import requests
from dotenv import load_dotenv

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()

# -----------------------------
# Build connector JSON in memory
# -----------------------------
connector_config = {
    "name": "postgres-connector",
    "config": {
        "connector.class": "io.debezium.connector.postgresql.PostgresConnector",
        "database.hostname": os.getenv("POSTGRES_HOST"),
        "database.port": os.getenv("POSTGRES_PORT"),
        "database.user": os.getenv("POSTGRES_USER"),
        "database.password": os.getenv("POSTGRES_PASSWORD"),
        "database.dbname": os.getenv("POSTGRES_DB"),
        "topic.prefix": "banking_server",
        "table.include.list": "public.customers,public.accounts,public.transactions",
        "plugin.name": "pgoutput",
        "slot.name": "banking_slot",
        "publication.autocreate.mode": "filtered",
        "tombstones.on.delete": "false",
        "decimal.handling.mode": "double",
        "snapshot.mode": "initial",
    },
}
#giải thích:
# - "name": Tên của connector, có thể đặt tùy ý nhưng nên có ý nghĩa.
# - "connector.class": Lớp Java của connector Debezium cho PostgreSQL.
# - "database.hostname", "database.port", "database.user", "database.password", "database.dbname": Thông tin kết nối đến cơ sở dữ liệu PostgreSQL, được lấy từ biến môi trường.
# - "topic.prefix": Tiền tố cho tên các topic Kafka mà connector sẽ tạo ra
# - "table.include.list": Danh sách các bảng trong PostgreSQL mà connector sẽ theo dõi, phân cách bằng dấu phẩy.
# - "plugin.name": Plugin PostgreSQL để sử dụng cho logical decoding (ở đây là "pgoutput").
# - "slot.name": Tên của replication slot mà connector sẽ sử dụng để theo dõi thay đổi.
# - "publication.autocreate.mode": Cách connector tự động tạo publication trong PostgreSQL (ở đây là "filtered" để chỉ bao gồm các bảng đã liệt kê).
# - "tombstones.on.delete": Cấu hình để không gửi tombstone messages khi có bản ghi bị xóa.
# - "decimal.handling.mode": Cách xử lý kiểu dữ liệu decimal, ở đây được cấu hình để chuyển đổi thành double trong Kafka để tránh các vấn đề về precision.

# -----------------------------
# Send request to Debezium Connect
# -----------------------------
url = "http://localhost:8083/connectors"
headers = {"Content-Type": "application/json"}
# Gửi yêu cầu POST để tạo connector mới với cấu hình đã định nghĩa ở trên.


response = requests.post(url, headers=headers, data=json.dumps(connector_config))

# -----------------------------
# Debug/Output
# -----------------------------
if response.status_code == 201:
    print("✅ Connector created successfully!")
elif response.status_code == 409:  #Nếu connector đã tồn tại, Debezium sẽ trả về lỗi 409.
    print("⚠️ Connector already exists.")
else:
    print(f"❌ Failed to create connector ({response.status_code}): {response.text}")