# Database Design — Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| Database | PostgreSQL |
| Database Hosting | Neon |
| ORM | SQLAlchemy |
| Migration Tool | Alembic |
| Author | Aditya Gangwal |
| Date | 13 December 2026 |
| Status | Proposed Relational Schema |

---

# 1. Purpose

This document defines the proposed relational database structure, entities, attributes, relationships, constraints, indexes, transaction rules and migration strategy for Veena Business OS V1.0.

The database shall support all approved business modules while maintaining inventory integrity, financial consistency, security and future extensibility.

# 2. Database Design Principles

- Relational database architecture.
- Normalization up to Third Normal Form where practical.
- UUID primary keys.
- Foreign key constraints.
- Fixed-precision decimal arithmetic.
- Atomic business transactions.
- Permanent inventory movement history.
- Balanced double-entry accounting.
- Historical price and cost preservation.
- Archival instead of destructive deletion.
- Explicit transaction reversals.
- Appropriate indexing.
- Secure database access.
- Future-ready modular structure.

# 3. Naming Conventions

| Component | Convention | Example |
|---|---|---|
| Table names | Plural snake_case | product_variants |
| Column names | snake_case | selling_price |
| Primary keys | id | id |
| Foreign keys | entity_id | product_id |
| Indexes | ix_table_columns | ix_products_name |
| Unique constraints | uq_table_columns | uq_variants_sku |
| Check constraints | ck_table_rule | ck_stock_nonnegative |
| Foreign key constraints | fk_table_reference | fk_variants_product |
| Boolean fields | is_ or has_ prefix | is_active |
| Timestamps | _at suffix | created_at |
| Calendar dates | _date suffix | expiry_date |

# 4. Standard Data Types

| Data Type | Usage |
|---|---|
| UUID | Primary and foreign keys |
| VARCHAR(n) | Bounded text values |
| TEXT | Descriptions and notes |
| INTEGER | Whole-number values |
| NUMERIC(18,2) | Posted monetary amounts |
| NUMERIC(20,6) | Inventory quantities and unit costs |
| BOOLEAN | Logical values |
| DATE | Manufacturing, expiry and business dates |
| TIMESTAMPTZ | Timezone-aware timestamps |
| JSONB | Flexible supporting metadata |

Financial calculations shall use Python Decimal and PostgreSQL NUMERIC types.

Monetary rounding shall occur at defined posting boundaries.

The application shall use INR as its initial currency.

Timestamps shall be stored as timezone-aware values and displayed using the Asia/Kolkata business timezone.

# 5. Common Column Definitions

Unless otherwise specified:

- Every table shall have an id column of type UUID as its primary key.
- Every table shall have a created_at column of type TIMESTAMPTZ.
- Mutable records shall include updated_at.
- Archivable master records shall include is_active and archived_at.
- Important business transactions shall include created_by referencing users.id.
- Posted transactions shall include posted_at where applicable.
- Mandatory fields shall use NOT NULL.
- Optional fields shall be explicitly nullable.
- Historical foreign keys shall generally use ON DELETE RESTRICT.
- UUID identifiers shall be generated using a secure UUID generation mechanism.

In the following table definitions:

- PK means Primary Key.
- FK means Foreign Key.
- UQ means Unique.
- NN means Not Null.
- NULL means Nullable.
- Common columns are inherited unless otherwise stated.

---

# 6. Administration and Authentication

## 6.1 roles

Purpose: Maintain authorization roles for current and future users.

| Column | Type | Constraint |
|---|---|---|
| id | UUID | PK |
| code | VARCHAR(50) | NN, UQ |
| name | VARCHAR(100) | NN |
| description | TEXT | NULL |
| is_active | BOOLEAN | Default true |

Initial role: OWNER.

Configurable role management is deferred beyond V1.

## 6.2 users

Purpose: Maintain authenticated application users.

| Column | Type | Constraint |
|---|---|---|
| id | UUID | PK |
| role_id | UUID | FK roles, NN |
| full_name | VARCHAR(150) | NN |
| email | VARCHAR(255) | NN, UQ |
| password_hash | TEXT | NN |
| is_active | BOOLEAN | Default true |
| last_login_at | TIMESTAMPTZ | NULL |
| created_at | TIMESTAMPTZ | NN |
| updated_at | TIMESTAMPTZ | NN |

Email addresses shall be normalized before uniqueness validation.

Plaintext passwords shall never be stored.

## 6.3 user_sessions

Purpose: Maintain revocable server-managed authentication sessions.

| Column | Type | Constraint |
|---|---|---|
| user_id | UUID | FK users, NN |
| token_hash | TEXT | NN, UQ |
| expires_at | TIMESTAMPTZ | NN |
| last_seen_at | TIMESTAMPTZ | NULL |
| revoked_at | TIMESTAMPTZ | NULL |

Only session token hashes shall be stored.

This table assumes self-managed session authentication. It may be replaced if managed authentication is selected.

## 6.4 business_settings

Purpose: Maintain business profile and application configuration.

| Column | Type | Constraint |
|---|---|---|
| business_name | VARCHAR(200) | NN |
| owner_name | VARCHAR(150) | NULL |
| email | VARCHAR(255) | NULL |
| phone | VARCHAR(30) | NULL |
| address | TEXT | NULL |
| logo_attachment_id | UUID | FK attachments, NULL |
| currency_code | VARCHAR(3) | Default INR |
| timezone | VARCHAR(100) | Default Asia/Kolkata |
| receipt_prefix | VARCHAR(20) | NN |
| expiry_alert_days | INTEGER | Nonnegative |
| settings | JSONB | Default empty object |

V1 shall maintain a single business settings record.

## 6.5 audit_logs

Purpose: Preserve important business and security activities.

| Column | Type | Constraint |
|---|---|---|
| user_id | UUID | FK users, NULL |
| action | VARCHAR(100) | NN |
| entity_type | VARCHAR(100) | NN |
| entity_id | UUID | NULL |
| old_values | JSONB | NULL |
| new_values | JSONB | NULL |
| request_id | VARCHAR(100) | NULL |
| description | TEXT | NULL |
| created_at | TIMESTAMPTZ | NN |

Audit records shall be append-only.

Passwords, session tokens and unnecessary sensitive information shall not be recorded.

---

# 7. Product Catalogue

## 7.1 categories

Purpose: Maintain hierarchical product and inventory categories.

| Column | Type | Constraint |
|---|---|---|
| parent_id | UUID | FK categories, NULL |
| name | VARCHAR(150) | NN |
| category_type | VARCHAR(30) | NN |
| description | TEXT | NULL |
| is_active | BOOLEAN | Default true |

Supported category types:

- FINISHED_GOOD
- RAW_MATERIAL
- PACKAGING
- BULK_PRODUCT

Parent-child category cycles shall be prevented.

## 7.2 units_of_measure

Purpose: Maintain compatible measurement units.

| Column | Type | Constraint |
|---|---|---|
| name | VARCHAR(100) | NN |
| symbol | VARCHAR(20) | NN, UQ |
| dimension | VARCHAR(20) | NN |
| conversion_factor | NUMERIC(20,6) | Greater than zero |
| is_base_unit | BOOLEAN | NN |
| is_active | BOOLEAN | Default true |

