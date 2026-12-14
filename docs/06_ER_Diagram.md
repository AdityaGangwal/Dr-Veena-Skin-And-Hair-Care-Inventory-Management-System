# Entity Relationship Diagram — Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| Database | PostgreSQL |
| Author | Aditya Gangwal |
| Date | 13 December 2026 |
| Status | Proposed Logical ERD |
| Reference | 05_Database_Design.md |

---

# 1. Purpose

This document defines the logical entity relationships for Veena Business OS V1.0.

The diagrams represent the proposed relational database structure and provide a reference for SQLAlchemy models, foreign key constraints, database migrations and business transaction implementation.

All diagrams represent logical groups within a single PostgreSQL database.

Common timestamps, audit fields and selected secondary attributes are omitted from diagrams for readability. The detailed column definitions are maintained in the Database Design document.

# 2. Relationship Notation

| Notation | Meaning |
|---|---|
| PK | Primary Key |
| FK | Foreign Key |
| UK | Unique Key |
| Exactly one | Mandatory single relationship |
| Zero or one | Optional single relationship |
| Zero or many | Optional multiple relationships |
| One or many | Mandatory multiple relationships |

Mermaid crow's foot notation shall be used throughout this document.

All primary keys shall use UUID values.

---

# 3. Master System ERD

```mermaid
erDiagram
    ROLES ||--o{ USERS : assigns
    CATEGORIES ||--o{ PRODUCTS : classifies
    PRODUCTS ||--o{ PRODUCT_VARIANTS : contains
    PRODUCT_VARIANTS o|--o| INVENTORY_ITEMS : maps_to

    INVENTORY_ITEMS ||--|| INVENTORY_BALANCES : maintains
    INVENTORY_ITEMS ||--o{ INVENTORY_BATCHES : contains
    INVENTORY_BATCHES ||--o{ STOCK_MOVEMENTS : records

    SUPPLIERS ||--o{ SUPPLIER_ITEMS : supplies
    INVENTORY_ITEMS ||--o{ SUPPLIER_ITEMS : sourced_from

    SUPPLIERS ||--o{ PURCHASE_ORDERS : receives
    PURCHASE_ORDERS ||--o{ PURCHASE_ORDER_ITEMS : contains
    INVENTORY_ITEMS ||--o{ PURCHASE_ORDER_ITEMS : ordered_as

    PURCHASE_ORDERS o|--o{ GOODS_RECEIPTS : fulfilled_by
    GOODS_RECEIPTS ||--o{ GOODS_RECEIPT_ITEMS : contains
    INVENTORY_BATCHES o|--o{ GOODS_RECEIPT_ITEMS : received_into

    SUPPLIERS ||--o{ PURCHASE_INVOICES : issues

    CUSTOMERS o|--o{ SALES_ORDERS : places
    SALES_ORDERS ||--o{ SALES_ORDER_ITEMS : contains
    PRODUCT_VARIANTS ||--o{ SALES_ORDER_ITEMS : sold_as

    SALES_ORDER_ITEMS ||--o{ STOCK_RESERVATIONS : reserves
    INVENTORY_BATCHES ||--o{ STOCK_RESERVATIONS : allocated_from

    SALES_ORDERS ||--o| SALES_INVOICES : generates
    SALES_INVOICES ||--o{ SALES_RETURNS : receives

    STOCK_CONVERSIONS ||--o{ STOCK_CONVERSION_LINES : contains
    INVENTORY_BATCHES ||--o{ STOCK_CONVERSION_LINES : participates

    JOURNAL_ENTRIES ||--o{ JOURNAL_ENTRY_LINES : contains
    ACCOUNTS ||--o{ JOURNAL_ENTRY_LINES : classifies

    PAYMENTS ||--o{ PAYMENT_ALLOCATIONS : distributes
    SALES_INVOICES o|--o{ PAYMENT_ALLOCATIONS : settles
    PURCHASE_INVOICES o|--o{ PAYMENT_ALLOCATIONS : settles

    EXPENSE_CATEGORIES ||--o{ EXPENSES : classifies
```

This overview intentionally excludes secondary relationships to maintain readability.

---

# 4. Administration and Authentication ERD

```mermaid
erDiagram
    ROLES ||--o{ USERS : assigned_to
    USERS ||--o{ USER_SESSIONS : authenticates
    USERS o|--o{ AUDIT_LOGS : performs
    USERS ||--o{ ATTACHMENTS : uploads
    ATTACHMENTS o|--o{ BUSINESS_SETTINGS : provides_logo

    ROLES {
        uuid id PK
        varchar code UK
        varchar name
        boolean is_active
    }

    USERS {
        uuid id PK
        uuid role_id FK
        varchar full_name
        varchar email UK
        text password_hash
        boolean is_active
        timestamptz last_login_at
    }

    USER_SESSIONS {
        uuid id PK
        uuid user_id FK
        text token_hash UK
        timestamptz expires_at
        timestamptz revoked_at
    }

    BUSINESS_SETTINGS {
        uuid id PK
        uuid logo_attachment_id FK
        varchar business_name
        varchar currency_code
        varchar timezone
        varchar receipt_prefix
        jsonb settings
    }

    AUDIT_LOGS {
        uuid id PK
        uuid user_id FK
        varchar action
        varchar entity_type
        uuid entity_id
        jsonb old_values
        jsonb new_values
        timestamptz created_at
    }

    ATTACHMENTS {
        uuid id PK
        uuid uploaded_by FK
        text object_key UK
        varchar content_type
    }
```

