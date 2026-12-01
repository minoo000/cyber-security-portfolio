-- SQL Injection 실습용 스키마 (MSSQL)
-- supermarket, order_record: 원본 실습 때 만든 테이블 구조 그대로 (한글 깨짐 방지를 위해 N 타입만 사용)
-- secret_member, escape_test: 원본 정의가 남아 있지 않아 코드·발표자료를 보고 재구성

IF DB_ID('mytest') IS NULL
    CREATE DATABASE mytest;
GO

USE mytest;
GO

-- 판매 상품
CREATE TABLE supermarket (
    food_no    INT       NULL,
    category   NCHAR(20) NULL,
    food_name  NCHAR(30) NULL,
    company    NCHAR(20) NULL,
    price      INT       NULL
);

-- 회원별 구매 기록 (취약한 조회 페이지가 읽는 테이블)
CREATE TABLE order_record (
    order_no   INT,
    member_id  CHAR(20),
    food_no    INT,
    buy_count  INT,
    buy_date   DATETIME
);

-- 공격자가 UNION으로 빼내는 대상: 조회 페이지와 무관한 민감 정보 테이블
CREATE TABLE secret_member (
    member_id      VARCHAR(20)  NOT NULL PRIMARY KEY,
    member_number  VARCHAR(20)  NOT NULL,
    email          VARCHAR(100) NOT NULL
);

-- INSERT 파라미터 바인딩 실험용 (app/insert_prepared_statement.py)
CREATE TABLE escape_test (
    input_text  NVARCHAR(200) NOT NULL
);
GO
