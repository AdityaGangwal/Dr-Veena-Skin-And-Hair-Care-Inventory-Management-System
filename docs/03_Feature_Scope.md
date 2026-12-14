# Feature Scope — Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| Target Release | V1.0 |
| Author | Aditya Gangwal |
| Date | 13 December 2026 |
| Status | Approved Scope Baseline |

---

## 1. Purpose

This document defines the approved feature scope, development boundaries, module dependencies and future expansion plans for Veena Business OS.

It shall be used to prevent scope creep, prioritize development and track feature completion.

## 2. Feature Status Definitions

| Status | Meaning |
|---|---|
| V1 | Included in Version 1.0 |
| Later | Deferred to a future release |
| Modified | Included with an approved implementation limitation |

Feature inclusion does not indicate that a feature has already been implemented or tested.

---

## 3. Approved Feature Scope

### 3.1 Business Administration

| Feature | Release |
|---|---|
| Secure login and logout | V1 |
| Single owner account | V1 |
| Owner and administrator role management | Later |
| Employee accounts | Later |
| Configurable role-based permissions | Later |
| Future-ready authorization architecture | V1 |
| Business profile and branding | V1 |
| Activity and audit logs | V1 |
| Database backup and recovery | V1 |
| Mobile, tablet and desktop support | V1 |

### 3.2 Dashboard

| Feature | Release |
|---|---|
| Daily, weekly and monthly revenue | V1 |
| Total products and variants | V1 |
| Finished goods stock valuation | V1 |
| Raw material stock valuation | V1 |
| Packaging stock valuation | V1 |
| Bulk product stock valuation | V1 |
| Low-stock alerts | V1 |
| Upcoming expiry alerts | V1 |
| Pending orders | V1 |
| Outstanding customer payments | V1 |
| Sales trend charts | V1 |
| Best-selling products | V1 |
| Quick actions for common operations | V1 |

### 3.3 Product Management

| Feature | Release |
|---|---|
| Add, edit and archive products | V1 |
| Product categories and subcategories | V1 |
| Product images and descriptions | V1 |
| Multiple sizes and variants | V1 |
| Unique SKU for each variant | V1 |
| Automatic SKU generation | V1 |
| Cost price and selling price | V1 |
| Wholesale and retail pricing | V1 |
| Customer-specific selling prices | V1 |
| MRP and discounts | V1 |
| GST and HSN fields | Later |
| Product search and filtering | V1 |
| Excel and CSV bulk product import | V1 |
| Barcode generation | Later |

### 3.4 Finished Goods Inventory

| Feature | Release |
|---|---|
| Current available stock | V1 |
| Stock-in and stock-out records | V1 |
| Opening stock | V1 |
| Batch-wise inventory | V1 |
| Manufacturing dates | V1 |
| Expiry dates | V1 |
| Low-stock thresholds per variant | V1 |
| Out-of-stock alerts | V1 |
| Expiry alerts | V1 |
| Damaged and expired stock records | V1 |
| Stock adjustment with mandatory reason | V1 |
| Stock movement history | V1 |
| FIFO physical stock allocation | V1 |
| FEFO stock allocation | Outside V1 |
| Moving weighted average inventory valuation | V1 |
| Physical stock reconciliation | V1 |
| Reserved and available stock tracking | V1 |
| Blocking expired and unverified required-expiry stock | V1 |
| Multiple storage locations | Later |

### 3.5 Raw Material Inventory

| Feature | Release |
|---|---|
| Raw material master catalogue | V1 |
| Ingredient and chemical categories | V1 |
| Packaging material inventory | V1 |
| Bottles, jars, caps and label inventory | V1 |
| Bulk cosmetic product inventory | V1 |
| Measurement units: kg, g, litre, ml and pieces | V1 |
| Automatic compatible unit conversions | V1 |
| Supplier-wise raw material records | V1 |
| Purchase cost per unit | V1 |
| Raw material batch tracking | V1 |
| Manufacturing and expiry dates | V1 |
| Low-stock and reorder thresholds | V1 |
| Raw material consumption history | V1 |
| Wastage and spillage tracking | V1 |
| Raw material stock valuation | V1 |
| Purchase and consumption reports | V1 |
| Material quality and document records | V1 |

### 3.6 Manual Stock Conversion

