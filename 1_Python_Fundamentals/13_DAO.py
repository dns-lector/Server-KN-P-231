# Доступ до даних, DAO
import json
import mysql.connector
import string, random, hashlib

class UserDao :
    def __init__(self, ini_file:str="db.json"):
        try :
            with open(ini_file, "r") as file:
                ini_data = json.load(file)
            self.db_connection = mysql.connector.connect(**ini_data)
        except OSError as err:
            print(err)
            raise err
        except mysql.connector.Error as err:
            print(err)
            raise err


    def install(self) :
        self.__install_user_roles()
        self.__seed_user_roles()
        self.__install_users()
        self.__seed_users()
        self.__install_user_accesses()
        self.__seed_user_accesses()
        self.__install_user_tokens()


    def generate_salt(self, sym_length:int=32) :
        symbols = string.ascii_letters + string.digits
        return "".join( random.choice(symbols) for _ in range(sym_length) )


    def kdf(self, password:str, salt:str, byte_length:int=16) :
        return hashlib.pbkdf2_hmac("SHA256", 
                password.encode(), 
                salt.encode(),
                iterations=1000000, 
                dklen=byte_length
            ).hex()
    

    def __install_user_accesses(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_accesses(
        user_access_id    CHAR(36)    PRIMARY KEY,
        user_id           CHAR(36)    NOT NULL,
        user_access_login VARCHAR(64) NOT NULL UNIQUE,
        user_access_salt  CHAR(32)    NOT NULL,
        user_access_dk    CHAR(32)    NOT NULL,
        user_role_id      VARCHAR(32) NOT NULL DEFAULT 'guest'
        ) ENGINE = InnoDB, 
          DEFAULT CHARSET = utf8mb4, 
          COLLATE utf8mb4_unicode_ci """
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql)
        print("Install user_accesses OK")
    

    def __seed_user_accesses(self):
        sql = """INSERT INTO user_accesses(user_access_id, user_id,
        user_access_login, user_access_salt, user_access_dk, user_role_id     ) 
          VALUES (?,?,?,?,?,?)
        ON DUPLICATE KEY UPDATE
          user_id = VALUES(user_id),
          user_access_login  = VALUES(user_access_login),
          user_access_salt = VALUES(user_access_salt),
          user_access_dk = VALUES(user_access_dk),
          user_role_id = VALUES(user_role_id)"""
        salt = self.generate_salt()
        dk = self.kdf('root', salt)
        with self.db_connection.cursor(prepared=True) as cursor:
            cursor.execute(sql, (
                'd231741c-ed69-11f1-832a-62517600596c',
                '4a837f18-ed64-11f1-832a-62517600596c', 
                'root',
                salt,
                dk,
                'admin'
            ))
            self.db_connection.commit()        
        print("Seed user_accesses OK")    


    def __install_users(self) :
            sql = """CREATE TABLE IF NOT EXISTS users(
            user_id         CHAR(36)     PRIMARY KEY,
            user_name       VARCHAR(128) NOT NULL,
            user_email      VARCHAR(256) NOT NULL, 
            user_created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
            user_deleted_at DATETIME     NULL
            ) ENGINE = InnoDB, 
              DEFAULT CHARSET = utf8mb4, 
              COLLATE utf8mb4_unicode_ci """
            with self.db_connection.cursor() as cursor:
                cursor.execute(sql)
            print("Install users OK")


    def __seed_users(self):
        sql = """INSERT INTO users(user_id, user_name, user_email) 
          VALUES (?,?,?)
        ON DUPLICATE KEY UPDATE
          user_name = VALUES(user_name),
          user_email  = VALUES(user_email)"""
        with self.db_connection.cursor(prepared=True) as cursor:
            cursor.execute(sql, (
                '4a837f18-ed64-11f1-832a-62517600596c', 
                'Кореневий адміністратор', 
                'change.me@default.mail'
            ))
            self.db_connection.commit()        
        print("Seed users OK")    


    def __install_user_roles(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_roles(
        user_role_id          VARCHAR(32)  PRIMARY KEY,
        user_role_description VARCHAR(256) NOT NULL,
        user_role_privileges  CHAR(2)      NOT NULL DEFAULT '00' 
        ) ENGINE = InnoDB, 
          DEFAULT CHARSET = utf8mb4, 
          COLLATE utf8mb4_unicode_ci """
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql)
        print("Install user_roles OK")


    def __seed_user_roles(self):
        sql = """INSERT INTO user_roles(user_role_id,
          user_role_description, user_role_privileges) 
          VALUES (?,?,?)
        ON DUPLICATE KEY UPDATE
          user_role_description = VALUES(user_role_description),
          user_role_privileges  = VALUES(user_role_privileges)"""
        with self.db_connection.cursor(prepared=True) as cursor:
            cursor.executemany(sql, [
                ('admin', 'Системний адміністратор', '99'),
                ('guest', 'Самостійно зареєстрований', '00')
            ])
            self.db_connection.commit()        
        print("Seed user_roles OK")    


    def __install_user_tokens(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_tokens(
        user_token_id  CHAR(36)  PRIMARY KEY,
        user_access_id CHAR(36)  NOT NULL,
        user_token_iat DATETIME  NOT NULL DEFAULT CURRENT_TIMESTAMP,
        user_token_exp DATETIME  NULL     DEFAULT (DATE_ADD(CURRENT_TIMESTAMP, INTERVAL 1 DAY))
        ) ENGINE = InnoDB,
        DEFAULT CHARSET = utf8mb4,
        COLLATE utf8mb4_unicode_ci """
        with self.db_connection.cursor() as cursor:
            cursor.execute(sql)
        print("Install user_tokens OK")



def main() :
    userDao = UserDao()
    userDao.install()
    # print(userDao.kdf('123', '456'))
    # print(userDao.kdf('123', '456'))
    # print(userDao.kdf('123', '456'))


if __name__ == '__main__' :
    main()
    
'''
Users                User_Accesses
user_id              user_access_id  
user_name            user_id
user_email           user_access_login
user_created_at      user_access_salt
user_deleted_at      user_access_dk
                     user_role_id
User_Roles
user_role_id               User_Tokens
user_role_description      user_token_id
user_role_privileges       user_access_id
                           user_token_iat
                           user_token_exp

Д.З. Створити таблицю БД з додатковими даними користувача:
user_data
user_data_id
user_id
user_data_phone
user_data_work_email
user_data_telegram
...
Додати метод до DAO, додати скріншоти 
'''