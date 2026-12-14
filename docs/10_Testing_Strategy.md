# Testing Strategy — Veena Business OS

| Attribute | Details |
|---|---|
| Project | Veena Business OS |
| Organization | Dr. Veena's Skin & Hair Care |
| Document Version | 1.0 |
| Target Release | V1.0 |
| Author | Aditya Gangwal |
| Date | December 2026 |
| Status | Proposed Testing Strategy |

---

# 1. Purpose

This document defines the testing methodology, test environments, test cases, quality standards and release acceptance criteria for Veena Business OS.

The testing strategy shall ensure that the application operates reliably, securely and accurately under normal and exceptional business conditions.

Particular emphasis shall be placed on inventory integrity, financial accuracy, transaction consistency, data security and recovery.

# 2. Testing Objectives

- Verify all approved functional requirements.
- Verify non-functional requirements.
- Prevent inventory inconsistencies.
- Prevent incorrect financial calculations.
- Prevent duplicate business transactions.
- Prevent unauthorized access.
- Validate concurrent operations.
- Verify transaction rollback.
- Verify backup and recovery.
- Validate usability and accessibility.
- Ensure production readiness.
- Prevent regression of previously implemented functionality.

# 3. Testing Principles

- Testing shall occur throughout development.
- Every critical business rule shall have corresponding tests.
- Automated tests shall use synthetic data.
- Production databases shall not be used for destructive testing.
- Tests shall be reproducible.
- Tests shall not depend unnecessarily on execution order.
- Failed tests shall be investigated before release.
- Financial calculations shall use decimal arithmetic.
- Critical database behavior shall be tested using PostgreSQL.
- Successful frontend responses shall not be considered sufficient evidence of database consistency.
- Every confirmed defect shall receive a regression test where practical.

# 4. Testing Levels

## 4.1 Unit Testing

Unit tests shall verify individual functions, calculations and isolated business rules.

Examples:

- SKU generation.
- Unit conversions.
- Weighted average costing.
- FIFO batch selection.
- Discount calculations.
- Invoice totals.
- Expiry eligibility.
- Journal entry balancing.
- Order status transitions.
- Payment allocation calculations.

Proposed tools:

- Pytest for Python.
- Vitest for TypeScript.

## 4.2 Integration Testing

Integration tests shall verify interactions between application components.

Examples:

- FastAPI and PostgreSQL.
- SQLAlchemy and database constraints.
- Inventory service and accounting service.
- Sales service and stock reservations.
- Purchase receipts and inventory movements.
- Payments and journal entries.

Integration tests shall use a dedicated PostgreSQL test database.

## 4.3 API Testing

API tests shall verify:

- Request validation.
- Response schemas.
- HTTP status codes.
- Authentication.
- Authorization.
- Error responses.
- Pagination.
- Filtering.
- Idempotency.
- Invalid state transitions.

Proposed tools:

- Pytest.
- HTTPX.
- Swagger UI for manual verification.

## 4.4 End-to-End Testing

End-to-end tests shall verify complete workflows through the application interface.

Examples:

- Login and logout.
- Product creation.
- Purchase receiving.
- POS checkout.
- Customer credit sale.
- Stock conversion.
- Expense recording.
- Receipt generation.
- Report export.

Proposed tool: Playwright.

## 4.5 Regression Testing

Previously verified functionality shall be retested after relevant changes.

Critical regression tests shall execute through continuous integration.

## 4.6 User Acceptance Testing

The business owner shall validate actual operational workflows before production release.

# 5. Testing Tools

| Tool | Purpose |
|---|---|
| Pytest | Backend automated testing |
| pytest-cov | Python code coverage |
| HTTPX | API testing |
| Vitest | Frontend unit testing |
| React Testing Library | Frontend component testing |
| Playwright | Browser end-to-end testing |
| PostgreSQL | Database integration testing |
| Locust | Performance and load testing |
| Bandit | Python security analysis |
| OWASP ZAP | Web application security testing |
| pip-audit | Python dependency vulnerability checks |
| npm audit | JavaScript dependency vulnerability checks |
| axe-core | Accessibility testing |
| GitHub Actions | Continuous integration |

Final tool selection shall be confirmed during implementation.

Security scanning shall be performed only against authorized development and testing environments.

# 6. Test Environments

## 6.1 Development Environment

Used for:

- Local feature development.
- Manual API testing.
- Debugging.
- Synthetic business data.

## 6.2 Automated Testing Environment

Used for:

- Unit tests.
- Integration tests.
- API tests.
- Concurrency tests.
- Migration tests.

The testing database shall be isolated from development and production databases.

## 6.3 Staging Environment

Used for:

- Production-like configuration testing.
- End-to-end testing.
- Security testing.
- Performance testing.
- User acceptance testing.
- Deployment rehearsal.

A temporary production-like environment may be used if permanent staging infrastructure is not financially practical.

## 6.4 Production Environment

Used exclusively for approved business operations.

Production verification shall be limited to controlled smoke tests, monitoring and approved non-destructive checks.

# 7. Test Data Strategy

Synthetic test data shall include:

- Owner account.
- Product categories.
- Product variants.
- Raw materials.
- Packaging materials.
- Bulk products.
- Suppliers.
- Customers.
- Inventory batches.
- Purchase orders.
- Goods receipts.
- Supplier invoices.
- Sales orders.
- Payments.
- Returns.
- Expenses.
- Journal entries.

Test data shall cover:

- Normal values.
- Boundary values.
- Invalid values.
- Empty values.
- Duplicate records.
- Archived records.
- Expired batches.
- Unknown expiry dates.
- Insufficient stock.
- Partial payments.
- Concurrent requests.
- Large datasets.

