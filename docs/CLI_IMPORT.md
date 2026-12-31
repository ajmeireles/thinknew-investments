# Trade Republic Import CLI

The repository includes a small command for importing a local Trade Republic CSV into an existing PostgreSQL portfolio.

## Requirements

- Python environment with the project development dependencies;
- DATABASE_URL set in the environment;
- an existing portfolio ID;
- a local Trade Republic CSV file.

Example:

```sh
DATABASE_URL='postgresql://...' \
  python scripts/import_trade_republic.py \
  --portfolio-id '<portfolio-id>' \
  --file '/path/to/Extrato_Trade_Republic.csv'
```

The command:

1. reads the file locally;
2. applies pending checked migrations;
3. normalizes the CSV;
4. persists the source document, events and tax records transactionally;
5. prints only migration and count metadata.

The command does not upload data to Stock Events and does not commit the source file to Git.

## Safety

Use an approved secret store or an ephemeral environment variable for DATABASE_URL. Do not place a real connection string in the repository, shell history that will be shared, issues or logs. Test with anonymized data first.
