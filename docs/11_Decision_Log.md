# Architecture and Business Decision Log — Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| Author | Aditya Gangwal |
| Date | December 2026 |
| Status | Initial Decision Baseline |
| Target Release | V1.0 |

---

# 1. Purpose

This document records architectural, technical, operational and business decisions made during the planning and development of Veena Business OS.

It shall provide a historical reference for understanding the reasoning behind the system design and support informed decision-making during future development.

# 2. Decision Status Definitions

| Status | Meaning |
|---|---|
| Accepted | Approved as part of the current project baseline |
| Proposed | Recommended but awaiting final implementation approval |
| Pending | Requires further investigation or business input |
| Deferred | Intentionally excluded from the current release |
| Rejected | Alternative not selected under current requirements |
| Superseded | Replaced by a subsequent documented decision |

Accepted decisions may be reconsidered if business requirements or technical constraints change.

# 3. Decision Record Format

Each significant decision shall document:

- Decision identifier.
- Decision title.
- Status.
- Context.
- Alternatives considered.
- Selected approach.
- Rationale.
- Benefits.
- Trade-offs.
- Related requirements.
- Implementation implications.

Existing decisions shall not be silently overwritten. Significant changes shall be documented through updated or superseding records.

# 4. Business and Product Decisions

## BRD-001 — Build an Integrated Business Operating System

Status: Accepted.

Context:

The business currently relies substantially on manual records and requires centralized management of inventory, purchases, sales and finances.

Alternatives:

- Basic inventory management application.
- Spreadsheet-based management.
- Third-party ERP subscription.
- Custom integrated business management platform.

Decision:

Develop Veena Business OS as an integrated modular business management platform.

Rationale:

- Greater control over business workflows.
- Reduced dependency on disconnected records.
- Support for future manufacturing.
- Support for future e-commerce integration.
- Support for future AI-powered business operations.

Trade-offs:

- Increased development effort.
- Greater maintenance responsibility.
- Requirement for comprehensive testing.

## BRD-002 — Single Owner in V1

Status: Accepted.

Decision:

V1 shall support one primary business owner account.

The architecture shall support future user roles and permissions without requiring a complete authentication redesign.

Benefits:

- Simplified initial implementation.
- Reduced access management complexity.
- Alignment with current business operations.

Trade-offs:

- No separate operational employee accounts in V1.
- Future role-based access control requires additional development.

## BRD-003 — Single Business Location

Status: Accepted.

Decision:

V1 shall support one inventory location.

Multi-location inventory, warehouse transfers and location-specific reporting shall be deferred.

## BRD-004 — Support Multiple Inventory Classifications

Status: Accepted.

Decision:

The system shall support:

- Finished goods.
- Raw materials.
- Packaging materials.
- Bulk products.

All four classifications shall use a shared inventory transaction engine.

Rationale:

The business requires more than finished product tracking and intends to expand into manufacturing.

## BRD-005 — Defer Full Manufacturing Management

Status: Accepted.

Decision:

Full manufacturing functionality shall not be included in V1.

Deferred capabilities include:

- Formulations.
- Bill of materials.
- Automated recipes.
- Production scheduling.
- Manufacturing yield optimization.
- Automated manufacturing costing.

Manual bulk-to-finished-goods conversion shall remain within V1.

## BRD-006 — Non-GST Receipts

Status: Accepted.

Decision:

V1 shall generate non-GST business receipts based on the current business requirements.

Future GST functionality shall be supported through architectural extensions.

The system shall not incorrectly represent non-GST receipts as GST tax invoices.

Applicable tax and invoicing obligations shall be reviewed before production use.

## BRD-007 — Multiple Selling Prices

Status: Accepted.

Decision:

The system shall support:

- Retail price.
- Wholesale price.
- Customer-specific price.
- Authorized custom selling price.
- Discounts.
- MRP where applicable.

Historical sales shall preserve the actual transaction price.

Exact pricing precedence and customer-specific price persistence require implementation-level approval.

## BRD-008 — Anonymous Walk-In Customers

Status: Accepted.

Decision:

Ordinary fully paid walk-in sales shall not require customer registration.

Credit sales shall require an identified customer.

Rationale:

- Faster checkout.
- Reduced unnecessary collection of personal information.
- Reliable tracking of outstanding payments.

## BRD-009 — Multiple Payment Methods

Status: Accepted.

Decision:

V1 shall support:

- Cash.
- UPI.
- Bank transfer.
- Split payments.
- Partial payments.
- Outstanding balances.

Payment gateways and automated bank verification shall be deferred.

Recorded payments shall represent manually confirmed business transactions.

## BRD-010 — Separate Order and Payment Status

Status: Accepted.

Decision:

Order status and payment status shall remain independent.

A completed order may be unpaid or partially paid.

A confirmed order may have an associated advance payment where supported by the approved accounting policy.

## BRD-011 — A4 and Thermal Receipts

Status: Accepted.

Decision:

The system shall support A4 and thermal receipt formats.

Proposed thermal widths are 58 mm and 80 mm.

Final printer compatibility remains pending.

## BRD-012 — Minimize Initial Operating Costs