Initial records:

| Unit | Symbol | Dimension | Base Conversion |
|---|---|---|---:|
| Gram | g | MASS | 1 |
| Kilogram | kg | MASS | 1000 |
| Millilitre | ml | VOLUME | 1 |
| Litre | L | VOLUME | 1000 |
| Piece | pcs | COUNT | 1 |

Conversions shall be permitted only between compatible dimensions.

## 7.3 products

Purpose: Maintain parent product information.

| Column | Type | Constraint |
|---|---|---|
| category_id | UUID | FK categories, NN |
| name | VARCHAR(200) | NN |
| description | TEXT | NULL |
| brand_name | VARCHAR(150) | NULL |
| is_active | BOOLEAN | Default true |
| archived_at | TIMESTAMPTZ | NULL |

A product may contain multiple variants.

## 7.4 product_variants

Purpose: Maintain sellable product sizes and pricing.

| Column | Type | Constraint |
|---|---|---|
| product_id | UUID | FK products, NN |
| sku | VARCHAR(100) | NN, UQ |
| variant_name | VARCHAR(150) | NN |
| size_value | NUMERIC(20,6) | Greater than zero |
| size_unit_id | UUID | FK units_of_measure, NN |
| reference_cost | NUMERIC(20,6) | Nonnegative, NULL |
| mrp | NUMERIC(18,2) | Nonnegative, NULL |
| retail_price | NUMERIC(18,2) | Nonnegative |
| wholesale_price | NUMERIC(18,2) | Nonnegative, NULL |
| is_active | BOOLEAN | Default true |
| archived_at | TIMESTAMPTZ | NULL |

SKU values shall remain unique even after archival.

Reference cost is informational and shall not replace the actual moving weighted average inventory cost.

## 7.5 product_images

Purpose: Associate stored images with products or variants.

| Column | Type | Constraint |
|---|---|---|
| product_id | UUID | FK products, NN |
| variant_id | UUID | FK product_variants, NULL |
| attachment_id | UUID | FK attachments, NN |
| alt_text | VARCHAR(255) | NULL |
| display_order | INTEGER | Default 0 |
| is_primary | BOOLEAN | Default false |

When variant_id is supplied, it must belong to the specified product.

---

# 8. Central Inventory Engine

## 8.1 inventory_items

Purpose: Maintain a common stock identity for all inventory classifications.

| Column | Type | Constraint |
|---|---|---|
| item_code | VARCHAR(100) | NN, UQ |
| name | VARCHAR(200) | NN |
| item_type | VARCHAR(30) | NN |
| product_variant_id | UUID | FK product_variants, UQ, NULL |
| category_id | UUID | FK categories, NN |
| base_unit_id | UUID | FK units_of_measure, NN |
| reorder_level | NUMERIC(20,6) | Nonnegative |
| expiry_required | BOOLEAN | NN |
| description | TEXT | NULL |
| is_active | BOOLEAN | Default true |
| archived_at | TIMESTAMPTZ | NULL |

Supported item types:

- FINISHED_GOOD
- RAW_MATERIAL
- PACKAGING
- BULK_PRODUCT

A finished goods inventory item must reference a product variant.

Non-finished inventory items shall not reference a sellable product variant.

Finished goods stock shall be measured in pieces regardless of the product's package size.

## 8.2 inventory_balances

Purpose: Maintain the current quantity and financial value of each inventory item.

| Column | Type | Constraint |
|---|---|---|
| inventory_item_id | UUID | FK inventory_items, NN, UQ |
| physical_quantity | NUMERIC(20,6) | Nonnegative |
| inventory_value | NUMERIC(20,6) | Nonnegative |
| average_unit_cost | NUMERIC(20,6) | Nonnegative |
| updated_at | TIMESTAMPTZ | NN |

This table shall contain one balance record per inventory item.

It shall be updated atomically with stock movements.

The balance record shall also serve as a concurrency locking point.

Average unit cost shall be derived from inventory value and quantity using the approved rounding policy.

## 8.3 inventory_batches

Purpose: Maintain physical stock batches.

| Column | Type | Constraint |
|---|---|---|
| inventory_item_id | UUID | FK inventory_items, NN |
| supplier_id | UUID | FK suppliers, NULL |
| internal_batch_code | VARCHAR(100) | NN, UQ |
| supplier_batch_number | VARCHAR(100) | NULL |
| received_quantity | NUMERIC(20,6) | Greater than zero |
| current_quantity | NUMERIC(20,6) | Nonnegative |
| acquisition_unit_cost | NUMERIC(20,6) | Nonnegative |
| manufacturing_date | DATE | NULL |
| expiry_date | DATE | NULL |
| expiry_status | VARCHAR(30) | NN |
| stock_status | VARCHAR(30) | NN |
| received_at | TIMESTAMPTZ | NN |
| verified_by | UUID | FK users, NULL |
| verified_at | TIMESTAMPTZ | NULL |
| notes | TEXT | NULL |

Expiry verification statuses:

- UNKNOWN
- VERIFIED
- NOT_APPLICABLE

Stock statuses:

- AVAILABLE
- BLOCKED
- QUARANTINED
- DAMAGED
- EXPIRED

Expiry eligibility shall also be evaluated dynamically using the current business date.

Acquisition unit cost represents historical receipt cost, not the current weighted average cost.

## 8.4 stock_movements

Purpose: Maintain the permanent inventory transaction ledger.

| Column | Type | Constraint |
|---|---|---|
| inventory_item_id | UUID | FK inventory_items, NN |
| batch_id | UUID | FK inventory_batches, NN |
| movement_type | VARCHAR(40) | NN |
| quantity_change | NUMERIC(20,6) | Nonzero |
| applied_unit_cost | NUMERIC(20,6) | Nonnegative |
| value_change | NUMERIC(20,6) | NN |
| reference_type | VARCHAR(50) | NN |
| reference_id | UUID | NN |
| reversal_of_id | UUID | FK stock_movements, NULL |
| reason | TEXT | NULL |
| created_by | UUID | FK users, NN |
| posted_at | TIMESTAMPTZ | NN |

Movement types include:

- OPENING_STOCK
- PURCHASE_RECEIPT
- PURCHASE_RETURN
- SALE
- SALES_RETURN
- CONVERSION_INPUT
- CONVERSION_OUTPUT
- MATERIAL_CONSUMPTION
- WASTAGE
- DAMAGE_WRITE_OFF
- EXPIRY_WRITE_OFF
- ADJUSTMENT_IN
- ADJUSTMENT_OUT
- REVERSAL

Movement records shall be immutable after posting.

The referenced batch must belong to the referenced inventory item.

## 8.5 stock_reservations

Purpose: Allocate eligible physical stock to confirmed sales orders.

| Column | Type | Constraint |
|---|---|---|
| sales_order_item_id | UUID | FK sales_order_items, NN |
| batch_id | UUID | FK inventory_batches, NN |
| reserved_quantity | NUMERIC(20,6) | Greater than zero |
| status | VARCHAR(20) | NN |
| reserved_at | TIMESTAMPTZ | NN |
| released_at | TIMESTAMPTZ | NULL |
| consumed_at | TIMESTAMPTZ | NULL |

