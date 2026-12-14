# System Architecture — Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| Application Version | V1.0 |
| Author | Aditya Gangwal |
| Date | 13 December 2026 |
| Status | Architecture Baseline |

---

# 1. Purpose

This document defines the technical architecture of Veena Business OS, including its application structure, component responsibilities, communication mechanisms, security architecture, transaction management, deployment strategy and future extensibility.

The architecture is designed to satisfy the approved Software Requirements Specification and Feature Scope.

# 2. Architectural Objectives

- Maintain a simple and cost-effective infrastructure.
- Ensure inventory and financial data consistency.
- Provide secure access to business information.
- Maintain clear separation of responsibilities.
- Support independent frontend and backend development.
- Enable modular development and testing.
- Support responsive and offline read-only interfaces.
- Provide a foundation for future manufacturing, e-commerce and AI integration.
- Avoid unnecessary architectural complexity.

---

# 3. Architecture Selection

## 3.1 Selected Architecture

Veena Business OS shall use a modular monolith backend with a separate frontend application and centralized relational database.

The backend shall operate as a single deployable application while maintaining independent logical business modules.

## 3.2 Architecture Alternatives

| Architecture | Advantages | Limitations | Decision |
|---|---|---|---|
| Traditional Monolith | Simple initial development | Difficult to maintain without clear boundaries | Not selected |
| Modular Monolith | Modular code, shared transactions, simple deployment | Requires disciplined module boundaries | Selected |
| Microservices | Independent deployment and scaling | Increased infrastructure and operational complexity | Deferred |
| Serverless-only | Reduced server management | Potential execution and transaction limitations | Not selected as primary architecture |

## 3.3 Rationale

The modular monolith architecture is appropriate because:

- The initial user base is small.
- Inventory, procurement, sales and finance are closely related.
- Shared database transactions simplify consistency management.
- Infrastructure costs can remain relatively low.
- Modules can be developed and tested independently.
- Selected modules can be extracted into independent services in the future if required.

---

# 4. High-Level Design

## 4.1 System Context Diagram

```mermaid
flowchart TD
    Owner[Business Owner]
    Devices[Desktop / Tablet / Mobile]
    Frontend[Next.js Frontend]
    Backend[FastAPI Backend]
    Database[(Neon PostgreSQL)]
    Storage[(Object Storage)]
    Backup[(Backup Storage)]
    Future[Future External Integrations]

    Owner --> Devices
    Devices -->|HTTPS| Frontend
    Frontend <-->|REST API / JSON| Backend
    Backend <-->|SQLAlchemy / TLS| Database
    Backend <-->|Secure File Operations| Storage
    Database -->|Scheduled Backup Process| Backup
    Backend -.-> Future
```

## 4.2 Architectural Layers

| Layer | Responsibility |
|---|---|
| Client Layer | User interaction through supported web browsers |
| Presentation Layer | Application pages, forms, dashboards and navigation |
| API Layer | HTTP request handling and response generation |
| Application Layer | Business workflows and service coordination |
| Domain Layer | Business rules and validation |
| Data Access Layer | Database queries and persistence |
| Data Layer | Business records, constraints and transactions |
| Infrastructure Layer | Hosting, storage, logging and backups |

---

# 5. Technology Stack

| Component | Technology |
|---|---|
| Frontend Framework | Next.js |
| Frontend Language | TypeScript |
| Styling | Tailwind CSS |
| UI Components | shadcn/ui |
| Icons | Lucide |
| Charts | Recharts |
| Backend Framework | FastAPI |
| Backend Language | Python |
| ASGI Server | Uvicorn |
| Data Validation | Pydantic |
| ORM | SQLAlchemy |
| PostgreSQL Driver | Psycopg |
| Database | PostgreSQL |
| Database Hosting | Neon |
| Database Migrations | Alembic |
| API Documentation | OpenAPI and Swagger UI |
| PDF Generation | ReportLab |
| Excel Processing | OpenPyXL |
| Backend Testing | Pytest |
| Frontend Testing | Playwright |
| Version Control | Git and GitHub |
| Offline Storage | IndexedDB |
| Offline Application Support | Service Worker / PWA |

