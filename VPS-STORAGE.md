# VPS storage and troubleshooting

The bot already uses Python's SQLite database (`app/database.py`). It stores local application records in `DATABASE_PATH` (default `tempmail.db`, relative to the service working directory). The database uses WAL and indexes. Incoming email contents are handled by the external InboxMail provider; the local database is not a complete mailbox archive.

## Persistent storage

Keep the existing database on a persistent local VPS filesystem. An absolute `DATABASE_PATH` outside the Git checkout is recommended for deployments. Before changing this setting, identify the current database from the application's startup log and the systemd service working directory. Do not point the service at an empty file and assume existing data has been transferred. Arrange an access-controlled SQLite-consistent backup before any migration; do not copy a live database file alone while WAL is in use. Restrict database and backup permissions to the service account. Never upload a database, credentials, email contents, or authentication codes to GitHub. Avoid retaining authentication codes and unnecessary personal data in archives.

The existing provider and Cloudflare configuration do not need changes merely to keep local SQLite records on the VPS.

## Read-only diagnostics

Check resource usage (`free -h`, `df -h`, `uptime`, `vmstat 1 5`) and locate the service with `systemctl list-units --type=service`. Check its working directory and status locally, and inspect recent service logs for database errors, provider timeouts, and rate-limit warnings. Do not share credentials, request URLs containing tokens, personal email addresses, or authentication codes from logs.

The current webhook entry point in `app/main.py` does not invoke the legacy all-alias polling job. The local database already has indexes; a few hundred addresses alone do not establish a database bottleneck. Measure local storage and provider latency separately before changing the implementation. A local database cannot eliminate the external provider's time to deliver new mail. Respect provider limits and use authorized mailboxes only.
