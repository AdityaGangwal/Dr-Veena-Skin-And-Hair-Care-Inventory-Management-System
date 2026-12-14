# API Specification — Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| API Version | V1 |
| Architecture | REST API |
| Backend | FastAPI |
| Data Format | JSON |
| Author | Aditya Gangwal |
| Date | 14 December 2026 |
| Status | Proposed API Contract |

---

# 1. Purpose

This document defines the application programming interfaces for Veena Business OS V1.0.

The API shall provide a secure communication interface between the Next.js frontend, FastAPI backend and future authorized integrations.

All business operations shall comply with the approved requirements, database design and system architecture.

# 2. API Design Principles

- REST-based resource organization.
- Consistent endpoint naming.
- Versioned API paths.
- JSON request and response bodies.
- Server-side validation.
- Authentication and authorization.
- Atomic business transactions.
- Idempotent critical operations.
- Consistent error responses.
- Pagination and filtering.
- Historical transaction preservation.
- Automatically generated OpenAPI documentation.
- Separation of frontend presentation and backend business logic.

# 3. Base URL

Development:

```text
http://localhost:8000/api/v1
```

Production:

```text
https://<application-domain>/api/v1
```

The production domain and hosting configuration remain to be finalized.

# 4. API Conventions

## 4.1 Resource Naming

- Use plural resource names.
- Use lowercase URL paths.
- Use hyphens between multiple words.
- Use UUIDs for resource identifiers.
- Use query parameters for filtering and pagination.
- Use explicit action endpoints for business state transitions.

Examples:

```text
GET /products
GET /products/{product_id}
POST /orders/{order_id}/confirm
POST /orders/{order_id}/complete
POST /products/{product_id}/archive
```

All endpoint paths in this document are relative to `/api/v1` unless otherwise stated.

## 4.2 Data Representation

| Data | Representation |
|---|---|
| Identifiers | UUID strings |
| Monetary values | Decimal strings |
| Inventory quantities | Decimal strings |
| Dates | YYYY-MM-DD |
| Timestamps | ISO 8601 with timezone |
| Currency | INR |
| Boolean values | true or false |
| Optional values | null |
| Status values | Defined uppercase enumerations |

Example:

```json
{
  "quantity": "10.000000",
  "unit_price": "250.00",
  "total_amount": "2500.00",
  "currency": "INR"
}
```

Decimal strings shall prevent unintended floating-point precision loss during API serialization.

The backend shall perform authoritative calculations using Decimal arithmetic.

## 4.3 Standard Success Response

```json
{
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Hair Growth Oil"
  }
}
```

## 4.4 Paginated Response

```json
{
  "data": [],
  "pagination": {
    "page": 1,
    "page_size": 25,
    "total_items": 60,
    "total_pages": 3
  }
}
```

Default page size: 25.

Proposed maximum page size: 100.

## 4.5 Error Response

```json
{
  "error": {
    "code": "INSUFFICIENT_STOCK",
    "message": "The requested quantity exceeds available stock.",
    "request_id": "example-request-id",
    "details": {
      "requested_quantity": "10",
      "available_quantity": "6"
    }
  }
}
```

Internal exceptions, SQL statements, credentials and stack traces shall not be exposed.

# 5. HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Successful operation |
| 201 | Resource created |
| 204 | Successful operation without response body |
| 400 | Invalid business request |
| 401 | Authentication required |
| 403 | Access denied |
| 404 | Resource not found |
| 409 | Business or resource conflict |
| 413 | Uploaded file exceeds permitted size |
| 415 | Unsupported file format |
| 422 | Request validation failed |
| 429 | Rate limit exceeded |
| 500 | Unexpected server error |
| 503 | Service temporarily unavailable |

# 6. Authentication API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /auth/login | Authenticate owner |
| POST | /auth/logout | Revoke current session |
| GET | /auth/me | Retrieve current user |
| POST | /auth/change-password | Change password |
| GET | /auth/sessions | Retrieve active sessions |
| POST | /auth/sessions/{id}/revoke | Revoke a session |

## 6.1 Login Request

```json
{
  "email": "owner@example.com",
  "password": "example-password"
}
```

## 6.2 Login Response

```json
{
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "full_name": "Business Owner",
    "role": "OWNER"
  }
}
```

The proposed authentication implementation shall use secure server-managed session cookies.

Authentication tokens shall not be returned in ordinary response bodies or stored in browser localStorage.

## 6.3 Authentication Rules

- V1 shall support one owner account.
- Public account registration shall not be available.
- Login attempts shall be rate-limited.
- Protected endpoints shall validate active sessions.
- Password hashes shall never appear in responses.
- Logout shall revoke the current session.
- State-changing cookie-authenticated requests shall require appropriate CSRF protection.
- The initial owner account shall be created through a secure initialization process.

