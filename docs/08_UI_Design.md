# UI/UX Design Specification — Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| Frontend | Next.js and TypeScript |
| Design Framework | Tailwind CSS and shadcn/ui |
| Author | Aditya Gangwal |
| Date | 14 December 2026 |
| Status | Proposed UI/UX Specification |

---

# 1. Purpose

This document defines the visual identity, user experience, navigation structure, page layouts, reusable components and interaction patterns for Veena Business OS V1.0.

The application shall provide a professional, premium and intuitive business management experience suitable for daily operations by a non-technical business owner.

# 2. Design Objectives

- Reduce manual administrative work.
- Minimize the time required to complete common operations.
- Present important business information clearly.
- Prevent accidental or invalid transactions.
- Maintain a consistent visual identity.
- Support desktop, tablet and mobile devices.
- Provide accessible and understandable interfaces.
- Support future business expansion without major redesign.

# 3. Target User

## 3.1 Primary User

Business owner responsible for:

- Product management.
- Inventory management.
- Supplier purchases.
- Customer sales.
- Payment tracking.
- Expense management.
- Business reporting.

The primary user shall not require programming or accounting expertise to perform ordinary operations.

## 3.2 Future Users

- Sales employees.
- Inventory managers.
- Accountants.
- Manufacturing staff.
- Business administrators.

Multiple operational users and configurable permissions remain deferred beyond V1.

# 4. Design System

## 4.1 Colour Palette

| Colour | HEX | Usage |
|---|---|---|
| Forest Green | #173D32 | Primary brand, sidebar, primary actions |
| Sage Green | #91AA95 | Secondary accents |
| Ivory | #F8F5ED | Application background |
| Muted Gold | #C4A46B | Premium highlights |
| Charcoal | #242424 | Primary text |
| White | #FFFFFF | Cards and input surfaces |
| Light Border | #E2E7E2 | Borders and separators |
| Secondary Text | #66736B | Supporting information |
| Success | #166534 | Successful operations |
| Warning | #92400E | Warnings |
| Error | #B91C1C | Errors and destructive operations |
| Information | #1D4ED8 | Informational states |

All foreground and background combinations shall be tested for accessible contrast.

Colour shall not be the sole indicator of transaction status.

## 4.2 Typography

Proposed fonts:

- Inter: primary application typography.
- Playfair Display: optional branding and selected decorative headings.
- System sans-serif: fallback.

| Element | Proposed Size |
|---|---|
| Page title | 28–32 px |
| Section heading | 20–24 px |
| Card heading | 16–18 px |
| Body text | 14–16 px |
| Table text | 14 px |
| Supporting text | 12–14 px |
| Financial KPI | 28–36 px |

Financial values shall use consistent number formatting and tabular numerals where supported.

## 4.3 Spacing

The design shall follow a consistent spacing scale:

- 4 px.
- 8 px.
- 12 px.
- 16 px.
- 24 px.
- 32 px.
- 48 px.

## 4.4 Border Radius

- Small controls: 6 px.
- Standard cards: 10–12 px.
- Dialogs: 12–16 px.
- Status indicators: pill-shaped where appropriate.

## 4.5 Icons

Lucide Icons shall provide consistent visual symbols.

Important actions shall include readable labels rather than relying exclusively on icons.

# 5. Application Layout

The authenticated application shall contain:

- Sidebar navigation.
- Top navigation bar.
- Main content area.
- Notification panel.
- User profile menu.
- Global feedback and confirmation components.

Desktop wireframe:

```text
+----------------+---------------------------------------+
| Brand          | Page title       Alerts     Profile   |
|                +---------------------------------------+
| Dashboard      |                                       |
| Point of Sale  |                                       |
| Products       |           Main Content                |
| Inventory      |                                       |
| Purchases      |                                       |
| Suppliers      |                                       |
| Orders         |                                       |
| Customers      |                                       |
| Finance        |                                       |
| Reports        |                                       |
| Settings       |                                       |
+----------------+---------------------------------------+
```

# 6. Navigation Structure

## 6.1 Main Navigation

| Module | Proposed Route |
|---|---|
| Dashboard | /dashboard |
| Point of Sale | /pos |
| Products | /products |
| Inventory | /inventory |
| Purchases | /purchases |
| Suppliers | /suppliers |
| Orders | /orders |
| Customers | /customers |
| Finance | /finance |
| Reports | /reports |
| Settings | /settings |

## 6.2 Inventory Subnavigation

