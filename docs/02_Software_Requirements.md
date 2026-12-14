# Software Requirements Specification (SRS)

## Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| Application Version | 1.0 |
| Author | Aditya Gangwal |
| Date | 13 December 2026 |
| Status | Requirements Baseline |

---

# 1. Introduction

## 1.1 Purpose

This document defines the functional requirements, non-functional requirements, business rules, constraints and acceptance criteria for Veena Business OS.

It serves as the reference for system architecture, database design, application development, testing and future maintenance.

## 1.2 Scope

Veena Business OS is a centralized web-based business management system for managing inventory, procurement, sales, customers, suppliers, finance and business analytics.

Version 1.0 focuses on digitizing existing business operations while establishing a foundation for future manufacturing, e-commerce and AI-powered automation.

## 1.3 Intended Users

### Business Owner

- Manage all business operations.
- Access inventory and financial information.
- Configure business settings.
- Manage purchases, sales and customer records.
- Review reports and audit logs.
- Manage backups and recovery.

Version 1.0 will support a single owner account. Additional employee accounts and configurable roles will be introduced in future releases.

## 1.4 Definitions

| Term | Definition |
|---|---|
| SKU | Stock Keeping Unit |
| POS | Point of Sale |
| FIFO | First In, First Out |
| COGS | Cost of Goods Sold |
| CRM | Customer Relationship Management |
| ERP | Enterprise Resource Planning |
| UUID | Universally Unique Identifier |
| API | Application Programming Interface |
| PWA | Progressive Web Application |
| RBAC | Role-Based Access Control |
| BOM | Bill of Materials |
| GRN | Goods Received Note |
| MRP | Maximum Retail Price |
| GST | Goods and Services Tax |

---

# 2. Overall System Description

## 2.1 Product Perspective

The application will replace existing notebook-based business records with a centralized digital platform.

The system will use:

- A Next.js frontend.
- A FastAPI backend.
- A PostgreSQL database hosted on Neon.
- REST APIs for communication.
- A modular monolith backend architecture.
- Secure authentication and authorization.
- A centralized inventory transaction engine.
- An internal double-entry accounting ledger.

## 2.2 Operating Environment

- Desktop computers and laptops.
- Tablets and smartphones.
- Modern web browsers.
- Cloud-hosted database.
- Internet connectivity for transactional operations.
- Limited offline read-only functionality.

## 2.3 Business Constraints

- Initial infrastructure budget of ₹0.
- Approximately 60 existing products and variants.
- Fewer than 20 raw materials initially.
- One inventory storage location.
- Existing records are primarily handwritten.
- Manufacturing and expiry information may be incomplete.
- Business is not currently GST registered.
- Full manufacturing functionality is deferred.
- Existing inventory must be physically verified before migration.

---

# 3. Functional Requirements

## 3.1 Business Administration

| ID | Requirement |
|---|---|
| FR-ADM-001 | The system shall provide secure owner login and logout. |
| FR-ADM-002 | The system shall maintain authenticated user sessions. |
| FR-ADM-003 | The system shall protect authenticated pages and API endpoints. |
| FR-ADM-004 | The system shall allow management of business name, logo, address and contact information. |
| FR-ADM-005 | The system shall record important user activities in audit logs. |
| FR-ADM-006 | The system shall support database backup and recovery. |
| FR-ADM-007 | The system shall provide responsive interfaces for desktop, tablet and mobile devices. |
| FR-ADM-008 | The authorization architecture shall support future role-based access control. |

## 3.2 Dashboard

| ID | Requirement |
|---|---|
| FR-DASH-001 | Display daily, weekly and monthly sales revenue. |
| FR-DASH-002 | Display total products and product variants. |
| FR-DASH-003 | Display finished goods inventory valuation. |
| FR-DASH-004 | Display raw material, packaging and bulk inventory valuation. |
| FR-DASH-005 | Display low-stock and out-of-stock alerts. |
| FR-DASH-006 | Display upcoming expiry alerts. |
| FR-DASH-007 | Display pending customer orders. |
| FR-DASH-008 | Display outstanding customer payments. |
| FR-DASH-009 | Display sales trend charts. |
| FR-DASH-010 | Display best-selling products. |
| FR-DASH-011 | Provide quick actions for common business operations. |

