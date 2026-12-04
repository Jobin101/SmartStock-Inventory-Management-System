

import os
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
from db import get_db_connection

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "development-key-change-me")


# -------------------------
# 1. DASHBOARD
# -------------------------

@app.route("/")
def dashboard():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT COUNT(*) AS total_products
                FROM products
                WHERE is_active = 1
            """)
            total_products = cursor.fetchone()["total_products"]

            cursor.execute("""
                SELECT COALESCE(SUM(s.quantity), 0) AS total_stock
                FROM stock s
                JOIN products p ON s.product_id = p.product_id
                WHERE p.is_active = 1
            """)
            total_stock = cursor.fetchone()["total_stock"]

            cursor.execute("""
                SELECT COUNT(*) AS low_stock
                FROM stock s
                JOIN products p ON s.product_id = p.product_id
                WHERE p.is_active = 1
                AND s.quantity <= s.reorder_level
            """)
            low_stock = cursor.fetchone()["low_stock"]

            cursor.execute("""
                SELECT COALESCE(SUM(s.quantity * p.price), 0) AS inventory_value
                FROM stock s
                JOIN products p ON s.product_id = p.product_id
                WHERE p.is_active = 1
            """)
            inventory_value = cursor.fetchone()["inventory_value"]

            cursor.execute("""
                SELECT c.category_name,
                       COALESCE(SUM(s.quantity), 0) AS total_quantity
                FROM categories c
                LEFT JOIN products p ON c.category_id = p.category_id
                    AND p.is_active = 1
                LEFT JOIN stock s ON p.product_id = s.product_id
                GROUP BY c.category_id, c.category_name
                ORDER BY c.category_name
            """)
            category_data = cursor.fetchall()

            cursor.execute("""
                SELECT p.product_name, p.sku,
                       s.quantity, s.reorder_level
                FROM products p
                JOIN stock s ON p.product_id = s.product_id
                WHERE p.is_active = 1
                AND s.quantity <= s.reorder_level
                ORDER BY s.quantity ASC
                LIMIT 10
            """)
            low_stock_products = cursor.fetchall()

            cursor.execute("""
                SELECT p.product_name, sm.movement_type,
                       sm.quantity, sm.movement_date, sm.remarks
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.product_id
                ORDER BY sm.movement_date DESC, sm.movement_id DESC
                LIMIT 8
            """)
            recent_movements = cursor.fetchall()

        return render_template(
            "dashboard.html",
            total_products=total_products,
            total_stock=total_stock,
            low_stock=low_stock,
            inventory_value=inventory_value,
            category_data=category_data,
            low_stock_products=low_stock_products,
            recent_movements=recent_movements
        )

    finally:
        connection.close()


# -------------------------
# 2. PRODUCTS
# -------------------------

@app.route("/products", methods=["GET", "POST"])
def products():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            if request.method == "POST":

                product_name = request.form.get("product_name", "").strip()
                sku = request.form.get("sku", "").strip()
                category_id = request.form.get("category_id")
                price = request.form.get("price")
                quantity = request.form.get("quantity")
                reorder_level = request.form.get("reorder_level")

                if not product_name or not sku:
                    flash("Product name and SKU are required.", "danger")
                    return redirect(url_for("products"))

                try:
                    category_id = int(category_id)
                    price = float(price)
                    quantity = int(quantity)
                    reorder_level = int(reorder_level)

                    if price < 0 or quantity < 0 or reorder_level < 0:
                        raise ValueError

                except (TypeError, ValueError):
                    flash("Enter valid category, price and stock values.", "danger")
                    return redirect(url_for("products"))

                try:
                    cursor.execute("""
                        INSERT INTO products
                        (product_name, sku, category_id, price, is_active)
                        VALUES (%s, %s, %s, %s, 1)
                    """, (product_name, sku, category_id, price))

                    product_id = cursor.lastrowid

                    cursor.execute("""
                        INSERT INTO stock
                        (product_id, quantity, reorder_level)
                        VALUES (%s, %s, %s)
                    """, (product_id, quantity, reorder_level))

                    if quantity > 0:
                        cursor.execute("""
                            INSERT INTO stock_movements
                            (product_id, movement_type, quantity, remarks)
                            VALUES (%s, 'IN', %s, %s)
                        """, (product_id, quantity, "Initial stock"))

                    connection.commit()
                    flash("Product added successfully!", "success")

                except Exception:
                    connection.rollback()
                    flash("Could not add product. Check whether the SKU already exists.", "danger")

                return redirect(url_for("products"))

            search = request.args.get("search", "").strip()

            cursor.execute("""
                SELECT p.product_id, p.product_name, p.sku,
                       p.price, c.category_name,
                       s.quantity, s.reorder_level
                FROM products p
                JOIN categories c ON p.category_id = c.category_id
                JOIN stock s ON p.product_id = s.product_id
                WHERE p.is_active = 1
                AND (p.product_name LIKE %s OR p.sku LIKE %s)
                ORDER BY p.product_id DESC
            """, (f"%{search}%", f"%{search}%"))

            product_list = cursor.fetchall()

            cursor.execute("""
                SELECT category_id, category_name
                FROM categories
                ORDER BY category_name
            """)
            category_list = cursor.fetchall()

        return render_template(
            "products.html",
            products=product_list,
            categories=category_list,
            search=search
        )

    finally:
        connection.close()


# -------------------------
# 3. EDIT PRODUCT
# -------------------------

@app.route("/products/edit/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            if request.method == "POST":

                product_name = request.form.get("product_name", "").strip()
                sku = request.form.get("sku", "").strip()

                try:
                    category_id = int(request.form.get("category_id"))
                    price = float(request.form.get("price"))

                    if not product_name or not sku or price < 0:
                        raise ValueError

                    cursor.execute("""
                        UPDATE products
                        SET product_name=%s, sku=%s,
                            category_id=%s, price=%s
                        WHERE product_id=%s AND is_active=1
                    """, (product_name, sku, category_id, price, product_id))

                    connection.commit()
                    flash("Product updated successfully!", "success")
                    return redirect(url_for("products"))

                except Exception:
                    connection.rollback()
                    flash("Could not update product. Check the details and SKU.", "danger")

            cursor.execute("""
                SELECT product_id, product_name, sku,
                       category_id, price
                FROM products
                WHERE product_id=%s AND is_active=1
            """, (product_id,))
            product = cursor.fetchone()

            cursor.execute("""
                SELECT category_id, category_name
                FROM categories
                ORDER BY category_name
            """)
            category_list = cursor.fetchall()

        if product is None:
            flash("Product not found.", "danger")
            return redirect(url_for("products"))

        return render_template(
            "edit_product.html",
            product=product,
            categories=category_list
        )

    finally:
        connection.close()


# -------------------------
# 4. DEACTIVATE PRODUCT
# -------------------------

@app.route("/products/deactivate/<int:product_id>", methods=["POST"])
def deactivate_product(product_id):

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE products
                SET is_active = 0
                WHERE product_id = %s
            """, (product_id,))

            connection.commit()

        flash("Product removed from active inventory.", "success")

    except Exception:
        connection.rollback()
        flash("Could not remove product.", "danger")

    finally:
        connection.close()

    return redirect(url_for("products"))


