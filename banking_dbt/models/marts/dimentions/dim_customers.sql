{{ config(materialized='table') }}

WITH latest AS (
    SELECT
        customer_id,
        first_name,
        last_name,
        email,
        created_at,
        dbt_valid_from   AS effective_from,
        dbt_valid_to     AS effective_to,
        CASE WHEN dbt_valid_to IS NULL THEN TRUE ELSE FALSE END AS is_current
        --case when dbt_valid_to is null thì là bản ghi hiện tại, 
        --ngược lại là bản ghi lịch sử
    FROM {{ ref('customers_snapshot') }}
    WHERE dbt_valid_to IS NULL
)

SELECT * FROM latest