#!C:\Python\Python313\python.exe

# Диспетчер доступу (Access Manager, ДД) - частина вимог до
# інформаційних систем, зокрема, веб-сайтів, регламентована
# нормативною документацією у сфері технічного
# захисту інформації (НД ТЗІ).
# ДД - невеликий модуль, через який проходять усі запити до
# системи, які призводять до зміни її стану. Для веб-систем
# це, формально, всі запити.
# У той же час, маршрутизація сервера може призводити до того,
# що пряме звернення до файлів чи директорій запускає чи
# відкриває їх одразу, без переходу до ДД. Запобігання цьому -
# редагування конфігурації серверу, для Apache це окремий
# файл .htaccess
# Але повна переадресація на ДД робить це у т.ч. і для 
# статичних ресурсів: зображень, JS, CSS файлів тощо. 
# 
import sys, io

# sys.stdout = codecs.getwriter('utf8')(sys.stdout.detach())
# sys.stdin  = codecs.getreader('utf8')(sys.stdin.detach())
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8")
sys.stdin  = io.TextIOWrapper(sys.stdin.buffer,  "utf-8")

# Передача параметрів
# В режимі CGI дані про запит збираються в оточенні запуска скрипта
# (environment): os.environ у форматі ключ:значення
# При цьому передається багато чутливої інформації.
# З метою її убезпечення лишаємо у програмі тільки необхідні дані  
import os

def quit() :
    sys.stdout.flush()  # Передаємо буфер обміну            
    os._exit(0)         # Примусово зупиняємо скрипт            


request = {k: v for k,v in os.environ.items() if k in (
    'REQUEST_METHOD','REQUEST_URI','QUERY_STRING'
) or k.startswith('HTTP_')}
# env = "<br>".join(f"{k} = {v}" for k,v in request.items())

# параметри запиту (query params) знаходяться у QUERY_STRING
# контроль роботи ДД - наявність серед параметрів того, що 
# закладений у .htaccess: access-token=123
query_params = {k: v for k,v in (
    x.split('=', 1) if '=' in x else (x, None)
    for x in request['QUERY_STRING'].split('&'))}  
# qp = "<br>".join(f"{k} = {v}" for k,v in query_params.items())

if query_params.get('access-token', None) != '123' :
    print('Status: 403 Forbidden\n') # Заголовок Status змінює код відповіді
    quit()    


# Після перевірки на правильність доступу вилучаємо шлях запиту
# та перевіряємо на те, що це є статичним ресурсом (файлом)
# З метою відокремлення усіх наявних файлів від доступу як до 
# статичних, усі статичні файли розміщуємо в окремій директорії
# ./static/
# Але додатково перевіряємо, що це не є директорія, а також
# що шлях не має символів обходу "../" "..\"
path = request['REQUEST_URI'].split('?', 1)[0]
if '.' in path and not path.endswith(('/', '\\')) :
    if "../" in path or "..\\" in path :
        print('Status: 400 Bad Request\n')
        quit()
    # формуємо тип контенту + обмежуємо формати файлів
    media_types = {
        '.png' : 'image/png',
        '.jpg' : 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.js'  : 'text/javascript',
        '.css' : 'text/css',
        '.html': 'text/html',
    }
    ext = path[path.rindex('.'):]
    if ext in media_types :
        # перевірка наявності файлу - спроба його відкриття
        try:
            with open(f"./static{path}", "rb") as file :
                sys.stdout.buffer.write(f"Content-Type: {media_types[ext]}\r\n\r\n".encode())
                sys.stdout.buffer.write(file.read())
        except:
            pass      
        else:
            quit()
# -- кінець роботи зі статичними файлами

# Внутрішня маршрутизація - визначення контролеру, методу тощо
# приклади: /ctrl/action/{id}, /lang/ctrl/slug, /ctrl?params 

sys.stdout.buffer.write(b"Content-Type: text/html; charset=utf-8\r\n\r\n")
with open("./views/am.html", "rb") as file :
    sys.stdout.buffer.write(file.read())

# print(env, '<br/>', qp, "<hr/>", path, ext)



# Д.З. CGI: Удосконалити роботу з query params: передбачити
# можливість формування масиву (list) за умови дублювання
# ключа параметру: ?x=10&x=20&y=30 -> x:[10,20], y:30 