Production application hosting and object storage providers remain to be finalized.

---

# 6. Frontend Architecture

## 6.1 Responsibilities

The frontend shall be responsible for:

- Rendering application pages.
- Providing responsive navigation.
- Displaying dashboards and reports.
- Collecting user input.
- Performing client-side validation.
- Communicating with backend APIs.
- Displaying loading, success and error states.
- Supporting receipt previews and printing.
- Maintaining permitted offline read-only data.

The frontend shall not directly access the PostgreSQL database.

## 6.2 Frontend Directory Structure

```text
frontend/
├── public/
│   ├── images/
│   └── icons/
├── src/
│   ├── app/
│   │   ├── (auth)/
│   │   │   └── login/
│   │   ├── (dashboard)/
│   │   │   ├── dashboard/
│   │   │   ├── pos/
│   │   │   ├── products/
│   │   │   ├── inventory/
│   │   │   ├── purchases/
│   │   │   ├── suppliers/
│   │   │   ├── orders/
│   │   │   ├── customers/
│   │   │   ├── finance/
│   │   │   ├── reports/
│   │   │   └── settings/
│   │   ├── layout.tsx
│   │   └── globals.css
│   ├── components/
│   │   ├── ui/
│   │   ├── layout/
│   │   ├── forms/
│   │   └── shared/
│   ├── features/
│   ├── hooks/
│   ├── lib/
│   │   ├── api/
│   │   ├── auth/
│   │   ├── offline/
│   │   └── utils/
│   └── types/
├── tests/
├── package.json
├── next.config.ts
└── .env.example
```

## 6.3 Frontend Design Principles

- Use reusable UI components.
- Maintain consistent application styling.
- Organize business-specific functionality by feature.
- Use TypeScript interfaces for application data.
- Avoid duplicating backend business rules.
- Provide accessible forms and navigation.
- Use responsive layouts.
- Display clear validation and error messages.

Client-side validation improves usability but shall not replace backend validation.

## 6.4 Frontend State Management

Application state shall be divided into:

| State Type | Examples |
|---|---|
| Local UI State | Dialogs, filters and selected tabs |
| Server State | Products, inventory, orders and customers |
| Authentication State | Current authenticated user |
| Form State | Product forms and sales order forms |
| Offline State | Cached products, stock and recent sales |

React state and hooks shall be used initially. Additional state-management libraries may be introduced if justified by application complexity.

---

# 7. Backend Architecture

## 7.1 Responsibilities

The backend shall be responsible for:

- Authentication and authorization.
- API request validation.
- Business rule enforcement.
- Inventory transaction processing.
- Financial transaction processing.
- Database communication.
- Report generation.
- Audit logging.
- File management.
- Notification generation.
- Transaction consistency and error handling.

## 7.2 Backend Directory Structure

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   ├── exceptions.py
│   │   └── logging.py
│   ├── db/
│   │   ├── base.py
│   │   ├── session.py
│   │   └── dependencies.py
│   ├── modules/
│   │   ├── auth/
│   │   ├── settings/
│   │   ├── products/
│   │   ├── inventory/
│   │   ├── suppliers/
│   │   ├── purchases/
│   │   ├── customers/
│   │   ├── sales/
│   │   ├── finance/
│   │   ├── dashboard/
│   │   ├── reports/
│   │   ├── notifications/
│   │   └── audit/
│   └── shared/
│       ├── constants/
│       ├── schemas/
│       └── utils/
├── alembic/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── api/
├── alembic.ini
├── requirements.txt
└── .env.example
```

## 7.3 Internal Module Structure

A typical business module may contain:

```text
inventory/
├── __init__.py
├── models.py
├── schemas.py
├── router.py
├── service.py
└── repository.py
```

| Component | Responsibility |
|---|---|
| models.py | SQLAlchemy database models |
| schemas.py | Pydantic request and response schemas |
| router.py | HTTP endpoints |
| service.py | Business logic and transaction coordination |
| repository.py | Reusable database queries |

Simple modules may omit unnecessary abstraction layers.

## 7.4 Backend Request Lifecycle

```mermaid
flowchart TD
    Request[Incoming HTTP Request]
    Middleware[Middleware]
    Router[API Router]
    Auth[Authentication and Authorization]
    Validation[Pydantic Validation]
    Service[Business Service]
    Repository[Data Access Layer]
    Database[(PostgreSQL)]
    Response[API Response]

    Request --> Middleware
    Middleware --> Router
    Router --> Auth
    Auth --> Validation
    Validation --> Service
    Service --> Repository
    Repository <--> Database
    Service --> Response