Reservation statuses:

- ACTIVE
- RELEASED
- CONSUMED

Only active reservations shall reduce available stock.

Reservations shall not generate physical stock movements.

## 8.6 stock_adjustments

Purpose: Maintain stock reconciliation and correction transactions.

| Column | Type | Constraint |
|---|---|---|
| adjustment_number | VARCHAR(50) | NN, UQ |
| adjustment_type | VARCHAR(30) | NN |
| reason | TEXT | NN |
| status | VARCHAR(20) | NN |
| created_by | UUID | FK users, NN |
| posted_at | TIMESTAMPTZ | NULL |

## 8.7 stock_adjustment_items

Purpose: Maintain individual adjustment quantities.

| Column | Type | Constraint |
|---|---|---|
| adjustment_id | UUID | FK stock_adjustments, NN |
| inventory_item_id | UUID | FK inventory_items, NN |
| batch_id | UUID | FK inventory_batches, NN |
| expected_quantity | NUMERIC(20,6) | Nonnegative |
| counted_quantity | NUMERIC(20,6) | Nonnegative |
| quantity_difference | NUMERIC(20,6) | NN |
| reason | TEXT | NULL |

The quantity difference must equal counted quantity minus expected quantity.

## 8.8 stock_conversions

Purpose: Maintain manual bulk-to-finished-goods conversion records.

| Column | Type | Constraint |
|---|---|---|
| conversion_number | VARCHAR(50) | NN, UQ |
| conversion_date | DATE | NN |
| status | VARCHAR(20) | NN |
| notes | TEXT | NULL |
| created_by | UUID | FK users, NN |
| posted_at | TIMESTAMPTZ | NULL |

## 8.9 stock_conversion_lines

Purpose: Record inputs, outputs and separately identified wastage.

| Column | Type | Constraint |
|---|---|---|
| conversion_id | UUID | FK stock_conversions, NN |
| inventory_item_id | UUID | FK inventory_items, NN |
| batch_id | UUID | FK inventory_batches, NN |
| line_type | VARCHAR(20) | NN |
| quantity | NUMERIC(20,6) | Greater than zero |
| applied_unit_cost | NUMERIC(20,6) | Nonnegative |
| total_cost | NUMERIC(20,6) | Nonnegative |

Line types:

- INPUT
- OUTPUT
- WASTAGE

Wastage quantities shall not be deducted twice if already included in input consumption.

Posted conversions shall preserve input-to-output batch traceability.

The total cost assigned to outputs and separately recognized losses must reconcile with the total cost consumed.

## 8.10 batch_status_history

Purpose: Maintain changes to inventory batch eligibility and condition.

| Column | Type | Constraint |
|---|---|---|
| batch_id | UUID | FK inventory_batches, NN |
| previous_status | VARCHAR(30) | NN |
| new_status | VARCHAR(30) | NN |
| reason | TEXT | NN |
| changed_by | UUID | FK users, NN |
| changed_at | TIMESTAMPTZ | NN |

Changing stock eligibility shall not automatically change physical quantity.

Physical disposal or write-off shall require a stock movement and applicable accounting entry.

---

# 9. Supplier and Procurement Management

## 9.1 suppliers

| Column | Type | Constraint |
|---|---|---|
| supplier_code | VARCHAR(50) | NN, UQ |
| name | VARCHAR(200) | NN |
| contact_person | VARCHAR(150) | NULL |
| phone | VARCHAR(30) | NULL |
| email | VARCHAR(255) | NULL |
| address | TEXT | NULL |
| notes | TEXT | NULL |
| is_active | BOOLEAN | Default true |

## 9.2 supplier_items

| Column | Type | Constraint |
|---|---|---|
| supplier_id | UUID | FK suppliers, NN |
| inventory_item_id | UUID | FK inventory_items, NN |
| supplier_item_code | VARCHAR(100) | NULL |
| purchase_unit_id | UUID | FK units_of_measure, NN |
| latest_quoted_price | NUMERIC(20,6) | Nonnegative, NULL |
| lead_time_days | INTEGER | Nonnegative, NULL |
| is_active | BOOLEAN | Default true |

Supplier, inventory item and purchase unit combinations shall be unique.

Historical supplier prices shall be retained through purchase records.

## 9.3 purchase_orders

| Column | Type | Constraint |
|---|---|---|
| purchase_order_number | VARCHAR(50) | NN, UQ |
| supplier_id | UUID | FK suppliers, NN |
| order_date | DATE | NN |
| expected_delivery_date | DATE | NULL |
| status | VARCHAR(30) | NN |
| total_amount | NUMERIC(18,2) | Nonnegative |
| notes | TEXT | NULL |
| created_by | UUID | FK users, NN |

Statuses:

- DRAFT
- ORDERED
- PARTIALLY_RECEIVED
- RECEIVED
- CANCELLED

## 9.4 purchase_order_items

| Column | Type | Constraint |
|---|---|---|
| purchase_order_id | UUID | FK purchase_orders, NN |
| inventory_item_id | UUID | FK inventory_items, NN |
| purchase_unit_id | UUID | FK units_of_measure, NN |
| ordered_quantity | NUMERIC(20,6) | Greater than zero |
| base_quantity | NUMERIC(20,6) | Greater than zero |
| unit_price | NUMERIC(20,6) | Nonnegative |
| discount_amount | NUMERIC(18,2) | Nonnegative |
| line_total | NUMERIC(18,2) | Nonnegative |

Received quantities shall be calculated from posted goods receipt records.

## 9.5 goods_receipts

| Column | Type | Constraint |
|---|---|---|
| receipt_number | VARCHAR(50) | NN, UQ |
| purchase_order_id | UUID | FK purchase_orders, NULL |
| supplier_id | UUID | FK suppliers, NN |
| received_date | DATE | NN |
| status | VARCHAR(20) | NN |
| supplier_delivery_reference | VARCHAR(100) | NULL |
| notes | TEXT | NULL |
| created_by | UUID | FK users, NN |
| posted_at | TIMESTAMPTZ | NULL |

## 9.6 goods_receipt_items

| Column | Type | Constraint |
|---|---|---|
| goods_receipt_id | UUID | FK goods_receipts, NN |
| purchase_order_item_id | UUID | FK purchase_order_items, NULL |
| inventory_item_id | UUID | FK inventory_items, NN |
| batch_id | UUID | FK inventory_batches, NULL until posting |
| received_quantity | NUMERIC(20,6) | Greater than zero |
| received_unit_id | UUID | FK units_of_measure, NN |
| base_quantity | NUMERIC(20,6) | Greater than zero |
| provisional_unit_cost | NUMERIC(20,6) | Nonnegative |
| total_cost | NUMERIC(18,2) | Nonnegative |

A posted receipt line must reference its resulting inventory batch.

## 9.7 purchase_invoices

| Column | Type | Constraint |
|---|---|---|
| supplier_id | UUID | FK suppliers, NN |
| invoice_number | VARCHAR(100) | NN |
| invoice_date | DATE | NN |
| due_date | DATE | NULL |
| subtotal | NUMERIC(18,2) | Nonnegative |
| discount_amount | NUMERIC(18,2) | Nonnegative |
| additional_charges | NUMERIC(18,2) | Nonnegative |
| total_amount | NUMERIC(18,2) | Nonnegative |
| status | VARCHAR(20) | NN |
| created_by | UUID | FK users, NN |
| posted_at | TIMESTAMPTZ | NULL |

