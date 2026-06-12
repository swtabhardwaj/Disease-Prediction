from tkinter import*
class Login_system:
    def __init__(self,root):
        self.root = root
        self.root.title("Login System")
        self.root.geometry("1350x700+0+0")
        #===images=============
        self.phn_image = PhotoImage("phn.png")


root = Tk()
obj = Login_system(root)
root.mainloop()