| Feature | Release |
|---|---|
| Manual bulk-to-finished-goods conversion | V1 |
| Manual selection of input batches | V1 |
| Recording actual input quantities | V1 |
| Recording packaging consumption | V1 |
| Recording actual finished goods quantities | V1 |
| Recording conversion wastage | V1 |
| Input stock availability validation | V1 |
| Atomic input deduction and output addition | V1 |
| Inventory cost transfer | V1 |
| Input-to-output batch traceability | V1 |
| Conversion history and reports | V1 |

Manual conversion is a limited inventory operation and shall not be treated as a complete manufacturing module.

### 3.7 Manufacturing and Production

| Feature | Release |
|---|---|
| Product formulations and BOM | Later |
| Ingredient quantities per formulation | Later |
| Predefined packaging requirements | Later |
| Manufacturing production batch creation | Later |
| Automated recipe-based raw material deduction | Later |
| Automated manufacturing output addition | Later |
| Full production cost calculation | Later |
| Expected versus actual production yield | Later |
| Manufacturing-specific wastage tracking | Later |
| Full manufacturing batch traceability | Later |
| Formula version history | Later |
| Manufacturing quality control workflow | Later |
| Production history and manufacturing reports | Later |

### 3.8 Supplier and Purchase Management

| Feature | Release |
|---|---|
| Supplier profiles and contact details | V1 |
| Supplier product catalogue | V1 |
| Supplier pricing history | V1 |
| Purchase orders | V1 |
| Purchase invoices | V1 |
| Goods received records | V1 |
| Automatic inventory updates on confirmed receipt | V1 |
| Partial deliveries | V1 |
| Supplier payment tracking | V1 |
| Outstanding supplier balances | V1 |
| Purchase returns | V1 |
| Supplier performance reports | V1 |

### 3.9 Sales and Order Management

| Feature | Release |
|---|---|
| Point of Sale interface | V1 |
| Create customer orders | V1 |
| Anonymous walk-in sales | V1 |
| Multiple products and variants per order | V1 |
| Automatic price calculations | V1 |
| Order discounts | V1 |
| GST calculations | Later |
| Future-ready tax architecture | V1 |
| Stock reservation upon order confirmation | V1 |
| Stock deduction upon sale completion | V1 |
| Order status tracking | V1 |
| Retail and wholesale orders | V1 |
| Multiple sales channels | V1 |
| Partial and full payments | V1 |
| Cash, UPI and bank payment records | V1 |
| Order cancellation | V1 |
| Product returns and refunds | V1 |
| Delivery and shipping charges | V1 |
| Non-GST PDF receipt generation | V1 |
| A4 receipt printing | V1 |
| Thermal receipt printing | V1 |
| Manual WhatsApp receipt sharing | V1 |

### 3.10 Customer Relationship Management

| Feature | Release |
|---|---|
| Customer profiles | V1 |
| Phone numbers and addresses | V1 |
| Customer purchase history | V1 |
| Total customer spending | V1 |
| Retail and wholesale classification | V1 |
| Repeat customer identification | V1 |
| Outstanding payment tracking | V1 |
| Customer notes | V1 |
| Customer search | V1 |
| Customer data export | V1 |
| Customer loyalty programme | Later |

### 3.11 Finance Management

| Feature | Release |
|---|---|
| Internal double-entry accounting ledger | V1 |
| Sales revenue tracking | V1 |
| Business expense tracking | V1 |
| Raw material purchase cost tracking | V1 |
| Packaging and shipping expense tracking | V1 |
| Expense categories | V1 |
| Accounts receivable | V1 |
| Accounts payable | V1 |
| Cost of goods sold | V1 |
| Gross and net profit reporting | V1 |
| Product-wise profit margins | V1 |
| Cash flow reports | V1 |
| Monthly profit and loss summary | V1 |
| Payment transaction history | V1 |
| Financial data export | V1 |
| Separation of personal and business expenses | V1 |
| Financial reversal and correction entries | V1 |

The finance module shall provide internal management accounting. Statutory accounting, tax filing and external accounting integrations are outside V1.

### 3.12 Reports and Analytics

| Feature | Release |
|---|---|
| Daily and monthly sales reports | V1 |
| Finished goods inventory reports | V1 |
| Raw material inventory reports | V1 |
| Packaging and bulk inventory reports | V1 |
| Manual conversion and consumption reports | V1 |
| Full manufacturing reports | Later |
| Purchase reports | V1 |
| Product performance reports | V1 |
| Customer purchase reports | V1 |
| Profitability reports | V1 |
| Expiry and wastage reports | V1 |
| Stock movement reports | V1 |
| Custom date filters | V1 |
| Excel and CSV export | V1 |
| PDF report generation | V1 |

