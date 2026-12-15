# App upload and file management

Upload your `.apk` or `.ipa`, wait for iOS re-signing, find its `fileId` and manage your files, in the portal or through the API.

[← Back to README](../README.md)

A native app test needs your app in your project's files first. Upload it once per build, in the portal or through the API. Either way you get a `fileId`, and a session installs the app with `appium:app = mzfile://<fileId>`.

- Every file is stored in the project selected in the header ([Organization › App › Project](workspace-and-devices.md#organization--app--project)). Check it before you upload.
- A file name must be unique in the project. A second upload with the same name is refused, so give each build its own name (for example `myapp-1.4.2.apk`).
- An iOS `.ipa` is re-signed by Mozark after the upload, by itself. Use its `fileId` only once re-signing has finished ([iOS re-signing: what you see](#ios-re-signing-what-you-see)). An Android `.apk` needs no re-signing.

## Upload in the portal

1. Open https://testinfra.mozark.ai and check the organization, app and project in the header.
2. In the left menu, under **Test Infrastructure**, click **File Management**.

   <img src="images/files-01-menu.png" alt="File Management in the left menu, under Test Infrastructure" width="360">

3. The page lists the project's files with the columns **Name**, **Path**, **Status**, **Size**, **Uploaded** and **Uploaded By**, and a row of actions for each file. Click **Upload File** (top right).

   <img src="images/files-02-list.png" alt="The files list with its columns and the Upload File button" width="800">

4. Drop your `.apk` or `.ipa` on the dialog, or click **browse**. The dialog shows the file name and size. Click **Upload**.

   <img src="images/files-03-upload-apk.png" alt="The Upload File dialog with an .apk selected" width="560">

   For an `.ipa`, the dialog adds a note: *IPA files are automatically re-signed after upload (1–3 min).*

   <img src="images/files-04-upload-ipa.png" alt="The Upload File dialog with an .ipa selected, showing the re-sign note" width="560">

5. While the file is sent, the button reads **Uploading…** and **Cancel** is grayed out.

   <img src="images/files-05a-uploading.png" alt="The dialog while the file uploads: Uploading…" width="560">

6. **For an `.apk`, that is all.** The dialog closes, a message says *"<file name>" uploaded successfully.*, and the file appears at the top of the list as **Uploaded**.

   <img src="images/files-06a-toast.png" alt="The confirmation after an .apk upload" width="560">

7. **For an `.ipa`,** the dialog stays open and re-signs the app; see the next section.

Files uploaded in the portal go to the path `misc`.

## iOS re-signing: what you see

After an `.ipa` upload, the dialog changes to **Re-signing IPA…**: *<file name> has been uploaded. Re-signing typically takes 1–3 minutes.*

<img src="images/files-05b-resigning-dialog.png" alt="The dialog while the .ipa is re-signed" width="560">

You can wait, or click **Close and monitor in file list**. When the re-sign is done, the dialog closes, a message says *"<file name>" re-signed and ready.*, and the row reads **Uploaded** (green):

<img src="images/files-06-uploaded.png" alt="After re-signing: the message and the file listed as Uploaded" width="800">

While an `.ipa` is being re-signed, its **Status** reads **Resigning…** (orange) and its **Re-sign IPA** button is grayed out:

<img src="images/files-05c-resigning-row.png" alt="An .ipa row while it is re-signed: Resigning…" width="800">

The status flow:

| Step | `.apk` | `.ipa` |
|---|---|---|
| Sending the file | Dialog button **Uploading…** | Dialog button **Uploading…** |
| Re-signing | (none) | Dialog **Re-signing IPA…**; row **Resigning…** (orange) |
| Ready | **Uploaded** (green) | **Uploaded** (green); details show `action: resigned` |

**How long it takes.** The portal says 1 to 3 minutes for re-signing. For a small app (a 109 KB `.apk`, a 141 KB `.ipa`), typical times are:

- `.apk`: **Uploading…** for about 2 s, then **Uploaded**.
- `.ipa` in the portal: **Uploading…** for about 3 s, then **Re-signing IPA…** for about 13 s; ready about 17 s after clicking **Upload**.
- `.ipa` re-signed again with **Re-sign IPA**: **Resigning…** for about 12 s.
- `.ipa` through the API: `meta.action` read `resigned` about 5 s after the upload.

A larger app takes longer. Plan for the portal's 1 to 3 minutes, and wait for **Uploaded** (or `action: resigned`) before you start a session with the file.

If re-signing fails, the status reads **Resign Failed** (red); see [When it fails](#when-it-fails).

## Find the fileId

Click a file's name to open its details panel:

- the **fileId** is the grey line under the file name;
- **File Info**: size, MIME type, path, app ID, project ID and organization;
- **Timestamps** (uploaded, updated) and **Uploader**;
- **Metadata**: `uploadedBy`, `projectId` and, for an `.ipa`, `action`. It reads `resigned` once the app is ready.

<img src="images/files-07-details.png" alt="The details panel of a re-signed .ipa: fileId under the name, Metadata action resigned" width="560">

Copy the fileId into your capabilities as `appium:app = mzfile://<fileId>`.

## Manage files

Each row has these buttons (the labels below are the buttons' tooltips):

<img src="images/files-08-row-actions.png" alt="The row actions: Re-sign IPA (iOS only), Download, Delete" width="800">

| Button | Shown on | What it does |
|---|---|---|
| **Re-sign IPA** (orange circular arrow) | `.ipa` rows only | Re-signs the app again. The row reads **Resigning…** until it is done. |
| **Download** (blue arrow) | every row | Downloads the file. |
| **Delete** (red bin) | every row | Deletes the file. |

The details panel ([Find the fileId](#find-the-fileid)) offers the same **Download** and **Delete**, an **Edit** link for the Metadata, and a **Danger Zone** with **Permanently Delete** (*Permanently deletes the file and all associated data. This cannot be undone.*).

**Columns.** The column button left of **Upload File** opens **Toggle Columns**: tick or untick Name, Path, Status, Size, Uploaded and Uploaded By, or click **Show all**, then **Done**.

<img src="images/files-09-columns.png" alt="Toggle Columns" width="360">

**Pages.** Below the list: the page number, a page-size choice (10, 20, 50 or 100 per page) and **Previous** / **Next**. The newest file is listed first. The page has no search box or filter.

<img src="images/files-10-pagination.png" alt="The page number and the page-size choice" width="250">

## Upload through the API

`mozark_client.py` does this for you:

```python
client = MozarkClient()
file_id = client.upload_app("myapp-1.4.2.ipa")  # .apk or .ipa; for an .ipa it waits until re-signed
driver = client.start_session("ios", app_file_id=file_id)
```

Or run the sample: set `MOZARK_APP_FILE` (an `.apk` or `.ipa`) in `python/.env` next to your credential, then `python test_native_app.py`. It picks Android or iOS from the file.

The calls, if you write your own client:

1. `POST https://api-testinfra.mozark.ai/files/` with `Authorization: Bearer <your-token>` and a multipart form: `projectId` = your project ID, then `file` = the app. The answer is HTTP 201 and carries the `fileId`. With curl:

   ```sh
   curl -sS -H "Authorization: Bearer <your-token>" \
     -F projectId=<your-project-id> \
     -F file=@myapp-1.4.2.apk \
     https://api-testinfra.mozark.ai/files/
   ```

   The answer is HTTP 201 with a JSON body that contains `"fileId": "<fileId>"`.
2. For an `.ipa`: `GET https://api-testinfra.mozark.ai/files/<fileId>` with the same header, every 10 s, until `meta.action` is `resigned`. While it runs, `meta.action` is `resign` (queued) or `resigning`. `upload_app` gives up after 10 minutes.

The file store takes the portal token (`Authorization: Bearer`) or the API key headers (`X-Username` / `X-Api-Key`). When a request carries both, the token is the one checked. `mozark_client.py` sends the token when `MOZARK_TOKEN` is set, and the API key otherwise.

## When it fails

| What you see | Meaning | What to do |
|---|---|---|
| HTTP 400 `File with same name and path already exists.` | A file with this name is already in the project. | Rename the file (one name per build) and upload again. |
| HTTP 401 `Authorization header is missing` | No credential was sent. | Send the token, or the API key headers (`X-Username` + `X-Api-Key`). |
| HTTP 401 on a token | The token has expired. | Copy a fresh one from Quick Start. |
| `meta.action` = `resign failed - <reason>`; **Resign Failed** in File Management | The `.ipa` could not be re-signed. `upload_app` raises a `RuntimeError` with the reason. | Send the `fileId` and the reason to support ([Support](../README.md#support)). |
| Still `resign` or `resigning` after 10 minutes | Re-signing has not finished. `upload_app` raises a `TimeoutError`. | Check the file in File Management; if it does not change, contact support with the `fileId`. |

---

[← Back to README](../README.md)