Status: Accepted.

Decision:

The project shall initially target minimal recurring infrastructure costs, preferably ₹0 per month where feasible.

Free-tier infrastructure may be used only where:

- Commercial usage is permitted.
- Security requirements are satisfied.
- Service limits are suitable.
- Backup and recovery requirements can be met.

Zero-cost production operation is a target, not a guaranteed outcome.

# 5. Technology and Architecture Decisions

## ADR-001 — Modular Monolith Architecture

Status: Accepted.

Context:

The system contains multiple related business domains but is initially being developed and maintained by a single developer.

Alternatives:

- Traditional unstructured monolith.
- Modular monolith.
- Microservices.
- Serverless-first architecture.

Decision:

Use a modular monolith backend with clearly separated business modules.

Rationale:

- Simpler deployment.
- Easier debugging.
- Shared database transactions.
- Reduced infrastructure overhead.
- Lower initial operating cost.
- Clear separation of business responsibilities.

Trade-offs:

- Modules share a deployment lifecycle.
- Independent scaling is limited.
- Module boundaries require architectural discipline.

Future consideration:

Individual modules may be extracted into independent services if business scale justifies the complexity.

## ADR-002 — Next.js Frontend

Status: Accepted.

Alternatives:

- Streamlit.
- Plain React.
- Next.js.
- Angular.
- Vue.

Decision:

Use Next.js with TypeScript.

Rationale:

- Structured application routing.
- Reusable React components.
- Responsive interface development.
- Flexible rendering approaches.
- Strong frontend ecosystem.
- Future e-commerce integration potential.

Trade-offs:

- Greater learning curve than Streamlit.
- Additional frontend build process.
- Separate frontend and backend integration.

## ADR-003 — TypeScript

Status: Accepted as part of the frontend stack.

Decision:

Use TypeScript instead of JavaScript-only application development.

Benefits:

- Compile-time type checking.
- Improved API contract representation.
- Better editor assistance.
- Safer refactoring.
- Improved maintainability.

Trade-offs:

- Additional type definitions.
- Increased initial learning effort.

TypeScript shall not replace runtime validation of external data.

## ADR-004 — Tailwind CSS and shadcn/ui

Status: Accepted.

Decision:

Use Tailwind CSS and shadcn/ui for the frontend design system.

Rationale:

- Consistent styling.
- Responsive layout support.
- Reusable interface components.
- Greater control over branding.
- Reduced repetitive UI development.

Accessibility shall still be verified for the final implemented components.

## ADR-005 — FastAPI Backend

Status: Accepted.

Alternatives:

- Flask.
- Django.
- FastAPI.
- Node.js and Express.

Decision:

Use FastAPI with Python.

Rationale:

- Pydantic-based request validation.
- Automatic OpenAPI documentation.
- Typed API contracts.
- Python ecosystem compatibility.
- Modular application development.
- Future AI and data analytics integration.

Trade-offs:

- Authentication and administration require explicit implementation.
- Application structure must be maintained consistently.
- Asynchronous programming shall be introduced only where appropriate.

## ADR-006 — PostgreSQL Database

Status: Accepted.

Alternatives:

- SQLite.
- MySQL.
- MongoDB.
- PostgreSQL.

Decision:

Use PostgreSQL as the primary relational database.

Rationale:

- Strong relational constraints.
- ACID transactions.
- Concurrent transaction handling.
- Row-level locking.
- Decimal financial data types.
- Advanced indexing.
- Structured relationships.
- Future scalability.

Trade-offs:

- Database infrastructure required.
- Connection management required.
- Backup and migration procedures required.
- Greater administration complexity than SQLite.

## ADR-007 — Neon PostgreSQL

Status: Accepted as the initial database provider choice.

Decision:

Use Neon PostgreSQL for proposed hosted database infrastructure.

Rationale:

- Managed PostgreSQL.
- Reduced infrastructure administration.
- Convenient development database setup.
- Potentially low initial operating costs.

Trade-offs:

- Internet dependency.
- Provider-specific service limits.
- Potential cold-start latency.
- Possible future operating costs.

Production suitability, commercial usage terms, backup capabilities and service limits shall be verified before deployment.

## ADR-008 — SQLAlchemy ORM

Status: Accepted.

Decision:

Use SQLAlchemy for database models, queries and transaction management.

Benefits:

- Python-based database interaction.
- Structured model definitions.
- Relationship management.
- Parameterized queries.
- Transaction control.
- Maintainable persistence layer.

Trade-offs:

- ORM behavior requires careful understanding.
- Inefficient queries may create performance problems.
- Complex operations may require explicit SQL.

## ADR-009 — Alembic Database Migrations

Status: Accepted.

Decision:

Use Alembic to manage version-controlled database schema changes.

Rationale:

- Reproducible database initialization.
- Controlled schema evolution.
- Migration history.
- Development and production consistency.

Production schemas shall not be modified through undocumented manual changes.

## ADR-010 — REST API

Status: Accepted.

Alternatives:

- REST.
- GraphQL.
- RPC-based APIs.

Decision:

Use versioned REST APIs under `/api/v1`.

