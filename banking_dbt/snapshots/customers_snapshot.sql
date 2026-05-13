{% snapshot customers_snapshot %}
{{
    config(
      target_schema='ANALYTICS',
      unique_key='customer_id',
      strategy='timestamp',
      updated_at='load_timestamp'
    )
}}
SELECT * FROM {{ ref('stg_customers') }}
--check_cols, xác định các cột sẽ được kiểm tra để phát hiện sự thay đổis trong dữ liệu.
      -- Khi strategy (chiến lược) là 'check', dbt sẽ so sánh giá trị của các cột được chỉ định
      -- trong check_cols giữa bản ghi hiện tại và bản ghi trước đó để xác định xem 
      --có sự thay đổi nào đã xảy ra hay không. Nếu có sự thay đổi, 
      --Dbt sẽ tạo một bản ghi mới trong snapshot với thông tin cập nhật. 
      --Nếu không có sự thay đổi, dbt sẽ giữ nguyên bản ghi hiện tại trong snapshot
      -- mà không tạo bản ghi mới. Điều này giúp theo dõi lịch sử thay đổi của dữ liệu 
      --một cách hiệu quả mà không cần phải lưu trữ 
      --tất cả các phiên bản của bản ghi nếu không có sự thay đổi nào xảy ra.
{% endsnapshot %}