## 3.3 Product Management

| ID | Requirement |
|---|---|
| FR-PROD-001 | Allow creation, modification and archival of products. |
| FR-PROD-002 | Support product categories and subcategories. |
| FR-PROD-003 | Support product images and descriptions. |
| FR-PROD-004 | Support multiple sizes and variants for each product. |
| FR-PROD-005 | Assign a unique SKU to every product variant. |
| FR-PROD-006 | Automatically generate unique SKU codes. |
| FR-PROD-007 | Maintain reference cost prices and default selling prices. |
| FR-PROD-008 | Support retail and wholesale pricing. |
| FR-PROD-009 | Support MRP and discounts. |
| FR-PROD-010 | Allow authorized selling price adjustments during sales. |
| FR-PROD-011 | Provide product search and filtering. |
| FR-PROD-012 | Support bulk product import using Excel and CSV files. |
| FR-PROD-013 | Validate imported records and report invalid or duplicate entries. |

## 3.4 Central Inventory Management

The system shall support four inventory classifications:

1. Finished goods.
2. Raw materials.
3. Packaging materials.
4. Bulk products.

| ID | Requirement |
|---|---|
| FR-INV-001 | Maintain current inventory balances for all inventory classifications. |
| FR-INV-002 | Record opening stock. |
| FR-INV-003 | Record stock-in and stock-out transactions. |
| FR-INV-004 | Maintain batch-wise inventory records. |
| FR-INV-005 | Record manufacturing and expiry dates where applicable. |
| FR-INV-006 | Maintain configurable low-stock thresholds. |
| FR-INV-007 | Generate low-stock and out-of-stock alerts. |
| FR-INV-008 | Generate upcoming expiry alerts. |
| FR-INV-009 | Track damaged, expired and unavailable stock. |
| FR-INV-010 | Allow stock adjustments with mandatory reasons. |
| FR-INV-011 | Maintain a permanent stock movement history. |
| FR-INV-012 | Allocate eligible physical stock using FIFO. |
| FR-INV-013 | Calculate inventory valuation using moving weighted average costing. |
| FR-INV-014 | Support physical stock reconciliation. |
| FR-INV-015 | Prevent negative inventory balances. |
| FR-INV-016 | Block expired stock from sale. |
| FR-INV-017 | Block stock with unknown required expiry dates until verified. |
| FR-INV-018 | Track physical, reserved, blocked and available stock separately. |
| FR-INV-019 | Support inventory search and filtering. |
| FR-INV-020 | Preserve historical stock movements through reversal transactions. |

## 3.5 Raw Materials, Packaging and Bulk Inventory

| ID | Requirement |
|---|---|
| FR-MAT-001 | Maintain a raw material master catalogue. |
| FR-MAT-002 | Support ingredient and chemical categories. |
| FR-MAT-003 | Maintain separate packaging material records. |
| FR-MAT-004 | Track bottles, jars, caps, labels and other packaging items. |
| FR-MAT-005 | Support bulk cosmetic product inventory. |
| FR-MAT-006 | Support kilograms, grams, litres, millilitres and pieces. |
| FR-MAT-007 | Automatically convert compatible measurement units. |
| FR-MAT-008 | Maintain supplier-wise material records. |
| FR-MAT-009 | Record purchase costs per unit. |
| FR-MAT-010 | Track material batches and supplier batch references. |
| FR-MAT-011 | Track manufacturing and expiry dates where applicable. |
| FR-MAT-012 | Maintain reorder and low-stock thresholds. |
| FR-MAT-013 | Record material consumption history. |
| FR-MAT-014 | Record wastage and spillage. |
| FR-MAT-015 | Calculate material inventory valuation. |
| FR-MAT-016 | Generate material purchase and consumption reports. |
| FR-MAT-017 | Maintain material quality information and supporting documents. |

