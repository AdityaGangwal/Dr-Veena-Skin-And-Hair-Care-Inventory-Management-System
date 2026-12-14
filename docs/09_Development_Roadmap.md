# Development Roadmap — Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| Target Release | V1.0 |
| Development Methodology | Incremental and Iterative |
| Author | Aditya Gangwal |
| Date | December 2026 |
| Status | Proposed Development Roadmap |

---

# 1. Purpose

This document defines the development phases, implementation sequence, milestones, dependencies, deliverables and release acceptance criteria for Veena Business OS.

The objective is to develop a secure, maintainable and production-ready business management platform through incremental implementation.

Each development phase shall produce independently testable functionality.

Intermediate development releases shall not be considered production-ready.

# 2. Development Methodology

The project shall follow an incremental and iterative development approach.

Each development task shall include:

1. Requirement review.
2. Technical design.
3. Database design or migration where required.
4. Backend implementation.
5. API validation.
6. Automated testing.
7. Frontend implementation.
8. Integration testing.
9. Documentation updates.
10. Git commit.

Development shall prioritize correctness and maintainability over rapid implementation of incomplete features.

# 3. Development Principles

- Build foundational services before dependent modules.
- Implement database constraints before exposing critical operations.
- Develop reusable business services.
- Avoid duplicate inventory and accounting logic.
- Use dummy data during development.
- Test critical business operations before moving forward.
- Preserve backward compatibility where practical.
- Document important technical decisions.
- Maintain version-controlled source code.
- Avoid unnecessary architectural complexity.
- Introduce future modules only when required.
- Keep real customer and business data outside public repositories.

# 4. Technology Stack

## 4.1 Frontend

- Next.js.
- TypeScript.
- Tailwind CSS.
- shadcn/ui.
- Lucide Icons.
- Recharts.
- React Hook Form.
- Zod.
- TanStack Query.

## 4.2 Backend

- Python.
- FastAPI.
- Pydantic.
- SQLAlchemy.
- Alembic.
- Psycopg.
- Uvicorn.

## 4.3 Database

- PostgreSQL.
- Neon PostgreSQL for proposed hosted database infrastructure.

## 4.4 Development Tools

- Visual Studio Code.
- Git.
- GitHub.
- PowerShell.
- Swagger UI.
- Pytest.
- Playwright.

## 4.5 Supporting Technologies

- IndexedDB for approved offline snapshots.
- ReportLab for proposed PDF generation.
- OpenPyXL for spreadsheet processing.
- Private object storage for uploaded files.

Exact package versions shall be selected and recorded during environment initialization.

# 5. Release Overview

| Release | Primary Objective | Estimated Working Days |
|---|---|---|
| V0.1 | Project foundation | 3–5 |
| V0.2 | Product and inventory engine | 6–10 |
| V0.3 | Supplier and procurement management | 4–6 |
| V0.4 | Sales, POS and CRM | 5–8 |
| V0.5 | Finance, analytics and reporting | 4–7 |
| V1.0 | Production readiness and deployment | 5–10 |

Total preliminary estimate: 27–46 focused working days.

Estimates exclude significant unexpected technical issues and may change based on learning requirements, testing results and business owner feedback.

# 6. Pre-Development Milestone

## 6.1 Documentation

- Project overview.
- Software requirements specification.
- Feature scope.
- System architecture.
- Database design.
- Entity relationship diagrams.
- API specification.
- UI/UX design.
- Development roadmap.
- Testing strategy.
- Decision log.

## 6.2 Repository Verification

- Confirm the correct Git repository root.
- Verify documentation files.
- Resolve any nested repository issues.
- Verify the configured Git remote.
- Review the .gitignore file.
- Ensure no credentials or sensitive files are tracked.
- Commit the initial documentation baseline.

## 6.3 Design Consistency Review

Before implementing database models:

- Reconcile database design and ERD inconsistencies.
- Define customer-specific product pricing persistence.
- Define required migration dependencies.
- Confirm transaction status enumerations.
- Resolve critical inventory and accounting design gaps.
- Review API and database field consistency.

## 6.4 Completion Criteria

- Documentation baseline completed.
- Repository structure verified.
- Initial Git commit created.
- Critical unresolved decisions identified.
- Development environment setup authorized.

# 7. Release V0.1 — Project Foundation

## 7.1 Objective

Establish the technical foundation required by all business modules.

## 7.2 Phase A: Development Environment

