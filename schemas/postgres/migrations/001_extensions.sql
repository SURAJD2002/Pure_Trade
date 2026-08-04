-- 001_extensions.sql
-- Enable TimescaleDB and UUID support for Pure Trade metadata tier.

CREATE EXTENSION IF NOT EXISTS timescaledb;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