## 3.6 Manual Stock Conversion

Full manufacturing management is outside the scope of Version 1.0.

| ID | Requirement |
|---|---|
| FR-CONV-001 | Allow manual conversion of bulk products into finished goods. |
| FR-CONV-002 | Allow manual selection of input inventory batches. |
| FR-CONV-003 | Record actual quantities of bulk and packaging materials consumed. |
| FR-CONV-004 | Record actual finished goods quantities produced. |
| FR-CONV-005 | Record conversion-related wastage. |
| FR-CONV-006 | Validate sufficient input stock before completing conversion. |
| FR-CONV-007 | Deduct consumed inputs and add finished goods atomically. |
| FR-CONV-008 | Calculate and transfer inventory costs associated with conversion. |
| FR-CONV-009 | Maintain input-to-output batch traceability. |
| FR-CONV-010 | Maintain conversion and material consumption history. |
| FR-CONV-011 | Require verified expiry information before converted products become sellable. |

The conversion module shall not require automated formulations, BOMs or production planning.

## 3.7 Supplier Management

| ID | Requirement |
|---|---|
| FR-SUP-001 | Create, update and archive supplier profiles. |
| FR-SUP-002 | Maintain supplier contact information. |
| FR-SUP-003 | Maintain supplier-specific item catalogues. |
| FR-SUP-004 | Maintain supplier pricing history. |
| FR-SUP-005 | Display supplier purchase history. |
| FR-SUP-006 | Display supplier outstanding balances. |
| FR-SUP-007 | Generate supplier performance reports. |

## 3.8 Purchase Management

| ID | Requirement |
|---|---|
| FR-PUR-001 | Create and manage purchase orders. |
| FR-PUR-002 | Support multiple items within a purchase order. |
| FR-PUR-003 | Record goods received from suppliers. |
| FR-PUR-004 | Support partial deliveries. |
| FR-PUR-005 | Automatically update inventory upon confirmed goods receipt. |
| FR-PUR-006 | Record supplier purchase invoices. |
| FR-PUR-007 | Support supplier invoice document uploads. |
| FR-PUR-008 | Record full and partial supplier payments. |
| FR-PUR-009 | Calculate outstanding supplier balances. |
| FR-PUR-010 | Support purchase returns. |
| FR-PUR-011 | Maintain purchase transaction history. |
| FR-PUR-012 | Prevent duplicate inventory updates from repeated receipt submissions. |
| FR-PUR-013 | Support purchases across all inventory classifications. |

## 3.9 Sales and Point of Sale

| ID | Requirement |
|---|---|
| FR-SALE-001 | Provide a dedicated Point of Sale interface. |
| FR-SALE-002 | Allow creation of customer orders. |
| FR-SALE-003 | Support multiple product variants within an order. |
| FR-SALE-004 | Automatically calculate order totals. |
| FR-SALE-005 | Support item-level and order-level discounts. |
| FR-SALE-006 | Allow customer-specific selling prices. |
| FR-SALE-007 | Support retail and wholesale sales. |
| FR-SALE-008 | Support anonymous walk-in sales. |
| FR-SALE-009 | Support multiple sales channels. |
| FR-SALE-010 | Maintain order status history. |
| FR-SALE-011 | Reserve stock upon order confirmation. |
| FR-SALE-012 | Deduct physical inventory upon sale completion. |
| FR-SALE-013 | Release reserved stock when an uncompleted order is cancelled. |
| FR-SALE-014 | Support full and partial customer payments. |
| FR-SALE-015 | Support cash, UPI and bank payment records. |
| FR-SALE-016 | Support multiple payment transactions against one sale. |
| FR-SALE-017 | Maintain customer outstanding balances. |
| FR-SALE-018 | Support product returns and refunds. |
| FR-SALE-019 | Support delivery and shipping charges. |
| FR-SALE-020 | Generate non-GST PDF receipts. |
| FR-SALE-021 | Support A4 receipt printing. |
| FR-SALE-022 | Support thermal receipt printing. |
| FR-SALE-023 | Support manual receipt sharing through WhatsApp. |
| FR-SALE-024 | Preserve historical selling prices, discounts and costs. |
| FR-SALE-025 | Prevent duplicate sale completion and inventory deductions. |

