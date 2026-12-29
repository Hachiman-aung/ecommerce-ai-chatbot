import asyncpg


class ProductRepository:
    def __init__(self, db_pool: asyncpg.Pool):
        self.db_pool = db_pool

    async def search_similar_products(self, query_vector: list, limit: int = 3):
        vector_str = f"[{','.join(map(str, query_vector))}]"

        async with self.db_pool.acquire() as conn:
            results = await conn.fetch("""
                SELECT 
                    p.product_id,
                    p.product_name,
                    p.name_my,
                    p.unit_price,
                    p.units_in_stock,
                    c.category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.category_id
                WHERE p.discontinued = 0
                ORDER BY p.product_embedding <=> $1::vector
                LIMIT $2;
            """, vector_str, limit)

            return [dict(row) for row in results]
