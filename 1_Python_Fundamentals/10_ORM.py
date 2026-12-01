# ORM, API, JSON
# ORM - Object Relation Mapping - відображення даних
#  та їх зв'язків на об'єкти та їх зв'язки
#  
# Віртуальне оточення Python - спосіб відокремлення проєктів
# з їх налаштуваннями та бібліотеками. Створюється як окрема
# директорія з локальними виконавчими кодами (Python) та
# додатковими модулями (бібліотеками). Традиційно вилучається
# з репозиторію (.gitignore). Для того щоб створити в.оточення
# подається команда 
# > python -m venv .venv
# якщо є декілька python, то може знадобитись прямо вказати 
# на конкретну версію
# > &"C:\path-to-python\python.exe" -m venv .venv
# Після встановлення оточення необхідно активувати.
# > .venv/Scripts/Activate.ps1  (для PowerShell)
# При цьому змінюється промпт
# (.venv) PS 
# Активація потрібна при кожній новій роботі з проєктом,
# часто IDE може автоматично активувати оточення (але
# слід переконатись - за видом промпта).  

# pip install requests
import requests, json
nbu_url = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json"


class NbuRate :
    '''
    {
        "r030": 840,
        "txt": "Долар США",
        "rate": 45.0811,
        "cc": "USD",
        "exchangedate": "24.11.2026",
        "special": "N"
    },
    '''

    def __init__(self, nbu_rate:dict|None=None,
                 r030:int|None=None, txt:str|None=None, rate:float|None=None, 
                 cc:str|None=None, exchangedate:str|None=None, special:str|None=None):
        if nbu_rate is None :
            nbu_rate = {}
            
        self.r030 = _t if (_t := nbu_rate.get("r030", None)) is not None else r030
        self.txt = _t if (_t := nbu_rate.get("txt", None)) is not None else txt
        self.rate = _t if (_t := nbu_rate.get("rate", None)) is not None else rate
        self.cc = _t if (_t := nbu_rate.get("cc", None)) is not None else cc
        self.exchangedate = _t if (_t := nbu_rate.get("exchangedate", None)) is not None else exchangedate
        self.special = _t if (_t := nbu_rate.get("special", None)) is not None else special
        


    def __str__(self):
        return "%s (%s): %f UAH" % (self.cc, self.txt, self.rate)




def main() :
    #response = requests.get(nbu_url)
    #data = response.json()
    with open("exchange.json", "r") as file:
        data = json.load(file)
    print("Loaded", len(data), "rates")
    rates = (NbuRate(r) for r in data)
    fragment = input("search: ")
    # реалізувати пошук
    print( *(r for r in rates if fragment in r.txt), sep='\n')


if __name__ == "__main__":
    main()

'''
Д.З. Запитати в користувача бажану дату, на яку потрібний курс
Перевірити, що це дата з минулого
Використати АРІ https://bank.gov.ua/ua/open-data/api-dev
з курсом на задану дату
Розширити можливість пошуку, включити пошук за скороченою
назвою (USD)
'''