### 3.13 Notifications and Integrations

| Feature | Release |
|---|---|
| In-app low-stock notifications | V1 |
| Raw material shortage alerts | V1 |
| Upcoming expiry notifications | V1 |
| Pending payment reminders | V1 |
| Manual WhatsApp receipt sharing | V1 |
| Automated WhatsApp notifications | Later |
| Email notifications | Later |
| Barcode scanner support | Later |
| QR code support | Later |
| Online storefront integration | Later |
| Shipping platform integration | Later |
| Payment gateway integration | Later |

### 3.14 Security and Technical Requirements

| Feature | Release |
|---|---|
| Secure authentication | V1 |
| Password hashing or managed authentication | V1 |
| Protected API endpoints | V1 |
| Server-side authorization | V1 |
| Future-ready role-based authorization | V1 |
| Server-side input validation | V1 |
| SQL injection protection | V1 |
| HTTPS in production | V1 |
| Secure environment variables | V1 |
| Atomic inventory transactions | V1 |
| Prevention of negative stock | V1 |
| Duplicate transaction prevention | V1 |
| Automated database backups | V1 |
| Backup restoration testing | V1 |
| Error logging | V1 |
| Automated API tests | V1 |
| GitHub version control | V1 |
| Database migrations | V1 |
| API documentation | V1 |
| Responsive and accessible UI | V1 |

### 3.15 Offline Functionality

| Feature | Release |
|---|---|
| Offline product catalogue viewing | V1 |
| Offline inventory balance viewing | V1 |
| Limited recent sales viewing | V1 |
| Last synchronization timestamp | V1 |
| Offline connectivity indicator | V1 |
| Sensitive cache cleanup on logout | V1 |
| Offline sale creation | Later |
| Offline inventory modification | Later |
| Offline payment recording | Later |
| Offline transaction synchronization | Later |

### 3.16 Future AI Capabilities

| Feature | Release |
|---|---|
| Natural language business assistant | Later |
| AI inventory assistant | Later |
| Demand forecasting | Later |
| Intelligent reorder suggestions | Later |
| AI finance assistant | Later |
| AI marketing assistant | Later |
| AI sales assistant | Later |
| Invoice data extraction using OCR | Later |
| Anomaly detection | Later |
| Central multi-agent orchestrator | Later |
| Human approval for sensitive AI actions | Later |

---

## 4. Approved Requirement Conflict Resolutions

| Conflict | Approved Resolution |
|---|---|
| Employee roles deferred but authorization required | Single owner account with future-ready authorization architecture. |
| Manufacturing deferred but bulk packaging required | Manual stock conversion without full manufacturing functionality. |
| GST calculations approved but GST fields deferred | Non-GST receipts initially, with future-ready tax architecture. |
| Manufacturing reports approved but manufacturing deferred | Manual conversion, packaging and material consumption reports initially. |
| Stock reservation and sale completion | Reserve stock upon confirmation and deduct upon completion. |

---

## 5. Fixed Technical Decisions

| Decision | Selected Approach |
|---|---|
| Primary keys | UUID |
| Inventory costing | Moving weighted average |
| Physical stock allocation | FIFO among eligible batches |
| Unknown required expiry dates | Block until verified |
| Accounting | Internal double-entry ledger |
| Walk-in sales | Anonymous sales supported |
| Receipt formats | A4 and thermal |
| Offline viewing | Products, stock and limited recent sales |
| Record deletion | Archive master records and reverse posted transactions |
| Initial authentication | Single owner account |
| Storage locations | One initially |
| Architecture | Modular monolith |
| Database | Neon PostgreSQL |

---

## 6. Module Dependencies

| Module | Dependencies |
|---|---|
| Authentication | Users, database and security configuration |
| Products | Categories and measurement units |
| Inventory | Product variants, inventory items, batches and units |
| Suppliers | Inventory item catalogue |
| Purchases | Suppliers, inventory engine and accounting services |
| Manual conversion | Inventory batches, costing and stock movements |
| Customers | Database and authentication |
| Sales and POS | Products, inventory, reservations, customers and accounting services |
| Finance | Inventory costing, purchases, sales, payments and expenses |
| Dashboard | Inventory, sales, purchases and finance |
| Reports | Relevant operational and financial modules |
| Notifications | Inventory, expiry and payment records |
| Offline viewing | Authentication, permitted data APIs and caching infrastructure |

