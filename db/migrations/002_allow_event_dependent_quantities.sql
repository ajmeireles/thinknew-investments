-- Quantity sign depends on the event type.
-- Buys can be positive, while sells and technical migrations can be negative.
ALTER TABLE financial_events
    DROP CONSTRAINT IF EXISTS financial_events_quantity_check;
