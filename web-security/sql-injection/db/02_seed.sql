-- 실습용 가짜 데이터 (실존 인물·정보 아님)
-- supermarket과 tom의 구매 기록은 원본 실습 데이터 그대로, 나머지는 재현용으로 추가
USE mytest;
GO

INSERT INTO supermarket VALUES (1, N'과일',   N'자몽',     N'마트',   1500);
INSERT INTO supermarket VALUES (2, N'음료수', N'망고주스', N'편의점', 1000);
INSERT INTO supermarket VALUES (3, N'음료수', N'식혜',     N'시장',   1000);
INSERT INTO supermarket VALUES (4, N'과자',   N'머랭쿠키', N'카페',   3000);

INSERT INTO order_record VALUES (1, 'tom',   1, 3, '2021-01-01');
INSERT INTO order_record VALUES (2, 'tom',   3, 1, '2021-01-02');
INSERT INTO order_record VALUES (3, 'tom',   3, 2, '2021-01-03');
INSERT INTO order_record VALUES (4, 'alice', 2, 2, '2021-01-02');
INSERT INTO order_record VALUES (5, 'alice', 4, 1, '2021-01-04');

INSERT INTO secret_member VALUES ('tom',   '900101-1000000', 'tom@example.com');
INSERT INTO secret_member VALUES ('alice', '920202-2000000', 'alice@example.com');
GO