Core accounting posting services shall be available before operational purchase and sales transactions are enabled for real business use.

---

## 7. Proposed Development Releases

### V0.1 — Application Foundation

- Project initialization.
- Database connection.
- Database migrations.
- Authentication.
- Authorization.
- Responsive application layout.
- Business settings.
- Initial audit and accounting infrastructure.

### V0.2 — Products and Inventory

- Product catalogue and variants.
- SKU generation.
- Measurement units.
- Finished goods inventory.
- Raw material inventory.
- Packaging inventory.
- Bulk product inventory.
- Batch and expiry tracking.
- Stock movement ledger.
- FIFO allocation.
- Moving weighted average costing.
- Stock reconciliation.
- Manual stock conversion.
- Excel and CSV import.

### V0.3 — Suppliers and Procurement

- Supplier management.
- Supplier catalogues.
- Purchase orders.
- Goods receipts.
- Partial deliveries.
- Purchase invoices.
- Purchase returns.
- Supplier payments.
- Accounts payable.

### V0.4 — Sales and CRM

- Customer management.
- Point of Sale.
- Sales orders.
- Anonymous walk-in sales.
- Stock reservation.
- Sale completion.
- Customer payments.
- Accounts receivable.
- Returns and refunds.
- A4 and thermal receipts.
- Manual WhatsApp sharing.

### V0.5 — Finance and Analytics

- Expense management.
- Complete financial reporting interfaces.
- Revenue and profitability tracking.
- Cash flow reports.
- Profit and loss reports.
- Dashboard analytics.
- Reports and exports.
- Notifications.

### V1.0 — Production Release

- Complete approved V1 functionality.
- Offline read-only viewing.
- Security verification.
- Automated testing.
- Backup and restoration verification.
- Performance testing.
- Production deployment.
- Business data migration.
- Owner acceptance testing.

Intermediate development releases are not automatically considered ready for live business use.

---

## 8. Proposed Future Release Roadmap

| Release | Proposed Focus |
|---|---|
| V1.1 | Employee accounts and configurable permissions |
| V1.2 | Barcode, QR code and GST functionality |
| V1.3 | Full manufacturing, formulations and BOM |
| V1.4 | Communication and logistics automation |
| V1.5 | E-commerce and payment gateway integration |
| V2.0 | AI assistants and multi-agent automation |

Future version numbering and feature priorities may change according to business requirements.

---

## 9. Scope Boundaries

Version 1.0 shall not require:

- Microservices architecture.
- Native Android or iOS applications.
- Multiple business organizations.
- Multiple warehouses.
- Full manufacturing automation.
- Confidential formulation management.
- Automated tax filing.
- External accounting software integration.
- Customer-facing online shopping.
- AI model subscriptions.
- Automated marketing campaigns.
- Full offline transactional processing.

The system shall remain extensible without implementing unnecessary future functionality prematurely.

---

## 10. Definition of Done

A feature shall be considered complete when:

- Its approved requirements are implemented.
- Relevant database migrations are available.
- Backend validation is implemented.
- Required authorization checks are enforced.
- The user interface is functional and responsive.
- Error handling is implemented.
- Relevant automated tests pass.
- Inventory and financial integrity are preserved.
- Documentation is updated.
- Applicable acceptance criteria are satisfied.

---

## 11. Scope Change Management

Any proposed scope change shall be evaluated against:

1. Business value.
2. Development complexity.
3. Infrastructure cost.
4. Security and privacy implications.
5. Database impact.
6. Existing module dependencies.
7. Development timeline.
8. Future maintainability.

Major changes shall require explicit approval before implementation.

Approved changes shall be recorded in the project decision log and reflected in the SRS and relevant architecture documentation.

---

## 12. Pending Implementation Details

The following details remain subject to implementation decisions:

- Return and refund eligibility policy.
- Sample and giveaway handling.
- Product bundles and kits.
- Thermal printer compatibility.
- Offline recent-sales retention period.
- Authentication provider or session implementation.
- Production hosting and object storage.
- Backup frequency and retention.
- Detailed data migration procedures.

These items shall be resolved when their respective modules are designed.

---

End of Feature Scope Document.