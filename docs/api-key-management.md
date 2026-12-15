# API key management

Create, view, rotate and revoke the User-level API keys your tests use.

[← Back to README](../README.md)

An **API key** is the credential for CI, scheduled runs and anything long-running (see [Get the credentials](credentials.md#get-the-credentials)). For quick trials you can use the temporary **portal token** from Appium Testing > Quick Start instead.

## Open the API keys page

1. Sign in to https://config.mozark.ai.
2. In the left menu, click **Integrations**. The **API keys** tab opens.

The table lists your keys with their **Name**, **Level**, **Created** date, **Valid until** date and **Status**. A sixth column, **Key ID**, can be turned on from the columns button next to **Filters**. Search by key ID, name or status, or use **Filters** to show keys by **Status** (Active, Disabled) or by when they were created (Last 7 days, Last 30 days).

<img src="images/api-keys-list.png" alt="The API Keys page" width="800">

## Create a key

1. Click **Generate API key**.
2. Fill in the three required fields:
   - **Key Level**: choose **User**. The dialog then shows the email of the account the key is created for: that email is the username you send with the key. The hub accepts User-level keys only.
   - **API key name**: a name that tells you where the key is used, for example `CI pipeline key`.
   - **Expiry date**: the last day the key is valid. It defaults to one year from today; click the date to choose another. Only today or a later date can be chosen.
3. Click **Generate API key**.
4. Copy the key when the portal shows it and store it straight away in your CI's secret store or in `.env` (see [Values](credentials.md#values)).

<img src="images/api-keys-generate-dialog-user.png" alt="The Generate API key dialog, User level" width="449">

## View keys

The **API keys** tab shows each key's name, level, dates and status. The key value itself is not listed, so store it in a secret store when it is created.

## Rotate a key

The portal has no rotate button. To replace a key:

1. Generate a new key (see [Create a key](#create-a-key)).
2. Put the new key into your CI secret store or `.env`, and check that a run passes with it.
3. Revoke the old key (see below).

Do this before the old key's **Valid until** date, so your runs continue without interruption.

## Revoke a key

1. On the **API keys** tab, find the key.
2. Click **Revoke** in its row.

Revoke a key at once if it may have leaked, and generate a new one.

## When a key expires

Each key is valid until the date in its **Valid until** column. After that, generate a new key. A request with a key that is wrong, revoked or expired returns **401** (see [Errors and what to do](errors-and-troubleshooting.md#errors-and-what-to-do)).

## Keep the key secret

- Treat an API key like a password. Anyone who has it can use your organization's devices until it expires or is revoked.
- Store it in a secret store or in `.env`, and keep it out of source code, shared documents and chat messages.
- Keep it out of logs and out of support requests.
- Give each pipeline or tool its own key, with a name that says where it is used, so you can revoke one without stopping the others.

---

[← Back to README](../README.md)