Supplier ID and invoice number shall form a unique combination.

Outstanding balances shall be derived from posted invoices, credits and payment allocations.

## 9.8 purchase_invoice_items

| Column | Type | Constraint |
|---|---|---|
| purchase_invoice_id | UUID | FK purchase_invoices, NN |
| inventory_item_id | UUID | FK inventory_items, NN |
| quantity | NUMERIC(20,6) | Greater than zero |
| unit_id | UUID | FK units_of_measure, NN |
| unit_price | NUMERIC(20,6) | Nonnegative |
| discount_amount | NUMERIC(18,2) | Nonnegative |
| line_total | NUMERIC(18,2) | Nonnegative |

## 9.9 purchase_invoice_receipt_matches

Purpose: Match supplier invoice quantities against goods receipt lines.

| Column | Type | Constraint |
|---|---|---|
| purchase_invoice_item_id | UUID | FK purchase_invoice_items, NN |
| goods_receipt_item_id | UUID | FK goods_receipt_items, NN |
| matched_base_quantity | NUMERIC(20,6) | Greater than zero |
| matched_receipt_value | NUMERIC(18,2) | Nonnegative |
| matched_invoice_value | NUMERIC(18,2) | Nonnegative |

Matched quantities shall not exceed the relevant invoice or receipt quantities.

## 9.10 purchase_returns

| Column | Type | Constraint |
|---|---|---|
| return_number | VARCHAR(50) | NN, UQ |
| supplier_id | UUID | FK suppliers, NN |
| purchase_invoice_id | UUID | FK purchase_invoices, NULL |
| return_date | DATE | NN |
| total_credit_amount | NUMERIC(18,2) | Nonnegative |
| reason | TEXT | NN |
| status | VARCHAR(20) | NN |
| created_by | UUID | FK users, NN |

## 9.11 purchase_return_items

| Column | Type | Constraint |
|---|---|---|
| purchase_return_id | UUID | FK purchase_returns, NN |
| goods_receipt_item_id | UUID | FK goods_receipt_items, NN |
| batch_id | UUID | FK inventory_batches, NN |
| quantity | NUMERIC(20,6) | Greater than zero |
| inventory_unit_cost | NUMERIC(20,6) | Nonnegative |
| supplier_credit_amount | NUMERIC(18,2) | Nonnegative |

Supplier credit amounts and inventory carrying costs shall be recorded separately.

---

# 10. Customer Management

## 10.1 customers

| Column | Type | Constraint |
|---|---|---|
| customer_code | VARCHAR(50) | NN, UQ |
| full_name | VARCHAR(200) | NN |
| phone | VARCHAR(30) | NULL |
| email | VARCHAR(255) | NULL |
| customer_type | VARCHAR(20) | NN |
| notes | TEXT | NULL |
| is_active | BOOLEAN | Default true |
| archived_at | TIMESTAMPTZ | NULL |

Customer types:

- RETAIL
- WHOLESALE

Customer spending and outstanding balances shall be derived from transaction records.

Phone numbers shall not be globally unique because multiple customers may share a contact number.

## 10.2 customer_addresses

| Column | Type | Constraint |
|---|---|---|
| customer_id | UUID | FK customers, NN |
| address_type | VARCHAR(20) | NN |
| address_line_1 | TEXT | NN |
| address_line_2 | TEXT | NULL |
| city | VARCHAR(100) | NULL |
| state | VARCHAR(100) | NULL |
| postal_code | VARCHAR(20) | NULL |
| country | VARCHAR(100) | Default India |
| is_default | BOOLEAN | Default false |

Anonymous walk-in sales shall use a nullable customer reference rather than creating duplicate anonymous customer profiles.

---

# 11. Sales and Order Management

## 11.1 sales_orders

| Column | Type | Constraint |
|---|---|---|
| order_number | VARCHAR(50) | NN, UQ |
| customer_id | UUID | FK customers, NULL |
| order_date | TIMESTAMPTZ | NN |
| sales_channel | VARCHAR(30) | NN |
| sale_type | VARCHAR(20) | NN |
| status | VARCHAR(30) | NN |
| subtotal | NUMERIC(18,2) | Nonnegative |
| discount_amount | NUMERIC(18,2) | Nonnegative |
| shipping_charge | NUMERIC(18,2) | Nonnegative |
| total_amount | NUMERIC(18,2) | Nonnegative |
| delivery_address_snapshot | JSONB | NULL |
| notes | TEXT | NULL |
| created_by | UUID | FK users, NN |
| confirmed_at | TIMESTAMPTZ | NULL |
| completed_at | TIMESTAMPTZ | NULL |
| cancelled_at | TIMESTAMPTZ | NULL |

Order statuses:

- DRAFT
- CONFIRMED
- COMPLETED
- CANCELLED
- PARTIALLY_RETURNED
- RETURNED

Sales channels:

- CLINIC
- WHATSAPP
- PHONE
- OTHER

Sale types:

- RETAIL
- WHOLESALE

Payment status shall be derived separately from financial records.

## 11.2 sales_order_items

| Column | Type | Constraint |
|---|---|---|
| sales_order_id | UUID | FK sales_orders, NN |
| product_variant_id | UUID | FK product_variants, NN |
| quantity | NUMERIC(20,6) | Positive whole number |
| unit_price | NUMERIC(18,2) | Nonnegative |
| discount_amount | NUMERIC(18,2) | Nonnegative |
| line_total | NUMERIC(18,2) | Nonnegative |
| product_name_snapshot | VARCHAR(200) | NN |
| sku_snapshot | VARCHAR(100) | NN |
| variant_name_snapshot | VARCHAR(150) | NN |

Historical sales prices shall remain unchanged when product prices are updated.

## 11.3 sale_batch_allocations

Purpose: Preserve the actual batches used to complete sales.

| Column | Type | Constraint |
|---|---|---|
| sales_order_item_id | UUID | FK sales_order_items, NN |
| batch_id | UUID | FK inventory_batches, NN |
| stock_movement_id | UUID | FK stock_movements, NN, UQ |
| quantity | NUMERIC(20,6) | Greater than zero |
| applied_unit_cost | NUMERIC(20,6) | Nonnegative |
| total_cost | NUMERIC(20,6) | Nonnegative |

These records shall remain immutable after sale completion.

## 11.4 sales_invoices

| Column | Type | Constraint |
|---|---|---|
| invoice_number | VARCHAR(50) | NN, UQ |
| sales_order_id | UUID | FK sales_orders, NN, UQ |
| customer_id | UUID | FK customers, NULL |
| invoice_date | TIMESTAMPTZ | NN |
| due_date | DATE | NULL |
| subtotal | NUMERIC(18,2) | Nonnegative |
| discount_amount | NUMERIC(18,2) | Nonnegative |
| shipping_charge | NUMERIC(18,2) | Nonnegative |
| total_amount | NUMERIC(18,2) | Nonnegative |
| customer_snapshot | JSONB | NULL |
| business_snapshot | JSONB | NN |
| currency_code | VARCHAR(3) | Default INR |
| created_by | UUID | FK users, NN |

