{% snapshot accounts_snapshot %}
--định nghĩa một snapshot có tên là accounts_snapshot, 
--cho phép theo dõi lịch sử thay đổi của dữ liệu tài khoản theo thời gian.
{{
    config(
      target_schema='ANALYTICS',
      unique_key='account_id',
      strategy='timestamp',
      updated_at='load_timestamp'
    )
}}

SELECT * FROM {{ ref('stg_accounts') }}

{% endsnapshot %}