# -------------------------
# 5. CATEGORIES
# -------------------------

@app.route("/categories", methods=["GET", "POST"])
def categories():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            if request.method == "POST":

                category_name = request.form.get("category_name", "").strip()
                description = request.form.get("description", "").strip()

                if not category_name:
                    flash("Category name is required.", "danger")
                else:
                    try:
                        cursor.execute("""
                            INSERT INTO categories
                            (category_name, description)
                            VALUES (%s, %s)
                        """, (category_name, description))

                        connection.commit()
                        flash("Category added successfully!", "success")

                    except Exception:
                        connection.rollback()
                        flash("Could not add category. It may already exist.", "danger")

                return redirect(url_for("categories"))

            cursor.execute("""
                SELECT c.category_id, c.category_name,
                       c.description,
                       COUNT(p.product_id) AS product_count
                FROM categories c
                LEFT JOIN products p
                    ON c.category_id = p.category_id
                    AND p.is_active = 1
                GROUP BY c.category_id, c.category_name, c.description
                ORDER BY c.category_id DESC
            """)
            category_list = cursor.fetchall()

        return render_template("categories.html", categories=category_list)

    finally:
        connection.close()


# -------------------------
# 6. STOCK MANAGEMENT
# -------------------------

@app.route("/stock", methods=["GET", "POST"])
def stock():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            if request.method == "POST":

                product_id = request.form.get("product_id")
                movement_type = request.form.get("movement_type")
                quantity = request.form.get("quantity")
                remarks = request.form.get("remarks", "").strip()

                try:
                    product_id = int(product_id)
                    quantity = int(quantity)

                    if quantity <= 0 or movement_type not in ("IN", "OUT"):
                        raise ValueError

                    cursor.execute("""
                        SELECT quantity
                        FROM stock
                        WHERE product_id = %s
                        FOR UPDATE
                    """, (product_id,))

                    current_stock = cursor.fetchone()

                    if current_stock is None:
                        raise ValueError("Stock record not found")

                    if movement_type == "OUT":
                        cursor.execute("""
                            UPDATE stock
                            SET quantity = quantity - %s
                            WHERE product_id = %s AND quantity >= %s
                        """, (quantity, product_id, quantity))

                        if cursor.rowcount == 0:
                            raise ValueError("Not enough stock available")

                    else:
                        cursor.execute("""
                            UPDATE stock
                            SET quantity = quantity + %s
                            WHERE product_id = %s
                        """, (quantity, product_id))

                    cursor.execute("""
                        INSERT INTO stock_movements
                        (product_id, movement_type, quantity, remarks)
                        VALUES (%s, %s, %s, %s)
                    """, (product_id, movement_type, quantity, remarks))

                    connection.commit()
                    flash("Stock updated successfully!", "success")

                except Exception as e:
                    connection.rollback()
                    flash(f"Stock update failed: {e}", "danger")

                return redirect(url_for("stock"))

            cursor.execute("""
                SELECT p.product_id, p.product_name, p.sku,
                       s.quantity, s.reorder_level
                FROM products p
                JOIN stock s ON p.product_id = s.product_id
                WHERE p.is_active = 1
                ORDER BY p.product_name
            """)
            product_list = cursor.fetchall()

            cursor.execute("""
                SELECT sm.movement_id, p.product_name,
                       sm.movement_type, sm.quantity,
                       sm.movement_date, sm.remarks
                FROM stock_movements sm
                JOIN products p ON sm.product_id = p.product_id
                ORDER BY sm.movement_date DESC, sm.movement_id DESC
                LIMIT 30
            """)
            movements = cursor.fetchall()

        return render_template(
            "stock.html",
            products=product_list,
            movements=movements
        )

    finally:
        connection.close()


# -------------------------
# 7. REPORTS
# -------------------------

@app.route("/reports")
def reports():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT p.product_name, p.sku,
                       c.category_name, p.price,
                       s.quantity, s.reorder_level,
                       (p.price * s.quantity) AS stock_value
                FROM products p
                JOIN categories c ON p.category_id = c.category_id
                JOIN stock s ON p.product_id = s.product_id
                WHERE p.is_active = 1
                ORDER BY stock_value DESC
            """)
            inventory_report = cursor.fetchall()

            cursor.execute("""
                SELECT movement_type, SUM(quantity) AS total_quantity
                FROM stock_movements
                GROUP BY movement_type
            """)
            movement_summary = cursor.fetchall()

        return render_template(
            "reports.html",
            inventory_report=inventory_report,
            movement_summary=movement_summary
        )

    finally:
        connection.close()


# -------------------------
# RUN APPLICATION
# -------------------------

if __name__ == "__main__":
    app.run(debug=True)