## 4.1 Business Rules

- V1 shall support a single owner account.
- The OWNER role shall be initialized during setup.
- The authorization structure shall support future roles.
- Users may have multiple revocable sessions.
- Audit records shall be append-only.
- Business settings shall contain a single active configuration.
- Authentication secrets shall not appear in audit records.

---

# 5. Product Catalogue ERD

```mermaid
erDiagram
    CATEGORIES o|--o{ CATEGORIES : parent_of
    CATEGORIES ||--o{ PRODUCTS : classifies
    CATEGORIES ||--o{ INVENTORY_ITEMS : classifies
    PRODUCTS ||--o{ PRODUCT_VARIANTS : contains
    UNITS_OF_MEASURE ||--o{ PRODUCT_VARIANTS : measures
    UNITS_OF_MEASURE ||--o{ INVENTORY_ITEMS : measures
    PRODUCTS ||--o{ PRODUCT_IMAGES : displays
    PRODUCT_VARIANTS o|--o{ PRODUCT_IMAGES : displays
    ATTACHMENTS ||--o{ PRODUCT_IMAGES : stores
    PRODUCT_VARIANTS o|--o| INVENTORY_ITEMS : maps_to

    CATEGORIES {
        uuid id PK
        uuid parent_id FK
        varchar name
        varchar category_type
        boolean is_active
    }

    PRODUCTS {
        uuid id PK
        uuid category_id FK
        varchar name
        text description
        varchar brand_name
        boolean is_active
    }

    PRODUCT_VARIANTS {
        uuid id PK
        uuid product_id FK
        uuid size_unit_id FK
        varchar sku UK
        varchar variant_name
        numeric size_value
        numeric reference_cost
        numeric mrp
        numeric retail_price
        numeric wholesale_price
    }

    UNITS_OF_MEASURE {
        uuid id PK
        varchar name
        varchar symbol UK
        varchar dimension
        numeric conversion_factor
        boolean is_base_unit
    }

    PRODUCT_IMAGES {
        uuid id PK
        uuid product_id FK
        uuid variant_id FK
        uuid attachment_id FK
        integer display_order
        boolean is_primary
    }

    INVENTORY_ITEMS {
        uuid id PK
        uuid product_variant_id FK,UK
        uuid category_id FK
        uuid base_unit_id FK
        varchar item_code UK
        varchar name
        varchar item_type
        numeric reorder_level
        boolean expiry_required
    }

    ATTACHMENTS {
        uuid id PK
        text object_key UK
    }
```

## 5.1 Business Rules

- Products may contain multiple variants.
- Every variant shall have a unique SKU.
- Every active sellable variant must have an associated inventory item.
- Raw materials, packaging and bulk inventory items shall not require product variants.
- Category hierarchy cycles shall be prevented.
- Product package size and stock measurement units shall remain separate.
- Finished goods shall be counted in pieces.
- Unit conversions shall only occur within compatible dimensions.
- Archived products shall retain their historical relationships.

---

# 6. Central Inventory Engine ERD

```mermaid
erDiagram
    INVENTORY_ITEMS ||--|| INVENTORY_BALANCES : maintains
    INVENTORY_ITEMS ||--o{ INVENTORY_BATCHES : contains
    INVENTORY_ITEMS ||--o{ STOCK_MOVEMENTS : tracks
    SUPPLIERS o|--o{ INVENTORY_BATCHES : supplies

    INVENTORY_BATCHES ||--o{ STOCK_MOVEMENTS : records
    INVENTORY_BATCHES ||--o{ STOCK_RESERVATIONS : reserves
    INVENTORY_BATCHES ||--o{ BATCH_STATUS_HISTORY : tracks

    SALES_ORDER_ITEMS ||--o{ STOCK_RESERVATIONS : allocates
    STOCK_MOVEMENTS o|--o{ STOCK_MOVEMENTS : reverses

    STOCK_ADJUSTMENTS ||--o{ STOCK_ADJUSTMENT_ITEMS : contains
    INVENTORY_ITEMS ||--o{ STOCK_ADJUSTMENT_ITEMS : adjusts
    INVENTORY_BATCHES ||--o{ STOCK_ADJUSTMENT_ITEMS : reconciles

    INVENTORY_ITEMS {
        uuid id PK
        varchar item_code UK
        varchar item_type
        uuid base_unit_id FK
        numeric reorder_level
        boolean expiry_required
    }

    INVENTORY_BALANCES {
        uuid id PK
        uuid inventory_item_id FK,UK
        numeric physical_quantity
        numeric inventory_value
        numeric average_unit_cost
    }

    INVENTORY_BATCHES {
        uuid id PK
        uuid inventory_item_id FK
        uuid supplier_id FK
        varchar internal_batch_code UK
        varchar supplier_batch_number
        numeric received_quantity
        numeric current_quantity
        numeric acquisition_unit_cost
        date manufacturing_date
        date expiry_date
        varchar expiry_status
        varchar stock_status
        timestamptz received_at
    }

    STOCK_MOVEMENTS {
        uuid id PK
        uuid inventory_item_id FK
        uuid batch_id FK
        uuid reversal_of_id FK
        varchar movement_type
        numeric quantity_change
        numeric applied_unit_cost
        numeric value_change
        varchar reference_type
        uuid reference_id
        timestamptz posted_at
    }

    STOCK_RESERVATIONS {
        uuid id PK
        uuid sales_order_item_id FK
        uuid batch_id FK
        numeric reserved_quantity
        varchar status
        timestamptz reserved_at
    }

    STOCK_ADJUSTMENTS {
        uuid id PK
        varchar adjustment_number UK
        varchar adjustment_type
        varchar status
        text reason
    }

    STOCK_ADJUSTMENT_ITEMS {
        uuid id PK
        uuid adjustment_id FK
        uuid inventory_item_id FK
        uuid batch_id FK
        numeric expected_quantity
        numeric counted_quantity
        numeric quantity_difference
    }

    BATCH_STATUS_HISTORY {
        uuid id PK
        uuid batch_id FK
        varchar previous_status
        varchar new_status
        text reason
        timestamptz changed_at
    }

    SUPPLIERS {
        uuid id PK
        varchar supplier_code UK
    }

    SALES_ORDER_ITEMS {
        uuid id PK
        uuid product_variant_id FK
        numeric quantity
    }
```