Rationale:

- Clear resource-oriented interfaces.
- Straightforward debugging.
- OpenAPI documentation.
- Broad client compatibility.
- Suitable for current application requirements.

Future external integrations shall use controlled and documented API contracts.

## ADR-011 — Separate Frontend and Backend

Status: Accepted.

Decision:

Maintain separate frontend and backend application directories within the same project repository.

The frontend shall communicate with FastAPI through authenticated APIs.

The frontend shall never connect directly to PostgreSQL.

Benefits:

- Separation of responsibilities.
- Independent frontend and backend testing.
- Reusable business APIs.
- Future mobile and e-commerce integration.

Trade-offs:

- Additional integration complexity.
- Session, CORS and deployment configuration requirements.

## ADR-012 — Private Object Storage

Status: Proposed.

Decision:

Store product images and business documents in suitable object storage.

Store file metadata and authorized references in PostgreSQL.

Benefits:

- Reduced database storage overhead.
- Controlled document access.
- Easier file lifecycle management.

Final storage provider remains pending.

## ADR-013 — Frontend Supporting Libraries

Status: Proposed.

Recommended libraries:

- TanStack Query for server state.
- React Hook Form for form management.
- Zod for frontend validation.
- Recharts for charts.
- Lucide Icons for icons.

Dependencies shall be introduced only when their corresponding functionality is implemented.

# 6. Database Design Decisions

## DBD-001 — UUID Primary Keys

Status: Accepted.

Alternatives:

- Sequential integer identifiers.
- UUID identifiers.

Decision:

Use UUID primary keys for business entities.

Rationale:

- Independent identifier generation.
- Reduced identifier collision risk across future integrations.
- Convenient data merging.
- Support for distributed application extensions.

Trade-offs:

- Larger indexes than integer identifiers.
- Less human-readable identifiers.
- Potential index locality concerns.

Human-readable business references shall remain separate from internal UUIDs.

UUIDs shall not be treated as authorization controls.

## DBD-002 — Relational Data Normalization

Status: Accepted.

Decision:

Use normalized relational tables for master data and operational records.

Controlled denormalization shall be permitted for:

- Historical invoice snapshots.
- Inventory balance summaries.
- Reporting optimization.
- Other justified performance requirements.

Derived values shall remain reconcilable with authoritative transaction records.

## DBD-003 — Decimal Financial Arithmetic

Status: Accepted.

Decision:

Use Python Decimal and PostgreSQL NUMERIC for monetary and inventory costing calculations.

Binary floating-point arithmetic shall not be used as the authoritative representation of posted financial amounts.

Proposed precision:

- Posted monetary amounts: NUMERIC(18,2).
- Quantities and unit costs: NUMERIC(20,6).

Final rounding and residual handling policies remain pending.

## DBD-004 — Archive Instead of Delete

Status: Accepted.

Decision:

Products, suppliers, customers and other referenced master records shall generally be archived rather than permanently deleted.

Benefits:

- Historical transaction preservation.
- Referential integrity.
- Auditability.

Trade-offs:

- Archived records require appropriate filtering.
- Database retention policies require consideration.

Applicable privacy-related deletion obligations shall be addressed separately.

## DBD-005 — Immutable Posted Transactions

Status: Accepted.

Decision:

Posted stock movements, completed invoices and posted journal entries shall not be directly modified through ordinary application workflows.

Corrections shall use authorized compensating transactions or reversals.

Rationale:

- Reliable audit history.
- Financial traceability.
- Reduced risk of silent record corruption.

## DBD-006 — Database Constraints

Status: Accepted.

Decision:

Use database-level constraints where appropriate, including:

- Primary keys.
- Foreign keys.
- Unique constraints.
- Check constraints.
- Required fields.

Cross-record business rules shall be enforced through transaction services and appropriate database safeguards.

Frontend validation alone shall not be considered sufficient.

## DBD-007 — Historical Snapshots

Status: Accepted.

Decision:

Posted invoices shall preserve relevant historical values, including:

- Product name.
- Variant description.
- SKU.
- Quantity.
- Selling price.
- Discounts.
- Customer details where required.
- Business details.
- Applicable cost information.

Subsequent master data changes shall not alter historical transaction documents.

# 7. Inventory Management Decisions

## IVD-001 — Unified Inventory Engine

Status: Accepted.

Decision:

Use a common inventory transaction engine for all four inventory classifications.

Rationale:

- Consistent quantity tracking.
- Reusable stock movement logic.
- Shared valuation rules.
- Simplified reconciliation.
- Reduced duplicate code.

## IVD-002 — Moving Weighted Average Costing

Status: Accepted.

Alternatives:

- FIFO financial costing.
- LIFO financial costing.
- Standard costing.
- Moving weighted average costing.

Decision:

Use moving weighted average costing for financial inventory valuation.

Formula:

New average cost = (Existing inventory value + Incoming inventory value) / (Existing quantity + Incoming quantity)

Rationale:

- Consistent pooled inventory valuation.
- Reduced sensitivity to individual purchase price fluctuations.
- Suitable for interchangeable inventory items.
- Simplified internal cost reporting.

