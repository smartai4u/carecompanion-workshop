# Security

This is training material, not a production system.

- All patients, staff and documents are synthetic. Never add real patient data.
- No API keys: authentication uses Microsoft Entra ID, and local key auth is disabled in the Bicep.
- `.env` is ignored by Git. It holds endpoints and an Application Insights connection string.

## Before any production use
This sample does **not** include user sign-in, per-patient authorisation, audit logging of record
access, private networking, or a clinical safety review. Healthcare workloads also need a legal
and compliance assessment (for example HIPAA or GDPR).

## Reporting a problem
Open a GitHub issue without including secrets or personal data.