## 6.1 Inventory Classifications

The inventory_items table shall support:

- FINISHED_GOOD
- RAW_MATERIAL
- PACKAGING
- BULK_PRODUCT

All four classifications shall use the same inventory balance, batch and movement structures.

## 6.2 Business Rules

- Every inventory item shall have one inventory balance.
- An inventory item may have multiple physical batches.
- Every stock movement must reference a valid inventory item and batch.
- The movement batch must belong to the movement inventory item.
- Stock quantities shall never become negative.
- Active reservations shall not exceed eligible stock.
- FIFO shall determine physical batch allocation.
- Moving weighted average shall determine financial costing.
- Expired stock shall not be allocated.
- Stock requiring expiry verification shall remain blocked until verified.
- Packaging that does not require an expiry date may use NOT_APPLICABLE.
- Posted stock movements shall be immutable.
- Reversals shall preserve the original transaction.

---

# 7. Manual Stock Conversion and Material Quality ERD

```mermaid
erDiagram
    STOCK_CONVERSIONS ||--o{ STOCK_CONVERSION_LINES : contains
    INVENTORY_ITEMS ||--o{ STOCK_CONVERSION_LINES : participates
    INVENTORY_BATCHES ||--o{ STOCK_CONVERSION_LINES : traces

    INVENTORY_ITEMS ||--o{ MATERIAL_QUALITY_RECORDS : inspected
    INVENTORY_BATCHES o|--o{ MATERIAL_QUALITY_RECORDS : inspected
    SUPPLIERS o|--o{ MATERIAL_QUALITY_RECORDS : supplied_by

    STOCK_CONVERSIONS {
        uuid id PK
        varchar conversion_number UK
        date conversion_date
        varchar status
        text notes
        timestamptz posted_at
    }

    STOCK_CONVERSION_LINES {
        uuid id PK
        uuid conversion_id FK
        uuid inventory_item_id FK
        uuid batch_id FK
        varchar line_type
        numeric quantity
        numeric applied_unit_cost
        numeric total_cost
    }

    INVENTORY_ITEMS {
        uuid id PK
        varchar item_code UK
        varchar item_type
    }

    INVENTORY_BATCHES {
        uuid id PK
        uuid inventory_item_id FK
        varchar internal_batch_code UK
        numeric current_quantity
        date expiry_date
    }

    MATERIAL_QUALITY_RECORDS {
        uuid id PK
        uuid inventory_item_id FK
        uuid batch_id FK
        uuid supplier_id FK
        date inspection_date
        varchar quality_status
        text notes
    }

    SUPPLIERS {
        uuid id PK
        varchar name
    }
```

## 7.1 Conversion Workflow

```mermaid
flowchart TD
    Bulk[Bulk Product Batch]
    Packaging[Packaging Material Batches]
    Conversion[Manual Stock Conversion]
    Output[Finished Goods Batch]
    Waste[Recorded Wastage]
    Movement[Stock Movement Ledger]
    Journal[Accounting Ledger]

    Bulk --> Conversion
    Packaging --> Conversion
    Conversion --> Output
    Conversion --> Waste
    Conversion --> Movement
    Conversion --> Journal
```

## 7.2 Business Rules

- Conversion lines shall be classified as INPUT, OUTPUT or WASTAGE.
- Actual quantities shall be entered by the owner.
- Draft conversions shall not modify inventory.
- Output batches shall be created during posting.
- Output line batch references may remain nullable while the conversion is in draft.
- All posted conversion lines must reference valid batches.
- Input stock shall be deducted atomically with output stock creation.
- Consumed inventory cost shall reconcile with output inventory value and recognized losses.
- Wastage shall not be deducted twice.
- Finished goods expiry information shall be verified before sale.
- Formula management and automated manufacturing remain deferred.

---

# 8. Supplier and Procurement ERD