Trade-offs:

- Financial outgoing cost may differ from the acquisition cost of the physically selected batch.
- Precision and rounding require careful handling.

Historical batch acquisition costs shall remain available for traceability.

## IVD-003 — FIFO Physical Allocation

Status: Accepted.

Alternatives:

- FIFO.
- LIFO.
- FEFO.
- Manual batch selection.

Decision:

Use FIFO for physical allocation among eligible inventory batches.

Eligibility checks shall occur before FIFO allocation.

Rationale:

- Prioritizes older received stock.
- Supports consistent allocation.
- Preserves batch traceability.

Trade-offs:

- FIFO does not necessarily prioritize the earliest expiry date.
- Expiry monitoring remains essential.

FEFO may be reconsidered in a future decision if expiry-related operational risks justify a change.

## IVD-004 — Batch-Level Inventory Tracking

Status: Accepted.

Decision:

Maintain batch-level inventory information, including:

- Internal batch identifier.
- Supplier batch reference.
- Receipt date.
- Manufacturing date where applicable.
- Expiry date.
- Expiry verification status.
- Physical quantity.
- Stock condition.
- Historical acquisition cost.

## IVD-005 — Unknown Expiry Handling

Status: Accepted.

Decision:

Inventory requiring expiry verification shall remain unavailable for sale or eligible consumption until expiry information is verified.

Unknown expiry dates shall not be invented.

Items for which expiry is genuinely not applicable may be marked accordingly under approved rules.

## IVD-006 — Stock Availability Separation

Status: Accepted.

Decision:

Distinguish:

- Physical stock.
- Eligible stock.
- Reserved stock.
- Blocked stock.
- Available stock.

Available stock shall be calculated from eligible stock after subtracting active reservations against eligible batches.

Reservations that become ineligible shall be identified and safely reallocated or rejected.

## IVD-007 — Prevent Negative Stock

Status: Accepted.

Decision:

No ordinary business transaction shall create negative physical stock or allocate more than available eligible stock.

Inventory validation shall occur within the protected database transaction.

## IVD-008 — Reserve at Confirmation

Status: Accepted.

Decision:

Draft sales orders shall not reserve stock.

Confirmed orders shall reserve eligible inventory.

Cancelled confirmed orders shall release applicable reservations.

## IVD-009 — Deduct at Completion

Status: Accepted.

Decision:

Physical stock shall be deducted when the sales order is successfully completed.

The system shall consume corresponding reservations and post associated financial records.

## IVD-010 — Manual Stock Conversion

Status: Accepted.

Decision:

V1 shall support manual conversion of bulk products and packaging materials into finished goods.

Conversion records shall include:

- Actual input quantities.
- Actual output quantities.
- Input batches.
- Output batches.
- Packaging consumption.
- Wastage.
- Cost transfer.
- Relevant financial postings.

Conversions shall execute atomically.

Full manufacturing recipes and automated production planning remain deferred.

## IVD-011 — Central Stock Movement Ledger

Status: Accepted.

Decision:

Every posted inventory quantity change shall produce an appropriate stock movement record.

Direct quantity modification outside approved transaction services shall be prohibited.

Inventory balances shall reconcile with posted movements and batch quantities.

Value-only adjustments require a separate approved design.

# 8. Procurement Decisions

## PRD-001 — Purchase Orders Do Not Increase Stock

Status: Accepted.

Decision:

Creating or confirming a purchase order shall not increase physical inventory.

Inventory shall increase only when a valid goods receipt is posted.

## PRD-002 — Separate Goods Receipts and Supplier Invoices

Status: Accepted.

Decision:

Goods receipts and supplier invoices shall be represented as separate business records.

Rationale:

- Physical delivery and invoicing may occur at different times.
- Partial deliveries must be supported.
- Received quantities must be reconciled against invoices.

## PRD-003 — Goods Received Not Invoiced

Status: Accepted as part of the accounting design.

Decision:

Posted goods receipts shall recognize inventory and an appropriate goods-received-not-invoiced obligation.

Supplier invoice posting shall reconcile the corresponding receipt values and supplier payable balances.

Exact purchase price variance handling remains pending.

## PRD-004 — Partial Deliveries and Payments

Status: Accepted.

Decision:

The system shall support:

- Partial goods receipts.
- Multiple receipts against a purchase order.
- Partial supplier payments.
- Outstanding supplier obligations.
- Purchase returns and supplier credits.

# 9. Financial and Accounting Decisions

## FND-001 — Internal Double-Entry Accounting

Status: Accepted.

Alternatives:

- Simple income and expense records.
- Single-entry bookkeeping.
- Internal double-entry accounting.

Decision:

Implement an internal double-entry ledger.

Every posted journal entry shall contain balanced debit and credit amounts.

Rationale:

- Financial consistency.
- Inventory valuation reconciliation.
- Receivables and payables tracking.
- Reliable profit reporting.
- Auditability.

Trade-offs:

- Increased implementation complexity.
- Accounting policies require explicit definition.
- Additional testing and reconciliation.

The application shall not be represented as a replacement for professional statutory accounting.