# 7. Business Settings API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /settings/business | Retrieve business profile |
| PATCH | /settings/business | Update business profile |
| GET | /settings/receipts | Retrieve receipt configuration |
| PATCH | /settings/receipts | Update receipt configuration |
| GET | /settings/notifications | Retrieve alert preferences |
| PATCH | /settings/notifications | Update alert preferences |
| GET | /audit-logs | Retrieve business activity history |

Business settings shall include branding, business contact information, receipt configuration, expiry alert thresholds and permitted application preferences.

# 8. Dashboard API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /dashboard/summary | Retrieve business KPIs |
| GET | /dashboard/sales-trend | Retrieve sales trend |
| GET | /dashboard/top-products | Retrieve best-selling products |
| GET | /dashboard/inventory-summary | Retrieve inventory overview |
| GET | /dashboard/alerts | Retrieve important alerts |
| GET | /dashboard/recent-activity | Retrieve recent transactions |

## 8.1 Dashboard Summary Response

```json
{
  "data": {
    "revenue": "38450.00",
    "gross_profit": "17500.00",
    "total_products": 60,
    "total_variants": 95,
    "finished_goods_value": "45000.00",
    "raw_material_value": "12000.00",
    "packaging_value": "6000.00",
    "bulk_product_value": "8000.00",
    "low_stock_items": 5,
    "expiring_batches": 3,
    "pending_orders": 4,
    "customer_outstanding": "6500.00",
    "supplier_outstanding": "4200.00",
    "currency": "INR"
  }
}
```

All example values are illustrative.

Dashboard financial values shall be derived from posted transactions.

# 9. Product Catalogue API

## 9.1 Categories

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /categories | Retrieve categories |
| POST | /categories | Create category |
| PATCH | /categories/{id} | Update category |
| POST | /categories/{id}/archive | Archive category |

## 9.2 Measurement Units

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /units | Retrieve supported units |
| POST | /units/convert | Convert compatible quantities |

## 9.3 Products

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /products | Retrieve products |
| POST | /products | Create product |
| GET | /products/{id} | Retrieve product details |
| PATCH | /products/{id} | Update product |
| POST | /products/{id}/archive | Archive product |
| POST | /products/{id}/restore | Restore archived product |
| POST | /products/{id}/images | Associate product image |
| DELETE | /products/{id}/images/{image_id} | Remove image association |

## 9.4 Product Variants

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /products/{id}/variants | Retrieve product variants |
| POST | /products/{id}/variants | Create variant |
| GET | /variants/{id} | Retrieve variant |
| PATCH | /variants/{id} | Update variant |
| POST | /variants/{id}/archive | Archive variant |
| POST | /variants/{id}/restore | Restore variant |

## 9.5 Product Creation Request

```json
{
  "name": "Hair Growth Oil",
  "category_id": "550e8400-e29b-41d4-a716-446655440001",
  "description": "Hair care product",
  "brand_name": "Dr. Veena's Skin & Hair Care"
}
```

## 9.6 Variant Creation Request

```json
{
  "variant_name": "100 ml",
  "size_value": "100",
  "size_unit_id": "550e8400-e29b-41d4-a716-446655440002",
  "sku": null,
  "retail_price": "399.00",
  "wholesale_price": "320.00",
  "mrp": "450.00",
  "reorder_level": "10",
  "expiry_required": true
}
```

If SKU is omitted or null, the backend shall generate a unique SKU.

Creating a sellable variant shall also initialize its associated inventory item and inventory balance within one database transaction.

## 9.7 Validation Rules

- Product name is mandatory.
- Category must exist and be active.
- SKU must be unique.
- Variant size must be positive.
- Prices must be nonnegative.
- Measurement units must be valid.
- Archived products shall retain historical references.
- Products with unresolved stock or active reservations shall not be archived without appropriate resolution.

# 10. Central Inventory API

## 10.1 Inventory Items

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /inventory/items | Retrieve inventory items |
| POST | /inventory/items | Create non-finished inventory item |
| GET | /inventory/items/{id} | Retrieve inventory details |
| PATCH | /inventory/items/{id} | Update inventory metadata |
| POST | /inventory/items/{id}/archive | Archive inventory item |
| GET | /inventory/items/{id}/balance | Retrieve stock and value |
| GET | /inventory/items/{id}/batches | Retrieve item batches |
| GET | /inventory/items/{id}/movements | Retrieve movement history |

Finished goods inventory identities shall be created through product variant creation.

The inventory creation endpoint shall support raw materials, packaging materials and bulk products.

## 10.2 Inventory Item Request

```json
{
  "name": "Empty 100 ml Bottle",
  "item_type": "PACKAGING",
  "category_id": "550e8400-e29b-41d4-a716-446655440003",
  "base_unit_id": "550e8400-e29b-41d4-a716-446655440004",
  "reorder_level": "50",
  "expiry_required": false
}
```

## 10.3 Inventory Balance Response

