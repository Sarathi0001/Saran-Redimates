from django.shortcuts import render, redirect
from django.http import HttpResponse
import mysql.connector as sql
from datetime import datetime


# ------------------------------ DB CONNECTION ------------------------------
def db():
    return sql.connect(
        host="localhost",
        user="root",
        password="sarathi@2002",
        database="billing"
    )


# ------------------------------ COMMON FUNCTIONS ------------------------------
def find_counter(product_id):
    con = db()
    cursor = con.cursor(dictionary=True)
    cursor.execute("SELECT product_id FROM tbl_counter WHERE product_id=%s", (product_id,))
    result = cursor.fetchone()
    cursor.close()
    con.close()
    return result


def find_bills(bill_no, product_id):
    con = db()
    cursor = con.cursor(dictionary=True)
    cursor.execute("SELECT product_id FROM tbl_bill WHERE bill_no=%s AND product_id=%s",
                   (bill_no, product_id))
    result = cursor.fetchone()
    cursor.close()
    con.close()
    return result


def find_product(product_id):
    con = db()
    cursor = con.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tbl_product WHERE product_id=%s", (product_id,))
    result = cursor.fetchone()
    cursor.close()
    con.close()
    return result


def counter():
    con = db()
    cursor = con.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tbl_counter")
    result = cursor.fetchall()
    cursor.close()
    con.close()
    return result


def bills(bill_no):
    con = db()
    cursor = con.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tbl_bill WHERE bill_no=%s", (bill_no,))
    result = cursor.fetchall()
    cursor.close()
    con.close()
    return result


# ---------------------------------------------------------------------------
#                             SALE INVOICE - INDEX
# ---------------------------------------------------------------------------
def index(request):

    if request.method == 'POST':

        product_id = request.POST.get('product_id')
        add_cart = request.POST.get('add_cart')
        edit_cart = request.POST.get('edit_cart')
        delete_cart = request.POST.get('delete_cart')
        save_invoice = request.POST.get('save_invoice')
        delete_cart_all = request.POST.get('delete_cart_all')

        # ------------------------- DELETE ALL -------------------------
        if delete_cart_all:
            con = db()
            cursor = con.cursor()
            cursor.callproc("sp_counter_delete_all")
            con.commit()
            cursor.close()
            con.close()
            return render(request, "saleinvoice/index.html", {"products": counter()})

        # ------------------------- SAVE INVOICE -------------------------
        if save_invoice:

            if not counter():
                return HttpResponse("<script>alert('Please Add Product'); location.replace('/sale-invoice')</script>")

            con = db()
            cursor = con.cursor()

            cursor.execute("SELECT bill_no FROM tbl_bill ORDER BY bill_no DESC LIMIT 1")
            row = cursor.fetchone()
            bill_no = 1 if row is None else row[0] + 1

            now = datetime.now()
            date = now.strftime("%y-%m-%d")
            time = now.strftime("%I:%M %p")

            # INSERT from counter INTO tbl_bill
            cursor.execute(f"""
                INSERT INTO tbl_bill (
                    bill_no, date, time, product_id, `group`, brand, size, 
                    purcharse_price, min_price, sale_price, quantity, amount, profit
                )
                SELECT {bill_no}, '{date}', '{time}', product_id, `group`, brand, size, 
                       purcharse_price, min_price, sale_price, quantity, amount, profit
                FROM tbl_counter
            """)

            # UPDATE PRODUCT STOCKS
            cursor.execute("""
                UPDATE tbl_product p 
                JOIN tbl_counter c ON p.product_id = c.product_id
                SET 
                    p.stock = p.stock - c.quantity,
                    p.stock_value = p.purcharse_price * (p.stock - c.quantity),
                    p.stock_profit = p.min_price * (p.stock - c.quantity),
                    p.profit = p.stock_profit - p.stock_value
            """)

            cursor.execute("DELETE FROM tbl_counter")
            con.commit()
            cursor.close()
            con.close()

            return redirect('/sale-invoice')

        # ------------------------- EDIT CART -------------------------
        if edit_cart:
            try:
                e_product_id = request.POST.get('e_product_id')
                purcharse_price = int(request.POST.get('e_purcharse_price'))
                sale_price = int(request.POST.get('e_sale_price'))
                quantity = int(request.POST.get('e_quantity'))
                amount = int(request.POST.get('e_amount'))

                profit = amount - (purcharse_price * quantity)

                con = db()
                cursor = con.cursor()
                cursor.callproc("sp_counter_update",
                                (e_product_id, sale_price, quantity, amount, profit))
                con.commit()
                cursor.close()
                con.close()

            except Exception as e:
                return HttpResponse(f"<script>alert('Error: {e}'); history.back();</script>")

            return render(request, "saleinvoice/index.html", {"products": counter()})

        # ------------------------- DELETE CART ITEM -------------------------
        if delete_cart:
            d_product_id = request.POST.get('d_product_id')
            con = db()
            cursor = con.cursor()
            cursor.callproc("sp_counter_delete", (d_product_id,))
            con.commit()
            cursor.close()
            con.close()

            return render(request, "saleinvoice/index.html", {"products": counter()})

        # ------------------------- ADD CART -------------------------
        if add_cart:
            try:
                a_product_id = request.POST.get('a_product_id')
                group = request.POST.get('group')
                brand = request.POST.get('brand')
                size = request.POST.get('size')
                purcharse_price = int(request.POST.get('purcharse_price'))
                min_price = request.POST.get('min_price')
                sale_price = int(request.POST.get('sale_price'))
                quantity = int(request.POST.get('quantity'))
                amount = int(request.POST.get('amount'))

                profit = amount - (purcharse_price * quantity)

                con = db()
                cursor = con.cursor()
                cursor.callproc(
                    "sp_counter_insert",
                    (a_product_id, group, brand, size,
                     purcharse_price, min_price, sale_price,
                     quantity, amount, profit)
                )
                con.commit()
                cursor.close()
                con.close()

            except Exception as e:
                return HttpResponse(f"<script>alert('Error: {e}'); history.back();</script>")

            return render(request, "saleinvoice/index.html", {"products": counter()})

        # ------------------------- FIND PRODUCT -------------------------
        add_product = find_product(product_id)

        if not add_product:
            return HttpResponse("<script>alert('Product not Found'); location.replace('/sale-invoice');</script>")

        if find_counter(product_id):
            return HttpResponse("<script>alert('Product already added'); location.replace('/sale-invoice');</script>")

        return render(request, "saleinvoice/index.html", {
            "add_product": add_product,
            "products": counter()
        })

    # GET REQUEST
    return render(request, "saleinvoice/index.html", {"products": counter()})


