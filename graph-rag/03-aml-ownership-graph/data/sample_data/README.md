# Sample Data

This directory contains JSON knowledge graph data files.
The main.py builds a sample graph automatically on first run.
To add your own data, create a file matching this format:

```json
{
  "entities": [
    {"name": "Entity Name", "type": "EntityType", "attribute": "value"}
  ],
  "relationships": [
    {"source": "Entity A", "target": "Entity B", "type": "RELATIONSHIP_TYPE", "detail": "optional"}
  ]
}
```

Supported entity types for financial institutions:
Bank, Company, Person, Account, Regulation, ICTProvider,
Instrument, Issuer, Fund, Collateral, Borrower, Loan, Jurisdiction

Common relationship types:
OWNS, CONTROLS, HAS_EXPOSURE, REGULATED_BY, CONNECTED_TO,
PROVIDES_SERVICE_TO, IS_SUBSIDIARY_OF, TRANSACTS_WITH,
SECURED_BY, ISSUED_BY, TRADED_ON, SANCTIONED, IS_PEP