```mermaid
erDiagram
    SUPPLIERS ||--o{ SUPPLIER_ITEMS : supplies
    INVENTORY_ITEMS ||--o{ SUPPLIER_ITEMS : sourced_from
    UNITS_OF_MEASURE ||--o{ SUPPLIER_ITEMS : measured_in

    SUPPLIERS ||--o{ PURCHASE_ORDERS : receives
    PURCHASE_ORDERS ||--o{ PURCHASE_ORDER_ITEMS : contains
    INVENTORY_ITEMS ||--o{ PURCHASE_ORDER_ITEMS : ordered_as
    UNITS_OF_MEASURE ||--o{ PURCHASE_ORDER_ITEMS : measured_in

    SUPPLIERS ||--o{ GOODS_RECEIPTS : delivers
    PURCHASE_ORDERS o|--o{ GOODS_RECEIPTS : fulfilled_by
    GOODS_RECEIPTS ||--o{ GOODS_RECEIPT_ITEMS : contains
    PURCHASE_ORDER_ITEMS o|--o{ GOODS_RECEIPT_ITEMS : fulfilled_by
    INVENTORY_ITEMS ||--o{ GOODS_RECEIPT_ITEMS : received_as
    INVENTORY_BATCHES o|--o{ GOODS_RECEIPT_ITEMS : received_into
    UNITS_OF_MEASURE ||--o{ GOODS_RECEIPT_ITEMS : measured_in

    SUPPLIERS {
        uuid id PK
        varchar supplier_code UK
        varchar name
        varchar phone
        varchar email
        boolean is_active
    }

    SUPPLIER_ITEMS {
        uuid id PK
        uuid supplier_id FK
        uuid inventory_item_id FK
        uuid purchase_unit_id FK
        numeric latest_quoted_price
        integer lead_time_days
    }

    PURCHASE_ORDERS {
        uuid id PK
        uuid supplier_id FK
        varchar purchase_order_number UK
        date order_date
        varchar status
        numeric total_amount
    }

    PURCHASE_ORDER_ITEMS {
        uuid id PK
        uuid purchase_order_id FK
        uuid inventory_item_id FK
        uuid purchase_unit_id FK
        numeric ordered_quantity
        numeric base_quantity
        numeric unit_price
        numeric line_total
    }

    GOODS_RECEIPTS {
        uuid id PK
        uuid supplier_id FK
        uuid purchase_order_id FK
        varchar receipt_number UK
        date received_date
        varchar status
    }

    GOODS_RECEIPT_ITEMS {
        uuid id PK
        uuid goods_receipt_id FK
        uuid purchase_order_item_id FK
        uuid inventory_item_id FK
        uuid batch_id FK
        uuid received_unit_id FK
        numeric received_quantity
        numeric base_quantity
        numeric provisional_unit_cost
    }

    INVENTORY_ITEMS {
        uuid id PK
        varchar item_code UK
    }

    INVENTORY_BATCHES {
        uuid id PK
        uuid inventory_item_id FK
        varchar internal_batch_code UK
    }

    UNITS_OF_MEASURE {
        uuid id PK
        varchar symbol UK
    }
```

## 8.1 Business Rules

- A supplier may supply multiple inventory items.
- An inventory item may have multiple suppliers.
- Purchase orders may contain multiple items.
- A purchase order may be fulfilled through multiple goods receipts.
- Direct goods receipts without a purchase order shall be supported.
- Receipt lines shall preserve original purchase units and normalized stock quantities.
- Posted receipt lines must reference inventory batches.
- Receipt posting shall update inventory and accounting atomically.

---

# 9. Supplier Invoices and Purchase Returns ERD

```mermaid
erDiagram
    SUPPLIERS ||--o{ PURCHASE_INVOICES : issues
    PURCHASE_INVOICES ||--o{ PURCHASE_INVOICE_ITEMS : contains
    INVENTORY_ITEMS ||--o{ PURCHASE_INVOICE_ITEMS : billed_as
    UNITS_OF_MEASURE ||--o{ PURCHASE_INVOICE_ITEMS : measured_in

    PURCHASE_INVOICE_ITEMS ||--o{ PURCHASE_INVOICE_RECEIPT_MATCHES : matches
    GOODS_RECEIPT_ITEMS ||--o{ PURCHASE_INVOICE_RECEIPT_MATCHES : reconciles

    SUPPLIERS ||--o{ PURCHASE_RETURNS : receives
    PURCHASE_INVOICES o|--o{ PURCHASE_RETURNS : credited_against
    PURCHASE_RETURNS ||--o{ PURCHASE_RETURN_ITEMS : contains
    GOODS_RECEIPT_ITEMS ||--o{ PURCHASE_RETURN_ITEMS : returned_from
    INVENTORY_BATCHES ||--o{ PURCHASE_RETURN_ITEMS : deducted_from

    PURCHASE_INVOICES {
        uuid id PK
        uuid supplier_id FK
        varchar invoice_number
        date invoice_date
        date due_date
        numeric total_amount
        varchar status
    }

    PURCHASE_INVOICE_ITEMS {
        uuid id PK
        uuid purchase_invoice_id FK
        uuid inventory_item_id FK
        uuid unit_id FK
        numeric quantity
        numeric unit_price
        numeric line_total
    }

    PURCHASE_INVOICE_RECEIPT_MATCHES {
        uuid id PK
        uuid purchase_invoice_item_id FK
        uuid goods_receipt_item_id FK
        numeric matched_base_quantity
        numeric matched_receipt_value
        numeric matched_invoice_value
    }

    PURCHASE_RETURNS {
        uuid id PK
        uuid supplier_id FK
        uuid purchase_invoice_id FK
        varchar return_number UK
        date return_date
        numeric total_credit_amount
        varchar status
    }

    PURCHASE_RETURN_ITEMS {
        uuid id PK
        uuid purchase_return_id FK
        uuid goods_receipt_item_id FK
        uuid batch_id FK
        numeric quantity
        numeric inventory_unit_cost
        numeric supplier_credit_amount
    }

    GOODS_RECEIPT_ITEMS {
        uuid id PK
        uuid batch_id FK
        numeric base_quantity
    }

    SUPPLIERS {
        uuid id PK
        varchar supplier_code UK
    }

    INVENTORY_ITEMS {
        uuid id PK
        varchar item_code UK
    }

    INVENTORY_BATCHES {
        uuid id PK
        numeric current_quantity
    }

    UNITS_OF_MEASURE {
        uuid id PK
        varchar symbol UK
    }
```