Tasks:

- Verify Python installation.
- Verify Node.js and npm installation.
- Verify Git installation.
- Configure Visual Studio Code.
- Create backend and frontend directories.
- Create Python virtual environment.
- Initialize backend dependencies.
- Initialize Next.js application.
- Configure environment variables.
- Create environment variable templates.
- Configure development scripts.

Deliverable:

A reproducible local development environment.

## 7.3 Phase B: Backend Initialization

Tasks:

- Create FastAPI application.
- Configure application settings.
- Configure API versioning.
- Create application directory structure.
- Configure structured logging.
- Implement standard error responses.
- Configure development CORS.
- Implement health and readiness endpoints.
- Verify Swagger UI.
- Configure automated backend testing.

Deliverable:

A functioning FastAPI application.

## 7.4 Phase C: Database Initialization

Tasks:

- Create Neon PostgreSQL development database.
- Configure secure database connection.
- Configure SQLAlchemy.
- Configure database sessions.
- Create common database model definitions.
- Configure UUID primary keys.
- Initialize Alembic.
- Create initial migrations.
- Verify database connectivity.
- Test migration upgrade and rollback.
- Configure separate test database access.

Deliverable:

A functioning PostgreSQL database with version-controlled schema migrations.

## 7.5 Phase D: Authentication and Administration

Tasks:

- Create roles and users.
- Create owner account initialization process.
- Implement secure password hashing or approved managed authentication.
- Implement login.
- Implement logout.
- Implement session validation.
- Implement session revocation.
- Implement protected API dependencies.
- Implement appropriate CSRF protection.
- Implement login rate limiting.
- Create business settings.
- Create audit logging foundation.

Deliverable:

A secure single-owner authentication system.

## 7.6 Phase E: Frontend Foundation

Tasks:

- Configure Tailwind CSS.
- Configure shadcn/ui.
- Define application theme.
- Configure typography.
- Create application sidebar.
- Create application header.
- Create login page.
- Create protected application layout.
- Create API client.
- Configure server-state management.
- Implement loading and error components.
- Create reusable form and table foundations.

Deliverable:

An authenticated application shell using the approved design system.

## 7.7 Phase F: Accounting Foundation

Tasks:

- Create chart of accounts.
- Create journal entry models.
- Create journal line models.
- Implement balanced journal validation.
- Implement transaction posting service.
- Implement permanent posting uniqueness.
- Implement reversal foundations.
- Seed approved system accounts.
- Test debit and credit balancing.

Deliverable:

A reusable internal double-entry accounting engine.

## 7.8 V0.1 Acceptance Criteria

- Frontend runs locally.
- Backend runs locally.
- Database connection succeeds.
- Initial migrations execute successfully.
- Owner can log in and log out.
- Unauthorized requests are rejected.
- Protected application layout functions.
- Accounting entries balance.
- Automated foundation tests pass.
- No secrets are committed to Git.

# 8. Release V0.2 — Product and Inventory Engine

## 8.1 Objective

Build the central inventory system supporting all approved inventory classifications.

## 8.2 Phase A: Product Catalogue

Tasks:

- Implement categories and subcategories.
- Implement measurement units.
- Implement product models.
- Implement product variants.
- Implement unique SKU generation.
- Implement retail and wholesale pricing.
- Implement product image associations.
- Implement product creation and editing.
- Implement archival and restoration.
- Implement product search and filtering.
- Build product management interface.

Deliverable:

A functioning product catalogue with multiple product variants.

## 8.3 Phase B: Inventory Master Data

Implement:

- Finished goods.
- Raw materials.
- Packaging materials.
- Bulk products.
- Inventory item codes.
- Base measurement units.
- Compatible unit conversions.
- Reorder thresholds.
- Inventory balance initialization.

Deliverable:

A unified inventory master system.

## 8.4 Phase C: Inventory Batches

Tasks:

- Create batch models.
- Create internal batch identifiers.
- Record supplier batch references.
- Record received quantities.
- Record manufacturing dates.
- Record expiry dates.
- Implement expiry verification.
- Implement blocked stock conditions.
- Implement batch status history.
- Implement eligible stock calculation.

Deliverable:

Batch-level inventory tracking.

## 8.5 Phase D: Inventory Transaction Engine

Tasks:

- Implement stock movement ledger.
- Implement stock-in operations.
- Implement stock-out operations.
- Implement opening inventory.
- Implement physical FIFO allocation.
- Implement moving weighted average costing.
- Implement inventory valuation.
- Implement transaction locking.
- Prevent negative inventory.
- Implement idempotency.
- Implement stock movement reversals.
- Integrate inventory accounting postings.

Deliverable:

A reliable central inventory transaction service.

## 8.6 Phase E: Adjustments and Reconciliation

Tasks:

- Implement stock count adjustments.
- Implement damaged stock handling.
- Implement expired stock handling.
- Implement adjustment reasons.
- Implement wastage recording.
- Implement inventory reconciliation.
- Verify batch and balance consistency.
- Verify inventory and accounting reconciliation.

Deliverable:

Controlled inventory correction workflows.

## 8.7 Phase F: Manual Stock Conversion

Tasks:

- Implement conversion drafts.
- Implement bulk product input selection.
- Implement packaging input selection.
- Implement FIFO input allocation.
- Implement actual output quantities.
- Implement wastage recording.
- Implement cost transfer.
- Implement output batch creation.
- Implement batch traceability.
- Implement atomic conversion posting.
- Implement safe reversal rules.

Deliverable:

A manual bulk-to-finished-goods conversion workflow.

## 8.8 Phase G: Inventory Interface and Imports

Tasks:

- Build inventory overview.
- Build finished goods interface.
- Build raw material interface.
- Build packaging interface.
- Build bulk product interface.
- Build batch management interface.
- Build movement history.
- Build stock adjustment interface.
- Build conversion interface.
- Implement spreadsheet import validation.
- Implement product and opening stock imports.

Deliverable:

An integrated inventory management interface.

## 8.9 V0.2 Acceptance Criteria

- Products and variants can be created.
- Unique SKUs are generated.
- All four inventory classifications are supported.
- Stock movements are recorded correctly.
- FIFO allocation functions correctly.
- Moving weighted average costing functions correctly.
- Negative stock is prevented.
- Expired and unverified required-expiry stock is blocked.
- Manual conversion preserves quantities and costs.
- Inventory and accounting balances reconcile.
- Failed transactions roll back completely.
- Inventory tests pass.

# 9. Release V0.3 — Supplier and Procurement Management

## 9.1 Objective

Implement the complete supplier purchasing lifecycle.

## 9.2 Phase A: Supplier Management

Tasks:

- Create supplier profiles.
- Record supplier contact information.
- Associate suppliers with inventory items.
- Record purchase units.
- Maintain supplier pricing history.
- Maintain supplier documents.
- Implement supplier search and archival.

Deliverable:

Supplier management module.

## 9.3 Phase B: Purchase Orders

Tasks:

- Implement purchase order creation.
- Implement purchase order items.
- Implement purchase quantity normalization.
- Implement pricing and discounts.
- Implement order confirmation.
- Implement cancellation.
- Implement partial delivery tracking.
- Implement outstanding purchase quantities.

Deliverable:

Purchase order management.

## 9.4 Phase C: Goods Receipts

Tasks:

- Implement goods receipt drafts.
- Support direct receipts.
- Support receipts against purchase orders.
- Support partial deliveries.
- Record batch information.
- Record provisional purchase costs.
- Update inventory through the central service.
- Post goods-received-not-invoiced accounting entries.
- Prevent duplicate receipts.

Deliverable:

Integrated stock receiving workflow.

## 9.5 Phase D: Supplier Invoices

Tasks:

- Record supplier invoices.
- Match invoices against received quantities.
- Validate invoice totals.
- Handle approved purchase price differences.
- Record supplier obligations.
- Maintain invoice due dates.
- Prevent duplicate invoicing.

Deliverable:

Supplier invoice and accounts payable management.

## 9.6 Phase E: Supplier Payments and Returns

Tasks:

- Implement supplier payment posting.
- Implement payment allocations.
- Support partial payments.
- Implement purchase returns.
- Record supplier credits.
- Implement supplier refunds.
- Maintain supplier statements.
- Implement reversal safeguards.

Deliverable:

Complete supplier financial workflow.

## 9.7 Phase F: Procurement Interface

Tasks:

- Build supplier list and profiles.
- Build purchase order forms.
- Build goods receipt forms.
- Build supplier invoice interface.
- Build receipt matching interface.
- Build purchase return interface.
- Build supplier payment interface.
- Display supplier outstanding balances.

## 9.8 V0.3 Acceptance Criteria

