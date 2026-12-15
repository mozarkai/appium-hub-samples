# Workspace and devices

How the portal organizes your work (Organization › App › Project) and which devices you can use (public and private).

[← Back to README](../README.md)

## Organization › App › Project

- **Organization**: your company's space. Users and their roles are managed in it (Admin Portal > **Users**).
- **App**: is part of one organization. Admin Portal > **Apps** shows each app's organization and number of projects.
- **Project**: is part of one app. Admin Portal > **Projects** shows each project's app and organization. Your Appium sessions run in a project: the hub URL on Appium Testing > Quick Start ends with `?projectId=`.
- **Pick where you work:** the header at the top right shows `Organization › App › Project`. To change it, click your name at the top right and choose from the **Organization**, **App** and **Project** lists.

<img src="images/workspace-header-selector.png" alt="The header shows Organization › App › Project; the profile menu changes it" width="800">

**IDs for the hub** (all three go in `mozark:options`; `orgId` and `projectId` are required, `appId` is optional). If the Organizations, Apps or Projects pages are not visible, ask your organization admin.

| ID | Why | Where to copy it |
|---|---|---|
| `orgId` | Required on every request. Limits the request to the devices your credential may use in your organization. | Admin Portal > Organizations > **Copy org id** |
| `projectId` | Required with `orgId` at session start; device access is checked for that project, and the session runs in it. | Admin Portal > Projects > **Copy project id**, or the Quick Start hub URL |
| `appId` | Names the app you are testing. Optional for the hub: leave it out, or send a real ID. A blank value is refused. The samples send it. | Admin Portal > Apps > **Copy app id** |

## Public and private devices

The hub returns only devices you may use in your `orgId`, each marked `pool: "public"` or `pool: "private"`.

- **Public:** devices in the global pool Mozark manages. The portal describes it as "Globally accessible — available to all users".
- **Private:** devices dedicated to your organization, or to one of its projects. Each runs one session at a time, with no parallel limit across them ([Parallel sessions](session-limits.md#parallel-sessions)).
- **Auto-select** picks a free device from both pools.
- **Private only:** call `POST /devices/free`, keep the rows with `pool: "private"`, and send their device IDs in `mozark:options.device.deviceIds` (see [Device selection](device-selection.md)).
- In the portal, Appium Testing > Quick Start > **Select Device** has **Public Devices** and **Private Devices** tabs; the private tab shows "No private devices available." when there are none.

---

[← Back to README](../README.md)
