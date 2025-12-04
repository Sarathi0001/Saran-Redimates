from django.shortcuts import render, redirect
import mysql.connector as sql

# Create your views here.
def index(request):
    session(request)
    if request.method == "POST":
        print(request.POST.get("product_id"))

        con = sql.connect(host = "localhost",
        user = "root",
        password = "sarathi@2002",
        database = "billing")
        cursor = con.cursor()
        query = "sp_product_delete"
        params = (int(request.POST.get("product_id")),)
        cursor.callproc(query, params)
        con.commit()
        cursor.close()
        
    con = sql.connect(host = "localhost", user = "root", password = "sarathi@2002", database = "billing")
    cursor = con.cursor(dictionary = True)
    cursor.execute("SELECT * FROM tbl_product")
    result = cursor.fetchall()
    con.commit()
    cursor.close()
    return render(request, "product/index.html", {"products" : result})

def add(request):
    session(request)
    if request.method == "POST":
        group = request.POST.get("group")
        brand = request.POST.get("brand")
        size = request.POST.get("size")
        purcharse_price = request.POST.get("purcharse_price")
        min_price = request.POST.get("min_price")
        sale_price = request.POST.get("sale_price")
        stock = request.POST.get("stock")
        stock_value = request.POST.get("stock_value")
        stock_profit = request.POST.get("stock_profit")
        profit = request.POST.get("profit")
        print(group, brand, size, purcharse_price, min_price, sale_price, stock, stock_value, stock_profit, profit)

        con = sql.connect(host = "localhost", user = "root", password = "sarathi@2002", database = "billing")
        query = "sp_product_insert"
        parms = (group, brand, size, purcharse_price, min_price, sale_price, stock, stock_value, stock_profit, profit)
        cursor = con.cursor()
        cursor.callproc(query, parms)
        con.commit()
        cursor.close()
    return render(request, "product/add.html")
    
def edit(request, product_id):
    session(request)
    print(id)
    if request.method == "POST":
        purcharse_price = request.POST.get("purcharse_price")
        min_price = request.POST.get("min_price")
        sale_price = request.POST.get("sale_price")
        stock = request.POST.get("stock")
        stock_value = request.POST.get("stock_value")
        stock_profit = request.POST.get("stock_profit")
        profit = request.POST.get("profit")
        print(purcharse_price, min_price, sale_price, stock, stock_value, stock_profit, profit)

        con = sql.connect(host = "localhost", user = "root", password = "sarathi@2002", database = "billing")
        query = "sp_product_update"
        parms = (product_id, purcharse_price, min_price, sale_price, stock, stock_value, stock_profit, profit)
        cursor = con.cursor()
        cursor.callproc(query, parms)
        con.commit()
        cursor.close()
        return redirect("/product")

    con = sql.connect(host = "localhost", user = "root", password = "sarathi@2002", database = "billing")
    cursor = con.cursor(dictionary = True)
    query = "SELECT * FROM tbl_product WHERE product_id = %s"
    params = (product_id,)
    cursor.execute(query,params)
    result = cursor.fetchone()
    # print(result)
    con.commit()
    cursor.close()
    return render(request, "product/edit.html", {"product" : result})

def session(request):
    try:
        if request.session["session-key"] != "%2z!?rF^B!NsP%qhDos23Lt}>iTtrBNh":
            return redirect("/")
    except:
        return redirect("/")