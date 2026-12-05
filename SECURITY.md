# Security

Do not report security vulnerabilities through public GitHub issues.

Contact [Supermetrics support](https://docs.supermetrics.com/) or email dev-rnd@supermetrics.com and identify the report as a security issue. Include the affected client or endpoint, reproduction steps, and potential impact. Avoid including credentials, access tokens, or customer data.

## Certifications and data handling

Supermetrics is ISO 27001 certified, completes a SOC 2 Type II audit every year, and is GDPR and CCPA compliant. Audit reports are available under NDA through Supermetrics support.

- Users sign in with OAuth 2.0. Data source credentials stay with Supermetrics and are never sent to the MCP client or the model.
- Data is encrypted in transit with TLS 1.2 or higher.
- Campaign write access is off until a user turns it on for an ad account in the Supermetrics Hub. New campaigns are created paused.
- Supermetrics does not use customer data to train public models.

See the [Supermetrics security overview](https://supermetrics.com/security) for details.

For information about Supermetrics' security and data-handling practices, see the [Supermetrics privacy policy](https://supermetrics.com/privacy-policy) and [terms of service](https://supermetrics.com/terms-of-service).
