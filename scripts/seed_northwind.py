import asyncio
import os
import asyncpg
from openai import AsyncOpenAI

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://postgres:password@localhost:5432/store_db")
OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

client = AsyncOpenAI(base_url=OLLAMA_URL, api_key="ollama")


async def translate_to_myanmar(text: str) -> str:
    prompt = f"Translate this product name into standard Myanmar Unicode (မြန်မာစာ). Return ONLY the translation:\n\n{text}"
    try:
        response = await client.chat.completions.create(
            model="qwen2.5:1.5b",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"⚠️ Translation warning for '{text}': {e}")
        return text


async def generate_embedding(text: str) -> list:
    response = await client.embeddings.create(
        model="bge-m3",
        input=text
    )
    return response.data[0].embedding


async def main():
    print("🔌 Connecting to PostgreSQL (Northwind Database)...")
    conn = await asyncpg.connect(DATABASE_URL)

    rows = await conn.fetch("""
        SELECT p.product_id, p.product_name, c.category_name, c.description AS category_desc
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.category_id
    """)

    print(
        f"📦 Found {len(rows)} Northwind products. Processing embeddings & translations...")

    for i, row in enumerate(rows, 1):
        p_id = row["product_id"]
        p_name = row["product_name"]
        cat_name = row["category_name"] or ""
        cat_desc = row["category_desc"] or ""

        print(f"[{i}/{len(rows)}] Processing: {p_name}...")

        name_my = await translate_to_myanmar(p_name)
        search_text = f"Product: {p_name}, Category: {cat_name}, Info: {cat_desc}"
        embedding = await generate_embedding(search_text)
        vector_str = f"[{','.join(map(str, embedding))}]"

        await conn.execute("""
            UPDATE products 
            SET name_my = $1, product_embedding = $2::vector
            WHERE product_id = $3
        """, name_my, vector_str, p_id)

    await conn.close()
    print("✅ All Northwind products have been embedded and translated!")

if __name__ == "__main__":
    asyncio.run(main())