- Suppliers can be created and maintained.
- Purchase orders can be confirmed.
- Partial goods receipts function correctly.
- Received stock updates inventory.
- Supplier invoices establish payable balances.
- Payments reduce applicable obligations.
- Purchase returns preserve batch traceability.
- Duplicate receipts and invoices are prevented.
- Inventory and accounting records reconcile.
- Procurement tests pass.

# 10. Release V0.4 — Sales, POS and CRM

## 10.1 Objective

Implement customer management and complete sales operations.

## 10.2 Phase A: Customer Management

Tasks:

- Implement customer profiles.
- Implement customer addresses.
- Implement retail and wholesale classification.
- Implement customer-specific product pricing.
- Implement customer search.
- Implement customer archival.
- Support anonymous walk-in customers.

Deliverable:

Customer management foundation.

## 10.3 Phase B: Sales Order Engine

Tasks:

- Implement sales order drafts.
- Implement sales order items.
- Implement price selection.
- Implement custom selling prices.
- Implement discounts.
- Implement shipping charges.
- Implement order status transitions.
- Implement order status history.
- Implement delivery information.

Deliverable:

Sales order management service.

## 10.4 Phase C: Stock Reservations

Tasks:

- Implement stock reservations.
- Allocate eligible batches using FIFO.
- Reserve stock during order confirmation.
- Prevent over-reservation.
- Release reservations during cancellation.
- Revalidate reserved stock during completion.
- Handle reservations that become ineligible.
- Test concurrent order confirmation.

Deliverable:

Reliable stock reservation service.

## 10.5 Phase D: Sale Completion

Tasks:

- Validate order status.
- Validate stock eligibility.
- Deduct physical inventory.
- Consume reservations.
- Calculate cost of goods sold.
- Create immutable sales invoice.
- Preserve product and price snapshots.
- Post revenue accounting entries.
- Post inventory and COGS entries.
- Implement atomic sale completion.
- Prevent duplicate sale posting.

Deliverable:

Complete sales transaction engine.

## 10.6 Phase E: Payments and Customer Credit

Tasks:

- Implement cash payments.
- Implement UPI payments.
- Implement bank transfer payments.
- Implement split payments.
- Implement partial payments.
- Implement accounts receivable.
- Require identified customers for outstanding credit.
- Implement customer payment allocations.
- Maintain customer statements.

Deliverable:

Customer payment and credit management.

## 10.7 Phase F: Point of Sale

Tasks:

- Build product search.
- Build product catalogue.
- Build cart management.
- Build quantity controls.
- Build customer selection.
- Build pricing and discount controls.
- Build payment interface.
- Implement immediate checkout.
- Prevent repeated submissions.
- Display successful transaction confirmation.

Deliverable:

A functioning clinic POS interface.

## 10.8 Phase G: Receipts

Tasks:

- Implement non-GST receipt data.
- Implement A4 PDF receipt.
- Implement thermal receipt layout.
- Implement receipt preview.
- Implement receipt printing.
- Implement receipt downloading.
- Implement manual sharing.
- Verify receipt totals against posted invoices.

Deliverable:

Printable and shareable receipts.

## 10.9 Phase H: Sales Returns and Refunds

Tasks:

- Implement return drafts.
- Validate original sold quantities.
- Preserve original batch allocations.
- Record return condition.
- Restore eligible inventory.
- Block damaged or unverified returned stock.
- Record customer credits.
- Implement refunds.
- Implement credit allocation.
- Preserve transaction history.

Deliverable:

Complete sales return and refund workflow.

## 10.10 V0.4 Acceptance Criteria

- Anonymous walk-in sales function correctly.
- Customer-specific prices are supported.
- Identified customers can purchase on credit.
- Order confirmation reserves stock.
- Sale completion deducts stock.
- Order cancellation releases reservations.
- Split and partial payments function correctly.
- Sales invoices preserve historical prices.
- Receipts match posted transactions.
- Returns cannot exceed original sold quantities.
- Duplicate checkout requests cannot create duplicate sales.
- Concurrent transactions cannot create negative stock.
- Sales, inventory and accounting records reconcile.
- Sales and CRM tests pass.

# 11. Release V0.5 — Finance, Analytics and Reporting

## 11.1 Objective

Provide business performance visibility and financial management.

## 11.2 Phase A: Expense Management

Tasks:

- Implement expense categories.
- Implement expense recording.
- Implement expense payments.
- Implement supporting documents.
- Implement expense reversals.
- Implement owner contributions.
- Implement owner drawings.
- Separate personal and business expenses.

Deliverable:

Business expense management.

## 11.3 Phase B: Financial Reporting

Tasks:

- Implement revenue calculations.
- Implement cost of goods sold reporting.
- Implement gross profit reporting.
- Implement operating expense reporting.
- Implement net profit reporting.
- Implement product profitability.
- Implement receivables reporting.
- Implement payables reporting.
- Implement cash flow reporting.
- Implement trial balance.
- Implement account ledger views.
- Implement financial reconciliation.

Deliverable:

Internal business accounting and financial reporting.

## 11.4 Phase C: Dashboard

Tasks:

- Implement daily, weekly and monthly revenue.
- Implement gross profit metrics.
- Implement inventory valuation.
- Implement product and variant counts.
- Implement pending order metrics.
- Implement outstanding payment metrics.
- Implement sales trends.
- Implement best-selling products.
- Implement recent activity.
- Implement quick actions.

Deliverable:

Business performance dashboard.

## 11.5 Phase D: Reports

Implement:

- Sales reports.
- Finished goods reports.
- Raw material reports.
- Packaging reports.
- Bulk product reports.
- Purchase reports.
- Product performance reports.
- Customer purchase reports.
- Profitability reports.
- Expiry reports.
- Wastage reports.
- Stock movement reports.
- Stock conversion reports.
- Material consumption reports.

## 11.6 Phase E: Export Functionality

Tasks:

- Implement CSV exports.
- Implement Excel exports.
- Implement PDF reports.
- Implement report filters.
- Validate exported totals.
- Protect exported business data.

## 11.7 Phase F: Notifications

Tasks:

- Implement low-stock alerts.
- Implement raw material shortage alerts.
- Implement expiry alerts.
- Implement unverified expiry alerts.
- Implement customer payment alerts.
- Implement supplier payment alerts.
- Implement notification deduplication.
- Implement notification read status.
- Link notifications to business records.

## 11.8 V0.5 Acceptance Criteria

- Expenses are recorded correctly.
- Revenue and COGS reconcile with sales.
- Profit and loss reconciles with accounting records.
- Receivables and payables reconcile with party balances.
- Dashboard values match source transactions.
- Reports support applicable filters.
- Exported reports contain accurate data.
- Alerts identify relevant business conditions.
- Finance and reporting tests pass.

# 12. Release V1.0 — Production Readiness

## 12.1 Objective

Prepare the complete application for safe daily business usage.

## 12.2 Phase A: Offline Read-Only Access

Tasks:

- Configure service worker.
- Configure IndexedDB.
- Define approved offline data.
- Implement product snapshots.
- Implement inventory snapshots.
- Implement limited recent sales snapshots.
- Display synchronization timestamps.
- Display offline status.
- Disable offline transaction posting.
- Clear applicable cached information during logout.
- Test offline access expiration.

## 12.3 Phase B: Security Hardening

Tasks:

- Review authentication security.
- Review session management.
- Review authorization.
- Review CSRF protection.
- Review CORS configuration.
- Review environment variables.
- Review file upload security.
- Review SQL injection prevention.
- Review sensitive logging.
- Review dependency vulnerabilities.
- Review private file access.
- Configure production HTTPS.

## 12.4 Phase C: Automated Testing

Tasks:

- Execute unit tests.
- Execute integration tests.
- Execute API tests.
- Execute end-to-end tests.
- Execute concurrency tests.
- Execute transaction rollback tests.
- Execute idempotency tests.
- Execute security tests.
- Execute accessibility tests.
- Execute financial reconciliation tests.

## 12.5 Phase D: Backup and Recovery

Tasks:

- Define backup frequency.
- Define backup retention.
- Configure automated backups.
- Protect backup files.
- Document recovery procedures.
- Restore backup into an isolated database.
- Verify restored inventory and accounting records.
- Record recovery test results.

## 12.6 Phase E: Production Deployment

Tasks:

- Select suitable hosting providers.
- Verify commercial usage terms.
- Verify database service limits.
- Configure production database.
- Configure backend hosting.
- Configure frontend hosting.
- Configure private object storage.
- Configure production environment variables.
- Configure domain and HTTPS.
- Execute production migrations.
- Configure application monitoring.
- Verify health endpoints.

Deployment shall remain subject to provider availability, commercial usage terms and operating costs.