```

The exact execution order of dependency resolution and request validation shall follow FastAPI's implementation. Authentication, authorization and validation must succeed before protected business operations are executed.

---

# 8. Business Module Architecture

## 8.1 Core Modules

| Module | Responsibility |
|---|---|
| Authentication | Owner login, logout and session management |
| Settings | Business profile and application configuration |
| Products | Product catalogue, categories, variants and SKU |
| Inventory | Stock items, batches, reservations and movements |
| Suppliers | Supplier profiles and catalogues |
| Purchases | Purchase orders, receipts, invoices and returns |
| Customers | Customer profiles and purchase history |
| Sales | POS, orders, receipts and refunds |
| Finance | Accounting ledger, expenses and payments |
| Dashboard | Aggregated business metrics |
| Reports | Operational and financial reports |
| Notifications | Stock, expiry and payment alerts |
| Audit | Important application activity history |

## 8.2 Module Dependency Diagram

```mermaid
flowchart TD
    Foundation[Database and Authentication]
    Products[Product Catalogue]
    Inventory[Inventory Engine]
    Accounting[Accounting Engine]
    Suppliers[Suppliers]
    Customers[Customers]
    Purchases[Purchases]
    Conversion[Manual Stock Conversion]
    Sales[Sales and POS]
    Finance[Finance Interface]
    Reports[Reports and Analytics]
    Dashboard[Dashboard]

    Foundation --> Products
    Foundation --> Accounting
    Foundation --> Suppliers
    Foundation --> Customers
    Products --> Inventory
    Inventory --> Purchases
    Suppliers --> Purchases
    Accounting --> Purchases
    Inventory --> Conversion
    Accounting --> Conversion
    Inventory --> Sales
    Customers --> Sales
    Accounting --> Sales
    Accounting --> Finance
    Purchases --> Reports
    Conversion --> Reports
    Sales --> Reports
    Finance --> Reports
    Reports --> Dashboard
```

## 8.3 Module Communication Rules

- Business modules shall communicate through defined service interfaces.
- Modules shall not bypass inventory or accounting validation.
- Cross-module transactions shall use a shared database transaction.
- Inventory modifications shall be performed through the inventory service.
- Financial postings shall be performed through the accounting service.
- Circular module dependencies shall be avoided.
- Reports shall not modify operational business records.

---

# 9. Database Architecture

## 9.1 Database Selection

PostgreSQL hosted on Neon shall serve as the centralized business database.

SQLAlchemy shall provide database interaction, and Alembic shall manage schema migrations.

## 9.2 Database Design Principles

- UUID primary keys.
- Foreign key constraints.
- Unique constraints for identifiers such as SKU.
- Appropriate database indexes.
- Normalized relational tables.
- Fixed-precision decimal values for money and quantities.
- Timezone-aware timestamps.
- Atomic database transactions.
- Historical transaction preservation.
- Archival of referenced master records.

## 9.3 Database Access Rules

- The frontend shall never connect directly to PostgreSQL.
- Database credentials shall remain on the backend.
- Database sessions shall be managed through request-scoped dependencies.
- Business transactions shall commit only after all required operations succeed.
- Failed transactions shall be rolled back.
- Database connections shall use encrypted transport.
- Application database permissions shall follow the principle of least privilege.
- Development and production environments shall use separate databases.

## 9.4 Database Migration Strategy

Alembic shall be used to:

- Create initial database tables.
- Add or modify columns.
- Introduce constraints and indexes.
- Track database schema versions.
- Apply controlled schema changes.

Migration scripts shall be committed to Git.

Production migrations shall be reviewed and tested before execution.

Destructive migrations shall require a verified backup and recovery plan.

---

# 10. Central Inventory Engine

## 10.1 Inventory Classifications

The inventory engine shall support:

- Finished goods.
- Raw materials.
- Packaging materials.
- Bulk products.

```mermaid
flowchart TD
    Finished[Finished Goods]
    Raw[Raw Materials]
    Packaging[Packaging Materials]
    Bulk[Bulk Products]

    Finished --> Engine[Central Inventory Engine]
    Raw --> Engine
    Packaging --> Engine
    Bulk --> Engine

    Engine --> Batches[Inventory Batches]
    Engine --> Movements[Stock Movement Ledger]
    Engine --> Reservations[Stock Reservations]
    Engine --> Costing[Inventory Costing]
    Engine --> Validation[Stock Validation]