GST-enabled invoicing and automated GST calculations are deferred to a future release.

## 3.10 Customer Relationship Management

| ID | Requirement |
|---|---|
| FR-CRM-001 | Create, update and archive customer profiles. |
| FR-CRM-002 | Maintain customer phone numbers and addresses. |
| FR-CRM-003 | Maintain customer purchase history. |
| FR-CRM-004 | Calculate total customer spending. |
| FR-CRM-005 | Support retail and wholesale customer classification. |
| FR-CRM-006 | Identify repeat customers. |
| FR-CRM-007 | Track outstanding customer payments. |
| FR-CRM-008 | Maintain customer notes. |
| FR-CRM-009 | Provide customer search and filtering. |
| FR-CRM-010 | Support authorized customer data export. |

## 3.11 Finance and Accounting

| ID | Requirement |
|---|---|
| FR-FIN-001 | Maintain an internal double-entry accounting ledger. |
| FR-FIN-002 | Track sales revenue. |
| FR-FIN-003 | Track business operating expenses. |
| FR-FIN-004 | Track raw material and packaging purchase costs. |
| FR-FIN-005 | Track shipping and delivery expenses. |
| FR-FIN-006 | Support configurable expense categories. |
| FR-FIN-007 | Maintain accounts receivable. |
| FR-FIN-008 | Maintain accounts payable. |
| FR-FIN-009 | Calculate cost of goods sold. |
| FR-FIN-010 | Calculate gross profit. |
| FR-FIN-011 | Calculate net profit based on recorded income and expenses. |
| FR-FIN-012 | Calculate product-wise profit margins. |
| FR-FIN-013 | Generate cash flow reports. |
| FR-FIN-014 | Generate monthly profit and loss summaries. |
| FR-FIN-015 | Maintain payment transaction history. |
| FR-FIN-016 | Support financial data export. |
| FR-FIN-017 | Separate personal and business financial transactions. |
| FR-FIN-018 | Automatically generate balanced journal entries for posted business transactions. |
| FR-FIN-019 | Support financial correction and reversal entries. |
| FR-FIN-020 | Prevent duplicate financial postings. |
| FR-FIN-021 | Support opening financial balances during data migration. |

The accounting module is intended for internal business management and is not a replacement for professional statutory accounting.

## 3.12 Reports and Analytics

| ID | Requirement |
|---|---|
| FR-REP-001 | Generate daily and monthly sales reports. |
| FR-REP-002 | Generate finished goods inventory reports. |
| FR-REP-003 | Generate raw material inventory reports. |
| FR-REP-004 | Generate packaging and bulk inventory reports. |
| FR-REP-005 | Generate manual conversion and material consumption reports. |
| FR-REP-006 | Generate purchase reports. |
| FR-REP-007 | Generate product performance reports. |
| FR-REP-008 | Generate customer purchase reports. |
| FR-REP-009 | Generate profitability reports. |
| FR-REP-010 | Generate expiry and wastage reports. |
| FR-REP-011 | Generate stock movement reports. |
| FR-REP-012 | Support custom date filters. |
| FR-REP-013 | Support Excel and CSV exports. |
| FR-REP-014 | Support PDF report generation. |

Full manufacturing reports are deferred until the manufacturing module is implemented.

## 3.13 Notifications and Alerts

| ID | Requirement |
|---|---|
| FR-NOT-001 | Generate in-app low-stock notifications. |
| FR-NOT-002 | Generate raw material shortage alerts. |
| FR-NOT-003 | Generate upcoming expiry notifications. |
| FR-NOT-004 | Generate pending payment reminders. |
| FR-NOT-005 | Allow notifications to be marked as read. |
| FR-NOT-006 | Avoid unnecessary duplicate notifications. |

