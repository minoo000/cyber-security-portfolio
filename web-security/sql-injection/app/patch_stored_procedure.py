"""패치 2: Stored Procedure.

쿼리는 DB의 Select_Buy_Items 프로시저(db/03_stored_procedure.sql)에 두고,
앱은 검색어를 프로시저 파라미터로만 넘긴다.
"""
from flask import Flask, render_template, request
from db import get_cursor  # 접속 정보는 .env에서 읽음 (app/db.py)


cursor = get_cursor() 

# flask 웹서버를 실행함
app = Flask(__name__)

@app.route("/item_search", methods=["GET", "POST"])
def item_search():
    search_text = ""
    
    if request.method == "POST":
        search_text = request.form["searchText"]
    
    search_sql = "{CALL Select_Buy_Items (?)}"

    cursor.execute(search_sql, search_text)  
    result_rows = cursor.fetchall()

    return render_template("sql_injection.html", rows = result_rows,
        search_text = search_text, sql_query = search_sql)


# 이 웹서버는 127.0.0.1 주소, 포트 5000번에서 동작하며, 에러를 자세히 표시한다 
if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000, debug=True)
