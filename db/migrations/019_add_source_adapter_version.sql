ALTER TABLE source_documents
    ADD COLUMN adapter_version TEXT NOT NULL DEFAULT 'UNVERSIONED';