## 3.14 Offline Viewing

| ID | Requirement |
|---|---|
| FR-OFF-001 | Allow offline viewing of previously synchronized products. |
| FR-OFF-002 | Allow offline viewing of cached inventory balances. |
| FR-OFF-003 | Allow offline viewing of limited recent sales information. |
| FR-OFF-004 | Display the last successful synchronization timestamp. |
| FR-OFF-005 | Clearly indicate when the application is offline. |
| FR-OFF-006 | Disable transactional operations while offline. |
| FR-OFF-007 | Clear application-managed sensitive cached data upon logout. |
| FR-OFF-008 | Synchronize permitted data after internet connectivity is restored. |

---

# 4. Non-Functional Requirements

## 4.1 Security

| ID | Requirement |
|---|---|
| NFR-SEC-001 | Use secure authentication mechanisms. |
| NFR-SEC-002 | Store passwords using secure password hashing if authentication is self-managed. |
| NFR-SEC-003 | Enforce server-side authorization on protected API endpoints. |
| NFR-SEC-004 | Use HTTPS in production. |
| NFR-SEC-005 | Validate all incoming API requests. |
| NFR-SEC-006 | Prevent SQL injection using parameterized database queries. |
| NFR-SEC-007 | Store secrets in secure environment variables. |
| NFR-SEC-008 | Prevent credentials and sensitive business data from entering source control. |
| NFR-SEC-009 | Maintain audit logs for important operations. |
| NFR-SEC-010 | Implement login rate limiting and secure session expiration. |
| NFR-SEC-011 | Restrict access to financial and customer information. |
| NFR-SEC-012 | Validate uploaded files and restrict unauthorized file access. |
| NFR-SEC-013 | Minimize sensitive information stored in offline caches. |

## 4.2 Performance

The following are initial performance targets and must be validated through testing.

| ID | Requirement |
|---|---|
| NFR-PERF-001 | Target dashboard loading within three seconds under normal warm-service conditions. |
| NFR-PERF-002 | Target routine API responses within one second, excluding network latency and cold starts. |
| NFR-PERF-003 | Target product search results within one second under expected initial data volumes. |
| NFR-PERF-004 | Support pagination for large record collections. |
| NFR-PERF-005 | Use appropriate database indexes for frequently accessed records. |
| NFR-PERF-006 | Support concurrent requests without compromising inventory integrity. |

## 4.3 Reliability and Data Integrity

| ID | Requirement |
|---|---|
| NFR-REL-001 | Use atomic database transactions for related inventory and financial updates. |
| NFR-REL-002 | Roll back incomplete transactions upon failure. |
| NFR-REL-003 | Prevent duplicate transaction processing. |
| NFR-REL-004 | Maintain database referential integrity. |
| NFR-REL-005 | Prevent negative inventory balances. |
| NFR-REL-006 | Ensure stock movement history reconciles with inventory balances. |
| NFR-REL-007 | Ensure posted accounting entries remain balanced. |
| NFR-REL-008 | Implement automated database backups. |
| NFR-REL-009 | Periodically verify database restoration. |
| NFR-REL-010 | Maintain application error logs without exposing sensitive information. |

## 4.4 Usability

| ID | Requirement |
|---|---|
| NFR-USE-001 | Provide an English-language interface. |
| NFR-USE-002 | Use the approved premium green and ivory theme. |
| NFR-USE-003 | Support desktop, tablet and mobile layouts. |
| NFR-USE-004 | Provide clear validation and error messages. |
| NFR-USE-005 | Minimize unnecessary steps for common business operations. |
| NFR-USE-006 | Provide accessible forms and navigation. |
| NFR-USE-007 | Require confirmation before irreversible business actions. |
| NFR-USE-008 | Clearly distinguish successful, failed and pending operations. |

## 4.5 Maintainability

