"""INSERT에도 파라미터 바인딩 적용.

작은따옴표가 들어간 입력(예: tom' --)을 넣어도 문장이 깨지지 않고
입력 그대로 escape_test 테이블에 저장되는지 확인하는 실험.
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
    
    search_sql = "insert into escape_test values(?)"
    
    if search_text:
        cursor.execute(search_sql, search_text)
        cursor.commit()  # 원본 실습 코드에는 commit이 없어 INSERT가 실제로 저장되지 않았음
        result_rows = [["insert 함", search_text, "", "", "", ""]]
    else:
        result_rows = [["아무것도 안함", "", "", "", "", ""]]

    return render_template("sql_injection.html", rows = result_rows,
        search_text = search_text, sql_query = search_sql)


# 이 웹서버는 127.0.0.1 주소, 포트 5000번에서 동작하며, 에러를 자세히 표시한다 
if __name__ == "__main__":
    app.run(host='127.0.0.1', port=5000, debug=True)