V1 invoices shall represent non-GST sales receipts.

A4 and thermal formats shall use the same invoice record.

## 11.5 sales_invoice_items

| Column | Type | Constraint |
|---|---|---|
| sales_invoice_id | UUID | FK sales_invoices, NN |
| sales_order_item_id | UUID | FK sales_order_items, NN |
| product_name | VARCHAR(200) | NN |
| variant_name | VARCHAR(150) | NN |
| sku | VARCHAR(100) | NN |
| quantity | NUMERIC(20,6) | Greater than zero |
| unit_price | NUMERIC(18,2) | Nonnegative |
| discount_amount | NUMERIC(18,2) | Nonnegative |
| line_total | NUMERIC(18,2) | Nonnegative |
| cost_of_goods_sold | NUMERIC(18,2) | Nonnegative |

## 11.6 sales_returns

| Column | Type | Constraint |
|---|---|---|
| return_number | VARCHAR(50) | NN, UQ |
| sales_invoice_id | UUID | FK sales_invoices, NN |
| return_date | TIMESTAMPTZ | NN |
| reason | TEXT | NN |
| total_credit_amount | NUMERIC(18,2) | Nonnegative |
| status | VARCHAR(20) | NN |
| created_by | UUID | FK users, NN |
| posted_at | TIMESTAMPTZ | NULL |

## 11.7 sales_return_items

| Column | Type | Constraint |
|---|---|---|
| sales_return_id | UUID | FK sales_returns, NN |
| sales_invoice_item_id | UUID | FK sales_invoice_items, NN |
| sale_batch_allocation_id | UUID | FK sale_batch_allocations, NN |
| quantity | NUMERIC(20,6) | Greater than zero |
| condition | VARCHAR(30) | NN |
| restock_batch_id | UUID | FK inventory_batches, NULL |
| credit_amount | NUMERIC(18,2) | Nonnegative |
| restored_inventory_cost | NUMERIC(20,6) | Nonnegative |

Return conditions:

- SELLABLE
- DAMAGED
- EXPIRED
- UNDER_REVIEW

Cumulative returned quantities shall not exceed originally sold quantities.

Only verified sellable returns may increase available stock.

Refunds shall be recorded separately through payment transactions.

## 11.8 sales_order_status_history

| Column | Type | Constraint |
|---|---|---|
| sales_order_id | UUID | FK sales_orders, NN |
| previous_status | VARCHAR(30) | NULL |
| new_status | VARCHAR(30) | NN |
| changed_by | UUID | FK users, NN |
| changed_at | TIMESTAMPTZ | NN |
| reason | TEXT | NULL |

---

# 12. Finance and Accounting

## 12.1 accounts

Purpose: Maintain the internal chart of accounts.

| Column | Type | Constraint |
|---|---|---|
| account_code | VARCHAR(30) | NN, UQ |
| account_name | VARCHAR(150) | NN |
| account_type | VARCHAR(30) | NN |
| parent_account_id | UUID | FK accounts, NULL |
| is_system_account | BOOLEAN | Default false |
| is_active | BOOLEAN | Default true |

Account types:

- ASSET
- LIABILITY
- EQUITY
- REVENUE
- EXPENSE

## 12.2 journal_entries

Purpose: Maintain financial transaction headers.

| Column | Type | Constraint |
|---|---|---|
| entry_number | VARCHAR(50) | NN, UQ |
| entry_date | DATE | NN |
| reference_type | VARCHAR(50) | NN |
| reference_id | UUID | NN |
| posting_type | VARCHAR(50) | NN |
| description | TEXT | NN |
| status | VARCHAR(20) | NN |
| reversal_of_id | UUID | FK journal_entries, NULL |
| created_by | UUID | FK users, NN |
| posted_at | TIMESTAMPTZ | NULL |

Reference type, reference ID and posting type shall uniquely identify each intended financial posting.

## 12.3 journal_entry_lines

Purpose: Maintain debit and credit amounts.

| Column | Type | Constraint |
|---|---|---|
| journal_entry_id | UUID | FK journal_entries, NN |
| account_id | UUID | FK accounts, NN |
| customer_id | UUID | FK customers, NULL |
| supplier_id | UUID | FK suppliers, NULL |
| debit_amount | NUMERIC(18,2) | Nonnegative |
| credit_amount | NUMERIC(18,2) | Nonnegative |
| description | TEXT | NULL |

Every line must contain either a positive debit or a positive credit, but not both.

Every posted journal entry must balance.

Cross-row balancing shall be enforced through the posting service and a suitable database-level deferred constraint mechanism.

Posted journal entries and their lines shall be immutable.

## 12.4 payments

Purpose: Record incoming and outgoing payment transactions.

| Column | Type | Constraint |
|---|---|---|
| payment_number | VARCHAR(50) | NN, UQ |
| customer_id | UUID | FK customers, NULL |
| supplier_id | UUID | FK suppliers, NULL |
| payment_direction | VARCHAR(10) | NN |
| payment_type | VARCHAR(30) | NN |
| payment_method | VARCHAR(20) | NN |
| payment_account_id | UUID | FK accounts, NN |
| amount | NUMERIC(18,2) | Greater than zero |
| payment_date | TIMESTAMPTZ | NN |
| transaction_reference | VARCHAR(150) | NULL |
| status | VARCHAR(20) | NN |
| reversal_of_id | UUID | FK payments, NULL |
| notes | TEXT | NULL |
| created_by | UUID | FK users, NN |

Payment directions:

- IN
- OUT

Payment methods:

- CASH
- UPI
- BANK_TRANSFER

Payment types include:

- CUSTOMER_PAYMENT
- SUPPLIER_PAYMENT
- CUSTOMER_REFUND
- SUPPLIER_REFUND
- EXPENSE_PAYMENT
- OWNER_CONTRIBUTION
- OWNER_DRAWING

The appropriate party and payment direction shall be validated according to payment type.

## 12.5 payment_allocations

Purpose: Associate payments with financial obligations.

| Column | Type | Constraint |
|---|---|---|
| payment_id | UUID | FK payments, NN |
| sales_invoice_id | UUID | FK sales_invoices, NULL |
| purchase_invoice_id | UUID | FK purchase_invoices, NULL |
| sales_return_id | UUID | FK sales_returns, NULL |
| purchase_return_id | UUID | FK purchase_returns, NULL |
| expense_id | UUID | FK expenses, NULL |
| allocated_amount | NUMERIC(18,2) | Greater than zero |

Exactly one allocation target shall be specified per allocation record.

Total active allocations shall not exceed the corresponding payment amount.

Allocations shall be validated against the payment direction, party and outstanding obligation.

## 12.6 credit_allocations

Purpose: Apply posted customer or supplier return credits to outstanding invoices without requiring an immediate cash refund.

| Column | Type | Constraint |
|---|---|---|
| sales_return_id | UUID | FK sales_returns, NULL |
| purchase_return_id | UUID | FK purchase_returns, NULL |
| sales_invoice_id | UUID | FK sales_invoices, NULL |
| purchase_invoice_id | UUID | FK purchase_invoices, NULL |
| allocated_amount | NUMERIC(18,2) | Greater than zero |