Real customer information, passwords, business documents and financial records shall not be included in public test fixtures.

# 8. Authentication and Administration Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| AUTH-001 | Login with valid credentials | Authenticated session created |
| AUTH-002 | Login with invalid password | Access rejected |
| AUTH-003 | Login with unknown email | Generic authentication error |
| AUTH-004 | Access protected API without session | HTTP 401 |
| AUTH-005 | Access restricted operation without permission | HTTP 403 |
| AUTH-006 | Logout | Session invalidated |
| AUTH-007 | Reuse revoked session | Access rejected |
| AUTH-008 | Use expired session | Access rejected |
| AUTH-009 | Repeated failed login attempts | Rate limiting applied |
| AUTH-010 | Submit invalid CSRF token | Protected request rejected |
| AUTH-011 | Change password | Password securely updated |
| AUTH-012 | Inspect stored credentials | No plaintext password stored |
| AUTH-013 | Perform critical business action | Appropriate audit record created |
| AUTH-014 | Attempt public registration | Registration unavailable |
| AUTH-015 | Logout after offline data synchronization | Applicable cached data cleared |

# 9. Product Catalogue Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| PROD-001 | Create valid product | Product created |
| PROD-002 | Create multiple product variants | Variants linked correctly |
| PROD-003 | Generate SKU | Unique SKU assigned |
| PROD-004 | Submit duplicate SKU | Duplicate rejected |
| PROD-005 | Enter negative selling price | Validation error |
| PROD-006 | Edit product information | Product updated |
| PROD-007 | Archive product | Product unavailable for new sales |
| PROD-008 | View historical sale of archived product | Historical information preserved |
| PROD-009 | Restore archived product | Product becomes active |
| PROD-010 | Search by product name | Matching records returned |
| PROD-011 | Search by SKU | Correct variant returned |
| PROD-012 | Upload valid product image | Image associated correctly |
| PROD-013 | Upload unsupported file | Upload rejected |
| PROD-014 | Import duplicate product records | Duplicate handling follows approved policy |
| PROD-015 | Apply customer-specific price | Correct approved price selected |
| PROD-016 | Change current selling price | Historical invoice price remains unchanged |

# 10. Inventory Master Data Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| INV-001 | Create finished goods inventory item | Correct variant association |
| INV-002 | Create raw material item | Item created |
| INV-003 | Create packaging item | Item created |
| INV-004 | Create bulk product item | Item created |
| INV-005 | Create duplicate item code | Duplicate rejected |
| INV-006 | Convert 1 kg to grams | 1000 g |
| INV-007 | Convert 2 L to millilitres | 2000 ml |
| INV-008 | Convert grams to millilitres without approved conversion | Conversion rejected |
| INV-009 | Enter negative stock quantity | Validation error |
| INV-010 | Enter fractional finished goods quantity | Validation error |
| INV-011 | Set reorder threshold | Threshold stored correctly |
| INV-012 | Reach reorder threshold | Alert follows approved threshold rule |

# 11. Batch and Expiry Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| BAT-001 | Create valid inventory batch | Batch created |
| BAT-002 | Create duplicate internal batch code | Duplicate rejected |
| BAT-003 | Receive stock with verified future expiry | Eligible stock increases |
| BAT-004 | Receive stock with unknown required expiry | Physical stock increases but stock remains blocked |
| BAT-005 | Attempt sale from expired batch | Sale rejected or eligible alternative allocated |
| BAT-006 | Verify valid expiry | Eligible stock updated |
| BAT-007 | Enter expiry earlier than manufacturing date | Validation error |
| BAT-008 | Block damaged batch | Batch unavailable for sale |
| BAT-009 | Attempt release of expired batch | Release rejected |
| BAT-010 | Record batch status change | History recorded |
| BAT-011 | Reserve batch that expires before completion | Reallocation or rejection |
| BAT-012 | Select batch marked expiry not applicable | Eligible only when policy permits |
| BAT-013 | Test expiry date boundary | Approved business timezone and expiry policy applied |
| BAT-014 | Block stock with active reservations | Invalid reservations identified and safely handled |

# 12. Inventory Transaction Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| STK-001 | Record opening inventory | Stock and opening accounting records created |
| STK-002 | Receive stock | Physical quantity increases |
| STK-003 | Deduct stock | Physical quantity decreases |
| STK-004 | Deduct more than available stock | Transaction rejected |
| STK-005 | Allocate from multiple eligible batches | FIFO allocation applied |
| STK-006 | Oldest batch is blocked | Next eligible batch selected |
| STK-007 | Post stock adjustment | Movement and accounting records created |
| STK-008 | Adjust stock without reason | Validation error |
| STK-009 | Reverse eligible stock adjustment | Compensating movement created |
| STK-010 | Attempt duplicate reversal | Rejected |
| STK-011 | Record wastage | Quantity and inventory value updated |
| STK-012 | Reconcile item balance with batch quantities | Quantities match |
| STK-013 | Reconcile inventory valuation with ledger | Values match within approved rounding policy |
| STK-014 | Fail during stock posting | Entire transaction rolled back |
| STK-015 | Directly edit posted movement | Operation rejected |
| STK-016 | Deduct final available quantity | Quantity and value reconcile correctly |
| STK-017 | Attempt duplicate stock posting | No duplicate movement created |
| STK-018 | Post approved value-only adjustment | Quantity unchanged and valuation correctly updated |

STK-018 depends on final approval of the value-only adjustment design.

# 13. Inventory Costing Tests