## 9.1 Business Rules

- Supplier invoices and goods receipts shall remain separate entities.
- Invoice lines may be matched against multiple receipt lines.
- Receipt matching shall prevent duplicate invoicing of received quantities.
- Purchase returns shall preserve original receipt and batch references.
- Returned quantities shall not exceed permitted quantities.
- Supplier credits and inventory carrying costs shall be recorded independently.
- Purchase price differences shall follow the approved accounting policy.

---

# 10. Customer and Sales ERD

```mermaid
erDiagram
    CUSTOMERS ||--o{ CUSTOMER_ADDRESSES : maintains
    CUSTOMERS o|--o{ SALES_ORDERS : places
    CUSTOMERS o|--o{ SALES_INVOICES : billed_to

    SALES_ORDERS ||--o{ SALES_ORDER_ITEMS : contains
    PRODUCT_VARIANTS ||--o{ SALES_ORDER_ITEMS : selected_as
    SALES_ORDERS ||--o{ SALES_ORDER_STATUS_HISTORY : tracks

    SALES_ORDER_ITEMS ||--o{ STOCK_RESERVATIONS : reserves
    INVENTORY_BATCHES ||--o{ STOCK_RESERVATIONS : allocated_from

    SALES_ORDER_ITEMS ||--o{ SALE_BATCH_ALLOCATIONS : consumes
    INVENTORY_BATCHES ||--o{ SALE_BATCH_ALLOCATIONS : supplied_from
    STOCK_MOVEMENTS ||--o| SALE_BATCH_ALLOCATIONS : records

    SALES_ORDERS ||--o| SALES_INVOICES : generates
    SALES_INVOICES ||--o{ SALES_INVOICE_ITEMS : contains
    SALES_ORDER_ITEMS ||--o{ SALES_INVOICE_ITEMS : snapshots

    CUSTOMERS {
        uuid id PK
        varchar customer_code UK
        varchar full_name
        varchar phone
        varchar email
        varchar customer_type
        boolean is_active
    }

    CUSTOMER_ADDRESSES {
        uuid id PK
        uuid customer_id FK
        varchar address_type
        text address_line_1
        varchar city
        varchar postal_code
    }

    SALES_ORDERS {
        uuid id PK
        uuid customer_id FK
        varchar order_number UK
        varchar sales_channel
        varchar sale_type
        varchar status
        numeric total_amount
        timestamptz completed_at
    }

    SALES_ORDER_ITEMS {
        uuid id PK
        uuid sales_order_id FK
        uuid product_variant_id FK
        numeric quantity
        numeric unit_price
        numeric discount_amount
        numeric line_total
    }

    SALES_ORDER_STATUS_HISTORY {
        uuid id PK
        uuid sales_order_id FK
        varchar previous_status
        varchar new_status
        timestamptz changed_at
    }

    STOCK_RESERVATIONS {
        uuid id PK
        uuid sales_order_item_id FK
        uuid batch_id FK
        numeric reserved_quantity
        varchar status
    }

    SALE_BATCH_ALLOCATIONS {
        uuid id PK
        uuid sales_order_item_id FK
        uuid batch_id FK
        uuid stock_movement_id FK,UK
        numeric quantity
        numeric applied_unit_cost
        numeric total_cost
    }

    SALES_INVOICES {
        uuid id PK
        uuid sales_order_id FK,UK
        uuid customer_id FK
        varchar invoice_number UK
        numeric total_amount
        jsonb customer_snapshot
        jsonb business_snapshot
    }

    SALES_INVOICE_ITEMS {
        uuid id PK
        uuid sales_invoice_id FK
        uuid sales_order_item_id FK
        varchar product_name
        varchar sku
        numeric quantity
        numeric unit_price
        numeric cost_of_goods_sold
    }

    PRODUCT_VARIANTS {
        uuid id PK
        varchar sku UK
    }

    INVENTORY_BATCHES {
        uuid id PK
        varchar internal_batch_code UK
    }

    STOCK_MOVEMENTS {
        uuid id PK
        numeric quantity_change
    }
```

## 10.1 Business Rules

- Anonymous walk-in sales shall be supported.
- Anonymous sales shall use a nullable customer reference.
- Outstanding customer credit shall require an identifiable customer.
- Draft orders shall not reserve stock.
- Confirmed orders shall reserve eligible stock.
- Completed orders shall deduct physical stock.
- Cancelled orders shall release reservations.
- A completed order shall generate exactly one sales invoice.
- Invoice records shall preserve historical prices and product descriptions.
- A4 and thermal receipts shall use the same invoice data.
- Completed sales shall be corrected through returns or reversals.

