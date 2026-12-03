import json
import random
import string

class Bank:
    database = "data.json"
    data = [] #dummy data

    with open("data.json","r") as fs:
        data = json.loads(fs.read())


    @classmethod
    def __update(cls):
        with open(cls.database,"w") as fs:
            fs.write(json.dumps(cls.data, indent=4))  
            
    @classmethod
    def __generate_account(cls):
        digit = random.choices(string.digits, k=3)  
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$^&*", k=1) 
        all = digit + alpha + special

        random.shuffle(all)
        return"".join(all)        

    def CreateAccount(self):
        info = {
            "name" : input("Enter your name: "),
            "age" : int(input("Enter your age: ")),
            "Phone" : int(input("Enter your contact number: ")),
            "email" : input("Enter your email id: "),
            "pin" : int(input("Enter your Pin: ")),
            "account_no" : Bank.__generate_account(),
            "Balance" : 0
        }
        if info["age"] < 18 or len(str(info["pin"])) != 4:
            print("Bank account cnanot be created...")

        else:
            print("Bank Account Created successfully...")
        for keys,value in info.items():
            print(f"{keys} : {value}")
        Bank.data.append(info)
        Bank.__update() 

    def DepositeMoney(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your Pin: "))

        user = [i for i in Bank.data if i["account_no"]==accountno and i["pin"] == pin]

        if user == False:
            print("User does not exists..")
        
        else:
            amount = int(input("Enter ammount to deposit: "))
            if amount > 10000 or amount < 0:
                print("Sorry the amount is too much to deposit")

            else:
                user[0]["Balance"] += amount
                Bank.__update()
                print("Amount deposited successfully..")  

    def WithdrawMoney(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your Pin: "))

        user = [i for i in Bank.data if i["account_no"]==accountno and i["pin"] == pin]

        if user == False:
            print("User does not exists..")
        
        else:
            amount = int(input("Enter ammount to withdraw: "))
            if user[0]["Balance"] < amount:
                print("Insufficent Balance")

            else:
                user[0]["Balance"] -= amount
                Bank.__update()
                print("Amount withdraw successfully..") 

    def ShowDetails(self):
        accountno = input("Enter your account number: ")
        pin = int(input("enter your pin: "))

        user = []
        for i in Bank.data:
            if i["account_no"] == accountno and i["pin"] == pin:
                user.append(i)
                
            if user == False:
                print("No such user exists...")

            else:
                for key, value in user[0].items():
                    print(f"{key}:{value}")

    def updateDetails(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your Pin: "))

        user = []
        for i in Bank.data:
            if i["account_no"] == accountno and i["pin"] == pin:
                user.append(i)

        if user == []:
            print("User does not exists..")  

        else:
            print("you cannot change your account number & balance")

            print("Fill the details for change or leave it empty if no change.") 

            new_info = {
                "name" : input("enter your new name: ") ,
                "age" : input("enter your new age: "),
                "email" : input("enter your updated email: "),
                "pin" : input("enter your new age: "),
                "contact" : input("enter your new contact: ")
            }       

            if new_info["name"] =="":
                new_info["name"] = user[0]["name"]

            if new_info["age"] =="":
                new_info["age"] = user[0]["age"]

            if new_info["email"] =="":
                new_info["email"] = user[0]["email"]  

            if new_info["pin"] =="":
                new_info["pin"] = user[0]["pin"]

            if new_info["contact"] =="":
                new_info["contact"] = user[0]["contact"]     

            new_info["account_no"] =user[0]["account_no"]
            new_info["Balance"] =user[0]["Balance"]       
     

            if type(new_info["age"]) == str:
                new_info["age"] = int(new_info["age"]) 

            if type(new_info["pin"]) == str:
                new_info["pin"] = int(new_info["pin"]) 

            if type(new_info["contact"]) == str:
                new_info["contact"] = int(new_info["contact"])     

            for i in new_info:
                if new_info[i] == user[0][i]:
                    continue
                else:
                    user[0][i] = new_info[i] 

            Bank.__update()
            print("Details updated successfully...")         

    def DeleteUser(self):
            accountno = input("Enter your account number: ")
            pin = int(input("enter your pin: "))
    
            user = []
            for i in Bank.data:
                if i["account_no"] == accountno and i["pin"] == pin:
                    user.append(i)
                                 
            if user == False:
                print("No such user exists...")
    
            else:
                check = input("Do you really want to delete your account (Y/N): ")
                if check == "N" or check == "n":
                    print("Bypassed")
    
                else:
                    Bank.data.remove(user[0])
                    print("User deleted successfully...")
                    Bank.__update()
         

user = Bank()

print("Press 1 for Creating new Bank account: ")
print("Press 2 for depositing amount in bank: ")
print("Press 3 for withdrawing the amount from bank: ")
print("Press 4 for show details: ") 
print("Press 5 for Updating user any user: ") 
print("Press 6 for Deleting any user: ") 

choice = int(input("Enter your choice :- ")) 
if choice == 1:
    user.CreateAccount() 
    # print(user.data)

if choice == 2:
    user.DepositeMoney()
if choice == 3:
    user.WithdrawMoney()    
if choice == 4:
    user.ShowDetails()
if choice == 5:
    user.updateDetails()
if choice == 6:
    user.DeleteUser()
      