The system shall use moving weighted average costing for financial valuation and FIFO for physical batch allocation.

## COST-001: Initial Receipt

Input:

- Quantity: 100 units.
- Unit cost: ₹50.

Expected:

- Physical quantity: 100.
- Inventory value: ₹5,000.
- Average unit cost: ₹50.

## COST-002: Additional Receipt

Existing inventory:

- Quantity: 100 units.
- Inventory value: ₹5,000.

New receipt:

- Quantity: 50 units.
- Unit cost: ₹80.
- Receipt value: ₹4,000.

Expected:

- Physical quantity: 150 units.
- Inventory value: ₹9,000.
- Average unit cost: ₹60.

## COST-003: Stock Deduction

Existing inventory:

- Quantity: 150 units.
- Average unit cost: ₹60.

Sale quantity: 20 units.

Expected:

- Cost of goods sold: ₹1,200.
- Remaining quantity: 130 units.
- Remaining inventory value: ₹7,800.
- Average unit cost: ₹60.

Physical stock shall be allocated from eligible FIFO batches.

## COST-004: Complete Stock Depletion

Expected:

- Physical quantity becomes zero.
- Inventory value becomes zero.
- Rounding residuals are handled according to approved policy.
- No negative inventory value remains.

## COST-005: New Receipt After Depletion

After inventory reaches zero, receive 10 units at ₹90.

Expected:

- Quantity: 10.
- Inventory value: ₹900.
- Average unit cost: ₹90.

## COST-006: Decimal Precision

Test fractional quantities and repeating decimal average costs.

Expected:

- Calculations use Decimal and PostgreSQL NUMERIC.
- Rounding follows approved policy.
- No unexplained reconciliation differences accumulate.

## COST-007: FIFO and Weighted Average Independence

Verify that physical batch allocation follows FIFO while outgoing inventory cost follows moving weighted average.

The remaining inventory valuation shall not be incorrectly calculated from the original acquisition costs of remaining batches.

## COST-008: Historical Cost Preservation

Subsequent purchase price changes shall not modify previously posted COGS.

# 14. Stock Reservation Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| RES-001 | Create draft order | No stock reserved |
| RES-002 | Confirm valid order | Eligible stock reserved |
| RES-003 | Confirm order exceeding available stock | Confirmation rejected |
| RES-004 | Complete confirmed order | Reservation consumed and physical stock deducted |
| RES-005 | Cancel confirmed order | Reservation released |
| RES-006 | Complete cancelled order | Rejected |
| RES-007 | Complete already completed order | No duplicate deduction |
| RES-008 | Reserve stock from blocked batch | Rejected |
| RES-009 | Reserve final available unit concurrently | Only one competing reservation succeeds |
| RES-010 | Revalidate expired reservation | Reallocate eligible stock or reject completion |
| RES-011 | Compare physical and available stock | Values follow eligibility and reservation rules |
| RES-012 | Fail during order confirmation | No partial reservations remain |

# 15. Manual Stock Conversion Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| CONV-001 | Create conversion draft | No inventory changes |
| CONV-002 | Convert bulk product into finished goods | Inputs deducted and output created |
| CONV-003 | Consume packaging materials | Packaging quantity deducted |
| CONV-004 | Record conversion wastage | Wastage quantity and cost recorded |
| CONV-005 | Insufficient bulk product | Posting rejected |
| CONV-006 | Insufficient packaging | Posting rejected |
| CONV-007 | Use expired input material | Posting rejected |
| CONV-008 | Create output with unknown required expiry | Output stock blocked |
| CONV-009 | Fail after input deduction | Entire conversion rolled back |
| CONV-010 | Submit conversion twice | Only one conversion posted |
| CONV-011 | Inspect conversion batch references | Input and output traceability preserved |
| CONV-012 | Reverse conversion with consumed output stock | Unsafe reversal rejected |
| CONV-013 | Verify conversion financial records | Input value reconciles with output and wastage |
| CONV-014 | Enter zero output quantity | Invalid conversion rejected |

## Conversion Cost Test

Input:

- 5 L bulk product costing ₹2,500.
- 50 packaging sets costing ₹1,000.

Output:

- 50 finished units of 100 ml each.
- No wastage.

Expected:

- Total transferred cost: ₹3,500.
- Finished goods unit cost: ₹70.
- Bulk and packaging inventory reduced.
- Finished goods inventory increased.
- Total inventory value unchanged.

# 16. Supplier and Procurement Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| PUR-001 | Create supplier | Supplier created |
| PUR-002 | Associate supplier with inventory item | Association created |
| PUR-003 | Create purchase order | Draft created |
| PUR-004 | Confirm purchase order | Order status updated without increasing stock |
| PUR-005 | Receive full purchase order | Stock received and order updated |
| PUR-006 | Receive partial delivery | Remaining quantity tracked |
| PUR-007 | Receive direct purchase | Valid receipt created without mandatory PO |
| PUR-008 | Receive more than permitted order quantity | Rejected or approved exception required |
| PUR-009 | Post goods receipt | Inventory and GRNI updated |
| PUR-010 | Submit duplicate receipt | Duplicate posting prevented |
| PUR-011 | Record supplier invoice | Invoice recorded |
| PUR-012 | Match invoice to goods receipt | Matched quantities and values recorded |
| PUR-013 | Match quantities exceeding receipt | Rejected |
| PUR-014 | Record duplicate supplier invoice number | Duplicate rejected |
| PUR-015 | Post invoice against received stock | GRNI and payable updated |
| PUR-016 | Record partial supplier payment | Outstanding balance reduced |
| PUR-017 | Record purchase return | Stock and supplier credit updated |
| PUR-018 | Return more than eligible received quantity | Rejected |
| PUR-019 | Archive supplier | Historical records preserved |
| PUR-020 | Fail during purchase posting | Inventory and financial changes rolled back |
| PUR-021 | Apply purchase price difference | Approved accounting policy applied |
| PUR-022 | Receive batch with unknown expiry | Stock recorded but blocked when required |