---

# 11. Sales Returns ERD

```mermaid
erDiagram
    SALES_INVOICES ||--o{ SALES_RETURNS : receives
    SALES_RETURNS ||--o{ SALES_RETURN_ITEMS : contains
    SALES_INVOICE_ITEMS ||--o{ SALES_RETURN_ITEMS : returned_from
    SALE_BATCH_ALLOCATIONS ||--o{ SALES_RETURN_ITEMS : traces
    INVENTORY_BATCHES o|--o{ SALES_RETURN_ITEMS : restocked_into

    SALES_INVOICES {
        uuid id PK
        varchar invoice_number UK
        numeric total_amount
    }

    SALES_INVOICE_ITEMS {
        uuid id PK
        uuid sales_invoice_id FK
        numeric quantity
        numeric cost_of_goods_sold
    }

    SALES_RETURNS {
        uuid id PK
        uuid sales_invoice_id FK
        varchar return_number UK
        text reason
        numeric total_credit_amount
        varchar status
    }

    SALES_RETURN_ITEMS {
        uuid id PK
        uuid sales_return_id FK
        uuid sales_invoice_item_id FK
        uuid sale_batch_allocation_id FK
        uuid restock_batch_id FK
        numeric quantity
        varchar condition
        numeric credit_amount
        numeric restored_inventory_cost
    }

    SALE_BATCH_ALLOCATIONS {
        uuid id PK
        uuid batch_id FK
        numeric quantity
        numeric applied_unit_cost
    }

    INVENTORY_BATCHES {
        uuid id PK
        varchar internal_batch_code UK
        varchar stock_status
    }
```

## 11.1 Business Rules

- A sales invoice may have multiple partial returns.
- Returned quantities shall not exceed originally sold quantities.
- Return lines shall preserve original sale cost information.
- Sellable returns shall restore inventory using original recorded sale costs.
- Damaged or unverified returns shall not increase available stock.
- Refunds shall be recorded separately as payment transactions.
- Customer credits shall be available for settlement of eligible outstanding invoices.

---

# 12. Double-Entry Accounting ERD

```mermaid
erDiagram
    ACCOUNTS o|--o{ ACCOUNTS : parent_of
    ACCOUNTS ||--o{ JOURNAL_ENTRY_LINES : classifies
    JOURNAL_ENTRIES ||--o{ JOURNAL_ENTRY_LINES : contains
    JOURNAL_ENTRIES o|--o{ JOURNAL_ENTRIES : reverses

    CUSTOMERS o|--o{ JOURNAL_ENTRY_LINES : identifies
    SUPPLIERS o|--o{ JOURNAL_ENTRY_LINES : identifies
    USERS ||--o{ JOURNAL_ENTRIES : posts

    ACCOUNTS {
        uuid id PK
        uuid parent_account_id FK
        varchar account_code UK
        varchar account_name
        varchar account_type
        boolean is_system_account
    }

    JOURNAL_ENTRIES {
        uuid id PK
        uuid reversal_of_id FK
        uuid created_by FK
        varchar entry_number UK
        date entry_date
        varchar reference_type
        uuid reference_id
        varchar posting_type
        varchar status
        timestamptz posted_at
    }

    JOURNAL_ENTRY_LINES {
        uuid id PK
        uuid journal_entry_id FK
        uuid account_id FK
        uuid customer_id FK
        uuid supplier_id FK
        numeric debit_amount
        numeric credit_amount
        text description
    }

    CUSTOMERS {
        uuid id PK
        varchar customer_code UK
    }

    SUPPLIERS {
        uuid id PK
        varchar supplier_code UK
    }

    USERS {
        uuid id PK
        varchar email UK
    }
```

## 12.1 Business Rules

- Every posted journal entry shall contain at least two journal lines.
- Each journal line shall reference one valid account.
- Each journal line shall contain either a positive debit or a positive credit.
- Total debits shall equal total credits.
- Posted journal entries and lines shall be immutable.
- Reversal entries shall reference original journal entries.
- Duplicate business postings shall be prevented.
- Accounts receivable and payable postings shall retain applicable party references.
- Financial reports shall use posted journal entries.
- Account hierarchy cycles shall be prevented.

---

# 13. Payments, Credits and Expenses ERD