```

## 10.2 Inventory Engine Responsibilities

- Maintain stock balances.
- Record inventory batches.
- Convert compatible measurement units.
- Validate available quantities.
- Allocate eligible batches using FIFO.
- Maintain stock reservations.
- Record stock movements.
- Calculate moving weighted average costs.
- Prevent negative stock.
- Block expired and unverified required-expiry stock.
- Support manual stock conversion.
- Support reconciliation and correction transactions.

## 10.3 Stock Balance Definitions

Physical stock represents the total quantity physically held.

Eligible stock represents physical stock that satisfies the required sale or consumption conditions.

Reserved stock represents eligible quantities allocated to confirmed orders.

Available stock is calculated as:

Available Stock = Eligible Physical Stock - Reserved Stock

Blocked stock shall not be included in available stock.

## 10.4 Stock Allocation

FIFO shall be used for physical batch allocation.

Eligible batches shall be ordered by receipt timestamp, with a deterministic secondary identifier to resolve ties.

Expired, damaged, blocked and unverified required-expiry batches shall be excluded.

Eligibility shall be checked again when a sale is completed.

If a reserved batch becomes ineligible before completion, the system shall attempt a valid reallocation or reject completion.

## 10.5 Inventory Costing

Moving weighted average costing shall be used for financial inventory valuation.

New Average Cost = (Existing Inventory Value + Incoming Inventory Value) / (Existing Quantity + Incoming Quantity)

Physical FIFO allocation shall remain independent of financial costing.

The system shall preserve historical transaction costs.

Inventory value and costing calculations shall use decimal arithmetic with defined rounding rules.

## 10.6 Stock Movement Ledger

Every posted inventory transaction shall generate a traceable stock movement.

Movement records shall include:

- Inventory item.
- Inventory batch.
- Quantity change.
- Movement type.
- Financial cost.
- Originating business transaction.
- Responsible user.
- Timestamp.
- Reason where applicable.

Completed movements shall not be directly modified or deleted.

Corrections shall be performed using adjustment or reversal transactions.

---

# 11. Procurement Architecture

Purchase orders, goods receipts, supplier invoices and payments shall be maintained as separate business entities.

```mermaid
flowchart TD
    Supplier[Supplier]
    PO[Purchase Order]
    Receipt[Goods Receipt]
    Inventory[Inventory Update]
    Invoice[Supplier Invoice]
    Payable[Accounts Payable]
    Payment[Supplier Payment]

    Supplier --> PO
    PO --> Receipt
    Receipt --> Inventory
    Receipt --> Invoice
    Invoice --> Payable
    Payment --> Payable
```

The system shall support partial deliveries and partial payments.

Confirming a goods receipt shall update inventory and create the required accounting posting.

If goods are received before a supplier invoice is recorded, the accounting engine shall use a goods-received-not-invoiced clearing account.

Recording the supplier invoice shall reconcile the relevant clearing balance with accounts payable.

Purchase cost differences shall be handled through a documented inventory and expense adjustment policy.

---

# 12. Sales Architecture

## 12.1 Order Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Confirmed
    Draft --> Cancelled
    Confirmed --> Completed
    Confirmed --> Cancelled
    Completed --> PartiallyReturned
    Completed --> Returned
    PartiallyReturned --> Returned
    Cancelled --> [*]
    Returned --> [*]
```

## 12.2 Order Processing Rules