# 17. Sales and POS Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| SALE-001 | Create draft order | Draft created without stock deduction |
| SALE-002 | Complete anonymous cash sale | Sale completed |
| SALE-003 | Complete anonymous credit sale | Rejected |
| SALE-004 | Complete identified customer credit sale | Receivable created |
| SALE-005 | Sell multiple product variants | Correct invoice lines generated |
| SALE-006 | Apply retail price | Correct price selected |
| SALE-007 | Apply wholesale price | Correct price selected |
| SALE-008 | Apply customer-specific price | Correct approved price selected |
| SALE-009 | Apply authorized custom price | Price recorded in invoice snapshot |
| SALE-010 | Apply valid discount | Invoice total updated |
| SALE-011 | Apply discount exceeding permitted amount | Rejected |
| SALE-012 | Add shipping charge | Final amount updated |
| SALE-013 | Confirm order | Stock reserved |
| SALE-014 | Complete confirmed order | Stock deducted exactly once |
| SALE-015 | Cancel confirmed order | Reservation released |
| SALE-016 | Sell insufficient stock | Rejected |
| SALE-017 | Sell expired stock | Rejected |
| SALE-018 | Submit checkout twice | Only one sale created |
| SALE-019 | Change product price after sale | Historical invoice unchanged |
| SALE-020 | Fail during accounting posting | Entire sale rolled back |
| SALE-021 | Generate A4 receipt | Receipt matches posted invoice |
| SALE-022 | Generate thermal receipt | Receipt matches posted invoice |
| SALE-023 | Fail during receipt generation after committed sale | Sale remains valid and receipt can be regenerated |
| SALE-024 | Modify completed invoice directly | Rejected |
| SALE-025 | Lose network response after successful checkout | Retry returns existing transaction result |
| SALE-026 | Complete sale with zero-value line | Approved sample or giveaway policy applied |

SALE-026 shall be finalized after the sample and giveaway policy is approved.

# 18. Customer Management Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| CRM-001 | Create customer | Customer created |
| CRM-002 | Create customer address | Address linked correctly |
| CRM-003 | Search customer by phone | Matching customers returned |
| CRM-004 | Classify wholesale customer | Classification stored |
| CRM-005 | View customer purchase history | Correct transactions displayed |
| CRM-006 | View outstanding balance | Correct receivable displayed |
| CRM-007 | Archive customer | Historical records preserved |
| CRM-008 | Export customer records | Authorized export generated |
| CRM-009 | Update customer address | Historical invoice address remains unchanged |
| CRM-010 | Configure customer-specific variant price | Price stored according to approved pricing design |

# 19. Payment Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| PAY-001 | Record cash payment | Payment posted |
| PAY-002 | Record UPI payment | Payment posted |
| PAY-003 | Record bank transfer | Payment posted |
| PAY-004 | Record split payment | Payment components reconcile |
| PAY-005 | Record partial customer payment | Outstanding amount reduced |
| PAY-006 | Allocate payment to multiple invoices | Allocations reconcile |
| PAY-007 | Allocate more than payment amount | Rejected |
| PAY-008 | Allocate more than invoice outstanding | Rejected |
| PAY-009 | Submit negative payment amount | Rejected |
| PAY-010 | Submit duplicate payment request | No duplicate payment created |
| PAY-011 | Reverse eligible payment | Compensating financial records created |
| PAY-012 | Reverse allocated payment | Approved allocation reversal rules applied |
| PAY-013 | Record supplier payment | Payable reduced correctly |
| PAY-014 | Record customer refund | Financial records updated |
| PAY-015 | Refund more than permitted amount | Rejected |
| PAY-016 | Record owner contribution | Capital and cash accounts updated |
| PAY-017 | Record owner drawing | Drawing and cash accounts updated |
| PAY-018 | Record approved customer advance | Liability and cash accounts updated |

Payment recording in V1 shall not be interpreted as automated verification by a bank or payment gateway.

# 20. Sales Return Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| RET-001 | Return eligible sold product | Return recorded |
| RET-002 | Return partial sold quantity | Remaining returnable quantity updated |
| RET-003 | Return more than originally sold | Rejected |
| RET-004 | Return sellable product | Eligible stock restored under approved policy |
| RET-005 | Return damaged product | Product not added to sellable stock |
| RET-006 | Return expired product | Product remains unavailable for sale |
| RET-007 | Record customer credit | Credit recorded |
| RET-008 | Refund returned product | Refund recorded |
| RET-009 | Submit duplicate return | Duplicate prevented |
| RET-010 | Verify original batch allocation | Traceability preserved |
| RET-011 | Reverse eligible return | Compensating records created |
| RET-012 | Fail during return posting | Entire transaction rolled back |

