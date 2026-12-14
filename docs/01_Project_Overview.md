# Veena Business OS

## 1. Project Information

| Attribute | Details |
|---|---|
| Project Name | Veena Business OS |
| Business | Dr. Veena's Skin & Hair Care |
| Project Type | Business Management and Inventory ERP |
| Version | 1.0 |
| Developer | Aditya Gangwal |
| Project Start | December 2026 |
| Status | Design and Development |

## 2. Introduction

Veena Business OS is a centralized, web-based business management system designed for Dr. Veena's Skin & Hair Care.

The application aims to digitize existing manual business operations by integrating inventory management, procurement, sales, customer management, financial tracking and business analytics into a single platform.

The system is designed to support current business requirements while providing a scalable foundation for future manufacturing, e-commerce and AI-powered automation.

## 3. Problem Statement

The business currently maintains inventory, customer records, sales and expenses primarily through physical notebooks.

This creates several operational challenges:

- Difficulty tracking real-time inventory.
- Lack of centralized product and customer records.
- Manual calculation of revenue, expenses and profit.
- Limited visibility into raw material and packaging stock.
- Difficulty tracking product batches and expiry dates.
- Risk of human error and duplicate records.
- Difficulty tracking outstanding customer and supplier payments.
- Limited historical reporting and business analytics.
- Difficulty scaling business operations.

## 4. Project Objectives

- Digitize existing business operations.
- Centralize all business data.
- Maintain accurate inventory records.
- Track finished goods, raw materials, packaging and bulk products.
- Simplify sales, purchases and billing.
- Improve customer and supplier management.
- Track revenue, expenses, profitability and outstanding payments.
- Generate actionable business reports.
- Ensure data security, integrity and recoverability.
- Provide a foundation for future business expansion.

## 5. Business Profile

- Industry: Cosmetics and personal care.
- Product range: Approximately 60 products and variants.
- Raw materials: Fewer than 20.
- Primary sales channel: Physical clinic or store.
- Business model: Reselling, outsourced production and future in-house manufacturing.
- Storage locations: One initially.
- Potential users: Two to three.
- Current record management: Manual notebooks.
- GST registration: Not currently registered.

## 6. Version 1.0 Scope

### Core Modules

1. Business administration and authentication.
2. Business dashboard.
3. Product and variant management.
4. Finished goods inventory.
5. Raw material inventory.
6. Packaging material inventory.
7. Bulk product inventory.
8. Manual stock conversion.
9. Supplier management.
10. Purchase management.
11. Point of Sale (POS).
12. Sales and order management.
13. Customer relationship management.
14. Finance and accounting.
15. Reports and analytics.
16. Notifications and alerts.
17. Backup and recovery.
18. Offline read-only viewing.

## 7. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js |
| Frontend Language | TypeScript |
| Styling | Tailwind CSS |
| UI Components | shadcn/ui |
| Backend | FastAPI |
| Backend Language | Python |
| Database | PostgreSQL |
| Database Hosting | Neon |
| ORM | SQLAlchemy |
| Data Validation | Pydantic |
| Database Migrations | Alembic |
| API Architecture | REST |
| Version Control | Git |
| Remote Repository | GitHub |
| Backend Testing | Pytest |
| Frontend Testing | Playwright |

## 8. Approved Architecture Decisions

- Modular monolith architecture.
- Separate frontend and backend applications.
- Centralized PostgreSQL database.
- UUID-based primary keys.
- Moving weighted average inventory costing.
- FIFO physical stock allocation.
- Batch-wise inventory tracking.
- Unknown expiry dates blocked until verified.
- Internal double-entry accounting ledger.
- Stock reservation upon order confirmation.
- Stock deduction upon sale completion.
- Anonymous walk-in sales supported.
- A4 and thermal receipt formats.
- Non-GST receipts initially.
- Single owner account initially.
- Future-ready role-based authorization architecture.
- Offline viewing of products, stock and recent sales.
- Archival and reversal of historical transactions.
- Manual bulk-to-finished-goods conversion.

## 9. Design Principles

- Simplicity and ease of use.
- Modular and maintainable architecture.
- Data integrity and consistency.
- Security by design.
- Responsive and accessible user interface.
- Transaction traceability.
- Scalability and extensibility.
- Cost-effective infrastructure.
- Minimal unnecessary technical complexity.

## 10. User Interface

The application will use a premium cosmetics-inspired visual identity.

| Colour | Hex Code |
|---|---|
| Forest Green | #173D32 |
| Sage Green | #91AA95 |
| Ivory | #F8F5ED |
| Muted Gold | #C4A46B |
| Charcoal | #242424 |

The interface will support desktop, tablet and mobile devices.

## 11. Future Expansion

The following capabilities are planned for future releases:

- Employee accounts and granular permissions.
- Full manufacturing management.
- Product formulations and Bill of Materials.
- Automated production planning.
- Barcode and QR code support.
- GST-enabled invoicing.
- Multiple storage locations.
- Customer-facing e-commerce website.
- Payment gateway integration.
- Automated WhatsApp notifications.
- AI-powered business assistants.
- Inventory demand forecasting.
- Intelligent business analytics.
- Multi-agent business automation.

## 12. Project Constraints

- Initial infrastructure budget of ₹0.
- Limited existing digital business records.
- Existing stock requires physical verification.
- Manufacturing and expiry information may be incomplete.
- Full offline transaction processing is outside the initial scope.
- Commercial hosting and object storage providers remain to be finalized.
- Applicable manufacturing and repackaging compliance must be verified before expanding operations.

## 13. Success Criteria

The project will be considered successful when:

- Daily business operations can be managed through the application.
- Inventory balances accurately reflect physical stock.
- Purchases and sales are traceable.
- Customer and supplier outstanding balances are accurate.
- Financial reports reconcile with recorded transactions.
- Invalid and duplicate inventory transactions are prevented.
- Business data can be securely backed up and restored.
- The business owner can operate the application independently.
- The architecture supports future expansion without major redesign.

## 14. Long-Term Vision

Transform Veena Business OS from an internal business management application into an intelligent, scalable business operating system that integrates inventory, manufacturing, sales, finance, customer relationships and AI-powered decision support.

## 15. Repository

https://github.com/AdityaGangwal/Dr-Veena-Skin-And-Hair-Care-Inventory-Management-System

---

This document serves as the foundational project overview. Detailed requirements, architecture, database design and implementation decisions are maintained in separate documents within the docs directory.