- Draft orders shall not affect inventory.
- Confirmed orders shall reserve eligible stock.
- Completed sales shall deduct physical stock.
- Cancellation before completion shall release reservations.
- Completed sales shall be corrected through returns or reversals.
- Payment status shall remain independent of order status.
- Anonymous walk-in sales shall be supported.
- Outstanding credit shall require an identifiable customer.

## 12.3 Sale Completion Sequence

```mermaid
sequenceDiagram
    actor Owner
    participant UI as Next.js
    participant API as FastAPI
    participant Sales as Sales Service
    participant Inv as Inventory Service
    participant Fin as Accounting Service
    participant DB as PostgreSQL

    Owner->>UI: Complete sale
    UI->>API: Submit completion request
    API->>API: Authenticate and validate
    API->>Sales: Complete order
    Sales->>DB: Begin transaction
    Sales->>Inv: Validate and deduct reserved stock
    Inv->>DB: Update batches and movements
    Sales->>Fin: Post revenue and COGS
    Fin->>DB: Create journal entries
    Sales->>DB: Save invoice and order status
    Sales->>DB: Commit transaction
    DB-->>Sales: Transaction committed
    Sales-->>API: Sale completed
    API-->>UI: Success response
    UI-->>Owner: Display receipt
```

If any required operation fails before commit, all related database changes shall be rolled back.

PDF rendering and other non-database operations shall occur after successful transaction commit and shall be safely retryable.

---

# 13. Manual Stock Conversion Architecture

Version 1.0 shall support manual conversion of bulk products and packaging materials into finished goods.

```mermaid
flowchart LR
    Bulk[Bulk Product]
    Bottles[Bottles]
    Caps[Caps]
    Labels[Labels]

    Bulk --> Conversion[Manual Conversion]
    Bottles --> Conversion
    Caps --> Conversion
    Labels --> Conversion

    Conversion --> Finished[Finished Goods Batch]
    Conversion --> Waste[Recorded Wastage]
    Conversion --> Ledger[Stock Movements]
    Conversion --> Finance[Accounting Posting]
```

The conversion service shall:

1. Validate selected input batches.
2. Validate available quantities.
3. Record actual material consumption.
4. Record actual finished output.
5. Record wastage.
6. Deduct input stock.
7. Create finished goods batches.
8. Transfer applicable inventory value.
9. Preserve batch traceability.
10. Commit all required database changes atomically.

Automated formulations, production scheduling and BOM management are outside V1.

---

# 14. Finance and Accounting Architecture

## 14.1 Accounting Engine

The application shall maintain an internal double-entry accounting ledger.

Each posted financial transaction shall generate balanced journal entries.

Total Debits = Total Credits

## 14.2 Initial Account Categories

- Cash.
- Bank.
- UPI or payment clearing accounts.
- Accounts receivable.
- Accounts payable.
- Goods received but not invoiced.
- Finished goods inventory.
- Raw material inventory.
- Packaging inventory.
- Bulk product inventory.
- Sales revenue.
- Sales returns and discounts.
- Cost of goods sold.
- Operating expenses.
- Inventory losses.
- Owner capital and drawings.

## 14.3 Example Accounting Postings

| Transaction | Debit | Credit |
|---|---|---|
| Inventory received before invoice | Inventory | Goods received but not invoiced |
| Matching supplier invoice | Goods received but not invoiced | Accounts payable |
| Supplier payment | Accounts payable | Cash or bank |
| Cash sale | Cash or bank | Sales revenue |
| Credit sale | Accounts receivable | Sales revenue |
| Cost recognition on sale | COGS | Inventory |
| Customer payment | Cash or bank | Accounts receivable |
| Operating expense paid | Expense account | Cash or bank |
| Manual stock conversion | Finished goods inventory | Input inventory accounts |
| Inventory write-off | Inventory loss | Inventory |

The table illustrates simplified postings. Discounts, refunds, advances, shipping charges, cost differences and conversion losses require additional posting rules.

## 14.4 Financial Integrity

- Posted journal entries must balance.
- Duplicate financial postings shall be prevented.
- Historical accounting entries shall be preserved.
- Corrections shall use reversal or adjustment entries.
- Financial reports shall use posted transactions.
- Personal and business transactions shall remain distinguishable.
- Inventory subledger values shall reconcile with relevant general ledger accounts.