```json
{
  "data": {
    "inventory_item_id": "550e8400-e29b-41d4-a716-446655440005",
    "item_code": "VN-HGO-100ML",
    "physical_quantity": "100",
    "eligible_quantity": "85",
    "reserved_quantity": "20",
    "blocked_quantity": "15",
    "available_quantity": "65",
    "average_unit_cost": "130.000000",
    "inventory_value": "13000.00",
    "unit": "pcs"
  }
}
```

Available quantity shall exclude blocked stock and active reservations against eligible batches.

Reservations that become ineligible shall be identified for reallocation or resolution.

## 10.4 Inventory Batches

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /inventory/batches | Retrieve inventory batches |
| GET | /inventory/batches/{id} | Retrieve batch details |
| POST | /inventory/batches/{id}/verify-expiry | Verify expiry information |
| POST | /inventory/batches/{id}/block | Block batch |
| POST | /inventory/batches/{id}/release | Release eligible blocked batch |
| GET | /inventory/batches/{id}/history | Retrieve batch status history |

Batch quantities shall not be directly editable.

Batch creation shall occur through approved inventory transactions such as opening stock, goods receipts, adjustments and conversions.

## 10.5 Stock Operations

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /inventory/opening-stock | Post opening inventory |
| GET | /inventory/movements | Retrieve movement ledger |
| GET | /inventory/reservations | Retrieve stock reservations |
| GET | /inventory/adjustments | Retrieve adjustments |
| POST | /inventory/adjustments | Create adjustment draft |
| GET | /inventory/adjustments/{id} | Retrieve adjustment |
| PATCH | /inventory/adjustments/{id} | Update adjustment draft |
| POST | /inventory/adjustments/{id}/post | Post adjustment |
| POST | /inventory/adjustments/{id}/reverse | Reverse eligible adjustment |
| POST | /inventory/adjustments/{id}/cancel | Cancel draft adjustment |
| GET | /inventory/low-stock | Retrieve low-stock items |
| GET | /inventory/expiry-alerts | Retrieve expiry-related alerts |
| GET | /inventory/valuation | Retrieve inventory valuation |

## 10.6 Inventory Business Rules

- FIFO shall determine eligible physical batch allocation.
- Moving weighted average shall determine financial costing.
- Negative stock shall be prohibited.
- Expired stock shall be blocked.
- Required but unverified expiry information shall block stock usage.
- Non-expiring packaging may use NOT_APPLICABLE.
- Posted stock movements shall remain immutable.
- Damage, wastage, samples and consumption shall use documented inventory movement operations.
- All stock changes shall use the central inventory service.
- Direct balance modification endpoints shall not exist.

# 11. Manual Stock Conversion API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /conversions | Retrieve conversion history |
| POST | /conversions | Create conversion draft |
| GET | /conversions/{id} | Retrieve conversion details |
| PATCH | /conversions/{id} | Update draft conversion |
| POST | /conversions/{id}/preview | Preview quantities and costs |
| POST | /conversions/{id}/post | Execute stock conversion |
| POST | /conversions/{id}/cancel | Cancel draft |
| POST | /conversions/{id}/reverse | Reverse eligible conversion |

## 11.1 Conversion Request

```json
{
  "conversion_date": "2026-12-14",
  "inputs": [
    {
      "inventory_item_id": "550e8400-e29b-41d4-a716-446655440010",
      "quantity": "5000"
    },
    {
      "inventory_item_id": "550e8400-e29b-41d4-a716-446655440011",
      "quantity": "50"
    }
  ],
  "outputs": [
    {
      "inventory_item_id": "550e8400-e29b-41d4-a716-446655440012",
      "quantity": "50",
      "expiry_date": null
    }
  ],
  "wastage": [],
  "notes": "Manual bulk hair oil packaging"
}
```

The backend shall allocate eligible input batches using FIFO.

Output batches requiring expiry information shall remain blocked until verified.

## 11.2 Conversion Rules

- Draft conversions shall not modify stock.
- Input quantities shall be validated.
- Output quantities shall be positive.
- Actual consumption shall be recorded.
- Wastage shall not be deducted twice.
- Inventory value transfers shall reconcile.
- Input-to-output batch traceability shall be maintained.
- Posting shall execute atomically.
- Reversal shall be rejected when downstream transactions make direct reversal unsafe.

Automated formulations and manufacturing remain outside V1.

# 12. Supplier API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /suppliers | Retrieve suppliers |
| POST | /suppliers | Create supplier |
| GET | /suppliers/{id} | Retrieve supplier details |
| PATCH | /suppliers/{id} | Update supplier |
| POST | /suppliers/{id}/archive | Archive supplier |
| GET | /suppliers/{id}/items | Retrieve supplier catalogue |
| POST | /suppliers/{id}/items | Associate supplied item |
| PATCH | /suppliers/{id}/items/{item_id} | Update supplier item |
| GET | /suppliers/{id}/price-history | Retrieve purchase price history |
| GET | /suppliers/{id}/purchases | Retrieve purchase history |
| GET | /suppliers/{id}/outstanding | Retrieve outstanding balance |
| GET | /suppliers/{id}/statement | Retrieve supplier statement |
| GET | /suppliers/{id}/performance | Retrieve supplier performance |

