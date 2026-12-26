-- Runs automatically the first time PostgreSQL starts with an empty volume.

-- staging: temporary landing area for silver data before it is modelled
create schema if not exists staging;

-- warehouse: the final star schema (dim_ and fact_ tables)
create schema if not exists warehouse;