---

# 15. Transaction and Concurrency Management

## 15.1 Atomic Transactions

Related business operations shall execute within a single database transaction.

Examples include:

- Completing a sale.
- Confirming a goods receipt.
- Processing a customer return.
- Posting a manual stock conversion.
- Recording an inventory adjustment.

The service coordinating the business operation shall own the transaction boundary.

Individual repositories shall not independently commit parts of a shared business transaction.

## 15.2 Concurrency Control

PostgreSQL row-level locking and appropriate database constraints shall prevent simultaneous requests from allocating the same stock.

Inventory rows and associated cost balances shall be locked in a consistent order to reduce deadlock risk.

Stock availability shall be revalidated within the transaction.

Deadlocks and transient database errors shall be handled through bounded, safe retry mechanisms.

## 15.3 Idempotency

Critical transaction endpoints shall support idempotent processing.

Examples:

- Sale completion.
- Goods receipt confirmation.
- Payment recording.
- Stock conversion.
- Return processing.

The system shall associate idempotency keys with the authenticated user, operation and request payload.

Repeated requests with the same valid key and payload shall not create duplicate inventory or financial records.

Reusing a key with a conflicting payload shall be rejected.

---

# 16. API Architecture

## 16.1 API Design

The application shall use REST APIs with JSON request and response bodies.

Base API path:

```text
/api/v1/
```

## 16.2 HTTP Methods

| Method | Purpose |
|---|---|
| GET | Retrieve records |
| POST | Create records or execute business operations |
| PATCH | Modify permitted fields |
| PUT | Replace permitted resource representations |
| DELETE | Remove permitted temporary resources only |

Historical business transactions shall not be directly deleted.

## 16.3 HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Successful request without response body |
| 400 | Invalid business request |
| 401 | Authentication required |
| 403 | Access denied |
| 404 | Resource not found |
| 409 | Resource or transaction conflict |
| 422 | Request validation failure |
| 429 | Rate limit exceeded |
| 500 | Unexpected server error |
| 503 | Service temporarily unavailable |

## 16.4 Error Response Structure

```json
{
  "error": {
    "code": "INSUFFICIENT_STOCK",
    "message": "The requested quantity exceeds available stock.",
    "request_id": "example-request-id",
    "details": {}
  }
}
```

Detailed internal exceptions and database errors shall not be exposed to users.

---

# 17. Authentication and Security Architecture

## 17.1 Authentication

Version 1.0 shall support a single owner account.

The proposed implementation is server-managed authentication with secure session cookies.

Passwords shall be hashed using a modern password-hashing algorithm such as Argon2id if authentication is self-managed.

Session identifiers shall be unpredictable, expire appropriately and be revocable.

Production authentication cookies shall use Secure and HttpOnly attributes with an appropriate SameSite policy.

The final authentication implementation shall be documented before development.

## 17.2 Authorization

All protected backend endpoints shall enforce authorization.

The initial authorization model shall support the owner role while remaining extensible for future employee roles and permissions.

Frontend route protection alone shall not be considered sufficient authorization.

## 17.3 Security Controls

- HTTPS in production.
- Secure password hashing.
- Session expiration and revocation.
- Login rate limiting.
- Server-side input validation.
- Parameterized database queries.
- CSRF protection for cookie-authenticated state-changing requests.
- Restricted CORS configuration where required.
- Secure environment variables.
- File type and size validation.
- Private document storage.
- Audit logging.
- Dependency security monitoring.
- Sensitive data minimization.
- Secure backup handling.

## 17.4 Secret Management

Sensitive values shall be stored in environment variables or an appropriate secret-management service.

Examples:

```text
DATABASE_URL
SESSION_SECRET
STORAGE_ACCESS_KEY
STORAGE_SECRET_KEY
APP_ENV
```

Actual credentials shall never be committed to Git.

An `.env.example` file shall contain placeholder values only.

---

# 18. File Storage Architecture

PostgreSQL shall primarily store structured business data.

Product images, supplier invoices, quality documents and other uploaded files shall be stored using an object storage service.

Database records shall retain:

- File identifier.
- Storage object key.
- File type.
- File size.
- Upload timestamp.
- Associated business record.
- Responsible user.

Private documents shall require authorized access.

The object storage provider and retention policies remain pending.

---

# 19. Offline Architecture

Version 1.0 shall support limited offline read-only functionality using PWA capabilities.

```mermaid
flowchart TD
    Browser[Web Application]
    Worker[Service Worker]
    Cache[Application Asset Cache]
    Local[(IndexedDB)]
    API[FastAPI Backend]
    DB[(PostgreSQL)]

    Browser --> Worker
    Worker --> Cache
    Browser <--> Local
    Browser <-->|Online Requests| API
    API <--> DB
```

## 19.1 Supported Offline Data

- Product catalogue.
- Previously synchronized inventory balances.
- Limited recent sales summaries.

## 19.2 Offline Restrictions

- No new sales.
- No inventory modifications.
- No payment recording.
- No purchase confirmation.
- No financial postings.
- No offline transaction queue.

## 19.3 Offline Security

- Minimize cached customer and financial information.
- Display the last successful synchronization time.
- Clearly indicate offline mode.
- Clear application-managed sensitive caches on logout.
- Restrict caching to approved data.
- Apply a defined offline access expiration policy.
- Treat offline inventory balances as historical snapshots.

Browser storage cannot guarantee confidentiality on a compromised or shared device. Offline functionality shall be enabled only after the associated security controls are tested.

---

# 20. Reporting and Notification Architecture

## 20.1 Reporting

Reports shall retrieve information from operational records and posted accounting entries.

Initial reports shall use PostgreSQL queries and appropriate indexes.

Separate analytics databases and data warehouses are not required for V1.

Large exports may use background processing if necessary.

## 20.2 Notifications

The notification service shall support:

- Low-stock alerts.
- Raw material shortage alerts.
- Upcoming expiry alerts.
- Pending payment reminders.

Notifications shall be generated through relevant business events and periodic checks.

Duplicate active notifications shall be avoided.

The scheduling mechanism remains to be finalized according to the production hosting environment.

---

# 21. Receipt Generation Architecture

The receipt service shall generate:

- A4 PDF receipts.
- Thermal receipt layouts.
- Printable receipts.
- Shareable receipt files.

Both receipt formats shall use the same immutable sales invoice data.

Thermal layouts shall target common 58 mm and 80 mm paper widths, subject to printer testing.

WhatsApp sharing shall initially be performed manually through supported browser or device capabilities.

Automated WhatsApp messaging is outside V1.

---

# 22. Deployment Architecture

## 22.1 Proposed Production Topology

```mermaid
flowchart TD
    User[Business Owner]
    HTTPS[HTTPS Entry Point]
    Frontend[Next.js Hosting]
    Backend[FastAPI Hosting]
    Database[(Neon PostgreSQL)]
    Storage[(Object Storage)]
    Backup[(Independent Backup Storage)]
    Scheduler[Scheduled Jobs]

    User --> HTTPS
    HTTPS --> Frontend
    HTTPS --> Backend
    Frontend --> Backend
    Backend --> Database
    Backend --> Storage
    Scheduler --> Backend
    Scheduler -->|Database Backup| Backup
    Database -.->|Backup Source| Backup
```

The preferred deployment topology shall expose the frontend and API through a common application origin where practical, simplifying secure session handling.

If separate origins are required, CORS, cookies and CSRF protections shall be configured and tested accordingly.

## 22.2 Environments

| Environment | Purpose |
|---|---|
| Development | Local application development |
| Testing | Automated and integration testing |
| Production | Live business operations |

Production credentials and business records shall not be used for routine development or automated tests.

## 22.3 Infrastructure Constraints

The initial development budget is ₹0.

Free-tier services may be used during development.

Production hosting shall be selected after verifying:

- Commercial-use eligibility.
- Database and storage limits.
- Service availability.
- Cold-start behavior.
- Backup and recovery support.
- Scheduled job support.
- Security configuration.
- Upgrade costs.

No production service availability or zero-cost guarantee is assumed.

---

# 23. Backup and Recovery Architecture

The backup strategy shall include:

