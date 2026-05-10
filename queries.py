import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="university",
    user="admin",
    password="admin123"
)
cur = conn.cursor()

def print_table(title, cur, query, params=None):
    print(f"\n{'='*70}")
    print(f"  {title}")
    print('='*70)
    if params:
        cur.execute(query, params)
    else:
        cur.execute(query)
    rows = cur.fetchall()
    cols = [desc[0] for desc in cur.description]
    col_widths = [max(len(str(col)), max((len(str(r[i])) for r in rows), default=0))
                  for i, col in enumerate(cols)]
    header = " | ".join(str(col).ljust(col_widths[i]) for i, col in enumerate(cols))
    print(header)
    print("-" * len(header))
    for row in rows:
        print(" | ".join(str(val).ljust(col_widths[i]) for i, val in enumerate(row)))
    print(f"  Рядків: {len(rows)}")

print_table("ТАБЛИЦЯ: Факультети",
    cur, "SELECT * FROM Факультети ORDER BY id_факультету;")

print_table("ТАБЛИЦЯ: Студенти",
    cur, "SELECT код_студента, прізвище, імя, курс, факультет, група, чи_є_старостою FROM Студенти ORDER BY код_студента;")

print_table("ТАБЛИЦЯ: Предмети",
    cur, "SELECT * FROM Предмети ORDER BY код_предмету;")

print_table("ТАБЛИЦЯ: Складання іспитів",
    cur, """
    SELECT сі.код_складання, сі.дата_складання,
           с.прізвище || ' ' || с.імя AS студент,
           п.назва AS предмет, сі.отримана_оцінка
    FROM Складання_іспитів сі
    JOIN Студенти с ON сі.код_студента = с.код_студента
    JOIN Предмети п ON сі.код_предмету = п.код_предмету
    ORDER BY сі.дата_складання;
""")

print_table("ЗАПИТ 1: Всі студенти-старости (відсортовано за прізвищем)",
    cur, """
    SELECT прізвище, імя, по_батькові, факультет, група
    FROM Студенти
    WHERE чи_є_старостою = TRUE
    ORDER BY прізвище;
""")

print_table("ЗАПИТ 2: Середній бал кожного студента",
    cur, """
    SELECT с.прізвище || ' ' || с.імя AS студент,
           ROUND(AVG(сі.отримана_оцінка), 2) AS середній_бал
    FROM Студенти с
    JOIN Складання_іспитів сі ON с.код_студента = сі.код_студента
    GROUP BY с.код_студента, с.прізвище, с.імя
    ORDER BY середній_бал DESC;
""")

print_table("ЗАПИТ 3: Загальна кількість годин на кожен предмет (підсумок)",
    cur, """
    SELECT назва, кількість_годин_за_семестр,
           кількість_семестрів, загальна_кількість_годин
    FROM Предмети
    ORDER BY загальна_кількість_годин DESC;
""")

subject_name = 'Програмування'
print_table(f"ЗАПИТ 4: Успішність студентів з предмету '{subject_name}' (параметр)",
    cur, """
    SELECT с.прізвище || ' ' || с.імя AS студент,
           сі.отримана_оцінка, сі.дата_складання
    FROM Складання_іспитів сі
    JOIN Студенти с ON сі.код_студента = с.код_студента
    JOIN Предмети п ON сі.код_предмету = п.код_предмету
    WHERE п.назва = %s
    ORDER BY сі.отримана_оцінка DESC;
""", (subject_name,))

print_table("ЗАПИТ 5: Кількість студентів на кожному факультеті (підсумок)",
    cur, """
    SELECT факультет, COUNT(*) AS кількість_студентів
    FROM Студенти
    GROUP BY факультет
    ORDER BY кількість_студентів DESC;
""")

print_table("ЗАПИТ 6: Оцінки кожного студента з кожного предмету (перехресний)",
    cur, """
    SELECT с.прізвище || ' ' || с.імя AS студент,
           п.назва AS предмет,
           сі.отримана_оцінка,
           сі.дата_складання
    FROM Студенти с
    JOIN Складання_іспитів сі ON с.код_студента = сі.код_студента
    JOIN Предмети п ON сі.код_предмету = п.код_предмету
    ORDER BY с.прізвище, п.назва;
""")

cur.close()
conn.close()
