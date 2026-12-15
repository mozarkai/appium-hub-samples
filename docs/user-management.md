# User management

Invite people to your organization, change their role or remove them, in the Admin Portal.

[← Back to README](../README.md)

Users and API keys are managed in the **Admin Portal**: https://config.mozark.ai. The steps below are for an Org.Admin account.

## Open the Users page

1. Sign in to https://config.mozark.ai.
2. In the left menu under **Administration**, click **Users**.

The table lists everyone in your organization, with their **Name**, **Email**, **Role** and **Invitation** status. Use the search box to find a user by name or email. **Filters** narrows the list by **Role Assignment** (Assigned, Not assigned) and **Project Scope** (Has project, Org-level only).

<img src="images/users-list-actions.png" alt="The Users page with the actions menu open" width="800">

## Roles

The portal offers six roles:

| Role | Level |
|---|---|
| `Org.Admin` | Organization |
| `Org.User` | Organization |
| `Org.Viewer` | Organization |
| `project.admin` | Project |
| `project.user` | Project |
| `project.viewer` | Project |

If these pages or API key creation are not visible, ask your organization admin.

If you are not sure which role a colleague needs, ask Mozark support before you invite them.

## Invite users

1. On the **Users** page, click **Invite user**.
2. In **Emails**, enter one or more email addresses. To invite several people at once, separate the addresses with commas.
3. Under **Role**, choose the role they will get. **Org.Viewer** is selected by default.
4. Click **Invite users**. Click **Cancel** to close the dialog without inviting anyone.

Everyone in one invitation gets the same role. To give people different roles, send one invitation per role.

<img src="images/users-invite-dialog.png" alt="The Invite user dialog" width="513">

## Change a user's role

1. On the **Users** page, find the user and click the **⋮** button in the **Actions** column.
2. Click **Manage role**.
3. Choose the new role and click **Save**.

Your own role is changed by another admin: your own row has no actions button.

<img src="images/users-manage-role.png" alt="The Manage role dialog" width="513">

## Remove a user

1. On the **Users** page, click the **⋮** button in the user's row.
2. Click **Delete user**.

---

[← Back to README](../README.md)