# 13. Procurement API

## 13.1 Purchase Orders

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /purchase-orders | Retrieve purchase orders |
| POST | /purchase-orders | Create purchase order |
| GET | /purchase-orders/{id} | Retrieve purchase order |
| PATCH | /purchase-orders/{id} | Update draft |
| POST | /purchase-orders/{id}/confirm | Confirm purchase order |
| POST | /purchase-orders/{id}/cancel | Cancel permitted order |
| POST | /purchase-orders/{id}/close | Close remaining unreceived quantity |

## 13.2 Purchase Order Request

```json
{
  "supplier_id": "550e8400-e29b-41d4-a716-446655440020",
  "order_date": "2026-12-14",
  "expected_delivery_date": "2026-12-18",
  "items": [
    {
      "inventory_item_id": "550e8400-e29b-41d4-a716-446655440021",
      "purchase_unit_id": "550e8400-e29b-41d4-a716-446655440022",
      "quantity": "5",
      "unit_price": "500.00",
      "discount_amount": "0.00"
    }
  ]
}
```

The backend shall calculate normalized quantities and purchase totals.

## 13.3 Goods Receipts

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /goods-receipts | Retrieve goods receipts |
| POST | /goods-receipts | Create receipt draft |
| GET | /goods-receipts/{id} | Retrieve receipt |
| PATCH | /goods-receipts/{id} | Update draft receipt |
| POST | /goods-receipts/{id}/post | Receive stock |
| POST | /goods-receipts/{id}/cancel | Cancel draft |
| POST | /goods-receipts/{id}/reverse | Reverse eligible receipt |

Goods receipt requests shall include supplier, optional purchase order, receipt date, item quantities, purchase units, provisional costs and batch information.

Partial deliveries shall be supported.

## 13.4 Supplier Invoices

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /purchase-invoices | Retrieve supplier invoices |
| POST | /purchase-invoices | Create invoice draft |
| GET | /purchase-invoices/{id} | Retrieve invoice |
| PATCH | /purchase-invoices/{id} | Update draft |
| POST | /purchase-invoices/{id}/matches | Match receipt lines |
| POST | /purchase-invoices/{id}/post | Post supplier invoice |
| POST | /purchase-invoices/{id}/reverse | Reverse eligible invoice |
| GET | /purchase-invoices/{id}/payments | Retrieve allocated payments |

## 13.5 Purchase Returns

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /purchase-returns | Retrieve purchase returns |
| POST | /purchase-returns | Create return draft |
| GET | /purchase-returns/{id} | Retrieve return |
| PATCH | /purchase-returns/{id} | Update return draft |
| POST | /purchase-returns/{id}/post | Post supplier return |
| POST | /purchase-returns/{id}/reverse | Reverse eligible return |

## 13.6 Procurement Rules

- Purchase orders shall not increase physical inventory.
- Posting goods receipts shall increase inventory.
- Supplier invoices shall establish financial obligations.
- Payments shall settle applicable obligations.
- Purchase quantities and receipt matches shall be validated.
- Inventory purchases shall not be duplicated as operating expenses.
- Posted receipts, invoices and returns shall preserve their historical records.

# 14. Material Quality API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /quality-records | Retrieve quality records |
| POST | /quality-records | Create quality record |
| GET | /quality-records/{id} | Retrieve quality record |
| PATCH | /quality-records/{id} | Update permitted metadata |
| POST | /quality-records/{id}/documents | Associate quality document |

This module shall maintain basic material quality records and supplier documents.

It shall not implement a complete manufacturing quality control system.

# 15. Customer API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /customers | Retrieve customers |
| POST | /customers | Create customer |
| GET | /customers/{id} | Retrieve customer |
| PATCH | /customers/{id} | Update customer |
| POST | /customers/{id}/archive | Archive customer |
| GET | /customers/{id}/addresses | Retrieve addresses |
| POST | /customers/{id}/addresses | Create address |
| PATCH | /customers/{id}/addresses/{address_id} | Update address |
| GET | /customers/{id}/orders | Retrieve order history |
| GET | /customers/{id}/payments | Retrieve payment history |
| GET | /customers/{id}/outstanding | Retrieve outstanding balance |
| GET | /customers/{id}/statement | Retrieve customer statement |
| GET | /customers/{id}/summary | Retrieve customer analytics |

## 15.1 Customer Creation Request

```json
{
  "full_name": "Example Customer",
  "phone": null,
  "email": null,
  "customer_type": "RETAIL",
  "notes": null
}
```

Customer information shall be collected only when necessary for business operations.

Anonymous walk-in sales shall not require customer registration.

# 16. Sales and POS API