- Inventory overview.
- Finished goods.
- Raw materials.
- Packaging materials.
- Bulk products.
- Batches.
- Stock movements.
- Stock adjustments.
- Stock conversions.
- Expiry management.

## 6.3 Purchase Subnavigation

- Purchase orders.
- Goods receipts.
- Supplier invoices.
- Purchase returns.

## 6.4 Finance Subnavigation

- Finance overview.
- Income and expenses.
- Payments.
- Receivables.
- Payables.
- Profit and loss.
- Cash flow.
- Accounting ledger.
- Reconciliation.

Advanced accounting information shall be separated from ordinary business workflows.

# 7. Responsive Design

## 7.1 Desktop

Proposed viewport: 1024 px and above.

- Persistent sidebar.
- Multi-column dashboard.
- Full data tables.
- Side-by-side POS catalogue and cart.
- Detailed financial reports.

## 7.2 Tablet

Proposed viewport: 768–1023 px.

- Collapsible sidebar.
- Reduced dashboard columns.
- Touch-friendly controls.
- Responsive tables.
- Adaptable POS layout.

## 7.3 Mobile

Proposed viewport: below 768 px.

- Drawer-based navigation.
- Single-column dashboard.
- Card-based record summaries where appropriate.
- Full-width forms.
- Expandable filters.
- Mobile-friendly receipt sharing.

Critical business operations shall remain accessible on mobile when an internet connection is available.

Offline functionality shall remain read-only.

# 8. Authentication Screen

The login screen shall include:

- Business logo.
- Application name.
- Email field.
- Password field.
- Show or hide password control.
- Login button.
- Authentication feedback.
- Loading indicator.

Public account registration shall not be available.

Authentication errors shall not reveal whether a specific account exists.

# 9. Dashboard

The dashboard shall provide an immediate overview of business performance.

## 9.1 Header

- Greeting.
- Current business date.
- Date range selector.
- Notification access.
- Quick actions.

## 9.2 KPI Cards

- Sales revenue.
- Gross profit.
- Total inventory valuation.
- Active products and variants.
- Low-stock items.
- Expiring batches.
- Pending orders.
- Customer outstanding.
- Supplier outstanding.

## 9.3 Charts

- Sales revenue trend.
- Best-selling products.
- Inventory valuation by classification.
- Revenue and expense comparison.

## 9.4 Attention Panel

- Low stock.
- Raw material shortage.
- Upcoming expiry.
- Unverified expiry.
- Pending customer payments.
- Pending supplier payments.
- Orders requiring action.

## 9.5 Quick Actions

- New sale.
- Add product.
- Receive stock.
- Create purchase order.
- Record expense.
- Record payment.

## 9.6 Dashboard Wireframe

```text
+------------------------------------------------------+
| Dashboard                  Date Range: This Month    |
+-----------------+-----------------+------------------+
| Revenue         | Gross Profit    | Inventory Value  |
+-----------------+-----------------+------------------+
| Customer Dues   | Supplier Dues   | Pending Orders   |
+-----------------------------------+------------------+
| Sales Trend                       | Best Sellers     |
|                                   |                  |
+-----------------------------------+------------------+
| Inventory Breakdown               | Attention Needed |
+-----------------------------------+------------------+
| Recent Business Activity                             |
+------------------------------------------------------+
```

Dashboard data shall be retrieved from the dashboard API endpoints.

Financial values shall be calculated by the backend.

# 10. Point of Sale

The POS shall prioritize fast and accurate clinic sales.

## 10.1 Product Catalogue

- Product search.
- SKU search.
- Category filters.
- Product images.
- Product variant selection.
- Retail and wholesale pricing.
- Available stock indicators.
- Add-to-cart controls.

## 10.2 Shopping Cart

- Selected product variants.
- Quantity controls.
- Unit price.
- Custom selling price.
- Item discount.
- Order discount.
- Shipping charge.
- Subtotal.
- Final payable amount.

## 10.3 Customer Selection

- Anonymous walk-in customer by default.
- Search existing customers.
- Select registered customer.
- Create customer when required.
- View customer outstanding balance.

Outstanding credit shall require an identified customer.

## 10.4 Payment Interface

- Cash.
- UPI.
- Bank transfer.
- Split payment.
- Partial payment for identified customers.
- Outstanding amount.

## 10.5 Checkout Workflow