Each record shall reference exactly one compatible credit source and one invoice target.

Total credit allocations and refunds shall not exceed the available credit.

## 12.7 expense_categories

| Column | Type | Constraint |
|---|---|---|
| name | VARCHAR(150) | NN, UQ |
| account_id | UUID | FK accounts, NN |
| description | TEXT | NULL |
| is_active | BOOLEAN | Default true |

## 12.8 expenses

| Column | Type | Constraint |
|---|---|---|
| expense_number | VARCHAR(50) | NN, UQ |
| expense_category_id | UUID | FK expense_categories, NN |
| supplier_id | UUID | FK suppliers, NULL |
| expense_date | DATE | NN |
| due_date | DATE | NULL |
| amount | NUMERIC(18,2) | Greater than zero |
| description | TEXT | NN |
| status | VARCHAR(20) | NN |
| created_by | UUID | FK users, NN |
| posted_at | TIMESTAMPTZ | NULL |

Personal withdrawals shall be recorded as owner drawings rather than business operating expenses.

## 12.9 Initial Chart of Accounts

| Code | Account | Type |
|---|---|---|
| 1000 | Cash | ASSET |
| 1010 | Bank | ASSET |
| 1020 | Payment Clearing | ASSET |
| 1100 | Accounts Receivable | ASSET |
| 1110 | Supplier Advances | ASSET |
| 1200 | Finished Goods Inventory | ASSET |
| 1210 | Raw Material Inventory | ASSET |
| 1220 | Packaging Inventory | ASSET |
| 1230 | Bulk Product Inventory | ASSET |
| 2000 | Accounts Payable | LIABILITY |
| 2010 | Goods Received Not Invoiced | LIABILITY |
| 2020 | Customer Advances and Credits | LIABILITY |
| 3000 | Owner Capital | EQUITY |
| 3010 | Owner Drawings | EQUITY |
| 4000 | Sales Revenue | REVENUE |
| 4010 | Sales Returns and Discounts | REVENUE |
| 4020 | Shipping Revenue | REVENUE |
| 5000 | Cost of Goods Sold | EXPENSE |
| 5010 | Inventory Losses | EXPENSE |
| 5020 | Purchase Price Variance | EXPENSE |
| 6000 | Operating Expenses | EXPENSE |
| 6010 | Shipping Expenses | EXPENSE |
| 6020 | Utilities | EXPENSE |
| 6030 | Marketing Expenses | EXPENSE |

The initial chart of accounts is a proposed internal management accounting structure and shall be reviewed before production use.

---

# 13. Supporting Infrastructure

## 13.1 attachments

Purpose: Maintain metadata for stored files.

| Column | Type | Constraint |
|---|---|---|
| object_key | TEXT | NN, UQ |
| original_filename | VARCHAR(255) | NN |
| content_type | VARCHAR(100) | NN |
| file_size_bytes | BIGINT | Positive |
| checksum | VARCHAR(128) | NULL |
| uploaded_by | UUID | FK users, NN |
| is_private | BOOLEAN | Default true |
| status | VARCHAR(20) | NN |

Files shall be stored in object storage rather than directly in PostgreSQL.

## 13.2 attachment_links

Purpose: Associate attachments with supported business records.

| Column | Type | Constraint |
|---|---|---|
| attachment_id | UUID | FK attachments, NN |
| entity_type | VARCHAR(50) | NN |
| entity_id | UUID | NN |
| document_type | VARCHAR(50) | NN |
| description | TEXT | NULL |

The service layer shall validate polymorphic entity references.

## 13.3 material_quality_records

Purpose: Maintain basic material and supplier quality documentation.

| Column | Type | Constraint |
|---|---|---|
| inventory_item_id | UUID | FK inventory_items, NN |
| batch_id | UUID | FK inventory_batches, NULL |
| supplier_id | UUID | FK suppliers, NULL |
| inspection_date | DATE | NULL |
| quality_status | VARCHAR(30) | NN |
| notes | TEXT | NULL |
| recorded_by | UUID | FK users, NN |

Supporting quality documents shall be associated through attachment links.

This is not a complete manufacturing quality control module.

## 13.4 notifications

| Column | Type | Constraint |
|---|---|---|
| user_id | UUID | FK users, NN |
| notification_type | VARCHAR(50) | NN |
| title | VARCHAR(200) | NN |
| message | TEXT | NN |
| reference_type | VARCHAR(50) | NULL |
| reference_id | UUID | NULL |
| deduplication_key | VARCHAR(255) | NULL |
| severity | VARCHAR(20) | NN |
| read_at | TIMESTAMPTZ | NULL |
| resolved_at | TIMESTAMPTZ | NULL |

A partial unique index shall prevent duplicate unresolved notifications with the same deduplication key.

## 13.5 idempotency_keys

Purpose: Prevent repeated critical requests from generating duplicate transactions.

| Column | Type | Constraint |
|---|---|---|
| user_id | UUID | FK users, NN |
| operation | VARCHAR(100) | NN |
| idempotency_key | VARCHAR(255) | NN |
| request_hash | VARCHAR(128) | NN |
| resource_id | UUID | NULL |
| response_status | INTEGER | NULL |
| response_body | JSONB | NULL |
| expires_at | TIMESTAMPTZ | NN |

User, operation and idempotency key shall form a unique combination.

Critical idempotency records shall be committed atomically with the corresponding business transaction.

Permanent transaction uniqueness constraints shall remain effective after temporary idempotency records expire.

## 13.6 import_jobs

Purpose: Track bulk Excel and CSV imports.

| Column | Type | Constraint |
|---|---|---|
| attachment_id | UUID | FK attachments, NN |
| import_type | VARCHAR(50) | NN |
| status | VARCHAR(20) | NN |
| total_rows | INTEGER | Nonnegative |
| successful_rows | INTEGER | Nonnegative |
| failed_rows | INTEGER | Nonnegative |
| error_summary | JSONB | NULL |
| created_by | UUID | FK users, NN |
| completed_at | TIMESTAMPTZ | NULL |

---

# 14. Inventory Calculation Rules

## 14.1 Physical Stock

Physical stock equals the sum of current quantities across all batches belonging to an inventory item.

The same quantity must reconcile with the cumulative stock movement ledger.

## 14.2 Eligible Stock

Eligible stock includes batches that:

- Have positive physical quantity.
- Are available for the intended operation.
- Are not damaged or quarantined.
- Are not expired.
- Have verified expiry information when required.

## 14.3 Available Stock

Available Stock = Eligible Physical Stock - Active Reserved Stock

Reserved quantities shall be calculated from active reservation records.

Blocked stock shall not be included in available stock.

## 14.4 Moving Weighted Average Cost

New Inventory Value = Existing Inventory Value + Incoming Inventory Value

New Average Unit Cost = New Inventory Value / New Physical Quantity

Example:

- Existing stock: 20 units at ₹100.
- Incoming stock: 30 units at ₹150.
- Total quantity: 50 units.
- Total inventory value: ₹6,500.
- Weighted average unit cost: ₹130.

If 10 units are sold:

- Cost of goods sold: ₹1,300.
- Remaining stock: 40 units.
- Remaining inventory value: ₹5,200.

FIFO shall determine the physical batches consumed.

Moving weighted average shall determine the financial cost.

## 14.5 Zero Quantity Handling

When inventory quantity becomes zero:

- Inventory value shall reconcile to zero.
- Average unit cost shall be reset to zero.
- Any remaining rounding difference shall be resolved through the final stock movement and corresponding accounting posting.

## 14.6 Historical Returns

Sellable customer returns shall restore inventory using the original recorded sale cost.

The returned cost and quantity shall participate in the new moving weighted average calculation.

Non-sellable returns shall follow the documented loss and disposal policy.

## 14.7 Blocked Inventory Valuation

Blocking a batch shall not automatically remove its inventory value.

Physical stock, sellable stock and financial carrying value are separate concepts.

Any required write-down or write-off shall generate a traceable accounting adjustment.

---

# 15. Database Relationships

| Parent Entity | Child Entity | Cardinality |
|---|---|---|
| roles | users | One-to-many |
| users | user_sessions | One-to-many |
| categories | categories | One-to-many |
| categories | products | One-to-many |
| products | product_variants | One-to-many |
| product_variants | inventory_items | One-to-zero-or-one |
| inventory_items | inventory_balances | One-to-one |
| inventory_items | inventory_batches | One-to-many |
| inventory_batches | stock_movements | One-to-many |
| inventory_batches | stock_reservations | One-to-many |
| inventory_batches | batch_status_history | One-to-many |
| suppliers | supplier_items | One-to-many |
| suppliers | purchase_orders | One-to-many |
| purchase_orders | purchase_order_items | One-to-many |
| purchase_orders | goods_receipts | One-to-many |
| goods_receipts | goods_receipt_items | One-to-many |
| suppliers | purchase_invoices | One-to-many |
| purchase_invoices | purchase_invoice_items | One-to-many |
| purchase_invoice_items | goods_receipt_items | Many-to-many through receipt matches |
| customers | sales_orders | One-to-many |
| customers | customer_addresses | One-to-many |
| sales_orders | sales_order_items | One-to-many |
| sales_order_items | stock_reservations | One-to-many |
| sales_order_items | sale_batch_allocations | One-to-many |
| sales_orders | sales_invoices | One-to-zero-or-one |
| sales_invoices | sales_invoice_items | One-to-many |
| sales_invoices | sales_returns | One-to-many |
| sales_returns | sales_return_items | One-to-many |
| stock_conversions | stock_conversion_lines | One-to-many |
| journal_entries | journal_entry_lines | One-to-many |
| accounts | journal_entry_lines | One-to-many |
| payments | payment_allocations | One-to-many |
| expense_categories | expenses | One-to-many |
| attachments | attachment_links | One-to-many |

The complete relationship diagram shall be maintained in 06_ER_Diagram.md.

---

# 16. Database Constraints

## 16.1 Unique Constraints

- User email.
- Role code.
- Product variant SKU.
- Inventory item code.
- Internal batch code.
- Supplier code.
- Customer code.
- Purchase order number.
- Goods receipt number.
- Sales order number.
- Sales invoice number.
- Return numbers.
- Conversion number.
- Payment number.
- Journal entry number.
- Account code.
- Supplier invoice number per supplier.
- One inventory balance per inventory item.
- One inventory item per finished product variant.
- One sales invoice per completed sales order.

## 16.2 Check Constraints

- Physical stock must not be negative.
- Batch quantities must not be negative.
- Inventory value must not be negative.
- Unit costs must not be negative.
- Prices must not be negative.
- Required transaction quantities must be positive.
- Count-based quantities must be whole numbers.
- Discounts must not exceed applicable amounts.
- Expiry date must not precede manufacturing date when both are known.
- Debit and credit amounts must not be negative.
- Journal lines must contain exactly one positive debit or credit.
- Payment allocations must specify exactly one target.
- Category and inventory type values must be valid.

## 16.3 Cross-Record Constraints

The following require transactional service validation, database triggers, composite foreign keys or appropriate deferred constraints:

- Batch and inventory item consistency.
- Product and variant consistency.
- Supplier and purchase order consistency.
- Reserved quantity not exceeding eligible stock.
- Invoice matching quantities not exceeding received quantities.
- Returned quantity not exceeding sold quantity.
- Payment allocations not exceeding payment amounts.
- Return credits not exceeding available credit.
- Posted journal entries balancing.
- Inventory balance reconciliation.
- Prevention of category hierarchy cycles.
- Valid polymorphic entity references.

Ordinary PostgreSQL CHECK constraints shall not be used to enforce aggregate conditions across multiple rows.

---

# 17. Indexing Strategy

| Table | Indexed Columns | Purpose |
|---|---|---|
| products | category_id, is_active | Catalogue filtering |
| products | name | Product lookup |
| product_variants | product_id | Variant lookup |
| product_variants | sku | Unique SKU lookup |
| inventory_items | item_type, is_active | Inventory filtering |
| inventory_batches | inventory_item_id, received_at, id | FIFO allocation |
| inventory_batches | expiry_date | Expiry reports |
| stock_movements | inventory_item_id, posted_at | Stock history |
| stock_movements | batch_id, posted_at | Batch history |
| stock_movements | reference_type, reference_id | Transaction traceability |
| stock_reservations | batch_id, status | Active reservation lookup |
| stock_reservations | sales_order_item_id | Order allocation lookup |
| purchase_orders | supplier_id, order_date | Supplier purchase history |
| purchase_invoices | supplier_id, due_date | Supplier outstanding reports |
| sales_orders | customer_id, order_date | Customer purchase history |
| sales_orders | status, order_date | Pending orders |
| sales_invoices | invoice_date | Sales reports |
| sales_invoices | customer_id, due_date | Customer outstanding reports |
| customers | phone | Customer lookup |
| payments | payment_date | Payment history |
| journal_entries | entry_date, status | Financial reporting |
| journal_entry_lines | account_id, journal_entry_id | Account ledger |
| notifications | user_id, read_at | Notification retrieval |
| audit_logs | entity_type, entity_id | Audit history |
| audit_logs | created_at | Activity reporting |

Unique constraints and primary keys already create supporting indexes in PostgreSQL.

Additional indexes shall be introduced only where query patterns justify them.

Partial indexes may be used for active reservations and available batches.

Substring product search may use PostgreSQL trigram indexes if required by performance testing.

---

# 18. Transaction Management

## 18.1 Sale Completion

The sale completion transaction shall:

1. Lock the relevant sales order.
2. Lock affected inventory balance records in a consistent order.
3. Validate active reservations.
4. Revalidate batch eligibility.
5. Reallocate eligible stock if necessary.
6. Calculate the current weighted average cost.
7. Deduct physical batch quantities.
8. Update inventory balances.
9. Create stock movements.
10. Consume stock reservations.
11. Create immutable batch allocations.
12. Create sales invoice records.
13. Post revenue and COGS journal entries.
14. Record any associated payment.
15. Update order status.
16. Record audit information.
17. Commit the complete transaction.

Any failure before commit shall roll back all associated changes.

## 18.2 Goods Receipt