## 16.1 Sales Orders

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /orders | Retrieve orders |
| POST | /orders | Create draft order |
| GET | /orders/{id} | Retrieve order |
| PATCH | /orders/{id} | Update permitted order fields |
| POST | /orders/{id}/items | Add draft order item |
| PATCH | /orders/{id}/items/{item_id} | Update draft item |
| DELETE | /orders/{id}/items/{item_id} | Remove draft item |
| POST | /orders/{id}/preview | Preview pricing and availability |
| POST | /orders/{id}/confirm | Reserve stock |
| POST | /orders/{id}/complete | Complete sale |
| POST | /orders/{id}/cancel | Cancel uncompleted order |
| GET | /orders/{id}/history | Retrieve order history |

## 16.2 Order Creation Request

```json
{
  "customer_id": null,
  "sales_channel": "CLINIC",
  "sale_type": "RETAIL",
  "items": [
    {
      "product_variant_id": "550e8400-e29b-41d4-a716-446655440030",
      "quantity": "2",
      "unit_price": "399.00",
      "discount_amount": "48.00"
    }
  ],
  "discount_amount": "0.00",
  "shipping_charge": "0.00",
  "notes": null
}
```

The backend shall calculate the authoritative total.

Custom selling prices shall be supported and preserved in transaction snapshots.

## 16.3 Order Confirmation Response

```json
{
  "data": {
    "order_number": "ORD-000001",
    "status": "CONFIRMED",
    "total_amount": "750.00",
    "reserved_quantity": "2"
  }
}
```

Confirmation shall reserve eligible stock without deducting physical inventory.

## 16.4 Sale Completion Request

```json
{
  "payments": [
    {
      "method": "CASH",
      "amount": "250.00"
    },
    {
      "method": "UPI",
      "amount": "500.00"
    }
  ]
}
```

Request header:

```text
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440031
```

## 16.5 Sale Completion Response

```json
{
  "data": {
    "order_number": "ORD-000001",
    "invoice_number": "INV-000001",
    "invoice_id": "550e8400-e29b-41d4-a716-446655440032",
    "status": "COMPLETED",
    "payment_status": "PAID",
    "total_amount": "750.00",
    "paid_amount": "750.00",
    "outstanding_amount": "0.00",
    "currency": "INR"
  }
}
```

## 16.6 Point of Sale

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /pos/products | Retrieve sellable product variants |
| POST | /pos/checkout | Create and complete immediate sale |

The POS checkout endpoint shall reuse the same sales, inventory and accounting services.

It shall create, reserve and complete the sale within one atomic transaction where applicable.

A separate POS inventory system shall not be created.

## 16.7 Sales Business Rules

- Draft orders shall not affect inventory.
- Confirmed orders shall reserve eligible stock.
- Completion shall deduct physical stock.
- Cancellation shall release reservations.
- Confirmed order items shall not be modified without an atomic reservation adjustment.
- Anonymous walk-in sales must be fully settled.
- Outstanding credit shall require an identified customer.
- Split payments shall be supported.
- Payment status shall remain separate from order status.
- Completed sales shall be corrected through returns or reversals.
- Non-GST receipts shall be generated in V1.
- Critical posting operations shall be idempotent.

# 17. Invoice and Receipt API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /invoices | Retrieve sales invoices |
| GET | /invoices/{id} | Retrieve invoice details |
| GET | /invoices/{id}/pdf | Retrieve A4 PDF receipt |
| GET | /invoices/{id}/thermal | Retrieve thermal receipt |
| GET | /invoices/{id}/payments | Retrieve payment allocations |

Receipt formats:

- A4 PDF.
- 58 mm thermal.
- 80 mm thermal.

Both formats shall use the same immutable invoice data.

PDF generation shall occur after successful sale posting and shall be safely retryable.

Manual WhatsApp sharing shall use supported device or browser sharing capabilities.

Automated WhatsApp messaging remains deferred.

# 18. Sales Returns and Refund API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /sales-returns | Retrieve sales returns |
| POST | /sales-returns | Create return draft |
| GET | /sales-returns/{id} | Retrieve return |
| PATCH | /sales-returns/{id} | Update draft |
| POST | /sales-returns/{id}/post | Post return |
| POST | /sales-returns/{id}/refund | Record refund |
| POST | /sales-returns/{id}/reverse | Reverse eligible return |

## 18.1 Return Request

```json
{
  "sales_invoice_id": "550e8400-e29b-41d4-a716-446655440040",
  "reason": "Customer returned product",
  "items": [
    {
      "sales_invoice_item_id": "550e8400-e29b-41d4-a716-446655440041",
      "sale_batch_allocation_id": "550e8400-e29b-41d4-a716-446655440042",
      "quantity": "1",
      "condition": "UNDER_REVIEW"
    }
  ]
}
```

## 18.2 Return Rules

- Returns must reference original sales records.
- Cumulative returned quantities shall not exceed sold quantities.
- Refunds shall not exceed eligible credit.
- Returned inventory shall not become available until its condition is verified.
- Sellable returns shall restore inventory at original recorded sale cost.
- Refunds and inventory returns shall be recorded as distinct but related operations.
- Return credits may settle outstanding invoices.

