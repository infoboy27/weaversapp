-- Initialize WeaversNodes Database
CREATE DATABASE IF NOT EXISTS weavers_db;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE weavers_db TO weavers;