| ID | Requirement |
|---|---|
| NFR-MNT-001 | Use a modular monolith backend architecture. |
| NFR-MNT-002 | Separate presentation, business logic and database access. |
| NFR-MNT-003 | Maintain Git-based version control. |
| NFR-MNT-004 | Manage database schema changes using Alembic migrations. |
| NFR-MNT-005 | Maintain API documentation. |
| NFR-MNT-006 | Maintain automated unit and integration tests. |
| NFR-MNT-007 | Maintain architecture and implementation documentation. |
| NFR-MNT-008 | Use reusable components and services where appropriate. |

## 4.6 Scalability and Extensibility

| ID | Requirement |
|---|---|
| NFR-SCL-001 | Use UUID-based primary keys. |
| NFR-SCL-002 | Support future employee accounts and role-based permissions. |
| NFR-SCL-003 | Support future manufacturing modules without replacing the core inventory engine. |
| NFR-SCL-004 | Support future e-commerce integration through reusable APIs. |
| NFR-SCL-005 | Support future AI integrations through controlled service interfaces. |
| NFR-SCL-006 | Allow future infrastructure upgrades without major application redesign. |

---

# 5. Business Rules

## 5.1 Inventory Rules

| ID | Business Rule |
|---|---|
| BR-INV-001 | Every inventory item must have a unique identifier. |
| BR-INV-002 | Every finished product variant must have a unique SKU. |
| BR-INV-003 | Every inventory transaction must generate a traceable stock movement. |
| BR-INV-004 | Physical stock cannot become negative. |
| BR-INV-005 | Reserved stock cannot exceed eligible physical stock. |
| BR-INV-006 | Available stock equals eligible physical stock minus reserved stock. |
| BR-INV-007 | Expired and damaged stock cannot be sold. |
| BR-INV-008 | Stock with unknown required expiry dates cannot be sold until verified. |
| BR-INV-009 | FIFO shall apply only to eligible inventory batches. |
| BR-INV-010 | Moving weighted average shall determine financial inventory costing. |
| BR-INV-011 | Completed stock movements cannot be directly edited or deleted. |
| BR-INV-012 | Inventory corrections must create traceable adjustment or reversal records. |
| BR-INV-013 | Stock adjustments require a reason. |
| BR-INV-014 | Weight-to-volume conversions require verified material-specific conversion information. |
| BR-INV-015 | Count-based inventory must use whole units. |

## 5.2 Purchase Rules

| ID | Business Rule |
|---|---|
| BR-PUR-001 | Creating a purchase order shall not increase inventory. |
| BR-PUR-002 | Confirmed goods receipt shall increase inventory. |
| BR-PUR-003 | Partial deliveries shall update only the quantities received. |
| BR-PUR-004 | Purchase invoices and payments shall be tracked separately from goods receipts. |
| BR-PUR-005 | Supplier returns shall reduce eligible returnable stock. |
| BR-PUR-006 | Purchase transactions shall preserve historical costs. |

## 5.3 Sales Rules

| ID | Business Rule |
|---|---|
| BR-SALE-001 | Draft orders shall not affect inventory. |
| BR-SALE-002 | Confirmed orders shall reserve stock. |
| BR-SALE-003 | Completed sales shall deduct physical inventory. |
| BR-SALE-004 | Cancellation before completion shall release reserved stock. |
| BR-SALE-005 | Completed sales shall be corrected through returns or reversal transactions. |
| BR-SALE-006 | Payment status shall be independent of order status. |
| BR-SALE-007 | Anonymous walk-in sales shall not require customer registration. |
| BR-SALE-008 | Credit sales shall require an identifiable customer record. |
| BR-SALE-009 | Historical selling prices shall remain unchanged when default prices are updated. |
| BR-SALE-010 | Returned products shall be added to sellable stock only after condition verification. |
| BR-SALE-011 | Receipts shall not charge GST while the business remains unregistered. |
| BR-SALE-012 | Sales shall not be completed when sufficient eligible stock is unavailable. |

## 5.4 Financial Rules