## 12.7 Phase F: Business Data Migration

Tasks:

- Prepare product catalogue.
- Prepare product variants.
- Prepare supplier records.
- Prepare customer records where necessary.
- Prepare raw material inventory.
- Prepare packaging inventory.
- Prepare bulk product inventory.
- Perform physical stock count.
- Record verified batch information.
- Identify unknown expiry information.
- Prepare opening inventory valuation.
- Prepare customer outstanding balances.
- Prepare supplier outstanding balances.
- Prepare other opening financial balances.
- Validate import files.
- Perform migration rehearsal.
- Obtain owner approval.
- Import verified production data.
- Reconcile opening balances.

Historical records that cannot be verified shall not be fabricated.

## 12.8 Phase G: User Acceptance Testing

Tasks:

- Demonstrate product management.
- Demonstrate inventory management.
- Demonstrate purchase receiving.
- Demonstrate stock conversion.
- Demonstrate POS checkout.
- Demonstrate payment recording.
- Demonstrate returns.
- Demonstrate receipt printing.
- Demonstrate reporting.
- Demonstrate backup and recovery procedures.
- Collect business owner feedback.
- Resolve critical usability issues.
- Conduct a controlled pilot before replacing existing records.

## 12.9 V1.0 Acceptance Criteria

- All approved V1 features are implemented.
- Critical automated tests pass.
- No unresolved critical security issues remain.
- Inventory balances reconcile.
- Accounting entries balance.
- Customer and supplier balances reconcile.
- Backup restoration succeeds.
- Production deployment succeeds.
- Opening business data is verified.
- Receipt formats function on intended hardware.
- Offline access remains read-only.
- The business owner approves the application.
- Applicable business and cosmetic packaging compliance requirements have been reviewed.

# 13. Module Dependency Matrix

| Module | Required Dependencies |
|---|---|
| Authentication | Backend, database |
| Product catalogue | Authentication, categories, units |
| Inventory engine | Catalogue, database, accounting foundation |
| Stock conversion | Inventory engine, batch tracking, accounting |
| Procurement | Suppliers, inventory engine, accounting |
| CRM | Authentication, customer models |
| Sales orders | Products, CRM, inventory |
| Stock reservations | Inventory batches, sales orders |
| POS | Sales, inventory, payments, accounting |
| Receipts | Completed sales, invoice records |
| Finance | Accounting, procurement, sales, expenses |
| Dashboard | Inventory, sales, finance |
| Reports | Relevant operational modules |
| Offline access | Authentication, approved read APIs |
| Production deployment | All required modules and testing |

# 14. Git Development Workflow

## 14.1 Main Branch

The main branch shall contain reviewed and functioning project code.

Incomplete or experimental changes shall not be merged until relevant tests pass.

## 14.2 Feature Branches

Proposed branch naming:

- feature/backend-foundation
- feature/frontend-foundation
- feature/authentication
- feature/accounting-engine
- feature/product-catalogue
- feature/inventory-engine
- feature/procurement
- feature/sales-pos
- feature/finance-reports

## 14.3 Other Branch Types

- fix/description
- docs/description
- refactor/description
- test/description

## 14.4 Commit Conventions

Examples:

```text
docs: add initial project documentation
feat: initialize FastAPI backend
feat: configure PostgreSQL connection
feat: implement owner authentication
feat: implement product variant models
fix: prevent negative inventory
test: verify weighted average costing
refactor: extract accounting posting service
```

Commits shall represent meaningful and reviewable changes.

## 14.5 Release Tags

Proposed release tags:

- v0.1.0
- v0.2.0
- v0.3.0
- v0.4.0
- v0.5.0
- v1.0.0

Release tags shall be created after milestone acceptance.

# 15. Continuous Integration

A proposed GitHub Actions workflow shall perform:

- Backend dependency installation.
- Backend linting.
- Backend automated tests.
- Frontend dependency installation.
- Frontend linting.
- TypeScript type checking.
- Frontend build verification.
- Applicable integration tests.

Production credentials shall not be exposed to ordinary test workflows.

Continuous deployment shall be introduced only after production deployment requirements are finalized.

# 16. Development Environments

## 16.1 Development

Used for:

- Feature implementation.
- Local debugging.
- Dummy data.
- API testing.
- Database migration development.

## 16.2 Testing

Used for:

- Automated tests.
- Integration tests.
- Concurrency tests.
- Migration validation.
- Backup restoration tests.

