# DBDesign.md - Simulated Credit Card Processor Database Design

**Project:** Simulated Credit Card Transaction Hub  
**Developer:** Yasli Kanimba Murenzi  
**Date:** February 15, 2026  
**Location:** Saint George, Utah

## Data Organization

This design uses **Amazon DynamoDB** (NoSQL, serverless) for fast, low-latency reads/writes in a Lambda-based API. It supports the simulation needs: quick merchant authentication, bank routing, fake account checks, and transaction logging.

Key data types needed:

- Merchants (authentication & basic info)
- Banks (simulated, with prefix mapping to be added later)
- Customer credit card accounts (fake data from grad students future table)
- Transactions (audit log)

### 1. Merchants Table

**Purpose:** Store approved merchants with their authentication tokens. The API checks this table on every incoming request to verify the merchant is legitimate.

- **Table name:** Merchants (exact match for import)
- **Partition Key:** Name (String) – Merchant name (e.g., "Walmart", "Cafe Rio")
- **Sort Key:** Token (String) – Unique auth token (e.g., "260fZojB")
- **Other Attributes (imported as String by default):**
  - (None additional in CSV – can add later via console or code: e.g., createdAt, status, merchantBankAccountId)

**Rationale for keys:**

- Partition Key = Name: Matches the CSV header exactly for import. Names are unique in the provided data, allowing fast lookup by merchant name if needed. In a real system, we'd use a generated merchantId, but here we follow the CSV and import instructions.
- Sort Key = Token: Enables composite primary key. Since each merchant has one token, this prevents duplicates and supports queries like "get merchant by name AND token" for secure auth checks (e.g., Query operation).
- Why not merchantId? The provided CSV uses Name/Token – import requires matching headers/case. This design fits the assignment data perfectly and avoids import failures.
- Access patterns: API can Query with Name + Token equality for validation (fast, single-item result). Scan for full list if needed (rare).

**Import notes:** Followed instructor steps – created S3 bucket 'db-import-yasli', uploaded merchants.csv, used 'Imports from S3' in DynamoDB console, set table 'Merchants', Partition Key 'Name', Sort Key 'Token'. Import succeeded (after fixing case sensitivity on first try). Added ~50 sample merchants from the CSV.

### 2. Banks Table (Planned – not yet imported)

**Purpose:** Map card prefixes to simulated banks (data from grad students coming soon).

- **Table name:** Banks
- **Partition Key:** bankId (String) – e.g., "CHRISTIE"
- **Sort Key:** none
- **Attributes:** bankName, prefixStart (e.g., "4"), apiEndpoint (simulated Lambda), etc.

**Rationale:** Short unique bankId prevents spelling errors. Prefix mapping done in code for quick routing.

### 3. CustomerAccounts Table (Planned – fake cards from grad students)

**Purpose:** Simulate customer cards for balance checks/CVV/expiry validation.

- **Table name:** CustomerAccounts
- **Partition Key:** cardNumber (String)
- **Sort Key:** none
- **Attributes:** cardholderName, expiryDate, cvv, balance (Number), bankId

**Rationale:** cardNumber unique → ideal partition key. Stored as String (PCI sim note below).

### 4. Transactions Table (Planned)

**Purpose:** Log every transaction for auditing/debugging.

- **Table name:** Transactions
- **Partition Key:** merchantName (String) – links to Merchants table
- **Sort Key:** transactionId (String) – UUID or timestamp+random
- **Attributes:** timestamp, maskedCardNumber, amount, status, reason, bankId, confirmationCode

**Rationale:** Partition by merchantName → efficient per-merchant history queries. Sort key enables time-ordered logs.

## Design Choices & Considerations

- **Credit card numbers:** Stored as String (preserves format, no math/overflow issues).
- **Bank identification:** Use fixed bankId codes (not names) to avoid typos/misspellings. Validate in API code.
- **Error reduction:** API will reject unknown merchant Names or mismatched Tokens. Fix bad data via code validation, not DB.
- **PCI compliance note:** This is a 100% simulation project, no real credit card numbers, CVV, or financial data are used/stored. In a real system, full PAN/CVV would never be stored (tokenization required). Here, fake data only for educational purposes.
- **Why this key structure for Merchants?** Matches CSV exactly for easy S3 import. Supports auth check (Query by Name + Token). Low write traffic → no hot partition risk. If scale grows, add GSI on Token for token-only lookups.
- **General best practices followed:** Identified access patterns (auth check, transaction log per merchant), even distribution (unique names/tokens), kept related data efficient.

## AWS Hands-On Experience

- Created S3 bucket and uploaded merchants.csv.
- Used DynamoDB "Imports from S3" → new table 'Merchants' with Partition Key 'Name' (String), Sort Key 'Token' (String).
- Import completed successfully; viewed items in console (Scan/Query tested).
- Poked around: Explored items, queried by Name+Token, checked metrics.
- Plan to add other tables manually or via import when data arrives.

This design is practical, import-friendly, and ready for the Lambda API to authenticate merchants quickly.
