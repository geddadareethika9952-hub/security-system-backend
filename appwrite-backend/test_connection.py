from appwrite.services.users import Users
from app.core.appwrite import client

users = Users(client)

try:
    result = users.list()

    print("APPWRITE CONNECTION SUCCESS")
    print("Users response:", result)

except Exception as e:
    print("APPWRITE CONNECTION FAILED")
    print(e)