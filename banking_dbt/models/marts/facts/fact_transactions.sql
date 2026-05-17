WITH accounts_dedup AS (

    SELECT *
    FROM {{ ref('stg_accounts') }}
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY account_id
        ORDER BY account_id
    ) = 1

),

transactions_dedup AS (

    SELECT *
    FROM {{ ref('stg_transactions') }}
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY transaction_id
        ORDER BY transaction_time DESC
    ) = 1

)

SELECT
    t.transaction_id,
    t.account_id,
    a.customer_id,
    t.amount,
    t.related_account_id,
    t.status,
    t.transaction_type,
    t.transaction_time,
    CURRENT_TIMESTAMP AS load_timestamp
FROM transactions_dedup t
LEFT JOIN {{ ref('dim_accounts') }} a
    ON t.account_id = a.account_id