```mermaid
flowchart TD
    A[Search Product] --> B[Add Product Variant]
    B --> C[Review Cart]
    C --> D[Select Customer]
    D --> E[Review Price and Discount]
    E --> F[Enter Payment Details]
    F --> G[Validate Sale]
    G --> H{Valid Transaction?}
    H -->|Yes| I[Complete Sale]
    H -->|No| J[Display Error]
    J --> C
    I --> K[Show Receipt]
    K --> L[Print or Share]
```

## 10.6 POS Wireframe

```text
+------------------------------------------------------+
| Point of Sale                                        |
+-------------------------------+----------------------+
| Search products               | Current Cart         |
| Category filters              | Customer             |
+-------------------------------+----------------------+
| Product 1     | Product 2     | Item 1     Qty       |
| Image         | Image         | Item 2     Qty       |
| Price         | Price         |                      |
+---------------+---------------+----------------------+
| Product 3     | Product 4     | Subtotal             |
| Image         | Image         | Discount             |
| Price         | Price         | Total                |
|               |               | Payment Details      |
|               |               | Complete Sale        |
+---------------+---------------+----------------------+
```

The final checkout button shall prevent accidental repeated submissions.

The backend shall remain responsible for authoritative pricing, inventory validation and financial posting.

# 11. Product Management

## 11.1 Product List

Display:

- Product image.
- Product name.
- Category.
- Variant count.
- Price range.
- Stock summary.
- Active or archived status.
- Available actions.

Features:

- Search.
- Category filters.
- Status filters.
- Sorting.
- Pagination.
- Product import.
- Add product.

## 11.2 Product Creation Form

Fields:

- Product name.
- Category and subcategory.
- Description.
- Brand.
- Product images.
- Active status.

## 11.3 Variant Management

Fields:

- Variant name.
- Package size.
- Measurement unit.
- SKU.
- Reference cost.
- MRP.
- Retail price.
- Wholesale price.
- Reorder threshold.
- Expiry requirement.

SKU generation shall be handled by the backend.

The reference cost shall be visually distinguished from actual weighted average inventory cost.

## 11.4 Product Details

Tabs:

- Overview.
- Variants.
- Inventory.
- Sales history.
- Price information.
- Product images.

Archived products shall retain historical data.

# 12. Inventory Management

## 12.1 Inventory Overview

Summary cards:

- Finished goods value.
- Raw material value.
- Packaging value.
- Bulk product value.
- Low-stock items.
- Blocked stock.
- Expiring batches.

## 12.2 Inventory List

Columns:

- Item code.
- Item name.
- Inventory classification.
- Physical quantity.
- Reserved quantity.
- Blocked quantity.
- Available quantity.
- Measurement unit.
- Average unit cost.
- Inventory value.
- Stock status.

The interface shall clearly distinguish physical stock from available stock.

## 12.3 Inventory Details

Tabs:

- Overview.
- Batches.
- Stock movements.
- Reservations.
- Purchase history.
- Consumption history.
- Quality records.

## 12.4 Batch Management

Display:

- Internal batch code.
- Supplier batch number.
- Received quantity.
- Remaining quantity.
- Manufacturing date.
- Expiry date.
- Expiry verification status.
- Stock condition.
- Supplier.
- Receipt date.

Actions:

- Verify expiry.
- Block batch.
- Release eligible batch.
- View movement history.

Batch quantities shall not be directly editable.

## 12.5 Stock Adjustments

The adjustment form shall display:

- Inventory item.
- Batch.
- Expected quantity.
- Counted quantity.
- Quantity difference.
- Adjustment reason.
- Estimated financial impact.
- Review and post action.

Posted adjustments shall not be directly edited.

# 13. Raw Materials, Packaging and Bulk Products

These inventory classifications shall use the shared inventory interface with classification-specific fields.

## 13.1 Raw Materials

- Material name.
- Ingredient category.
- Measurement unit.
- Supplier.
- Batch details.
- Expiry details.
- Reorder threshold.
- Quality documents.
- Consumption history.

## 13.2 Packaging

- Packaging name.
- Packaging category.
- Size or specification.
- Quantity.
- Supplier.
- Purchase cost.
- Reorder threshold.

## 13.3 Bulk Products

- Bulk product name.
- Measurement unit.
- Batch details.
- Available quantity.
- Average cost.
- Expiry verification.
- Conversion history.

# 14. Manual Stock Conversion

The conversion interface shall support manual bulk-to-finished-goods operations.

## 14.1 Input Section

- Bulk product selection.
- Input quantity.
- Packaging material selection.
- Packaging quantity.
- Available stock information.

