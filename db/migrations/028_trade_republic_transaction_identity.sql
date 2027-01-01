-- Derive identity from the existing account and documentary provenance.
-- Existing duplicates cause migration failure; no financial evidence is deleted.
ALTER TABLE financial_events ADD COLUMN trade_republic_account_id UUID
    REFERENCES financial_accounts(id);

CREATE FUNCTION set_trade_republic_identity()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    provider_format text;
    documentary_id text;
    account_id uuid;
BEGIN
    IF TG_OP = 'UPDATE' THEN
        IF OLD.trade_republic_account_id IS NOT NULL AND (
            NEW.portfolio_id IS DISTINCT FROM OLD.portfolio_id
            OR NEW.source_record_id IS DISTINCT FROM OLD.source_record_id
            OR NEW.source_transaction_id IS DISTINCT FROM OLD.source_transaction_id
        ) THEN
            RAISE EXCEPTION 'Trade Republic transaction identity is immutable';
        END IF;
    END IF;
    SELECT d.source_format, s.source_transaction_id
      INTO provider_format, documentary_id
      FROM source_records s JOIN source_documents d ON d.id = s.source_document_id
      WHERE s.id = NEW.source_record_id AND d.portfolio_id = NEW.portfolio_id;
    IF NEW.source_record_id IS NOT NULL AND NOT FOUND THEN
        RAISE EXCEPTION 'Source record does not belong to event portfolio';
    END IF;
    IF provider_format IN ('trade_republic', 'trade_republic_csv') THEN
        SELECT financial_account_id INTO account_id FROM portfolios
          WHERE id = NEW.portfolio_id;
        IF account_id IS NULL OR NEW.source_transaction_id IS NULL
           OR btrim(NEW.source_transaction_id) = ''
           OR documentary_id IS DISTINCT FROM NEW.source_transaction_id THEN
            RAISE EXCEPTION 'Invalid Trade Republic transaction identity';
        END IF;
        NEW.trade_republic_account_id := account_id;
    ELSE
        NEW.trade_republic_account_id := NULL;
    END IF;
    IF TG_OP = 'UPDATE' THEN
        IF OLD.trade_republic_account_id IS NOT NULL
           AND NEW.trade_republic_account_id IS DISTINCT FROM OLD.trade_republic_account_id THEN
            RAISE EXCEPTION 'Trade Republic account identity is immutable';
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER financial_events_trade_republic_identity
BEFORE INSERT OR UPDATE ON financial_events
FOR EACH ROW EXECUTE FUNCTION set_trade_republic_identity();

UPDATE financial_events e SET trade_republic_account_id = p.financial_account_id
FROM portfolios p, source_records s, source_documents d
WHERE e.portfolio_id = p.id AND e.source_record_id = s.id
  AND s.source_document_id = d.id
  AND d.source_format IN ('trade_republic', 'trade_republic_csv');

CREATE UNIQUE INDEX financial_events_trade_republic_active_identity
ON financial_events (trade_republic_account_id, source_transaction_id)
WHERE trade_republic_account_id IS NOT NULL AND status <> 'VOIDED';

-- Freeze identity-bearing provenance once a Trade Republic event references it.
CREATE FUNCTION protect_trade_republic_provenance()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_TABLE_NAME = 'portfolios' THEN
        IF NEW.financial_account_id IS DISTINCT FROM OLD.financial_account_id
           AND EXISTS (SELECT 1 FROM financial_events
                       WHERE portfolio_id = OLD.id AND trade_republic_account_id IS NOT NULL) THEN
            RAISE EXCEPTION 'Trade Republic account provenance is immutable';
        END IF;
    ELSIF TG_TABLE_NAME = 'source_records' THEN
        IF (NEW.source_document_id IS DISTINCT FROM OLD.source_document_id
            OR NEW.source_transaction_id IS DISTINCT FROM OLD.source_transaction_id)
           AND EXISTS (SELECT 1 FROM financial_events
                       WHERE source_record_id = OLD.id AND trade_republic_account_id IS NOT NULL) THEN
            RAISE EXCEPTION 'Trade Republic source provenance is immutable';
        END IF;
    ELSIF TG_TABLE_NAME = 'source_documents' THEN
        IF (NEW.portfolio_id IS DISTINCT FROM OLD.portfolio_id
            OR NEW.source_format IS DISTINCT FROM OLD.source_format)
           AND EXISTS (SELECT 1 FROM financial_events e JOIN source_records s
                       ON s.id = e.source_record_id WHERE s.source_document_id = OLD.id
                       AND e.trade_republic_account_id IS NOT NULL) THEN
            RAISE EXCEPTION 'Trade Republic document provenance is immutable';
        END IF;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER protect_trade_republic_portfolio
BEFORE UPDATE ON portfolios FOR EACH ROW EXECUTE FUNCTION protect_trade_republic_provenance();
CREATE TRIGGER protect_trade_republic_source
BEFORE UPDATE ON source_records FOR EACH ROW EXECUTE FUNCTION protect_trade_republic_provenance();
CREATE TRIGGER protect_trade_republic_document
BEFORE UPDATE ON source_documents FOR EACH ROW EXECUTE FUNCTION protect_trade_republic_provenance();