## 16.3 Production

Used exclusively for approved business operations.

Production data shall not be used for destructive development testing.

Environment credentials and database access shall remain separated.

# 17. Definition of Done

A development task shall be considered complete when:

- Requirements are satisfied.
- Code is implemented.
- Database migrations are included where required.
- Input validation is implemented.
- Authentication and authorization are enforced.
- Applicable error handling is implemented.
- Automated tests pass.
- Business rules are verified.
- Documentation is updated.
- No credentials are exposed.
- Changes are committed to Git.
- Dependent functionality remains operational.

# 18. Risk Management

| Risk | Mitigation |
|---|---|
| Excessive feature scope | Maintain approved V1 boundaries |
| Inventory inconsistency | Central transaction engine and reconciliation |
| Incorrect financial calculations | Decimal arithmetic and balanced accounting |
| Duplicate transactions | Idempotency and permanent uniqueness |
| Concurrent stock deductions | Database locking and concurrency tests |
| Data loss | Automated backups and restoration tests |
| Security vulnerabilities | Secure authentication and security reviews |
| Incorrect historical data | Verified opening balances and stock counts |
| Free-tier restrictions | Review commercial terms and service limits |
| Complex user interface | Business owner feedback and usability testing |
| Development delays | Incremental milestones and revised estimates |
| Nested repository issues | Verify repository root before implementation |
| Schema inconsistencies | Review database, ERD and API contracts together |

# 19. Learning and Development Objectives

The project shall provide practical experience in:

- Software engineering lifecycle.
- Requirements analysis.
- System design.
- Relational database design.
- Database normalization.
- PostgreSQL.
- SQLAlchemy ORM.
- Alembic migrations.
- REST API development.
- FastAPI.
- Pydantic validation.
- Authentication and authorization.
- React and Next.js.
- TypeScript.
- Responsive frontend development.
- Transaction management.
- Database concurrency.
- Inventory costing.
- Double-entry accounting.
- Automated testing.
- Git workflows.
- Continuous integration.
- Cloud deployment.
- Security engineering.
- Production monitoring.
- Backup and recovery.

Each major implementation step shall include an explanation of its purpose, internal operation, implementation process and verification method.

# 20. Future Release Roadmap

## V1.1 — Multi-User Management

- Employee accounts.
- Configurable permissions.
- Role-based access control.
- User activity management.

## V1.2 — Advanced Retail Operations

- Barcode and QR support.
- GST configuration where applicable.
- Enhanced billing workflows.

## V1.3 — Manufacturing Management

- Formulations.
- Bill of materials.
- Production planning.
- Manufacturing batches.
- Automated material consumption.
- Yield tracking.
- Quality control.
- Production costing.

## V1.4 — Communication and Logistics

- Automated WhatsApp notifications.
- Email notifications.
- Shipping integrations.
- Delivery tracking.

## V1.5 — E-Commerce Integration

- Customer-facing website.
- Online product catalogue.
- Online ordering.
- Payment gateway integration.
- Unified inventory synchronization.

## V2.0 — AI-Powered Business OS

Potential capabilities:

- Business intelligence assistant.
- Inventory forecasting.
- Demand prediction.
- Supplier analysis.
- Financial analysis.
- Customer insights.
- Automated report generation.
- Procurement recommendations.
- Specialized AI agents.
- Agent orchestration.
- Human approval workflows.
- Controlled execution through authorized business APIs.

AI-generated recommendations shall not automatically modify critical business records without approved authorization and safeguards.

Future releases are conceptual and subject to separate requirements and feasibility reviews.

# 21. Change Management

Any proposed feature change shall be evaluated for:

- Business value.
- Development effort.
- Database impact.
- API impact.
- Security impact.
- Testing requirements.
- Release dependencies.
- Operating cost.

Approved changes shall be recorded in the decision log and relevant design documents.

# 22. Final Project Success Criteria

Veena Business OS shall be considered successful when:

- The business can manage products digitally.
- All inventory classifications are tracked accurately.
- Supplier purchases are recorded.
- Customer sales can be completed through POS.
- Payments and outstanding balances are tracked.
- Financial reports provide reliable business insights.
- Manual notebook dependency is substantially reduced.
- Business records are securely maintained.
- Backup recovery is verified.
- The owner can operate the application independently.
- The architecture supports future manufacturing, e-commerce and AI integration.

---

End of Development Roadmap.