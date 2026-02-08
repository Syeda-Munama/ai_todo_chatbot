---
name: database-skill
description: Design relational database schemas, create tables, and manage migrations using best practices.
---

# Database Schema & Migration Design

## Instructions

1. **Schema planning**
   - Identify entities and relationships
   - Normalize data (up to 3NF where applicable)
   - Define primary and foreign keys clearly

2. **Table creation**
   - Use appropriate data types
   - Apply constraints (NOT NULL, UNIQUE, CHECK)
   - Add indexes for frequently queried fields

3. **Migrations**
   - Create reversible migrations (up & down)
   - Keep migrations atomic and incremental
   - Version-control all schema changes

4. **Relationships**
   - One-to-one, one-to-many, many-to-many
   - Enforce referential integrity
   - Use junction tables when needed

## Best Practices
- Use clear, consistent naming conventions
- Avoid redundant columns
- Store derived data only when necessary
- Plan for scalability and future changes
- Document schema decisions

## Example Structure
```sql
-- Users table
CREATE TABLE users (
  id SERIAL PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(150) UNIQUE NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Posts table
CREATE TABLE posts (
  id SERIAL PRIMARY KEY,
  user_id INTEGER NOT NULL,
  title VARCHAR(200) NOT NULL,
  content TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id)
);
