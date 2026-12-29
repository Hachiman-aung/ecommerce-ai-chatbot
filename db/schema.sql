-- 1. Enable vector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- 2. Alter Northwind's products table to support AI search & Myanmar Unicode
ALTER TABLE products 
ADD COLUMN IF NOT EXISTS name_my VARCHAR(255),
ADD COLUMN IF NOT EXISTS product_embedding vector(1024);

-- 3. HNSW Index for fast vector similarity search
CREATE INDEX IF NOT EXISTS idx_products_embedding_hnsw 
ON products USING hnsw (product_embedding vector_cosine_ops);

-- 4. Create Layer 3 Semantic Cache table
CREATE TABLE IF NOT EXISTS semantic_cache (
    id SERIAL PRIMARY KEY,
    query_text TEXT NOT NULL,
    query_hash VARCHAR(64) NOT NULL,
    query_lang VARCHAR(10) DEFAULT 'en',
    response_text TEXT NOT NULL,
    query_embedding vector(1024) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_cache_embedding_hnsw 
ON semantic_cache USING hnsw (query_embedding vector_cosine_ops);