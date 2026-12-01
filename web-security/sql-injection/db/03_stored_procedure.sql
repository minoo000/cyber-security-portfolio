-- 패치 2: 저장 프로시저
-- 입력값은 @member_id 파라미터로만 들어가고 SQL 문장 구조에는 섞이지 않는다.
-- 주의: 프로시저 안에서 EXEC('...' + @member_id + '...')처럼 동적 SQL을 만들면 다시 취약해진다.
USE mytest;
GO

CREATE OR ALTER PROCEDURE Select_Buy_Items
    @member_id VARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;

    SELECT o.member_id, s.food_name, o.buy_count, o.buy_date,
           s.price, (s.price * o.buy_count) AS total_price
    FROM order_record o (NOLOCK)
    JOIN supermarket s (NOLOCK) ON s.food_no = o.food_no
    WHERE o.member_id = @member_id
    ORDER BY o.buy_count DESC;
END
GO

-- 앱 계정은 프로시저 실행 권한만 주고 테이블 직접 조회는 막는 것이 이상적이다.
-- GRANT EXECUTE ON Select_Buy_Items TO pyuser;