# 19. Finance API

## 19.1 Payments

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /payments | Retrieve payment history |
| POST | /payments | Record and post payment |
| GET | /payments/{id} | Retrieve payment |
| POST | /payments/{id}/allocate | Allocate available payment |
| POST | /payments/{id}/reverse | Reverse eligible payment |
| POST | /payment-allocations/{id}/reverse | Reverse allocation |
| POST | /credit-allocations | Apply eligible return credit |
| POST | /credit-allocations/{id}/reverse | Reverse credit allocation |

## 19.2 Payment Request

```json
{
  "payment_type": "CUSTOMER_PAYMENT",
  "customer_id": "550e8400-e29b-41d4-a716-446655440050",
  "payment_method": "UPI",
  "amount": "500.00",
  "transaction_reference": null,
  "allocations": [
    {
      "target_type": "SALES_INVOICE",
      "target_id": "550e8400-e29b-41d4-a716-446655440051",
      "amount": "500.00"
    }
  ]
}
```

The backend shall validate payment direction, party, method, account and allocation eligibility.

## 19.3 Expenses

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /expense-categories | Retrieve expense categories |
| POST | /expense-categories | Create category |
| PATCH | /expense-categories/{id} | Update category |
| GET | /expenses | Retrieve expenses |
| POST | /expenses | Create expense draft |
| GET | /expenses/{id} | Retrieve expense |
| PATCH | /expenses/{id} | Update draft |
| POST | /expenses/{id}/post | Post expense |
| POST | /expenses/{id}/reverse | Reverse eligible expense |

## 19.4 Expense Request

```json
{
  "expense_category_id": "550e8400-e29b-41d4-a716-446655440052",
  "expense_date": "2026-12-14",
  "amount": "1200.00",
  "description": "Business electricity expense"
}
```

Personal withdrawals shall be recorded separately as owner drawings.

## 19.5 Accounting Ledger

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /finance/accounts | Retrieve chart of accounts |
| GET | /finance/accounts/{id}/ledger | Retrieve account ledger |
| GET | /finance/journal-entries | Retrieve journal entries |
| GET | /finance/journal-entries/{id} | Retrieve journal details |
| GET | /finance/trial-balance | Retrieve trial balance |
| GET | /finance/profit-loss | Retrieve profit and loss |
| GET | /finance/balance-sheet | Retrieve balance sheet |
| GET | /finance/cash-flow | Retrieve cash flow |
| GET | /finance/receivables | Retrieve customer receivables |
| GET | /finance/payables | Retrieve supplier payables |
| GET | /finance/reconciliation | Retrieve reconciliation results |
| POST | /finance/opening-balances | Post verified opening balances |

Ordinary business operations shall automatically generate accounting entries.

Unrestricted journal creation or editing shall not be exposed through the normal application interface.

Corrections shall use originating business reversal workflows.

## 19.6 Profit and Loss Response

```json
{
  "data": {
    "date_from": "2026-12-01",
    "date_to": "2026-12-31",
    "net_sales_revenue": "50000.00",
    "cost_of_goods_sold": "22000.00",
    "gross_profit": "28000.00",
    "operating_expenses": "8000.00",
    "net_profit": "20000.00",
    "currency": "INR"
  }
}
```

Financial reports shall be derived from posted accounting transactions.

The internal ledger shall support management reporting and is not a substitute for statutory accounting or tax compliance.

# 20. Reports API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /reports/sales | Sales reports |
| GET | /reports/inventory | Inventory reports |
| GET | /reports/raw-materials | Raw material reports |
| GET | /reports/packaging | Packaging inventory reports |
| GET | /reports/bulk-products | Bulk inventory reports |
| GET | /reports/purchases | Purchase reports |
| GET | /reports/product-performance | Product performance |
| GET | /reports/customer-purchases | Customer purchase reports |
| GET | /reports/profitability | Profitability reports |
| GET | /reports/expiry | Expiry reports |
| GET | /reports/wastage | Wastage reports |
| GET | /reports/stock-movements | Movement reports |
| GET | /reports/conversions | Stock conversion reports |
| GET | /reports/material-consumption | Consumption reports |
| GET | /reports/{report_type}/export | Export supported report |

Supported export formats:

- CSV.
- XLSX.
- PDF.

Reports shall support applicable date ranges, categories, inventory types, suppliers, customers and product filters.

Report generation shall not modify operational business records.

# 21. Notification API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /notifications | Retrieve notifications |
| GET | /notifications/unread-count | Retrieve unread count |
| POST | /notifications/{id}/read | Mark notification as read |
| POST | /notifications/read-all | Mark all as read |
| POST | /notifications/{id}/resolve | Resolve permitted alert |

Notification categories:

- LOW_STOCK
- RAW_MATERIAL_SHORTAGE
- UPCOMING_EXPIRY
- EXPIRED_BATCH
- UNVERIFIED_EXPIRY
- CUSTOMER_PAYMENT_DUE
- SUPPLIER_PAYMENT_DUE

