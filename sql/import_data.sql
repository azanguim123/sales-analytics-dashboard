-- Run with psql from the project root:
--   psql -d sales_db -f sql/create_tables.sql
--   psql -d sales_db -f sql/import_data.sql
\copy sales FROM 'data/cleaned_superstore.csv' WITH (FORMAT csv, HEADER true);
