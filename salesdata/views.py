from django.shortcuts import render
import mysql.connector as sql

# Create your views here.
def index (request):
    if request.method == 'POST':
        from_date = request.POST.get('from_date')
        to_date = request.POST.get('to_date')
        search_type = request.POST.get('search_type')

        if to_date:
            # print(fetch_bill_range(from_date, to_date, search_type))
            return render(request, 'salesdata/index.html', {'bills': fetch_bill_range(from_date, to_date, search_type), "search_type": search_type})
        else:
            # print(fetch_bill_one(from_date, search_type))

            return render(request, 'salesdata/index.html', {'bills': fetch_bill_one(from_date, search_type), "search_type": search_type})
    return render(request, 'salesdata/index.html')

def fetch_bill_one(from_date, search_type):
    con = sql.connect(host="localhost", user="root", password="sarathi@2002", database="billing")
    cursor =con.cursor(dictionary=True)
    query = f"SELECT * FROM tbl_bill WHERE date = '{from_date}' ORDER BY {search_type} DESC;"
    cursor.execute(query)
    result = cursor.fetchall()
    con.commit()
    cursor.close()
    return result

def fetch_bill_range(from_date, to_date, search_type):
    con = sql.connect(host="localhost", user="root", password="sarathi@2002", database="billing")
    cursor =con.cursor(dictionary=True)
    query = f"""
    SELECT * FROM tbl_bill WHERE date BETWEEN '{from_date}' AND '{to_date}' ORDER BY {search_type} DESC"""
    cursor.execute(query)
    result = cursor.fetchall()
    con.commit()
    cursor.close()
    return result