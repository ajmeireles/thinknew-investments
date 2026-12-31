-- Preserve the temporal context used to interpret source values.
ALTER TABLE source_documents
    ADD COLUMN source_locale TEXT,
    ADD COLUMN source_timezone TEXT,
    ADD COLUMN source_calendar TEXT NOT NULL DEFAULT 'gregorian';
