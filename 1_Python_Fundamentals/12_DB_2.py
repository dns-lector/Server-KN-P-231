# Параметризовані та підготовлені запити

import mysql.connector, json

with open("db.json", "r") as file :
    db_ini = json.load(file)

db_connection = None

def connect_db() :
    global db_connection
    try :
        db_connection = mysql.connector.connect(**db_ini)
    except mysql.connector.Error as err :
        print(err)
    else :
        print("Connection OK")


def param_query() :
    if db_connection is None :
            connect_db()        
            if db_connection is None :
                print("simple_query() stopped due to no connection")
                return
    # Параметризовані запити - це запити, в яких
    # розділяються текст запиту та параметри до нього.
    # Реалізація - на рівні мови програмування
    # Краще підходять для одиничних запитів з параметрами
    # ненадійного походження
    # До SQL запиту додаються плейсхолдери (%s), а метод
    # виконання cursor.execute приймає два параметри, другий 
    # з яких є кортежем - заповнювачем плейсхолдерів  
    sql = "SELECT DATEDIFF(CURRENT_DATE, %s) AS DAYS" 
    try:
        with db_connection.cursor(dictionary=True) as cursor:
            cursor.execute(sql, ('2026-01-01',)) # ключ словника формується саме
            row = next(cursor)                   # так, як зазначено у запиті.
            print(row)                           # Перетворення case (розмір літер)
    except mysql.connector.Error as err :        # не здійснюється
        print(err) 


def prepared_query() :
    if db_connection is None :
            connect_db()        
            if db_connection is None :
                print("simple_query() stopped due to no connection")
                return
    # Підготовлені запити - це запити які виконуються 
    # у два етапи: підготовка, та виконання з передачею параметрів.
    # Реалізація - на рівні СУБД
    # Краще підходить для багаторазових запитів з однаковим
    # текстом, але різними параметрами
    # У тексті запиту замість плейсхолдерів - "?"
    # При створенні курсора зазначаємо prepared=True
    # Параметри - аналогічно у cursor.execute   
    sql = "SELECT DATEDIFF(CURRENT_DATE, ?) AS DAYS" 
    try:
        with db_connection.cursor(dictionary=True, prepared=True) as cursor:
            cursor.execute(sql, ('2026-01-01',)) # без багаторазового виконання
            row = next(cursor)                   # підготовлені запити є менш
            print(row)                           # ефективними за звичайні
            cursor.execute(sql, ('2026-11-01',)) # 
            row = next(cursor)                   # 
            print(row)                           # 
    except mysql.connector.Error as err :        # 
        print(err) 


def main():
    param_query()
    print("--------")
    prepared_query()


if __name__ == "__main__":
    main()

'''
Д.З. Реалізувати взаємодію з користувачем:
користувач вводить дату,
вона передається до запиту БД (на визначення кількості днів від початку року)
Виводиться повідомлення про кількість днів.
Виконати попередню перевірку введених даних
* визначати дату початку року програмно
'''