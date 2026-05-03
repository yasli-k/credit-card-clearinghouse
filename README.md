# Credit Card Clearinghouse API

A serverless credit card transaction processing system built on AWS, developed as a capstone project for SE3100 at Utah Tech University.

## Architecture

```
Merchant / POS Terminal
        │
        ▼
  AWS API Gateway  ──►  AWS Lambda (Python)  ──►  DynamoDB (Transaction Log)
                               │
               ┌───────┬───────┼───────┬────────┐
               ▼       ▼       ▼       ▼        ▼
           Jeff's  Topher's  Wild   Calibear  Joseph's
            Bank    Bank     West    Bank      Bank
                             Bank
```

The system acts as a **clearinghouse** — a middleware layer that abstracts the complexity of multiple bank APIs away from merchants. Merchants send one standardized payload and the Lambda handles routing, validation, and logging automatically.

## Features

- Routes transactions to **6 different bank APIs** based on the `bank` field
- Validates merchant credentials against a **DynamoDB Merchants table** before any bank call
- Logs every transaction to a **DynamoDB Transaction table** for full audit trail
- Handles bank timeouts, unsupported banks, invalid card data, and bad credentials
- Returns **6 standardized response strings** regardless of which bank was called
- Fully serverless — scales automatically with zero infrastructure management

## Standardized Response Codes

| Response | Meaning |
|----------|---------|
| `Approved.` | Transaction accepted by the bank |
| `Declined - Insufficient Funds.` | Card balance too low |
| `Declined - Invalid Merchant Credentials.` | Merchant not authorized |
| `Declined - Invalid Bank or Card Information.` | Bad/missing card data |
| `Error - Bank Not Available.` | Bank API timed out or crashed |
| `Error - Bank Not Supported.` | Unknown bank name in request |

## Tech Stack

- **AWS Lambda** — serverless compute (Python 3.x)
- **AWS API Gateway** — public HTTP endpoint
- **AWS DynamoDB** — NoSQL for merchants and transaction logs
- **GitHub Actions** — CI/CD pipeline, auto-deploys on push to `main`
- **Python** — `boto3`, `urllib3`, `uuid`, `json`

## Request Payload

```json
{
  "bank": "Jeffs Bank",
  "merchant_name": "Contact Climbing",
  "merchant_token": "BqzXGsPJ",
  "card_holder": "Jane Smith",
  "cc_number": "4539976741512043",
  "card_type": "debit",
  "cvv": "123",
  "amount": "14.99",
  "card_zip": "84790",
  "exp_date": "06/29",
  "timestamp": "05:02:2026 22:00:00"
}
```

## Supported Banks

| Bank | Auth Method |
|------|------------|
| Jeff's Bank | CCH name + token in body |
| Topher's Bank | CCH name + token in body |
| Wild West Bank | CCH name + token in body |
| Calibear Bank | API key in request header |
| Joseph's Bank | CCH name + token in body |
| Corbin's Bank | Username + password in headers |

## DynamoDB Schema

**Merchants table** — partition key: `Name`, sort key: `Token`

**Transaction table** — partition key: `TransactionId`
Stores: merchant, bank, last 4 digits of card, amount, timestamp, status

## Live Stats (May 2026)

- 500+ transactions processed across 6 banks
- Most active bank: Jeff's Bank (259 transactions, 51.8%)
- Most active merchant: Contact Climbing (220 transactions)
- Average transaction amount: $6,010.87

## Author

**Yasli Kanimba**
