> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Authentication

> Create and manage API keys to authenticate your requests to the Magic Hour API.

## Overview

Magic Hour uses API keys to authenticate requests. Your API keys carry many privileges, so be sure to keep them secure! Do not share your secret API keys in publicly accessible areas such as GitHub, client-side code, and so forth.

All API requests must be authenticated by including your API key in the `Authorization` header:

```bash theme={null}
Authorization: Bearer your_api_key_here
```

## Creating Your First API Key

**1. Sign in to Magic Hour**

Visit [magichour.ai](https://magichour.ai/sign-up?utm_source=docs\&utm_medium=referral\&utm_campaign=authentication) and sign in to your account. If you don't have an account yet, you can create one for free.

![Sign in page](https://mintcdn.com/magichour/jj1tYAcivRE8aZA_/get-started/images/sign-in-to-magic-hour.jpg?fit=max\&auto=format\&n=jj1tYAcivRE8aZA_\&q=85\&s=3704d89dd82ddf3caf3d1eb5c559b237)

**2. Navigate to Developer Hub**

Once signed in, go directly to the [API Keys section of the Developer Hub](https://magichour.ai/developer?tab=api-keys\&ref=docs-authentication\&utm_source=docs\&utm_medium=referral\&utm_campaign=authentication).

![Developer Hub with API Keys](https://mintcdn.com/magichour/jj1tYAcivRE8aZA_/get-started/images/navigate-to-developer-hub.jpg?fit=max\&auto=format\&n=jj1tYAcivRE8aZA_\&q=85\&s=6c57bb8db62ebdd324c32e4752aea5f4)

**3. Create New API Key**

Click the **"Create API Key"** button to generate a new key.

![Create API Key button](https://mintcdn.com/magichour/jj1tYAcivRE8aZA_/get-started/images/create-new-api-key.jpg?fit=max\&auto=format\&n=jj1tYAcivRE8aZA_\&q=85\&s=eb4243d87433148524a35f864cd67600)

**4. Configure Your API Key**

Give your API key a descriptive name to help you identify its purpose later:

* **Name**: Choose a clear name (e.g., "Production App", "Development Testing", "Mobile App")

  ![API Key configuration](https://mintcdn.com/magichour/jj1tYAcivRE8aZA_/get-started/images/configure-your-api-key.jpg?fit=max\&auto=format\&n=jj1tYAcivRE8aZA_\&q=85\&s=42c65e5410b7a5289fa18a6de9753860)

Click **"Create Key"** to generate your new API key.

**5. Copy and Store Your API Key**

**Important**: Your API key will only be shown once. Copy it immediately and store it securely.

![API Key created](https://mintcdn.com/magichour/jj1tYAcivRE8aZA_/get-started/images/copy-and-store-api-key.jpg?fit=max\&auto=format\&n=jj1tYAcivRE8aZA_\&q=85\&s=8680e299f848c4ede67cc6184a15d3f4)

> [!WARNING]
>
> **Save your API key now!** You won't be able to see the full key again after closing this dialog. If you lose it, you'll need to create a new one.

## Managing Your API Keys

### Viewing API Keys

In the Developer Hub, you can see all your API keys with:

* **Name**: The descriptive name you gave the key
* **Last 4 Characters**: The last 4 characters of the key
* **Created**: When the key was created

![API Keys list](https://mintcdn.com/magichour/jj1tYAcivRE8aZA_/get-started/images/managing-your-api-keys.jpg?fit=max\&auto=format\&n=jj1tYAcivRE8aZA_\&q=85\&s=adc387d0090d0d9d2f523a17e3ba53be)

### Revoking API Keys

To revoke an API key:

1. Find the key in your API Keys list
2. Click the **Delete (Trash Icon)** button next to the key
3. Click "Delete key" to confirm the revocation

![Revoke API Key](https://mintcdn.com/magichour/jj1tYAcivRE8aZA_/get-started/images/revoking-api-keys.jpg?fit=max\&auto=format\&n=jj1tYAcivRE8aZA_\&q=85\&s=1188aa2945e5de10e26474c0ecdec50c)

> [!WARNING]
>
> **Immediate Effect**: Revoked keys stop working immediately. Any applications using the revoked
> key will start receiving authentication errors.

### Rotating API Keys

For security best practices, regularly rotate your API keys:

1. **Create a new API key** with the same permissions
2. **Update your applications** to use the new key
3. **Test thoroughly** to ensure everything works
4. **Revoke the old key** once you're confident the new key is working

## Using API Keys

Set `MAGIC_HOUR_API_KEY` in your environment as shown below. The cURL example calls
[Get account details](https://docs.magichour.ai/api-reference/account/get-account-details.md) so you can verify the key without
spending credits. A successful response includes your `tier` and available `credits`. Keep the
account response private.

### In Code

```python Python SDK theme={null}
from magic_hour import Client

import os

client = Client(token=os.environ["MAGIC_HOUR_API_KEY"])
```

```javascript Node.js SDK theme={null}
import { Client } from "magic-hour";

const token = process.env.MAGIC_HOUR_API_KEY;
if (!token) throw new Error("Set MAGIC_HOUR_API_KEY first.");

const client = new Client({ token });
```

```bash cURL theme={null}
curl -fsS "https://api.magichour.ai/v1/account" \
  -H "Authorization: Bearer ${MAGIC_HOUR_API_KEY:?Set MAGIC_HOUR_API_KEY first.}"
```

### Environment Variables

Store your API key as an environment variable for security:

```bash .env file theme={null}
MAGIC_HOUR_API_KEY=your_api_key_here
```

```bash Shell Export theme={null}
export MAGIC_HOUR_API_KEY=your_api_key_here
```

```bash Windows theme={null}
set MAGIC_HOUR_API_KEY=your_api_key_here
```

## Security Best Practices

### ✅ Do

* **Store keys securely** in environment variables or secure key management systems
* **Use different keys** for different environments (development, staging, production)
* **Rotate keys regularly** (every 90 days recommended)
* **Revoke unused keys** immediately
* **Monitor key usage** in the Developer Hub
* **Implement proper error handling** for authentication failures

### ❌ Don't

* **Never commit keys** to version control (Git, SVN, etc.)
* **Don't expose keys** in client-side code (JavaScript, mobile apps)
* **Don't share keys** via email, chat, or other insecure channels
* **Don't use production keys** in development environments
* **Don't ignore security warnings** about exposed keys

### Key Storage Solutions

**For Development:**

* Environment variables (`.env` files)
* Local configuration files (excluded from version control)

**For Production:**

* AWS Secrets Manager
* Azure Key Vault
* Google Secret Manager
* HashiCorp Vault
* Kubernetes Secrets

## Authentication Errors

Common authentication errors and how to resolve them:

### `401 Unauthorized`

**Cause**: Invalid or missing API key
**Solutions**:

* Check that your API key is correct
* Ensure the `Authorization` header is properly formatted
* Verify the key hasn't been revoked

## Monitoring Usage

Check your account's credit balance with
[`GET /v1/account`](https://docs.magichour.ai/api-reference/account/get-account-details). The balance covers all API keys on
the account, so compare it against the requests you expect to have sent.

This helps you:

* Detect unusual activity that might indicate a compromised key
* Plan for capacity and billing

## Next Steps

> [card] [Quick Start Guide](https://docs.magichour.ai/get-started/quick-start.md)
>
> Make your first API call with your new API key

> [card] [Google Colab Cookbook](https://colab.research.google.com/drive/1NTHL_lr_s-qBJ-mSecSXPzRLi9_V5JiU?usp=sharing)
>
> Try the Magic Hour APIs with ready-to-run sample code. Just add your API key.

> [card] [SDKs](https://docs.magichour.ai/integration/adding-api-to-your-app.md)
>
> Use official SDKs for easier integration

> [card] [Pricing](https://docs.magichour.ai/billing/overview.md)
>
> Understand how API usage affects billing

> [card] [Webhooks](https://docs.magichour.ai/integration/webhook/overview.md)
>
> Set up webhooks for real-time notifications

## Need Help?

If you're having trouble with authentication:

* Check our [troubleshooting guide](https://docs.magichour.ai/get-started/quick-start.md#troubleshooting)
* Contact support at [support@magichour.ai](mailto:support@magichour.ai)
* Join our community on [Discord](https://discord.gg/JX5rgsZaJp)

> [!NOTE]
>
> **Security Concern?** If you believe your API key has been compromised, revoke it immediately in
> the Developer Hub and create a new one.


This documentation is built and hosted on [Mintlify](https://mintlify.com), a developer documentation platform.