Notification resolution shall not bypass the underlying business condition.

Automated email and WhatsApp notifications remain deferred.

# 22. File Management API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /attachments | Upload file |
| GET | /attachments/{id} | Retrieve file metadata |
| GET | /attachments/{id}/download | Retrieve authorized file |
| POST | /attachments/{id}/archive | Archive permitted file |

Supported initial document types:

- Product images.
- Supplier invoices.
- Material quality documents.
- Business logo.
- Import spreadsheets.
- Supporting business documents.

Uploads shall use multipart/form-data.

The backend shall validate file type, size, authorization and storage metadata.

Private files shall not be publicly accessible through permanent unrestricted URLs.

Exact upload limits and object storage provider remain pending.

# 23. Import and Export API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /imports/templates/{type} | Download import template |
| POST | /imports | Create import job |
| GET | /imports/{id} | Retrieve import status |
| POST | /imports/{id}/validate | Validate uploaded data |
| POST | /imports/{id}/commit | Commit validated import |
| GET | /imports/{id}/errors | Retrieve row-level errors |

Initial import categories:

- Products and variants.
- Raw materials.
- Packaging materials.
- Bulk products.
- Suppliers.
- Customers.
- Opening inventory.

Import validation shall detect:

- Missing mandatory fields.
- Duplicate SKU values.
- Invalid measurement units.
- Invalid numeric values.
- Invalid dates.
- Inconsistent references.

Opening inventory imports shall use the same inventory and accounting services as manually posted opening stock.

Imports shall not bypass business validation.

# 24. Offline Data API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /offline/manifest | Retrieve snapshot version metadata |
| GET | /offline/products | Retrieve approved product snapshot |
| GET | /offline/inventory | Retrieve approved inventory snapshot |
| GET | /offline/recent-sales | Retrieve limited sales summaries |

Offline responses shall include synchronization timestamps.

Example:

```json
{
  "data": [],
  "meta": {
    "snapshot_version": "example-version",
    "generated_at": "2026-12-14T16:00:00Z",
    "read_only": true
  }
}
```

Offline functionality shall be read-only.

No offline sales, payments, purchases or stock adjustments shall be permitted.

Cached recent sales shall exclude unnecessary customer information.

Offline retention and access expiration shall be defined before implementation.

# 25. System Health API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Application liveness |
| GET | /ready | Database and dependency readiness |

These endpoints shall return minimal operational information without exposing credentials or infrastructure details.

Detailed diagnostic information shall remain restricted.

# 26. Filtering, Searching and Pagination

Example:

```text
GET /products?page=1&page_size=25&search=oil&is_active=true
```

```text
GET /inventory/items?item_type=RAW_MATERIAL&low_stock=true
```

```text
GET /orders?status=COMPLETED&date_from=2026-12-01&date_to=2026-12-31
```

Supported query parameters may include:

- page
- page_size
- search
- sort_by
- sort_order
- date_from
- date_to
- category_id
- supplier_id
- customer_id
- item_type
- status
- is_active

Only explicitly supported sort fields shall be accepted.

Date filters shall follow the Asia/Kolkata business timezone.

# 27. Idempotency

Critical posting requests shall require an Idempotency-Key header.

Applicable operations include:

- POS checkout.
- Sale completion.
- Goods receipt posting.
- Supplier invoice posting.
- Payment posting.
- Stock conversion.
- Inventory adjustment posting.
- Return posting.
- Refund posting.
- Opening balance posting.
- Transaction reversals.
- Financial allocation operations.

Repeated requests with the same key and identical payload shall return the previously committed result.

Reusing the same key with a different payload shall return a conflict error.

Idempotency records and corresponding business transactions shall be committed atomically.

Permanent transaction uniqueness rules shall provide additional protection after temporary idempotency records expire.

# 28. Standard Business Error Codes

| Error Code | Meaning |
|---|---|
| AUTHENTICATION_REQUIRED | No valid session |
| INVALID_CREDENTIALS | Authentication failed |
| SESSION_EXPIRED | Session is no longer valid |
| ACCESS_DENIED | Operation is not authorized |
| RESOURCE_NOT_FOUND | Requested resource does not exist |
| VALIDATION_ERROR | Invalid request data |
| DUPLICATE_SKU | SKU already exists |
| INSUFFICIENT_STOCK | Requested stock is unavailable |
| BATCH_EXPIRED | Batch is expired |
| EXPIRY_NOT_VERIFIED | Required expiry information is missing |
| BATCH_BLOCKED | Batch is not eligible |
| INVALID_UNIT_CONVERSION | Incompatible measurement units |
| INVALID_STATUS_TRANSITION | Operation is not permitted in current state |
| CUSTOMER_REQUIRED | Outstanding sale requires customer |
| PAYMENT_EXCEEDS_BALANCE | Payment allocation exceeds permitted amount |
| RETURN_QUANTITY_EXCEEDED | Return exceeds original quantity |
| REFUND_LIMIT_EXCEEDED | Refund exceeds available credit |
| JOURNAL_NOT_BALANCED | Accounting posting failed validation |
| DUPLICATE_TRANSACTION | Business transaction already posted |
| IDEMPOTENCY_CONFLICT | Idempotency key payload mismatch |
| REVERSAL_NOT_ALLOWED | Downstream transactions prevent reversal |
| STALE_RESOURCE | Resource changed since retrieval |
| FILE_TOO_LARGE | File exceeds permitted size |
| UNSUPPORTED_FILE_TYPE | File format is not permitted |
| SERVICE_UNAVAILABLE | Required service is unavailable |

