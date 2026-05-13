import boto3
from kafka import KafkaConsumer
import json
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv

# -----------------------------
# Load secrets from .env
# -----------------------------
load_dotenv()

# Kafka consumer settings
consumer = KafkaConsumer(
    'banking_server.public.customers',
    'banking_server.public.accounts',
    'banking_server.public.transactions',
    bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP"),
    auto_offset_reset='earliest',
    enable_auto_commit=True,
    group_id=f"{os.getenv('KAFKA_GROUP')}-{datetime.now().strftime('%Y%m%d%H%M%S')}",  # Unique group per run
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

# MinIO client
s3 = boto3.client(
    's3',
    endpoint_url=os.getenv("MINIO_ENDPOINT"),
    aws_access_key_id=os.getenv("MINIO_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("MINIO_SECRET_KEY")
)

bucket = os.getenv("MINIO_BUCKET")

# Create bucket if not exists
if bucket not in [b['Name'] for b in s3.list_buckets()['Buckets']]:
    s3.create_bucket(Bucket=bucket)

# Consume and write function
def write_to_minio(table_name, records):
    if not records:
        return
    df = pd.DataFrame(records)
    date_str = datetime.now().strftime('%Y-%m-%d')
    file_path = f'{table_name}_{date_str}.parquet'
    #tại sao cần dùng parquet: Parquet là một định dạng file cột (columnar) được tối ưu hóa cho việc lưu trữ và truy vấn dữ liệu lớn.
    # - Hiệu suất: Parquet cho phép nén dữ liệu tốt hơn và chỉ đọc các cột cần thiết, giúp tăng tốc độ truy vấn và giảm chi phí lưu trữ.
    # - Tương thích: Parquet được hỗ trợ rộng rãi trong hệ sinh thái big data, bao gồm Spark, Hive, Presto, và nhiều công cụ khác.
    df.to_parquet(file_path, engine='fastparquet', index=False)
    s3_key = f'{table_name}/date={date_str}/{table_name}_{datetime.now().strftime("%H%M%S%f")}.parquet'
    s3.upload_file(file_path, bucket, s3_key)
    os.remove(file_path)
    print(f'✅ Uploaded {len(records)} records to s3://{bucket}/{s3_key}')
    
    # - Hàm write_to_minio nhận vào tên bảng và danh sách các bản ghi. Nếu danh sách bản ghi rỗng, hàm sẽ trả về ngay lập tức.
    # - Dữ liệu được chuyển đổi thành DataFrame của pandas để dễ dàng xử lý và lưu dưới dạng file Parquet.
    # - Tên file Parquet được đặt theo định dạng {table_name}_{date}.         

# Batch consume
batch_size = 50
buffer = {
    'banking_server.public.customers': [],
    'banking_server.public.accounts': [],
    'banking_server.public.transactions': []
}

print("✅ Connected to Kafka. Listening for messages...")

for message in consumer:
    topic = message.topic
    event = message.value
    payload = event.get("payload", {})
    record = payload.get("after")  # Only take the actual row

    if record:
        buffer[topic].append(record)
        print(f"[{topic}] -> {record}")  # Debugging

    if len(buffer[topic]) >= batch_size:
        write_to_minio(topic.split('.')[-1], buffer[topic])
        buffer[topic] = []

#logic:
# - KafkaConsumer: Khởi tạo một consumer để kết nối đến Kafka và subscribe vào các topic tương ứng với các bảng trong PostgreSQL.
# - Boto3 client: Tạo một client để kết nối đến MinIO, sử dụng các thông tin cấu hình từ biến môi trường.
# - write_to_minio: Hàm để ghi dữ liệu vào MinIO. Nó nhận tên bảng và danh sách các bản ghi, chuyển đổi chúng thành DataFrame, lưu tạm thời dưới dạng file Parquet, sau đó upload lên MinIO và xóa file tạm.
# - Batch consume: Consumer sẽ liên tục lắng nghe các message từ Kafka. Khi nhận được message, nó sẽ trích xuất dữ liệu và lưu vào buffer. Khi buffer đạt đến kích thước batch_size, nó sẽ gọi hàm write_to_minio để ghi dữ liệu vào MinIO và sau đó xóa buffer để chuẩn bị cho batch tiếp theo.    