```mermaid
erDiagram
    CUSTOMERS o|--o{ PAYMENTS : pays
    SUPPLIERS o|--o{ PAYMENTS : settles
    ACCOUNTS ||--o{ PAYMENTS : processed_through
    PAYMENTS o|--o{ PAYMENTS : reverses

    PAYMENTS ||--o{ PAYMENT_ALLOCATIONS : distributes
    SALES_INVOICES o|--o{ PAYMENT_ALLOCATIONS : settles
    PURCHASE_INVOICES o|--o{ PAYMENT_ALLOCATIONS : settles
    SALES_RETURNS o|--o{ PAYMENT_ALLOCATIONS : refunds
    PURCHASE_RETURNS o|--o{ PAYMENT_ALLOCATIONS : refunds
    EXPENSES o|--o{ PAYMENT_ALLOCATIONS : settles

    SALES_RETURNS o|--o{ CREDIT_ALLOCATIONS : provides
    PURCHASE_RETURNS o|--o{ CREDIT_ALLOCATIONS : provides
    SALES_INVOICES o|--o{ CREDIT_ALLOCATIONS : receives
    PURCHASE_INVOICES o|--o{ CREDIT_ALLOCATIONS : receives

    ACCOUNTS ||--o{ EXPENSE_CATEGORIES : maps_to
    EXPENSE_CATEGORIES ||--o{ EXPENSES : classifies
    SUPPLIERS o|--o{ EXPENSES : incurred_with

    PAYMENTS {
        uuid id PK
        uuid customer_id FK
        uuid supplier_id FK
        uuid payment_account_id FK
        uuid reversal_of_id FK
        varchar payment_number UK
        varchar payment_direction
        varchar payment_type
        varchar payment_method
        numeric amount
        varchar status
    }

    PAYMENT_ALLOCATIONS {
        uuid id PK
        uuid payment_id FK
        uuid sales_invoice_id FK
        uuid purchase_invoice_id FK
        uuid sales_return_id FK
        uuid purchase_return_id FK
        uuid expense_id FK
        numeric allocated_amount
    }

    CREDIT_ALLOCATIONS {
        uuid id PK
        uuid sales_return_id FK
        uuid purchase_return_id FK
        uuid sales_invoice_id FK
        uuid purchase_invoice_id FK
        numeric allocated_amount
    }

    EXPENSE_CATEGORIES {
        uuid id PK
        uuid account_id FK
        varchar name UK
    }

    EXPENSES {
        uuid id PK
        uuid expense_category_id FK
        uuid supplier_id FK
        varchar expense_number UK
        date expense_date
        numeric amount
        varchar status
    }

    ACCOUNTS {
        uuid id PK
        varchar account_code UK
    }

    CUSTOMERS {
        uuid id PK
    }

    SUPPLIERS {
        uuid id PK
    }

    SALES_INVOICES {
        uuid id PK
        numeric total_amount
    }

    PURCHASE_INVOICES {
        uuid id PK
        numeric total_amount
    }

    SALES_RETURNS {
        uuid id PK
        numeric total_credit_amount
    }

    PURCHASE_RETURNS {
        uuid id PK
        numeric total_credit_amount
    }
```

## 13.1 Business Rules

- Payments may be allocated to multiple eligible financial obligations.
- Each payment allocation shall reference exactly one target.
- Allocations shall not exceed the corresponding payment amount.
- Credit allocations shall reference exactly one compatible return and invoice.
- Credits and refunds shall not exceed available return credit.
- Split payments shall be supported through multiple payment records.
- Partial payments shall be supported.
- Cash, UPI and bank transfer shall be supported.
- Payment and credit reversals shall preserve historical records.
- Personal withdrawals shall be recorded as owner drawings.
- Inventory purchases shall not be duplicated as operating expenses.

---

# 14. Supporting Infrastructure ERD

```mermaid
erDiagram
    USERS ||--o{ ATTACHMENTS : uploads
    ATTACHMENTS ||--o{ ATTACHMENT_LINKS : associated_with
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ IDEMPOTENCY_KEYS : initiates
    USERS ||--o{ IMPORT_JOBS : initiates
    ATTACHMENTS ||--o{ IMPORT_JOBS : provides

    USERS {
        uuid id PK
        varchar email UK
    }

    ATTACHMENTS {
        uuid id PK
        uuid uploaded_by FK
        text object_key UK
        varchar original_filename
        varchar content_type
        bigint file_size_bytes
        boolean is_private
    }

    ATTACHMENT_LINKS {
        uuid id PK
        uuid attachment_id FK
        varchar entity_type
        uuid entity_id
        varchar document_type
    }

    NOTIFICATIONS {
        uuid id PK
        uuid user_id FK
        varchar notification_type
        varchar title
        text message
        varchar reference_type
        uuid reference_id
        varchar deduplication_key
        timestamptz read_at
        timestamptz resolved_at
    }

    IDEMPOTENCY_KEYS {
        uuid id PK
        uuid user_id FK
        varchar operation
        varchar idempotency_key
        varchar request_hash
        uuid resource_id
        jsonb response_body
        timestamptz expires_at
    }

    IMPORT_JOBS {
        uuid id PK
        uuid attachment_id FK
        uuid created_by FK
        varchar import_type
        varchar status
        integer total_rows
        integer successful_rows
        integer failed_rows
        jsonb error_summary
    }
```

## 14.1 Business Rules

- Files shall be stored in private object storage where required.
- Attachment links shall reference validated business records.
- Duplicate unresolved notifications shall be prevented.
- Critical transaction retries shall use idempotency keys.
- Import jobs shall preserve validation and processing results.
- Sensitive information shall be excluded from unnecessary stored metadata.

---

# 15. Polymorphic Business References

Several entities require references to different business transaction types.

| Table | Reference Fields | Purpose |
|---|---|---|
| stock_movements | reference_type, reference_id | Originating inventory operation |
| journal_entries | reference_type, reference_id | Originating financial operation |
| audit_logs | entity_type, entity_id | Audited business record |
| attachment_links | entity_type, entity_id | Associated business document |
| notifications | reference_type, reference_id | Related business event |

These fields are polymorphic references rather than ordinary foreign keys.

A PostgreSQL foreign key cannot dynamically reference different tables according to a type column.

The application shall validate supported reference types and referenced records.

Critical financial and inventory relationships shall use explicit foreign keys wherever practical.

A shared transaction registry may be considered during implementation if stronger database-level referential integrity is required.