- Automated database backups.
- Independent encrypted backup copies.
- Object storage backup or recovery procedures.
- Controlled backup retention.
- Periodic restoration testing.
- Documented recovery procedures.
- Restricted backup access.

Proposed initial recovery targets:

| Metric | Target |
|---|---|
| Recovery Point Objective | Maximum 24 hours of data loss |
| Recovery Time Objective | Restore service within 4 hours |

These are proposed targets, not verified capabilities.

The final backup schedule and recovery objectives shall depend on business requirements, provider capabilities and successful recovery testing.

---

# 24. Logging and Monitoring

The application shall maintain:

- Application error logs.
- Request identifiers.
- Authentication failure logs.
- Important business activity logs.
- Database transaction failure logs.
- Backup execution records.
- Health-check endpoints.

Passwords, session identifiers, database credentials and unnecessary customer information shall not be included in logs.

Audit logs and technical application logs shall serve separate purposes.

---

# 25. Testing Architecture

## 25.1 Testing Levels

| Level | Purpose |
|---|---|
| Unit Testing | Verify individual business rules and functions |
| Integration Testing | Verify interactions between services and PostgreSQL |
| API Testing | Verify endpoint behavior and authorization |
| End-to-End Testing | Verify complete user workflows |
| Concurrency Testing | Verify simultaneous stock operations |
| Security Testing | Verify authentication and data protection |
| Recovery Testing | Verify database and file restoration |

## 25.2 Critical Test Areas

- Negative stock prevention.
- FIFO allocation.
- Moving weighted average costing.
- Expiry validation.
- Stock reservation and cancellation.
- Atomic sale completion.
- Partial purchase deliveries.
- Duplicate transaction prevention.
- Balanced accounting entries.
- Inventory and accounting reconciliation.
- Returns and refunds.
- Authentication and authorization.
- Offline restrictions.
- Backup restoration.

---

# 26. Future Extensibility

The modular architecture shall support future capabilities without prematurely implementing them.

```mermaid
flowchart TD
    UI[Veena Business OS]
    API[Business Service APIs]
    Inventory[Inventory]
    Sales[Sales]
    Finance[Finance]
    Database[(PostgreSQL)]

    UI --> API
    API --> Inventory
    API --> Sales
    API --> Finance

    Inventory --> Database
    Sales --> Database
    Finance --> Database

    AI[Future AI Orchestrator]
    Agents[Specialized AI Agents]
    Approval[Human Approval Layer]
    Store[Future E-commerce Store]
    Manufacturing[Future Manufacturing Module]

    AI -.-> Agents
    Agents -.-> Approval
    Approval -.-> API
    Store -.-> API
    Manufacturing -.-> API
```

Future AI agents shall access business information through controlled service interfaces.

AI agents shall not receive unrestricted production database access.

Sensitive actions shall require appropriate authorization and human approval.

Future integrations shall preserve existing inventory and accounting integrity rules.

---

# 27. Architecture Constraints

- Single business organization initially.
- Single storage location initially.
- Single owner account initially.
- Online connectivity required for transactions.
- Limited offline read-only access.
- Non-GST receipts initially.
- No full manufacturing module.
- No microservices requirement.
- No AI functionality in V1.
- Initial development budget of ₹0.

---

# 28. Pending Technical Decisions

The following implementation decisions remain open:

- Production frontend hosting.
- Production backend hosting.
- Object storage provider.
- Final authentication and session implementation.
- Database connection pooling configuration.
- Database isolation and locking details.
- Inventory costing precision and rounding policy.
- Purchase cost adjustment policy.
- Return and refund accounting rules.
- Offline cache expiration and retention.
- Notification scheduling mechanism.
- Backup provider and retention period.
- Thermal printer compatibility.
- Production monitoring tools.

All significant decisions shall be documented in the Architecture Decision Log.

---

# 29. Related Documents

- 01_Project_Overview.md
- 02_Software_Requirements.md
- 03_Feature_Scope.md
- 05_Database_Design.md
- 06_ER_Diagram.md
- 07_API_Specification.md
- 08_UI_Design.md
- 09_Development_Roadmap.md
- 10_Testing_Strategy.md
- 11_Decision_Log.md

---

End of System Architecture Document.