## FND-002 — Accounting Foundation Before Business Modules

Status: Accepted in the development roadmap.

Decision:

Implement the accounting posting foundation during V0.1.

Procurement, inventory and sales modules shall integrate with the accounting engine during their implementation.

The full finance user interface shall be developed later.

## FND-003 — Revenue and Cash Are Separate

Status: Accepted.

Decision:

Revenue recognition shall remain separate from payment collection.

Completed credit sales may generate revenue and accounts receivable without immediate cash collection.

## FND-004 — Cost of Goods Sold

Status: Accepted.

Decision:

Completed sales shall recognize cost of goods sold using the applicable moving weighted average inventory cost.

Posted COGS shall be preserved as historical transaction information.

## FND-005 — Separate Personal and Business Finances

Status: Accepted.

Decision:

Owner contributions and owner drawings shall remain distinct from operating revenue and expenses.

Personal withdrawals shall not incorrectly reduce reported operating profit.

## FND-006 — Receivables and Payables

Status: Accepted.

Decision:

Maintain customer receivables and supplier payables through posted transactions and payment allocations.

Outstanding balances shall reconcile with relevant accounting control accounts.

## FND-007 — Financial Reversals

Status: Accepted.

Decision:

Posted financial transactions shall be corrected through controlled reversals or compensating entries.

The original transaction history shall remain available.

Exact reversal dependencies and allocation reversal rules require further design.

## FND-008 — Opening Financial Balances

Status: Accepted.

Decision:

The system shall support verified opening financial balances during migration.

Historical business records that cannot be verified shall not be fabricated.

Opening balance data structures, source documentation and allocation procedures remain pending.

# 10. Transaction Reliability Decisions

## TRD-001 — Atomic Transactions

Status: Accepted.

Decision:

Critical operations shall execute within atomic database transactions.

Applicable operations include:

- Sale completion.
- Goods receipt posting.
- Stock adjustments.
- Stock conversions.
- Payment posting.
- Returns.
- Financial posting.

Failure shall not leave partial business changes.

## TRD-002 — Database Row-Level Locking

Status: Accepted in the architecture.

Decision:

Use appropriate PostgreSQL row-level locking for competing inventory and financial operations.

Deterministic lock ordering shall be used where practical.

Rationale:

- Prevent overselling.
- Prevent lost updates.
- Prevent conflicting payment allocations.
- Preserve transaction consistency.

Trade-offs:

- Lock contention.
- Potential deadlocks.
- Additional concurrency testing.

## TRD-003 — Idempotency

Status: Accepted.

Decision:

Critical transaction endpoints shall support idempotency.

Repeated requests with the same valid idempotency key and equivalent payload shall not create duplicate business effects.

Permanent transaction uniqueness shall supplement temporary request idempotency.

Retention and transaction identity policies remain pending.

## TRD-004 — Central Business Services

Status: Accepted.

Decision:

Inventory and accounting logic shall be implemented in reusable backend services.

API routes shall not independently duplicate critical business posting logic.

## TRD-005 — Receipt Generation After Transaction Commit

Status: Accepted in the architecture.

Decision:

Receipt generation shall occur from committed invoice records.

A receipt generation failure shall not invalidate an already completed sale.

The receipt shall be regenerable from the authoritative invoice data.

# 11. Security Decisions

## SEC-001 — Authentication Required

Status: Accepted.

Decision:

Business operations and private data shall require authentication.

Public registration shall not be supported in V1.

## SEC-002 — Secure Session Architecture

Status: Proposed.

Alternatives:

- Browser-stored JWT tokens.
- Server-managed sessions.
- Managed authentication provider.

Recommended approach:

Use secure server-managed sessions with HttpOnly cookies, appropriate CSRF protection and session revocation.

If self-managed authentication is selected, use a suitable modern password hashing algorithm such as Argon2id.

Final authentication implementation shall be confirmed during V0.1.

## SEC-003 — Backend Authorization

Status: Accepted.

Decision:

Authorization shall be enforced by the backend.

Frontend route restrictions shall improve usability but shall not replace backend security checks.

## SEC-004 — Environment Variables and Secret Management

Status: Accepted.

Decision:

Database credentials, session secrets, storage credentials and other sensitive configuration shall remain outside version-controlled source code.

Environment variable templates may be committed without real credentials.

## SEC-005 — Audit Logging

Status: Accepted.

Decision:

Critical administrative and business actions shall generate appropriate audit records.

Audit logs shall avoid unnecessary sensitive information.

## SEC-006 — Private Business Data

Status: Accepted.

Decision:

Real customer records, financial records, private business documents, database backups and proprietary formulations shall not be committed to public repositories.

Synthetic data shall be used for development and demonstrations.

## SEC-007 — Secure Production Communication

Status: Accepted.

Decision:

Production application communication shall use HTTPS.

Database connections and private file access shall follow suitable security configurations.

# 12. Offline and Recovery Decisions

## ORD-001 — Read-Only Offline Access

Status: Accepted.

Alternatives:

- Online-only application.
- Read-only offline access.
- Full offline transaction synchronization.

Decision:

Support read-only offline access to approved product, inventory and limited recent sales information.

Rationale:

- Useful during temporary connectivity loss.
- Reduced synchronization complexity.
- Reduced inventory and financial conflict risk.

Trade-offs:

- Sales cannot be completed offline.
- Cached information may become outdated.
- Offline data requires privacy controls.

## ORD-002 — No Offline Transaction Queue

Status: Accepted.

Decision:

V1 shall not queue offline sales, payments, stock adjustments or other critical financial operations for later synchronization.

## ORD-003 — Offline Storage Technology

Status: Proposed.

Decision:

Use IndexedDB and an appropriate service worker strategy for approved offline snapshots.

The system shall display the last synchronization time.

Retention, device access and logout behavior shall be verified during implementation.

## ORD-004 — Automated Backups

Status: Accepted.

Decision:

The system shall support automated backups and documented restoration procedures.

Backup verification shall include actual restoration into an isolated environment.

## ORD-005 — Recovery Targets

Status: Proposed.

Initial targets:

- Recovery Point Objective: 24 hours.
- Recovery Time Objective: 4 hours.

Final targets shall depend on business requirements, provider capabilities and available infrastructure.

# 13. User Interface Decisions

## UID-001 — Premium Green and Ivory Design

Status: Accepted.

Approved primary palette:

- Forest Green: #173D32.
- Sage Green: #91AA95.
- Ivory: #F8F5ED.
- Muted Gold: #C4A46B.
- Charcoal: #242424.

The interface shall prioritize professional presentation and operational clarity.

## UID-002 — Responsive Application

Status: Accepted.

Decision:

Support desktop, tablet and mobile layouts.

Desktop shall prioritize detailed management workflows.

Mobile shall provide accessible operational interfaces and approved offline viewing.

## UID-003 — Reusable UI Components

Status: Accepted as a design approach.

Decision:

Use reusable tables, forms, status indicators, metric cards, dialogs and shared application components.

## UID-004 — Accessibility Target

Status: Proposed.

Decision:

Target WCAG 2.2 AA accessibility principles.

Compliance shall require actual automated and manual verification.

## UID-005 — Simplified Accounting Interface

Status: Accepted as a design approach.

Decision:

Routine business users shall interact with understandable sales, purchase, expense and payment workflows.

Advanced accounting records shall remain available through dedicated financial screens.

## UID-006 — Critical Action Confirmation

Status: Accepted.

Decision:

Critical posting and reversal operations shall provide appropriate review and confirmation interfaces.

Frontend controls shall supplement, not replace, backend validation and idempotency.

# 14. Development and Testing Decisions

## DEV-001 — Incremental Development

Status: Accepted.

Decision:

Develop the application through the following milestones:

- V0.1: Project foundation.
- V0.2: Inventory engine.
- V0.3: Procurement.
- V0.4: Sales and CRM.
- V0.5: Finance and analytics.
- V1.0: Production readiness.

Intermediate releases shall not be considered ready for real business operations.

## DEV-002 — Git and GitHub

Status: Accepted.

Decision:

Use Git for source control and GitHub for repository management.

Proposed practices:

- Feature branches.
- Meaningful commits.
- Release tags.
- Pull requests where useful.
- Automated verification.

## DEV-003 — Continuous Integration

Status: Proposed.

Decision:

Use GitHub Actions for applicable automated tests, linting, type checking and build verification.

Production deployment shall require separate release approval.

## DEV-004 — PostgreSQL Integration Testing

Status: Accepted.

Decision:

Critical database integration and concurrency tests shall use PostgreSQL rather than relying exclusively on SQLite.

## DEV-005 — Automated Testing

Status: Accepted.

Decision:

Use automated testing throughout development.

Primary planned tools:

- Pytest.
- Playwright.

Additional proposed tools shall be selected when required.

## DEV-006 — Test Coverage Targets

Status: Proposed.

Initial targets:

- Backend overall line coverage: 80%.
- Critical inventory and accounting services: 90%.

Coverage shall not replace meaningful business rule, concurrency and rollback testing.

## DEV-007 — Separate Environments

Status: Accepted.

Decision:

Maintain isolated development, testing and production environments.

A temporary staging environment may be introduced for release validation.

## DEV-008 — Learning-Oriented Implementation

Status: Accepted.

Decision:

Each major development step shall explain:

- What is being implemented.
- Why it is required.
- How it works internally.
- How to implement it.
- How to verify it.
- How the concept is used in professional software engineering.

Development shall proceed only after the current implementation step is verified.

# 15. Future Scope Decisions

## FTR-001 — Multi-User Management

Status: Deferred.

Future capabilities:

- Employee accounts.
- Configurable roles.
- Role-based permissions.
- User activity monitoring.

## FTR-002 — Manufacturing Management

Status: Deferred.

Future capabilities:

- Formulation management.
- Bill of materials.
- Production planning.
- Manufacturing execution.
- Automated consumption.
- Yield analysis.
- Quality control.
- Production costing.

Proprietary formulations shall receive appropriate access protection.

## FTR-003 — Barcode and GST Support

Status: Deferred.

