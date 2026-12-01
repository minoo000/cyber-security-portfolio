"""취약한 구매내역 조회 페이지.

검색어를 SQL 문자열에 그대로 이어 붙인다 → SQL Injection 가능.
공격 재현 방법은 README의 "2. 공격 재현" 참고.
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

    search_sql = "select o.member_id, s.food_name, o.buy_count, o.buy_date, " \
                 "s.price, (s.price * o.buy_count) " \
                 "total_price from order_record o(nolock) " + \
                 "join supermarket s(nolock) " + \
                 "on s.food_no = o.food_no " + \
                 "where o.member_id = '" + search_text + "' " + \
                 "order by o.buy_count desc"

    cursor.execute(search_sql)
    result_rows = cursor.fetchall()

    return render_template("sql_injection.html", rows=result_rows,
                           search_text=search_text, sql_query=search_sql)


# 이 웹서버는 127.0.0.1 주소, 포트 5000번에서 동작하며, 에러를 자세히 표시한다 
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