---

# 16. Cross-Module Transaction Relationships

## 16.1 Sale Completion

```mermaid
flowchart TD
    Order[Sales Order]
    Lines[Sales Order Items]
    Reservations[Stock Reservations]
    Batches[Inventory Batches]
    Movements[Stock Movements]
    Balances[Inventory Balances]
    Invoice[Sales Invoice]
    InvoiceLines[Sales Invoice Items]
    Allocations[Sale Batch Allocations]
    Payment[Payments]
    Journal[Journal Entries]
    JournalLines[Journal Entry Lines]

    Order --> Lines
    Lines --> Reservations
    Reservations --> Batches
    Batches --> Movements
    Movements --> Balances
    Movements --> Allocations
    Order --> Invoice
    Invoice --> InvoiceLines
    Invoice --> Payment
    Invoice --> Journal
    Payment --> Journal
    Journal --> JournalLines
```

All required database changes shall execute within a single atomic transaction when a sale is completed.

## 16.2 Procurement

```mermaid
flowchart TD
    PO[Purchase Order]
    GR[Goods Receipt]
    Batch[Inventory Batch]
    Movement[Stock Movement]
    Balance[Inventory Balance]
    PI[Supplier Invoice]
    Match[Invoice Receipt Matching]
    Payment[Supplier Payment]
    Journal[Accounting Journal]

    PO --> GR
    GR --> Batch
    Batch --> Movement
    Movement --> Balance
    GR --> Match
    PI --> Match
    PI --> Payment
    GR --> Journal
    PI --> Journal
    Payment --> Journal
```

Goods receipts, supplier invoices and supplier payments shall be separately posted business events.

---

# 17. Relationship Integrity Matrix

| Relationship | Enforcement |
|---|---|
| Product to variant | Foreign key |
| Variant to inventory item | Unique foreign key and activation validation |
| Inventory item to balance | Unique foreign key and transactional initialization |
| Inventory item to batch | Foreign key |
| Batch to stock movement | Foreign key and item consistency validation |
| Supplier to inventory item | Junction table and composite uniqueness |
| Purchase order to goods receipt | Optional foreign key |
| Invoice to receipt matching | Junction table and quantity validation |
| Customer to sales order | Optional foreign key |
| Sales order to invoice | Unique foreign key |
| Order item to reservation | Foreign key and stock availability validation |
| Sale allocation to return item | Foreign key and cumulative return validation |
| Journal entry to journal lines | Foreign key and balanced posting validation |
| Payment to allocation | Foreign key and allocation limit validation |
| Credit to invoice | Foreign keys and compatible credit validation |

Aggregate and cross-row business rules shall be enforced transactionally.

Where appropriate, composite foreign keys, triggers and deferred constraints shall provide additional database-level protection.

---

# 18. Deletion and Archival Policy

## 18.1 Master Records

The following records may be archived rather than deleted:

- Products.
- Product variants.
- Inventory items.
- Categories.
- Suppliers.
- Customers.
- Users.
- Expense categories.

Archival shall preserve all existing historical relationships.

## 18.2 Transaction Records

The following records shall not be directly deleted after posting:

- Stock movements.
- Goods receipts.
- Purchase invoices.
- Sales invoices.
- Payments.
- Stock conversions.
- Sales returns.
- Purchase returns.
- Journal entries.
- Journal entry lines.
- Audit logs.

Corrections shall use documented reversal or adjustment transactions.

Foreign keys shall generally use restrictive deletion behavior for historical records.

Temporary drafts may be removed only when no posted transaction depends on them.

---

# 19. ERD Validation Checklist

- All approved V1 modules are represented.
- UUID primary keys are used consistently.
- Mandatory relationships are identified.
- Optional relationships are identified.
- Junction tables resolve many-to-many relationships.
- Unique relationships are explicitly defined.
- All inventory classifications share one inventory engine.
- Physical stock and financial costing remain separate.
- Historical sale prices are preserved.
- Partial deliveries and payments are supported.
- Batch traceability is maintained.
- Anonymous walk-in sales are supported.
- Financial entries support double-entry accounting.
- Transaction reversal relationships are maintained.
- Deferred manufacturing and AI modules are excluded.
- No unnecessary duplicate master tables are introduced.

---

# 20. Implementation Review Items

The following refinements shall be resolved before generating final SQLAlchemy models:

- Nullable output batch references for draft conversions.
- Opening financial balances and allocation targets.
- Payment and credit allocation reversal tracking.
- Partial batch damage and quarantine representation.
- Value-only inventory adjustments for purchase cost differences.
- Sample and giveaway movement types and accounting treatment.
- Reconciliation of high-precision inventory values with monetary journal postings.
- Enforcement of posted-record immutability.
- Permanent transaction reference integrity.
- Exact uniqueness constraints for invoice and batch allocation relationships.

Any schema changes shall be reflected in both the Database Design and ERD documents.

---

# 21. Future Extension Strategy

Future modules shall extend the existing relationships:

- Manufacturing shall connect formulations and production batches to inventory movements.
- Multiple storage locations shall extend inventory balances and batch allocation.
- Employee management shall extend users, roles and permissions.
- E-commerce shall use the existing product, customer and sales structures.
- AI agents shall access authorized business services rather than unrestricted database tables.

These future entities are not part of the V1 implementation.

---

End of Entity Relationship Diagram Document.