| ID | Business Rule |
|---|---|
| BR-FIN-001 | Total debits must equal total credits for every posted journal entry. |
| BR-FIN-002 | Sales revenue and cash receipts shall be tracked separately. |
| BR-FIN-003 | Credit sales shall create accounts receivable. |
| BR-FIN-004 | Unpaid supplier invoices shall create accounts payable. |
| BR-FIN-005 | Inventory purchases shall be treated as inventory assets rather than immediately recognized as COGS. |
| BR-FIN-006 | COGS shall be recognized when the corresponding sale is completed. |
| BR-FIN-007 | Historical sale costs shall be preserved. |
| BR-FIN-008 | Personal expenses shall not be included in business operating expenses. |
| BR-FIN-009 | Financial amounts shall use fixed-precision decimal values. |
| BR-FIN-010 | Posted financial transactions shall be corrected using reversal or adjustment entries. |
| BR-FIN-011 | Refunds and returns shall update associated financial balances. |
| BR-FIN-012 | Manual stock conversion shall preserve inventory value, accounting separately for recorded losses. |

## 5.5 Data Management Rules

| ID | Business Rule |
|---|---|
| BR-DATA-001 | Master records referenced by historical transactions shall be archived rather than deleted. |
| BR-DATA-002 | Completed transactions shall retain their original historical details. |
| BR-DATA-003 | Important records shall maintain creation timestamps and responsible user references. |
| BR-DATA-004 | Sensitive business information shall not be stored in public repositories. |
| BR-DATA-005 | Offline cached data shall not be treated as authoritative live data. |
| BR-DATA-006 | Transactional operations shall require an active internet connection. |

---

# 6. External Interface Requirements

## 6.1 User Interface

The application shall provide the following primary navigation modules:

- Dashboard
- Point of Sale
- Products
- Inventory
- Purchases
- Suppliers
- Orders
- Customers
- Finance
- Reports
- Settings

## 6.2 Software Interfaces

- Next.js frontend.
- FastAPI REST backend.
- PostgreSQL database.
- Object storage for images and documents.
- PDF generation services.
- Excel and CSV import/export utilities.
- Manual WhatsApp sharing through supported device capabilities.

## 6.3 Hardware Interfaces

- Desktop computers.
- Laptops.
- Smartphones.
- Tablets.
- Standard A4 printers.
- Thermal receipt printers.

Printer-specific compatibility shall be verified during implementation.

---

# 7. Acceptance Criteria

| ID | Scenario | Expected Result |
|---|---|---|
| AC-001 | Valid owner login | Owner gains authorized access. |
| AC-002 | Invalid login | Access is denied. |
| AC-003 | Create product with multiple variants | Each variant receives a unique SKU. |
| AC-004 | Import duplicate SKU | Invalid record is rejected and reported. |
| AC-005 | Receive 50 purchased units | Inventory increases by 50 units. |
| AC-006 | Confirm an order for 10 units | Ten eligible units become reserved without reducing physical stock. |
| AC-007 | Complete the confirmed order | Physical stock decreases by 10 and the reservation is cleared. |
| AC-008 | Cancel an uncompleted order | Reserved stock becomes available again. |
| AC-009 | Attempt sale exceeding available stock | Transaction is rejected. |
| AC-010 | Attempt sale from expired stock | Transaction is rejected. |
| AC-011 | Attempt sale from unverified required-expiry stock | Transaction is rejected. |
| AC-012 | Purchase 2 kg of material | Internal stock increases by 2,000 g. |
| AC-013 | Complete manual bulk conversion | Input stock decreases and finished stock increases atomically. |
| AC-014 | Conversion fails during processing | All associated database changes are rolled back. |
| AC-015 | Receive inventory at different costs | Moving weighted average cost is recalculated correctly. |
| AC-016 | Sell products from multiple eligible batches | Oldest eligible stock is allocated first. |
| AC-017 | Complete a ₹1,000 sale with ₹600 payment | ₹400 is recorded as outstanding against an identified customer. |
| AC-018 | Post a financial transaction | Total debits equal total credits. |
| AC-019 | Receive a partial supplier delivery | Only received quantities are added to stock. |
| AC-020 | Return a verified sellable product | Inventory and financial records are updated consistently. |
| AC-021 | Generate customer receipt | Correct A4 and thermal layouts are available. |
| AC-022 | Access the application offline | Cached permitted data is visible with synchronization time. |
| AC-023 | Attempt offline sale creation | Transaction is disabled. |
| AC-024 | Archive a previously sold product | Historical sales remain accessible. |
| AC-025 | Submit the same transaction twice | Inventory and financial records are updated only once. |
| AC-026 | Restore a database backup | Required business records are successfully recovered. |
| AC-027 | Two requests compete for the same available stock | Combined allocations cannot exceed eligible stock. |
| AC-028 | Generate a monthly profit and loss report | Report reconciles with posted accounting transactions. |
| AC-029 | Access a protected API without authentication | Request is denied. |
| AC-030 | Reverse a completed transaction | Original history is retained and correcting records are created. |