# 21. Accounting and Financial Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| FIN-001 | Create balanced journal entry | Posting succeeds |
| FIN-002 | Create unbalanced journal entry | Posting rejected |
| FIN-003 | Post journal line with debit and credit together | Rejected |
| FIN-004 | Post journal line with negative amount | Rejected |
| FIN-005 | Complete sale | Revenue and COGS posted |
| FIN-006 | Receive purchase stock | Inventory and GRNI posted |
| FIN-007 | Record supplier invoice | Payable posted correctly |
| FIN-008 | Record customer payment | Receivable reduced |
| FIN-009 | Record operating expense | Expense recognized |
| FIN-010 | Record owner withdrawal | Not classified as operating expense |
| FIN-011 | Record inventory wastage | Inventory loss recognized |
| FIN-012 | Reverse posted journal | Compensating entry created |
| FIN-013 | Modify posted journal directly | Rejected |
| FIN-014 | Post same business event twice | Duplicate posting prevented |
| FIN-015 | Generate trial balance | Total debits equal total credits |
| FIN-016 | Generate profit and loss | Results reconcile with ledger |
| FIN-017 | Generate cash flow | Results reconcile with cash accounts |
| FIN-018 | Reconcile receivables | Customer balances match control account |
| FIN-019 | Reconcile payables | Supplier balances match control account |
| FIN-020 | Reconcile inventory | Inventory valuation matches control accounts |
| FIN-021 | Import opening balances | Balanced opening records created |
| FIN-022 | Reconcile goods received but not invoiced | GRNI matches unmatched receipts |
| FIN-023 | Fail during financial posting | No incomplete journal remains |
| FIN-024 | Post transaction with rounding differences | Approved rounding policy applied |

# 22. Financial Calculation Example

Scenario:

- Sell 5 products at ₹400 each.
- Total selling price: ₹2,000.
- Weighted average inventory cost: ₹150 per unit.
- Customer pays ₹1,200 immediately.
- Remaining amount is outstanding.

Expected:

- Revenue: ₹2,000.
- Cost of goods sold: ₹750.
- Gross profit: ₹1,250.
- Cash received: ₹1,200.
- Accounts receivable: ₹800.
- Inventory reduction: ₹750.

Expected journal lines:

| Account | Debit | Credit |
|---|---:|---:|
| Cash | 1200 | 0 |
| Accounts Receivable | 800 | 0 |
| Sales Revenue | 0 | 2000 |
| Cost of Goods Sold | 750 | 0 |
| Finished Goods Inventory | 0 | 750 |
| Total | 2750 | 2750 |

If an operating expense of ₹300 is subsequently recognized:

- Gross profit: ₹1,250.
- Operating expense: ₹300.
- Net profit: ₹950.

Revenue, cash received and profit shall remain distinct financial measures.

# 23. Transaction Atomicity Tests

Critical business operations shall follow all-or-nothing transaction behavior.

## TXN-001: Sale Failure

Simulate a failure after inventory deduction but before journal posting.

Expected:

- Inventory deduction rolled back.
- No completed invoice.
- No posted journal.
- No partial payment record.
- Existing reservation remains consistent.

## TXN-002: Goods Receipt Failure

Simulate failure after batch creation.

Expected:

- Batch creation rolled back.
- Inventory balance unchanged.
- Purchase order received quantity unchanged.
- No financial posting.

## TXN-003: Conversion Failure

Simulate failure after bulk and packaging deduction but before finished goods creation.

Expected:

- Bulk stock restored.
- Packaging stock restored.
- No finished goods created.
- No partial conversion posting.

## TXN-004: Payment Failure

Simulate failure after payment creation but before journal posting.

Expected:

- Payment creation rolled back.
- Outstanding balance unchanged.
- No incomplete journal entry.

## TXN-005: Return Failure

Simulate failure after stock restoration but before customer credit posting.

Expected:

- Stock restoration rolled back.
- Returnable quantity unchanged.
- No incomplete credit record.

# 24. Concurrency Testing

Concurrency tests shall use independent database sessions and synchronized competing requests.

## CONC-001: Last Available Product

Initial inventory: one eligible unit.

Two independent requests attempt to purchase the unit simultaneously.

Expected:

- Exactly one transaction succeeds.
- The competing transaction receives a stock conflict.
- Final physical quantity is zero.
- No negative stock exists.
- Only one completed sale is recorded.

## CONC-002: Simultaneous Reservations

Two orders attempt to reserve quantities exceeding total available stock.

Expected:

- Reservations never exceed eligible stock.

## CONC-003: Concurrent Goods Receipts

Two valid goods receipts are posted against the same inventory item.

Expected:

- Both valid receipts are reflected.
- No lost inventory update.
- Weighted average cost is calculated consistently.

## CONC-004: Concurrent Payment Allocation

Two requests attempt to allocate payments against the same outstanding invoice.

Expected:

- Invoice cannot become incorrectly overpaid.
- Allocations remain consistent.

## CONC-005: Concurrent Duplicate Checkout

Two requests submit the same checkout idempotency key simultaneously.

Expected:

- Only one business transaction is posted.

## CONC-006: Lock Ordering

Simulate competing transactions involving multiple inventory items.

Expected:

- Deterministic lock ordering is applied.
- Deadlocks are handled safely if they occur.
- Failed transactions do not leave partial records.

# 25. Idempotency Testing

| Test ID | Scenario | Expected Result |
|---|---|---|
| IDEM-001 | First valid request with unique key | Transaction created |
| IDEM-002 | Repeat same key and same payload | Existing result returned |
| IDEM-003 | Repeat same key with different payload | Idempotency conflict |
| IDEM-004 | Simultaneous requests with same key | Only one transaction posted |
| IDEM-005 | Retry after committed transaction and lost response | Existing transaction returned |
| IDEM-006 | Retry after rolled-back transaction | Valid retry allowed under approved policy |
| IDEM-007 | Reuse key under different operation or user | Scope rules enforced |
| IDEM-008 | Retry historical transaction after key expiration | Permanent posting safeguards prevent duplicate business event where identifiable |