# 29. API Security

- All business endpoints shall require authentication.
- Login and minimal health endpoints shall be publicly accessible as appropriate.
- Authorization shall be enforced on the backend.
- Session cookies shall use secure production settings.
- CSRF protection shall be implemented where required.
- CORS shall allow only approved origins.
- HTTPS shall be mandatory in production.
- Request bodies shall use explicit Pydantic schemas.
- SQL queries shall use safe parameter binding.
- Uploaded files shall be validated.
- Rate limiting shall protect sensitive operations.
- Sensitive information shall not appear in logs.
- Audit records shall be created for important business actions.
- API responses shall expose only necessary fields.

# 30. API Transaction Management

Critical business operations shall use shared database transactions.

Example sale completion:

```mermaid
sequenceDiagram
    participant UI as Next.js
    participant API as FastAPI
    participant S as Sales Service
    participant I as Inventory Service
    participant F as Accounting Service
    participant DB as PostgreSQL

    UI->>API: POST /orders/id/complete
    API->>API: Authenticate and validate
    API->>S: Complete sale
    S->>DB: Begin transaction
    S->>I: Validate and deduct stock
    I->>DB: Save inventory changes
    S->>F: Post financial entries
    F->>DB: Save journal entries
    S->>DB: Save invoice and order status
    S->>DB: Commit transaction
    DB-->>S: Commit successful
    S-->>API: Sale result
    API-->>UI: Completed sale response
```

Any required operation failing before commit shall roll back the transaction.

# 31. API Documentation

FastAPI shall generate OpenAPI documentation.

Development documentation endpoints:

```text
http://localhost:8000/docs
http://localhost:8000/redoc
http://localhost:8000/openapi.json
```

The documentation shall include:

- Endpoint descriptions.
- Request schemas.
- Response schemas.
- Authentication requirements.
- Validation constraints.
- Supported status codes.
- Example requests and responses.

Production documentation access shall be restricted or disabled according to the deployment security policy.

# 32. API Testing Requirements

Each endpoint shall be tested for applicable scenarios:

- Valid requests.
- Invalid requests.
- Missing mandatory fields.
- Invalid identifiers.
- Authentication failures.
- Authorization failures.
- Duplicate submissions.
- Invalid status transitions.
- Insufficient stock.
- Expired or unverified batches.
- Partial payments.
- Transaction rollback.
- Concurrent requests.
- Historical record preservation.
- Pagination and filtering.
- Financial reconciliation.

# 33. Future API Extensions

The following API modules remain deferred:

- Employee management.
- Configurable permissions.
- GST taxation.
- Barcode and QR operations.
- Formulation management.
- Manufacturing.
- Multiple warehouse locations.
- Customer loyalty.
- E-commerce.
- Payment gateways.
- Shipping integrations.
- Automated WhatsApp and email.
- AI agents and orchestration.
- Human approval workflows for AI actions.

Future integrations shall use controlled business APIs and shall not bypass existing inventory or accounting rules.

# 34. Pending API Implementation Decisions

- Final session authentication implementation.
- Exact request and response schemas for every endpoint.
- Pagination and export limits.
- Optimistic concurrency version fields.
- Idempotency key retention.
- File upload size limits.
- Offline cache retention.
- Receipt rendering implementation.
- Background job scheduling.
- Opening balance allocation structures.
- Accounting reversal policies.
- Purchase order closure status.
- Partial batch damage representation.
- Rate limiting infrastructure.

Any required database changes shall be reflected in the Database Design and ERD documents.

# 35. API Acceptance Criteria

The API implementation shall be accepted when:

- Approved business workflows are accessible through documented endpoints.
- Protected endpoints reject unauthorized requests.
- Invalid data is rejected.
- Inventory cannot become negative.
- FIFO allocation and weighted average costing operate correctly.
- Expired and unverified required-expiry stock is blocked.
- Duplicate requests cannot create duplicate transactions.
- Sales and purchase transactions remain atomic.
- Accounting entries remain balanced.
- Historical transaction records are preserved.
- Reports reconcile with posted records.
- Both receipt formats use consistent invoice data.
- Offline access remains read-only.
- Automated API tests pass.
- OpenAPI documentation reflects implemented behavior.

---

End of API Specification Document.