---

# 8. Out-of-Scope Requirements

The following features are deferred beyond Version 1.0:

- Employee accounts and configurable role management.
- Full manufacturing management.
- Product formulations and BOM management.
- Automated ingredient consumption.
- Production planning and scheduling.
- Advanced manufacturing quality control.
- Manufacturing-specific analytics.
- Barcode generation and scanning.
- QR code integration.
- GST and HSN-enabled invoicing.
- Multiple inventory storage locations.
- Customer loyalty programmes.
- Automated WhatsApp notifications.
- Email notifications.
- Customer-facing e-commerce website.
- Shipping platform integrations.
- Online payment gateways.
- Full offline transaction processing.
- AI business assistants.
- Demand forecasting.
- Intelligent reorder recommendations.
- Invoice OCR.
- Anomaly detection.
- Multi-agent business automation.

---

# 9. Risks and Dependencies

| Risk | Mitigation |
|---|---|
| Incomplete historical records | Physical stock verification and controlled data migration. |
| Unknown expiry dates | Block affected stock until verified. |
| Free-tier infrastructure limitations | Monitor usage and evaluate upgrades when necessary. |
| Incorrect opening inventory costs | Verify available invoices and opening valuations. |
| Duplicate transactions | Idempotency controls and database constraints. |
| Concurrent inventory updates | Database locking and atomic transactions. |
| Internet unavailability | Limited offline read-only functionality. |
| Database failure | Automated backups and tested recovery procedures. |
| Unauthorized access | Secure authentication and protected APIs. |
| Financial calculation errors | Double-entry accounting and automated reconciliation tests. |
| Printer incompatibility | Test supported receipt sizes and printer configurations. |
| Manufacturing and repackaging compliance | Verify applicable regulatory requirements before operational use. |

---

# 10. Implementation Constraints and Pending Technical Decisions

The following details shall be finalized during system design and implementation:

- Production frontend hosting provider.
- Production backend hosting provider.
- Object storage provider.
- Authentication and session implementation.
- Backup frequency, retention and recovery targets.
- Exact database constraints and indexes.
- API request and response schemas.
- Currency rounding and inventory costing precision.
- Recent-sales offline cache retention period.
- Thermal printer compatibility.
- Return and refund approval procedures.
- Data migration templates.

These decisions shall be recorded in the project decision log.

---

# 11. Requirements Traceability

Each functional requirement shall be linked to relevant:

- Application modules.
- Database entities.
- API endpoints.
- User interface components.
- Automated test cases.
- Acceptance criteria.

Requirement identifiers shall remain stable throughout development.

Changes to the approved scope shall be documented before implementation.

---

# 12. Approval and Change Management

The Version 1.0 feature scope and major architectural decisions have been approved during business discovery and system design.

This SRS consolidates those decisions into a structured engineering requirements baseline.

Implementation-specific requirements and acceptance criteria may be refined during development, provided changes are documented and do not silently alter approved business behaviour.

---

End of Software Requirements Specification.