The system shall distinguish temporary request idempotency from permanent business transaction uniqueness.

# 26. API Validation Tests

Test all applicable endpoints for:

- Missing mandatory fields.
- Invalid UUID.
- Invalid date.
- Invalid enumeration.
- Invalid decimal amount.
- Negative quantity.
- Unsupported measurement unit.
- Duplicate unique identifier.
- Unknown resource.
- Unauthorized request.
- Invalid state transition.
- Unsupported content type.
- Excessive upload size.
- Invalid pagination.
- Invalid filter parameters.
- Unexpected server failure.

Expected behavior:

- Appropriate HTTP status.
- Consistent error response structure.
- Human-readable error message.
- No unauthorized data disclosure.
- No unintended database changes.

# 27. Security Testing

## 27.1 Authentication Security

Verify:

- Password hashing.
- Secure session token generation.
- Session expiration.
- Session revocation.
- Login rate limiting.
- Generic authentication errors.
- Secure cookie configuration.

## 27.2 Authorization Security

Verify:

- Protected API endpoints.
- Owner-only operations.
- Authorized document access.
- Access restrictions for future role configurations.
- Prevention of unauthorized object access.

## 27.3 Input Security

Verify resistance to:

- SQL injection.
- Cross-site scripting.
- Cross-site request forgery.
- Invalid file uploads.
- Path traversal.
- Malformed requests.
- Mass assignment of protected fields.

## 27.4 Configuration Security

Verify:

- Production HTTPS.
- Appropriate CORS configuration.
- No exposed database credentials.
- No committed environment secrets.
- No sensitive stack traces.
- Restricted database permissions.
- Secure backup storage.

## 27.5 Dependency Security

- Scan Python dependencies.
- Scan JavaScript dependencies.
- Review identified vulnerabilities.
- Resolve unacceptable security risks before release.

Security scanners shall supplement manual security review rather than replace it.

# 28. Frontend Testing

## 28.1 Component Tests

Verify:

- Buttons.
- Form validation.
- Data tables.
- Status indicators.
- Currency formatting.
- Quantity formatting.
- Product cards.
- Cart controls.
- Payment forms.
- Confirmation dialogs.
- Error alerts.
- Loading indicators.
- Offline banners.

## 28.2 Interaction Tests

Verify:

- Search.
- Filtering.
- Sorting.
- Pagination.
- Form submission.
- Unsaved changes.
- Modal interactions.
- Keyboard navigation.
- Prevention of repeated submission.

## 28.3 Responsive Testing

Test representative desktop, tablet and mobile viewport sizes.

Verify:

- Navigation.
- Form readability.
- Table usability.
- POS checkout.
- Dashboard layouts.
- Receipt previews.
- Touch interactions.

# 29. Accessibility Testing

The application shall target WCAG 2.2 AA accessibility principles.

Verify:

- Colour contrast.
- Keyboard-only navigation.
- Visible focus indicators.
- Form labels.
- Screen reader announcements.
- Accessible dialogs.
- Meaningful button labels.
- Readable financial information.
- Status indicators not dependent solely on colour.
- Reduced motion support.
- Appropriate touch target sizes.

Automated accessibility checks shall be supplemented by manual testing.

# 30. Offline Testing

| Test ID | Scenario | Expected Result |
|---|---|---|
| OFF-001 | Synchronize approved product data | Snapshot stored |
| OFF-002 | Disconnect internet | Offline indicator displayed |
| OFF-003 | View cached products | Approved data available |
| OFF-004 | View cached inventory | Approved data available |
| OFF-005 | View cached recent sales | Limited approved information available |
| OFF-006 | Attempt offline checkout | Operation disabled |
| OFF-007 | Attempt offline payment posting | Operation disabled |
| OFF-008 | Attempt offline stock adjustment | Operation disabled |
| OFF-009 | Inspect synchronization timestamp | Last successful synchronization displayed |
| OFF-010 | Restore internet connection | Approved data refreshed |
| OFF-011 | Logout | Applicable offline data cleared |
| OFF-012 | Inspect offline storage | Unnecessary personal information absent |
| OFF-013 | Offline access exceeds approved retention period | Access restricted according to policy |

Offline writes and queued financial transactions shall not be supported in V1.

# 31. Reporting and Export Tests

| Test ID | Scenario | Expected Result |
|---|---|---|
| REP-001 | Generate daily sales report | Correct business date applied |
| REP-002 | Generate monthly revenue report | Correct transactions included |
| REP-003 | Generate inventory valuation report | Values reconcile with inventory records |
| REP-004 | Generate product profitability report | Revenue and COGS reconcile |
| REP-005 | Generate expiry report | Correct batch eligibility and dates |
| REP-006 | Generate customer outstanding report | Correct receivables |
| REP-007 | Generate supplier outstanding report | Correct payables |
| REP-008 | Export CSV | Correct records and headers |
| REP-009 | Export Excel | Correct records and numeric values |
| REP-010 | Export PDF | Correct totals and readable layout |
| REP-011 | Apply date range filter | Only applicable records included |
| REP-012 | Generate report with no records | Valid empty report |
| REP-013 | Export unauthorized report | Access rejected |
| REP-014 | Export user-entered spreadsheet formula-like text | Spreadsheet formula injection mitigated |
| REP-015 | Compare dashboard and detailed report | Values reconcile under equivalent filters |

# 32. Notification Testing

Verify:

- Low-stock notification creation.
- Raw material shortage notifications.
- Upcoming expiry notifications.
- Unknown required-expiry notifications.
- Pending customer payment notifications.
- Pending supplier payment notifications.
- Duplicate notification prevention.
- Read and unread states.
- Resolution status.
- Navigation to related records.

Reading a notification shall not automatically resolve the underlying business condition.

# 33. Performance Testing

## 33.1 Proposed Performance Targets

| Operation | Initial Target |
|---|---|
| Routine API request | Within 1 second under defined normal load |
| Product search | Within 1 second under defined normal load |
| Dashboard loading | Within 3 seconds under warm normal conditions |
| POS checkout | Within 3 seconds under defined normal conditions |
| Standard report generation | Within 10 seconds for agreed dataset |
| Large report export | Measured and optimized according to dataset |

Targets are provisional and shall be measured against documented infrastructure, network conditions, dataset sizes and concurrency levels.

Cold starts and external network latency shall be measured separately.

## 33.2 Proposed Test Dataset

- 100 products.
- 300 product variants.
- 100 inventory materials and packaging items.
- 50 suppliers.
- 2,000 customers.
- 10,000 sales orders.
- 50,000 stock movements.

These synthetic dataset sizes are proposed growth-oriented testing scenarios rather than current business volumes.

## 33.3 Load Testing

Test:

- Concurrent API reads.
- Product searches.
- Dashboard requests.
- Sales checkout.
- Report generation.
- Database connection usage.

Load testing shall use an authorized environment with appropriate service limits.

# 34. Database and Migration Testing

Verify:

- UUID generation.
- Foreign key constraints.
- Unique constraints.
- Check constraints.
- Decimal precision.
- Required indexes.
- Transaction isolation.
- Database connection handling.
- Migration upgrade.
- Supported migration downgrade.
- Data preservation during migrations.
- Migration from previous release.
- Fresh database initialization.

Destructive migrations shall require an approved backup and recovery plan.

Database-specific behavior shall not be validated exclusively through SQLite.

# 35. Import and Data Migration Testing

Verify:

- Valid spreadsheet imports.
- Invalid spreadsheet format.
- Missing required columns.
- Duplicate records.
- Invalid measurement units.
- Invalid prices.
- Invalid quantities.
- Unknown expiry information.
- Opening stock import.
- Opening financial balances.
- Import preview.
- Import validation errors.
- Duplicate import prevention.
- Failed import recovery.
- Post-import reconciliation.

Historical data shall not be invented to satisfy missing records.

# 36. Backup and Recovery Testing

## 36.1 Backup Verification

Verify:

- Backup creation.
- Backup completeness.
- Backup integrity.
- Secure storage.
- Access restrictions.
- Retention policy.
- Backup failure notifications.

## 36.2 Restoration Test

1. Create representative business records.
2. Generate database backup.
3. Restore into an isolated database.
4. Verify table structure.
5. Verify record counts.
6. Verify inventory balances.
7. Verify customer and supplier outstanding balances.
8. Verify accounting entries.
9. Verify application connectivity.
10. Verify associated private documents and attachments.
11. Record restoration duration and recovery results.

## 36.3 Proposed Recovery Targets

- Recovery Point Objective: 24 hours.
- Recovery Time Objective: 4 hours.

These are provisional maximum recovery targets and shall be reviewed against actual business risk and available backup infrastructure.

A successful backup operation shall not be considered sufficient until restoration has been tested.

# 37. Receipt Testing

Verify:

- Business branding.
- Receipt number.
- Transaction date.
- Product descriptions.
- Quantity.
- Unit price.
- Discounts.
- Shipping charges.
- Final amount.
- Payment details.
- Outstanding amount.
- A4 rendering.
- Thermal rendering.
- PDF downloading.
- Printer compatibility.
- Manual sharing.

Receipt amounts shall match immutable posted invoice records.

V1 receipts shall follow the approved non-GST receipt format.

# 38. End-to-End Business Scenarios

## E2E-001: Complete Procurement Cycle

1. Create supplier.
2. Create purchase order.
3. Receive partial delivery.
4. Receive remaining delivery.
5. Record supplier invoice.
6. Match invoice against receipts.
7. Record partial payment.
8. Record final payment.
9. Verify supplier statement.
10. Reconcile inventory and accounting.

## E2E-002: Complete Retail Sale

1. Login.
2. Search product.
3. Select product variant.
4. Add quantity.
5. Select anonymous walk-in.
6. Record full payment.
7. Complete sale.
8. Generate receipt.
9. Verify stock deduction.
10. Verify revenue and COGS.

## E2E-003: Customer Credit Sale

1. Create customer.
2. Create sales order.
3. Confirm order.
4. Reserve stock.
5. Record partial payment.
6. Complete order.
7. Verify outstanding balance.
8. Record remaining payment.
9. Verify customer statement.

## E2E-004: Manual Stock Conversion

1. Receive bulk product.
2. Receive packaging materials.
3. Create conversion draft.
4. Enter actual input quantities.
5. Enter output quantity.
6. Record wastage where applicable.
7. Post conversion.
8. Verify finished goods batch.
9. Verify inventory valuation.
10. Verify batch traceability.

## E2E-005: Sales Return

1. Complete sale.
2. Locate original invoice.
3. Create return.
4. Record product condition.
5. Post return.
6. Record credit or refund.
7. Verify stock eligibility.
8. Verify accounting records.

## E2E-006: Business Financial Review

1. Record purchases.
2. Complete sales.
3. Record payments.
4. Record operating expenses.
5. Record owner drawing.
6. Generate profit and loss.
7. Generate cash flow.
8. Generate trial balance.
9. Reconcile all relevant control accounts.