The goods receipt transaction shall:

1. Validate supplier and purchase order.
2. Validate received quantities.
3. Lock affected inventory balances.
4. Create inventory batches.
5. Record stock movements.
6. Recalculate weighted average costs.
7. Update purchase order status.
8. Post inventory and clearing-account journal entries.
9. Commit the transaction.

## 18.3 Stock Conversion

The conversion transaction shall:

1. Validate input and output quantities.
2. Lock affected inventory balances.
3. Validate input batches and availability.
4. Calculate consumed inventory costs.
5. Deduct input stock.
6. Record conversion-related wastage.
7. Create finished goods batches.
8. Transfer applicable inventory value.
9. Create stock movement records.
10. Create accounting entries.
11. Commit the transaction.

## 18.4 Concurrency Strategy

PostgreSQL READ COMMITTED isolation with explicit row-level locking is the proposed initial approach.

All stock-changing operations shall lock the relevant inventory balance rows before modifying quantities, reservations or costs.

Locks shall be acquired in a deterministic order.

Batch eligibility changes shall follow the same locking protocol.

The system shall revalidate business conditions after acquiring locks.

## 18.5 Idempotency

Critical posting operations shall use idempotency keys and permanent transaction uniqueness constraints.

A repeated request must not produce duplicate:

- Sales invoices.
- Stock deductions.
- Goods receipts.
- Payments.
- Journal entries.
- Stock conversions.
- Returns.

---

# 19. Financial Reporting Rules

Financial reports shall use posted journal entries.

Draft transactions shall not affect financial reports.

## 19.1 Gross Profit

Gross Profit = Net Sales Revenue - Cost of Goods Sold

## 19.2 Net Profit

Net Profit = Recognized Revenue - Recognized Expenses

Net profit shall reflect only the transactions and adjustments recorded in the system.

## 19.3 Customer Outstanding Balance

Customer outstanding balances shall reconcile posted invoices, applied payments, return credits and opening receivable balances.

## 19.4 Supplier Outstanding Balance

Supplier outstanding balances shall reconcile posted supplier invoices, applied payments, supplier credits and opening payable balances.

## 19.5 Inventory Reconciliation

The following values shall be reconciled periodically:

- Inventory movement ledger quantity.
- Inventory batch quantity.
- Inventory balance quantity.
- Inventory movement ledger value.
- Inventory balance value.
- Relevant general ledger inventory account balances.

---

# 20. Database Security

- Database credentials shall remain on the backend.
- Connections shall use encrypted transport.
- Application access shall use least-privilege database permissions.
- Migration credentials shall be separated from routine application credentials where practical.
- Development and production databases shall be separate.
- Production data shall not be used in automated tests.
- Password hashes and session hashes shall not appear in API responses.
- Sensitive information shall not appear in application logs.
- Posted inventory and accounting records shall be protected against unauthorized updates and deletion.
- Backup files shall be encrypted and access-controlled.

---

# 21. Migration Strategy

Database changes shall be managed using Alembic.

Proposed migration sequence:

| Migration Group | Tables and Changes |
|---|---|
| 001 | Roles, users, sessions and attachments |
| 002 | Business settings and audit logs |
| 003 | Categories, units, products, variants and images |
| 004 | Suppliers and inventory item catalogue |
| 005 | Inventory balances, batches, movements and adjustments |
| 006 | Accounting accounts and journal structures |
| 007 | Purchase orders, goods receipts, invoices and returns |
| 008 | Stock conversions and quality records |
| 009 | Customers, addresses, sales orders and reservations |
| 010 | Sales invoices, batch allocations and sales returns |
| 011 | Expenses, payments and financial allocations |
| 012 | Notifications, idempotency and import records |
| 013 | Additional constraints, indexes and reconciliation safeguards |

Actual migration revisions may differ based on implementation dependencies.

Core inventory and accounting integrity safeguards must be installed before real business transactions are enabled.

---

# 22. Initial Seed Data

The development database shall contain:

- OWNER authorization role.
- Initial measurement units.
- Initial chart of accounts.
- Default business settings.
- Default expense categories.
- Supported transaction statuses.
- Dummy product and inventory records for testing.

The initial owner account shall be created through a secure initialization process.

Default production passwords shall not be committed to source control.

---

# 23. Data Migration

Existing handwritten business records shall be migrated through controlled import templates.

Migration stages:

1. Prepare product catalogue.
2. Prepare product variants and SKU records.
3. Prepare raw material catalogue.
4. Prepare packaging and bulk item catalogue.
5. Prepare supplier records.
6. Verify physical inventory quantities.
7. Verify batch and expiry information.
8. Establish opening inventory costs.
9. Prepare customer records.
10. Establish opening receivable balances.
11. Establish opening payable balances.
12. Establish opening cash and bank balances.
13. Post opening inventory and accounting entries.
14. Reconcile migrated records.
15. Obtain business owner approval.

Unknown expiry dates shall not be fabricated.

Unknown inventory costs shall require a documented valuation decision before production posting.

---

# 24. Backup and Recovery

The database recovery strategy shall include:

- Automated database backups.
- Independent encrypted backup copies.
- Controlled retention.
- Periodic restoration testing.
- Schema migration backups where required.
- Documented recovery procedures.

Backup frequency, retention and production recovery objectives remain subject to infrastructure selection and testing.

---

# 25. Deferred Database Entities

The following entities are not required in V1:

- formulations
- formulation_versions
- formulation_ingredients
- bill_of_materials
- production_orders
- manufacturing_batches
- production_yields
- warehouse_locations
- inventory_transfers
- employee_permissions
- customer_loyalty_points
- product_bundles
- online_store_sessions
- shipping_integrations
- ai_agents
- ai_agent_tasks
- ai_approval_requests
- demand_forecasts

Future entities shall integrate with the existing inventory and financial engines rather than replacing them.

---

# 26. Pending Technical Decisions

The following require detailed implementation review:

- Final authentication implementation.
- Exact decimal rounding and residual allocation policy.
- Supplier invoice price variance handling.
- Opening balance posting and migration procedures.
- Treatment of customer and supplier advances.
- Refund and return accounting policies.
- Inventory write-down and disposal policies.
- Partial batch damage and quarantine handling.
- Manual conversion wastage valuation.
- Offline cache retention.
- Sample and giveaway handling.
- Database connection pooling configuration.
- Backup infrastructure.
- Object storage provider.
- Database-level enforcement of posted-record immutability.

These decisions shall be documented before the relevant production workflows are enabled.

---

# 27. Database Acceptance Criteria

The database implementation shall be accepted when:

- All required tables are created through migrations.
- Primary and foreign key constraints operate correctly.
- Duplicate SKU values are rejected.
- Invalid quantities are rejected.
- Negative stock is prevented.
- FIFO allocation selects eligible batches correctly.
- Weighted average costs are calculated correctly.
- Inventory quantities and values reconcile.
- Concurrent requests cannot oversell stock.
- Duplicate transactions cannot generate duplicate postings.
- Every posted journal entry balances.
- Purchase and sales records preserve historical prices.
- Archived records retain historical relationships.
- Transaction reversals preserve original records.
- Database backups can be successfully restored.

---

End of Database Design Document.