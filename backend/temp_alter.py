from app.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    conn.execute(text('ALTER TABLE user_purchase_history ADD CONSTRAINT fk_uph_user FOREIGN KEY (user_id) REFERENCES users(user_id)'))
    conn.execute(text('ALTER TABLE user_purchase_history ADD CONSTRAINT fk_uph_product FOREIGN KEY (product_id) REFERENCES products(product_id)'))
    conn.commit()
