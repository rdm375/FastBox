# FastBox v1.0 User Guide

FastBox is an anonymous local sharing box with uploads, chat, message boards, media previews, and full-text search.

## Uploading files

Open `/`, then drag and drop a file onto the upload area or double-click / double-tap the upload area to open the system file picker. FastBox uploads automatically as soon as a file is selected, stays on the home page, and refreshes the recent uploads list. Files are stored permanently in `storage/uploads/` using a UUID filename, while the original filename is recorded in SQLite.

Security behavior:

- Path traversal is blocked
- Filenames are sanitized
- Duplicate original names are safe because stored names use UUIDs
- Empty and oversized uploads are rejected

## Downloading files

Open `/files` and select a filename. Downloads preserve the original filename.

## Files and media browser

Open `/files` to browse uploaded content. The same page can toggle between a classic file list and a media gallery. In gallery view, filters are available for:

- Images
- Videos
- Audio
- PDFs
- Other files

FastBox does not transcode media. Playback and previews depend on browser support. Unsupported media falls back to a download link.

## Chat

Open `/chat`, enter a nickname, and send messages. Messages are broadcast over WebSockets and persisted in SQLite. Join/leave notifications are stored as system messages.

## Message board

Open `/board` to create anonymous threads and replies. Posts support a small safe Markdown subset:

- `**bold**`
- `*italic*`
- `` `code` ``
- `#`, `##`, `###` headings

Optional image attachments are supported for common web image formats. HTML is escaped and sanitizer hooks remove common XSS vectors.

## Search

Open `/search?q=your-term` or use the search form. FastBox searches:

- Uploaded filenames and MIME metadata
- Chat messages
- Board thread titles and bodies
- Board replies

Results are highlighted and can be filtered by content type.

## Moderation tools

Open `/moderation` to delete uploads, board threads, chat messages, or individual message board attachments. The moderation tools use one password from `FASTBOX_ADMIN_PASSWORD`; if unset, the development default is `fastbox`.

Set a real password before deployment:

```bash
export FASTBOX_ADMIN_PASSWORD='long-random-password'
```

Thread deletion also removes replies and search index rows. Upload deletion removes the stored file, upload metadata, and search index row.

## Storage statistics

Open `/stats` to see upload counts, chat counts, board counts, database size, and storage size.

## Configuration

Open `/config` after signing in through `/admin` to view safe runtime settings and edit the existing `max_upload`, `max_attachment`, and `accent_color` values in the configuration table. Because the page is protected by the portal session, there is no separate password field on the configuration form.

## Backup

FastBox data consists of `fastbox.db` and the `storage/` directory. Stop the app, then copy both:

```bash
cp fastbox.db fastbox.db.backup
cp -r storage storage.backup
```

## Deployment guidance

FastBox is intended for trusted local networks. For broader deployment:

- Put it behind a reverse proxy
- Use HTTPS
- Set `FASTBOX_ADMIN_PASSWORD`
- Add network-level access controls
- Back up regularly
- Consider stronger authentication and rate limiting

## Troubleshooting

**The app will not import FastAPI**
Run `python -m pip install -r requirements.txt` in the active virtual environment.

**Uploads are rejected**
Check file size, filename, and available disk space.

**Video or audio does not play**
Use a browser-supported format such as MP4/WebM for video or MP3/OGG/WAV for audio.

**Search returns nothing**
Confirm the content was created through FastBox so it was indexed.

**Moderation password fails**
Check your shell environment and restart the app after changing `FASTBOX_ADMIN_PASSWORD`.

## FAQ

**Is FastBox anonymous?**
Yes, for normal users. Nicknames are user-entered labels, not accounts.

**Can I run it offline?**
Yes.

**Is it safe for the public internet?**
Not by default. It is built for trusted networks and hackability.

**Where are files stored?**
Uploads are in `storage/uploads/`; board attachments are in `storage/attachments/`.

**Where is the database?**
`fastbox.db` in the project directory.


## Branding asset

FastBox includes a retro neon `static/favicon.ico` served at `/favicon.ico` for browser tabs, bookmarks, and mobile shortcuts.


## Drag-and-drop upload behavior

FastBox uses the standard vanilla JavaScript drag-and-drop pattern: prevent default drag events on the drop area, highlight the target while dragging, read dropped files from `event.dataTransfer.files`, and upload with `FormData`. The same visual pattern is used on the home upload area, board thread attachments, and reply attachments. Double-click / double-tap file picker behavior remains available for mobile and accessibility.


## Accent color theming

FastBox supports lightweight configuration without a full settings subsystem. After signing in through `/admin`, open `/config` to change the maximum general upload size, maximum board attachment size, and accent color. The selected six-digit hex color is stored in SQLite and applied through CSS custom properties across links, borders, focus rings, drop zones, and controls.

You can also set the first-run default with:

```bash
export FASTBOX_ACCENT_COLOR="#50dcff"
```

Only six-digit hex colors such as `#32cd32`, `#50dcff`, or `#ff7850` are accepted.

## Moderation item IDs

The Moderation page shows the 25 most recent uploads, threads, chat messages, and message board attachments with previews, IDs, and selection checkboxes. Select one or more rows, enter the moderation password once at the top of the Recent item IDs section, then click **Delete selected items**. FastBox detects whether each selected ID belongs to an upload, thread, chat message, or board attachment, so no separate item type is required. Deleting a board attachment removes the stored image and clears it from its thread or reply without deleting the text post.

## Admin

Visit `/admin` directly to sign in once with the admin password. The portal is intentionally not linked from the public navigation. After login, it links to:

- Stats
- Config
- Moderation
- Health

Moderation still accepts the password directly for compatibility, but the portal is the recommended entry point for operational work.