## 14.2 Output Section

- Finished product variant.
- Actual output quantity.
- Batch information.
- Manufacturing date where applicable.
- Expiry information.

## 14.3 Wastage Section

- Material.
- Wastage quantity.
- Reason.
- Estimated cost impact.

## 14.4 Conversion Summary

- Total input material cost.
- Recognized wastage cost.
- Finished goods inventory value.
- Estimated cost per output unit.
- Input and output batch references.

## 14.5 Conversion Actions

- Save draft.
- Preview conversion.
- Post conversion.
- Cancel draft.
- Reverse eligible conversion.

The interface shall not automatically generate formulations or manufacturing recipes.

# 15. Supplier Management

## 15.1 Supplier List

Display:

- Supplier name.
- Contact details.
- Supplied item categories.
- Outstanding balance.
- Last purchase.
- Active status.

## 15.2 Supplier Profile

Tabs:

- Overview.
- Supplied items.
- Purchase orders.
- Goods receipts.
- Invoices.
- Payments.
- Price history.
- Documents.
- Statement.

# 16. Purchase Management

## 16.1 Purchase Order Form

- Supplier selection.
- Order date.
- Expected delivery date.
- Item selection.
- Purchase unit.
- Quantity.
- Unit cost.
- Discounts.
- Total amount.
- Notes.

## 16.2 Goods Receipt Form

- Supplier.
- Optional purchase order.
- Received items.
- Actual received quantities.
- Purchase units.
- Batch information.
- Manufacturing and expiry dates.
- Provisional costs.

Partial receipt quantities shall be clearly displayed.

## 16.3 Supplier Invoice Screen

- Supplier invoice number.
- Invoice date.
- Due date.
- Invoice items.
- Goods receipt matching.
- Invoice amount.
- Outstanding amount.
- Payment history.
- Supporting documents.

## 16.4 Purchase Returns

- Original receipt or invoice.
- Returned items.
- Batch references.
- Return quantity.
- Return reason.
- Supplier credit.
- Review and post action.

# 17. Sales Order Management

## 17.1 Orders List

Display:

- Order number.
- Customer.
- Order date.
- Sales channel.
- Order amount.
- Order status.
- Payment status.
- Outstanding amount.

## 17.2 Order Details

- Customer information.
- Ordered products.
- Pricing and discounts.
- Reservation information.
- Delivery information.
- Payment history.
- Order status history.
- Invoice.
- Return history.

## 17.3 Order Statuses

- Draft.
- Confirmed.
- Completed.
- Cancelled.
- Partially returned.
- Returned.

## 17.4 Payment Statuses

- Unpaid.
- Partially paid.
- Paid.

Refund and credit information shall be displayed separately where applicable.

Order status and payment status shall remain independent.

# 18. Customer Management

## 18.1 Customer List

- Customer name.
- Phone number.
- Customer classification.
- Total purchases.
- Outstanding balance.
- Last purchase date.

## 18.2 Customer Profile

- Contact information.
- Addresses.
- Order history.
- Payment history.
- Outstanding invoices.
- Customer-specific pricing where supported.
- Purchase analytics.
- Notes.
- Customer statement.

Customer information shall be protected and displayed only when required.

# 19. Finance and Accounting

The finance interface shall prioritize understandable business information.

## 19.1 Finance Dashboard

- Sales revenue.
- Cost of goods sold.
- Gross profit.
- Operating expenses.
- Net profit.
- Cash inflow.
- Cash outflow.
- Receivables.
- Payables.

## 19.2 Expense Management

Fields:

- Expense category.
- Date.
- Amount.
- Description.
- Supplier where applicable.
- Payment information.
- Supporting document.

Personal withdrawals shall remain separate from business expenses.

## 19.3 Payment Management

- Payment type.
- Customer or supplier.
- Payment method.
- Amount.
- Transaction reference.
- Invoice allocation.
- Remaining unallocated amount.

## 19.4 Profit and Loss

Display:

- Net sales revenue.
- Cost of goods sold.
- Gross profit.
- Operating expenses.
- Other applicable income and expenses.
- Net profit.

## 19.5 Advanced Accounting

- Chart of accounts.
- Journal entries.
- Account ledger.
- Trial balance.
- Reconciliation results.

Ordinary users shall not need to manually create journal entries for routine sales and purchases.

The accounting system shall support internal management reporting rather than replace statutory accounting.

# 20. Reports

Reports shall provide:

- Report selection.
- Date range.
- Applicable filters.
- Summary metrics.
- Data tables.
- Charts where useful.
- Export controls.

Supported reports:

- Sales.
- Inventory.
- Raw materials.
- Packaging.
- Bulk products.
- Purchases.
- Product performance.
- Customer purchases.
- Profitability.
- Expiry.
- Wastage.
- Stock movements.
- Stock conversions.
- Material consumption.

Supported export formats:

- CSV.
- Excel.
- PDF.

# 21. Notifications

The notification panel shall provide:

- Unread notification count.
- Notification category.
- Message.
- Related business record.
- Creation time.
- Read status.
- Resolution status.

Alerts shall link to relevant business records.

Reading or dismissing an alert shall not resolve the underlying stock or financial condition.

# 22. Receipt Design

## 22.1 A4 Receipt

Include:

- Business logo and name.
- Business contact information.
- Receipt number.
- Date.
- Customer information where applicable.
- Product details.
- Quantity.
- Unit price.
- Discounts.
- Total amount.
- Payment details.
- Outstanding amount.
- Business footer.

## 22.2 Thermal Receipt

A compact receipt layout shall include the same essential transaction information.

Proposed printer widths:

- 58 mm.
- 80 mm.

Actual printer compatibility shall be tested before production deployment.

## 22.3 Receipt Actions

- Preview.
- Print.
- Download PDF.
- Share manually using supported device capabilities.

Receipts shall not display GST charges in V1.

# 23. Settings

Settings shall include:

- Business profile.
- Business logo.
- Contact information.
- Receipt configuration.
- Notification preferences.
- Expiry alert thresholds.
- Account security.
- Active sessions.
- Backup and recovery information.
- Application information.

Backup functionality shall be protected from unauthorized access.

# 24. Reusable UI Components

| Component | Purpose |
|---|---|
| AppSidebar | Primary navigation |
| AppHeader | Page title and account controls |
| PageHeader | Page-specific heading and actions |
| MetricCard | Business KPIs |
| DataTable | Searchable business records |
| StatusBadge | Transaction status |
| SearchInput | Search functionality |
| FilterPanel | Record filtering |
| DateRangePicker | Reporting periods |
| CurrencyDisplay | INR formatting |
| QuantityDisplay | Stock quantity formatting |
| FormField | Consistent form controls |
| ConfirmationDialog | Critical action confirmation |
| ErrorAlert | Validation and operation errors |
| EmptyState | No records available |
| LoadingSkeleton | Loading feedback |
| ProductCard | Product catalogue |
| CartItem | POS cart line |
| PaymentForm | Payment collection |
| BatchSelector | Batch selection |
| ReceiptPreview | Receipt rendering |
| OfflineBanner | Offline status and restrictions |
| FileUploader | Document and image uploads |

Components shall be reusable across relevant modules.

# 25. Form Design Standards

- Every field shall have a readable label.
- Mandatory fields shall be identified.
- Validation errors shall appear near the affected field.
- Financial amounts shall use appropriate numeric inputs.
- Measurement units shall be visible.
- Destructive actions shall require confirmation.
- Unsaved changes shall be identified where appropriate.
- Submission buttons shall show processing states.
- Failed submissions shall preserve entered information where safe.
- Backend validation errors shall be mapped to relevant fields.

Frontend validation shall improve usability but shall not replace backend validation.

# 26. Transaction Confirmation

Critical operations shall display a review summary before posting.

Examples:

- Complete sale.
- Post goods receipt.
- Post supplier invoice.
- Post stock adjustment.
- Post stock conversion.
- Record payment.
- Post return.
- Reverse transaction.

The review shall show applicable quantities, financial amounts and consequences.

Successful posting shall display the generated reference number.

Duplicate submissions shall be prevented through frontend processing controls and backend idempotency.

# 27. Loading, Empty and Error States

## 27.1 Loading

Use:

- Skeleton cards.
- Table placeholders.
- Button processing indicators.

## 27.2 Empty State

Provide understandable messages and relevant actions.

Example:

"No products have been added yet. Add your first product to begin managing inventory."

## 27.3 Error State

Display:

- Human-readable error message.
- Relevant corrective action.
- Retry option where appropriate.
- Request reference when useful for troubleshooting.

Technical stack traces shall not be displayed.

# 28. Offline Experience

When internet connectivity is unavailable:

- Display a persistent offline indicator.
- Display the last successful synchronization time.
- Allow access to approved cached product information.
- Allow access to approved cached inventory information.
- Allow access to limited recent sales summaries.
- Clearly identify cached information as potentially outdated.
- Disable all business transaction posting.
- Disable payments and stock modifications.

Cached information shall be minimized and cleared according to the approved logout and retention policies.

# 29. Accessibility

The application shall target WCAG 2.2 AA accessibility principles.

Requirements:

- Sufficient colour contrast.
- Keyboard navigation.
- Visible focus indicators.
- Screen reader-compatible labels.
- Semantic HTML.
- Accessible dialogs.
- Readable text.
- Touch-friendly controls.
- Reduced motion support.
- Status indicators using text and colour.
- Accessible charts with supporting textual summaries.

Accessibility compliance shall be verified through automated and manual testing.

# 30. Frontend State Management

The proposed frontend architecture shall use:

- React state for local interactions.
- TanStack Query for server data and cache management.
- React Hook Form for form state.
- Zod for frontend schema validation.
- IndexedDB for approved offline snapshots.

A large global state management library shall not be introduced unless justified by implementation requirements.

Financial and inventory calculations displayed as previews shall be confirmed by backend responses.

# 31. Frontend Directory Structure

```text
frontend/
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
│   │   ├── shared/
│   │   └── charts/
│   ├── features/
│   │   ├── auth/
│   │   ├── products/
│   │   ├── inventory/
│   │   ├── purchases/
│   │   ├── sales/
│   │   ├── customers/
│   │   └── finance/
│   ├── hooks/
│   ├── lib/
│   │   ├── api/
│   │   ├── validation/
│   │   ├── formatting/
│   │   └── offline/
│   └── types/
├── public/
├── tests/
└── package.json
```

The directory structure may be refined during implementation.

# 32. API Integration

Frontend modules shall communicate with the FastAPI backend through the documented REST API.

The frontend shall:

- Handle authenticated sessions.
- Send validated requests.
- Display backend responses.
- Handle authorization failures.
- Handle business conflicts.
- Refresh affected cached data after successful transactions.
- Avoid exposing credentials.
- Avoid direct PostgreSQL connections.

The backend shall remain the authoritative source of business data.

# 33. Performance and Usability

- Use pagination for large tables.
- Debounce search inputs where appropriate.
- Optimize product images.
- Avoid unnecessary API requests.
- Load expensive components when required.
- Maintain responsive user interactions.
- Avoid unnecessary animations.
- Preserve filters where useful.
- Display meaningful loading feedback.

Performance targets shall be validated against realistic business data.

# 34. Security and Privacy

- Protected routes shall require authentication.
- Frontend route protection shall not replace backend authorization.
- Sensitive authentication tokens shall not be stored in localStorage.
- Private business documents shall use authorized access.
- Customer information shall be minimized.
- Offline storage shall exclude unnecessary personal information.
- Logout shall clear applicable cached information.
- Sensitive financial data shall not be included in public application logs.

# 35. Future UI Extensions

Deferred interfaces include:

- Employee management.
- Configurable permissions.
- Barcode scanning.
- GST configuration.
- Manufacturing and formulations.
- Production planning.
- Multiple warehouse management.
- Customer loyalty.
- E-commerce storefront.
- Shipping integrations.
- Automated messaging.
- AI assistant.
- AI approval centre.
- AI business orchestration dashboard.

Future modules shall reuse the existing design system and application layout.

# 36. UI Acceptance Criteria

The frontend shall be accepted when:

- All approved V1 workflows are accessible.
- Navigation is consistent.
- The business owner can complete routine operations without technical assistance.
- Desktop, tablet and mobile layouts function correctly.
- Forms provide understandable validation feedback.
- Inventory quantities are clearly distinguished.
- Critical operations require appropriate confirmation.
- Transaction failures do not falsely indicate success.
- Financial information matches backend records.
- Receipt layouts render correctly.
- Offline access remains read-only.
- Accessibility and usability tests pass.
- No sensitive business data is exposed unnecessarily.

# 37. Pending Design Decisions

- Final font selection.
- Business logo asset.
- Exact product image dimensions.
- Final mobile POS layout.
- Receipt printer compatibility.
- Offline cache retention and access policy.
- Detailed customer-specific pricing workflow.
- Final dashboard KPI prioritization.
- Return condition and refund workflows.
- Backup administration interface.

These decisions shall be resolved during implementation and business owner acceptance testing.

---

End of UI/UX Design Specification.