# 39. Test Directory Structure

Proposed backend structure:

```text
backend/
├── app/
├── tests/
│   ├── conftest.py
│   ├── fixtures/
│   ├── unit/
│   │   ├── test_costing.py
│   │   ├── test_fifo.py
│   │   ├── test_units.py
│   │   ├── test_pricing.py
│   │   └── test_accounting.py
│   ├── integration/
│   │   ├── test_inventory.py
│   │   ├── test_procurement.py
│   │   ├── test_sales.py
│   │   └── test_payments.py
│   ├── api/
│   ├── concurrency/
│   ├── security/
│   └── migrations/
└── pyproject.toml
```

Proposed frontend structure:

```text
frontend/
├── src/
├── tests/
│   ├── unit/
│   ├── components/
│   ├── integration/
│   └── e2e/
├── playwright.config.ts
└── package.json
```

Directory structures may be refined during implementation.

# 40. Continuous Integration Testing

GitHub Actions shall execute applicable automated checks.

Proposed pipeline:

```mermaid
flowchart TD
    A[Git Push or Pull Request] --> B[Install Dependencies]
    B --> C[Lint and Type Checks]
    C --> D[Unit Tests]
    D --> E[PostgreSQL Integration Tests]
    E --> F[Frontend Build]
    F --> G[Applicable E2E Tests]
    G --> H{All Required Checks Pass?}
    H -->|Yes| I[Eligible for Merge]
    H -->|No| J[Investigate and Fix]
```

Production deployment shall require separate release approval.

Production secrets shall not be exposed to ordinary pull request workflows.

# 41. Test Coverage Targets

Proposed initial targets:

- Backend overall line coverage: at least 80%.
- Critical inventory and accounting services: at least 90% line coverage.
- Critical business rules: explicit positive and negative test cases.
- Critical transaction workflows: integration and rollback tests.
- Critical user journeys: end-to-end tests.

Coverage percentages shall not replace meaningful assertions, boundary testing, concurrency testing or business reconciliation.

# 42. Defect Management

## Severity Levels

| Severity | Description |
|---|---|
| Critical | Data loss, unauthorized access, incorrect financial posting or inventory corruption |
| High | Major business workflow unavailable or materially incorrect |
| Medium | Functionality impaired with a reasonable workaround |
| Low | Minor visual, documentation or usability issue |

Each defect shall include:

- Defect identifier.
- Title.
- Environment.
- Reproduction steps.
- Expected result.
- Actual result.
- Severity.
- Supporting evidence.
- Assigned status.
- Resolution.
- Regression test reference where applicable.

Sensitive business information shall not be included in public issue reports.

# 43. Requirements Traceability

Test cases shall be mapped to relevant requirements in the Software Requirements Specification.

Example:

| Requirement | Related Tests |
|---|---|
| FR-INV-012: FIFO allocation | STK-005, STK-006, COST-007 |
| FR-INV-013: Weighted average costing | COST-001 to COST-008 |
| FR-INV-016 and 017: Expiry controls | BAT-003 to BAT-014 |
| FR-SALE-011: Stock reservation | RES-001 to RES-012 |
| FR-SALE-012: Stock deduction | SALE-014, RES-004 |
| FR-SALE-013: Reservation release | SALE-015, RES-005 |
| FR-SALE-025: Idempotency | IDEM-001 to IDEM-008 |
| FR-FIN-001: Double-entry ledger | FIN-001 to FIN-024 |
| AC-027: Concurrent operations | CONC-001 to CONC-006 |
| AC-028: Financial reconciliation | FIN-015 to FIN-022 |

The complete traceability matrix shall be maintained as tests are implemented.

# 44. User Acceptance Testing

The business owner shall independently perform representative daily operations.

Acceptance scenarios:

- Login.
- Add product.
- Create product variant.
- Receive purchased stock.
- Verify batch expiry.
- Complete walk-in sale.
- Complete customer credit sale.
- Record customer payment.
- Record supplier payment.
- Record expense.
- Perform stock conversion.
- Record return.
- Print receipt.
- Review dashboard.
- Generate reports.
- Review outstanding balances.

Feedback shall be recorded and critical usability issues resolved.

# 45. Release Acceptance Criteria

V1.0 shall be eligible for production release when:

- All mandatory functional requirements are verified.
- All critical automated tests pass.
- No unresolved critical or high-severity defects remain.
- Inventory quantities reconcile.
- Inventory valuation reconciles with accounting.
- All posted journal entries balance.
- Customer and supplier balances reconcile.
- Duplicate transaction prevention is verified.
- Concurrency tests pass.
- Transaction rollback tests pass.
- Authentication and authorization tests pass.
- No unacceptable security vulnerabilities remain.
- Backup restoration succeeds.
- Receipt compatibility is verified.
- Offline access remains read-only.
- Production deployment smoke tests pass.
- Business owner acceptance is obtained.
- Applicable operational and regulatory requirements are reviewed.

# 46. Pending Testing Decisions

- Final coverage thresholds.
- Exact test database infrastructure.
- Staging environment availability.
- Performance test concurrency levels.
- Final financial rounding policy.
- Expiry date boundary policy.
- Customer-specific pricing precedence.
- Payment allocation reversal rules.
- Sample and giveaway policy.
- Partial batch damage representation.
- Backup frequency and retention.
- Offline data retention.
- Printer hardware specifications.

Tests dependent on unresolved policies shall be finalized before the corresponding features are accepted.

---

End of Testing Strategy.New-Item -Path "docs/11_Decision_Log.md" -ItemType File