Future capabilities:

- Barcode generation.
- Barcode scanning.
- QR codes.
- GST configuration.
- Applicable tax reporting.

## FTR-004 — E-Commerce Integration

Status: Deferred.

Future capabilities:

- Customer-facing storefront.
- Online ordering.
- Payment gateway integration.
- Unified inventory synchronization.
- Delivery integration.

## FTR-005 — Automated Communication

Status: Deferred.

Future capabilities:

- WhatsApp notifications.
- Email notifications.
- Customer reminders.
- Supplier communication.
- Delivery updates.

## FTR-006 — AI-Powered Business Management

Status: Deferred.

Potential future capabilities:

- Business intelligence assistant.
- Inventory forecasting agent.
- Procurement recommendation agent.
- Sales analysis agent.
- Financial analysis agent.
- Customer insights agent.
- Manufacturing planning agent.
- Report generation agent.
- Multi-agent orchestration.

AI agents shall interact with controlled business services and authorized APIs.

AI agents shall not receive unrestricted database write access.

Critical business actions shall require appropriate human approval, authorization and auditability.

# 16. Rejected Alternatives

| Alternative | Reason Not Selected |
|---|---|
| Streamlit as the primary production frontend | Limited flexibility for complex application workflows |
| SQLite as the primary production database | Less suitable for planned centralized concurrent operations |
| Microservices in V1 | Excessive initial infrastructure and operational complexity |
| MongoDB as the primary database | Relational business records and financial constraints favour PostgreSQL |
| Frontend direct database access | Weak separation of security and business responsibilities |
| Floating-point financial arithmetic | Risk of precision and reconciliation errors |
| Hard deletion of referenced business records | Loss of historical integrity |
| Direct editing of posted transactions | Reduced auditability |
| Full offline transaction synchronization | Conflict and reconciliation complexity |
| Full manufacturing in V1 | Excessive initial scope |
| Autonomous AI execution in V1 | Insufficient operational foundation and approval safeguards |

These alternatives are rejected for the current project requirements rather than considered universally unsuitable.

# 17. Pending Decision Register

| ID | Pending Decision | Required Before |
|---|---|---|
| PD-001 | Final authentication implementation | V0.1 authentication |
| PD-002 | Exact dependency versions | Environment initialization |
| PD-003 | Database connection and pooling configuration | V0.1 database |
| PD-004 | Customer-specific pricing table and API | Catalogue and CRM schema finalization |
| PD-005 | Customer-specific pricing precedence | Sales implementation |
| PD-006 | Financial precision and rounding rules | Accounting and inventory engine |
| PD-007 | Opening balance data structures | Financial posting implementation |
| PD-008 | Value-only inventory adjustments | Inventory engine |
| PD-009 | Partial batch damage representation | Inventory adjustments |
| PD-010 | Exact expiry date boundary rules | Batch eligibility implementation |
| PD-011 | Purchase price variance accounting | Supplier invoice implementation |
| PD-012 | Purchase order closure and over-receipt rules | Procurement implementation |
| PD-013 | Payment allocation reversal rules | Payment implementation |
| PD-014 | Customer advance and refund policies | Sales and payments |
| PD-015 | Sample and giveaway handling | Sales implementation |
| PD-016 | Product bundle handling | Sales implementation |
| PD-017 | Return eligibility and condition policies | Returns implementation |
| PD-018 | Permanent transaction identity and idempotency retention | Transaction service |
| PD-019 | Object storage provider | File upload implementation |
| PD-020 | File upload limits and supported formats | File upload implementation |
| PD-021 | Offline cache retention and device security | Offline implementation |
| PD-022 | Thermal printer compatibility | Receipt acceptance |
| PD-023 | Backup frequency and retention | Production deployment |
| PD-024 | Final recovery objectives | Production deployment |
| PD-025 | Frontend and backend hosting providers | Production deployment |
| PD-026 | Commercial usage terms and infrastructure costs | Production deployment |
| PD-027 | Business domain and production URL | Production deployment |
| PD-028 | Monitoring and notification scheduling | Production deployment |
| PD-029 | Applicable cosmetic packaging and manufacturing compliance | Live conversion operations |
| PD-030 | Applicable tax and accounting obligations | Production business use |
| PD-031 | Final logo and branding assets | UI implementation |
| PD-032 | Repository root and nested folder verification | Initial documentation commit |
| PD-033 | Performance and coverage targets | Relevant testing milestones |
| PD-034 | Final schema and migration consistency review | Database implementation |
| PD-035 | Inventory adjustment and conversion draft relationships | Inventory schema implementation |

Pending decisions shall be resolved when required by the corresponding development milestone.

# 18. Documentation Consistency Register

The following issues were identified during planning and require resolution.

## DOC-001 — Customer-Specific Pricing

Affected documents:

- Database Design.
- ER Diagram.
- API Specification.
- UI Design.

Issue:

Customer-specific pricing is an accepted requirement, but the current database catalogue does not define a dedicated persistent pricing relationship.

Proposed resolution:

Introduce a customer_variant_prices table with customer and product variant relationships, appropriate uniqueness constraints and price validation.

