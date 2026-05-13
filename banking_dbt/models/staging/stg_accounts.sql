{{ config(materialized='view') }}
-- giải thích: Cấu hình này đặt chế độ vật liệu hóa của mô hình thành 'view', 
-- có nghĩa là kết quả của truy vấn sẽ được lưu dưới dạng một view trong cơ sở dữ liệu.
-- Điều này cho phép truy cập nhanh hơn vào dữ liệu mà không cần phải 
-- tái tính toán mỗi lần truy vấn, nhưng cũng có thể dẫn đến hiệu suất 
--kém hơn nếu view trở nên quá lớn hoặc phức tạp.

with ranked as (
    select
        v:id::string            as account_id,
        v:customer_id::string   as customer_id,
        v:account_type::string  as account_type,
        v:balance::float        as balance,
        v:currency::string      as currency,
        v:created_at::timestamp as created_at,
        current_timestamp       as load_timestamp,
        row_number() over (
            partition by v:id::string
            order by v:created_at desc
        ) as rn
    from {{ source('raw', 'accounts') }}
)
--v:variant::type là cú pháp của Snowflake để truy cập các trường trong cột kiểu VARIANT,
--cho phép bạn trích xuất dữ liệu có cấu trúc từ cột VARIANT.

select
    account_id,
    customer_id,
    account_type,
    balance,
    currency,
    created_at,
    load_timestamp
from ranked
where rn = 1