# ---------------------------------------------------------------------------
#                        SALE INVOICE - EDIT EXISTING BILL
# ---------------------------------------------------------------------------
def edit(request, bill_no):

    if request.method == 'POST':

        product_id = request.POST.get('product_id')
        add_cart = request.POST.get('add_cart')
        edit_cart = request.POST.get('edit_cart')
        delete_cart = request.POST.get('delete_cart')
        delete_all = request.POST.get('delete_cart_all')

        # ------------------------- DELETE ALL -------------------------
        if delete_all:
            con = db()
            cursor = con.cursor()
            cursor.callproc("sp_bill_delete_all",[int(bill_no)])
            con.commit()
            cursor.close()
            con.close()
            return redirect("/sales-data/")

        # ------------------------- EDIT BILL PRODUCT -------------------------
        if edit_cart:
            try:
                pid = request.POST.get('e_product_id')
                bill_id = request.POST.get('e_bill_id')

                purcharse_price = int(request.POST.get('e_purcharse_price'))
                sale_price = int(request.POST.get('e_sale_price'))
                qty = int(request.POST.get('e_quantity'))
                old_qty = int(request.POST.get('e_old_quantity'))
                amount = int(request.POST.get('e_amount'))

                profit = amount - (purcharse_price * qty)

                con = db()
                cursor = con.cursor()
                cursor.callproc("sp_bill_update",
                                (pid, bill_id, sale_price, qty, old_qty, amount, profit))
                con.commit()
                cursor.close()
                con.close()

            except Exception as e:
                return HttpResponse(f"<script>alert('Error: {e}'); history.back();</script>")

            return render(request, "saleinvoice/edit.html", {"products": bills(bill_no)})

        # ------------------------- DELETE ITEM -------------------------
        if delete_cart:
            pid = request.POST.get('d_product_id')
            bill_id = request.POST.get('d_bill_id')
            qty = request.POST.get('d_quantity')

            con = db()
            cursor = con.cursor()
            cursor.callproc("sp_bill_delete", (pid, bill_id, qty))
            con.commit()
            cursor.close()
            con.close()

            return render(request, "saleinvoice/edit.html", {"products": bills(bill_no)})

        # ------------------------- FIND PRODUCT -------------------------
        add_product = find_product(product_id)

        if not add_product:
            return HttpResponse(f"<script>alert('Product not Found'); location.replace('/sale-invoice/{bill_no}')</script>")

        if find_bills(bill_no, product_id):
            return HttpResponse(f"<script>alert('Product already added'); location.replace('/sale-invoice/{bill_no}')</script>")

        return render(request, "saleinvoice/edit.html", {
            "add_product": add_product,
            "products": bills(bill_no)
        })

    # GET REQUEST
    return render(request, "saleinvoice/edit.html", {"products": bills(bill_no)})
