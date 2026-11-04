# Робота з файлами
# При роботі з файлами розрізняють дві ситуації:
# - робота з файловою системою (пошук, копіювання,
#     видалення файлів та директорій тощо)
# - робота з даними, що зберігаються у файлах
#  
def write_file() :
    '''Приклад роботи з файлом без автоматичного 
    управління ресурсами'''
    file = None
    try :
        file = open("data_1.txt", "w")
        file.write("Latin charset data\n")
        file.write("Кириличні дані\n")
        file.flush()
    except OSError as err :
        print("write_file():", err)
    else :
        print("File write OK")
    finally :
        if file != None :
            file.close()


def write_file_2() :
    '''Ілюстрація роботи з ресурсним блоком, який
    автоматично звільняє ресурс після завершення'''
    try :
        with open("data_2.txt", "w") as file :
            file.write('# Дані для підключення БД\n')
            file.write('host:localhost\n')
            file.write('port : 3306\n')
            file.write(' user :user_231 # логін\n')
            file.write(' pass: pass_231 # пароль\n')
            file.write('# БД за замовчанням\n')
            file.write('scheme: server_231\r\n')
    except OSError as err:
        print("write_file_2():", err)
    else :
        print("File write OK")


def main() :
    write_file()
    write_file_2()


if __name__ == '__main__' :
    main()