Add corresponding API endpoints and pricing precedence rules.

Status: Pending approval.

## DOC-002 — Migration Dependency Completeness

Affected documents:

- Database Design.
- ER Diagram.
- Development Roadmap.

Issue:

Some supporting tables are not explicitly assigned to migration groups.

Examples:

- attachment_links.
- batch_status_history.
- sales_order_status_history.

Resolution:

Review all tables and foreign key dependencies before generating migrations.

Status: Pending.

## DOC-003 — Value-Only Inventory Adjustments

Affected documents:

- Database Design.
- Inventory transaction design.
- Accounting design.
- Testing Strategy.

Issue:

The current stock movement constraint requires a nonzero quantity change, which does not directly support value-only inventory adjustments.

Resolution:

Define a separate valuation adjustment structure or an appropriately constrained movement model.

Status: Pending.

## DOC-004 — Conversion Draft Batch References

Affected documents:

- Database Design.
- ER Diagram.
- API Specification.

Issue:

Output batches may not exist when a conversion draft is created, while the current schema describes mandatory batch references.

Resolution:

Define draft-compatible relationships and enforce complete batch references when posting.

Status: Pending.

## DOC-005 — Partial Batch Damage

Affected documents:

- Database Design.
- Inventory Design.
- Testing Strategy.

Issue:

A single batch status may not adequately represent situations where only part of a batch becomes damaged.

Resolution:

Define quantity-level stock conditions, controlled batch splitting or another traceable representation.

Status: Pending.

## DOC-006 — Reservations Against Ineligible Batches

Affected documents:

- Database Design.
- API Specification.
- UI Design.

Issue:

Available stock calculations must not incorrectly subtract reservations associated with stock already excluded from eligibility.

Resolution:

Use consistent eligibility-aware availability calculations and handle invalid reservations explicitly.

Status: Clarified in the API design; implementation verification pending.

## DOC-007 — Opening Balance Accounting

Affected documents:

- Database Design.
- Finance API.
- Development Roadmap.

Issue:

Opening inventory and opening financial balances require explicit source references and safeguards against duplicate financial recognition.

Resolution:

Define opening balance workflows, allocation structures, posting identities and reconciliation procedures.

Status: Pending.

## DOC-008 — Expiry Verification History

Affected documents:

- Database Design.
- ER Diagram.
- Audit Design.

Issue:

Batch status history alone may not preserve all changes to expiry dates and verification details.

Resolution:

Define complete expiry verification audit history through appropriate history records or structured audit events.

Status: Pending.

## DOC-009 — API and Schema Field Consistency

Affected documents:

- Database Design.
- ER Diagram.
- API Specification.

Issue:

Conceptual field names, relationship optionality and some request examples may differ across documents.

Resolution:

Perform a cross-document review before generating canonical SQLAlchemy models and Pydantic schemas.

Status: Pending.

## DOC-010 — Financial Posting Dependencies

Affected documents:

- Development Roadmap.
- Database Design.
- Accounting Design.

Issue:

Some financial services require payment, expense, customer or supplier structures introduced in later milestones.

Resolution:

Separate the generic accounting foundation from domain-specific financial posting workflows and introduce supporting tables when required.

Status: Pending implementation planning.

# 19. Decision Change Management

When an existing decision requires modification:

1. Identify the affected decision.
2. Document the reason for change.
3. Evaluate alternative approaches.
4. Assess business impact.
5. Assess database impact.
6. Assess API impact.
7. Assess security impact.
8. Assess migration requirements.
9. Assess testing requirements.
10. Obtain appropriate approval.
11. Record the new decision.
12. Update affected documents.
13. Implement and verify the change.

Superseded decisions shall remain available for historical reference.

# 20. Decision Record Template

```text
Decision ID:
Decision Title:
Date:
Status:

Context:

Alternatives Considered:

Selected Decision:

Rationale:

Benefits:

Trade-offs:

Affected Documents:

Related Requirements:

Implementation Milestone:

Verification Method:

Supersedes:
```

# 21. Initial Decision Baseline

The current project baseline establishes:

- Modular monolith architecture.
- Next.js and TypeScript frontend.
- FastAPI and Python backend.
- PostgreSQL relational database.
- SQLAlchemy and Alembic.
- Versioned REST APIs.
- UUID primary keys.
- Unified inventory engine.
- Moving weighted average costing.
- FIFO physical batch allocation.
- Batch and expiry tracking.
- Stock reservations at confirmation.
- Stock deduction at completion.
- Internal double-entry accounting.
- Atomic transactions.
- Idempotent critical operations.
- Historical transaction preservation.
- Read-only offline access.
- Secure business data management.
- Incremental development.
- Automated testing.
- Future manufacturing and AI extensibility.

The decision baseline shall remain subject to documented refinements as implementation progresses.

# 22. Approval and Review

This document consolidates decisions established during the planning phase.

Accepted decisions represent the current project baseline.

Proposed and pending decisions shall not be treated as finalized implementation requirements until reviewed.

The complete documentation baseline shall be reviewed before implementation begins.

---

End of Architecture and Business Decision Log.