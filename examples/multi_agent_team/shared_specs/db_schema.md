# Database Schema Rules (PostgreSQL 16)
- Primary keys use UUIDv7 for time-ordered indexing.
- All schema changes require reversible migrations (`up.sql` / `down.sql`).
- Never run `ALTER TABLE ... ADD COLUMN ... DEFAULT` without checking lock impact.
