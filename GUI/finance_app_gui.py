import tkinter as tk
from tkinter import filedialog
import data_manage as dm
import Database.database_manage as dbm
import helper_functions as hf
import finance_app as fa


class App:
    def __init__(self, root):

        self.root = root
        width= self.root.winfo_screenwidth()               
        height= self.root.winfo_screenheight()               
        self.root.geometry("%dx%d" % (width, height))

        self.root.title("Personal Finance Application")

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=0, minsize= 50)

        self.root.rowconfigure(1, weight=1)

        self.header_lbl = tk.Label(master=self.root, text="Personal Finance App")
        self.header_lbl.grid(row=0, column=0, sticky="ew")

        # Establish 'main' frame within the window that will house all of the other screen frames
        self.parent_frame = tk.Frame(master=self.root)
        self.parent_frame.grid(row=1, column=0, sticky="nsew")


        self.parent_frame.columnconfigure(0, weight=1)
        self.parent_frame.rowconfigure(0, weight=1)

        # I'm creating a sub frame to house each type of screen the app will have - this will allow me to 
        # cycle through different screens as directed by the user
        # I'm passing 'self' in here so that we can access the methods defined within the main App
        self.welcome_screen = Welcome(self.parent_frame, self)

        self.transaction_screen = Transactions(self.parent_frame, self)

        self.import_transactions_screen = Import_Transactions(self.parent_frame, self)

        # All of the various screens need to be assigned to the same area of the screen so I can 
        # cycle through the screens and all will occupy the same area of the screen

        self.welcome_screen.grid(row=0, column=0, sticky="nsew")
        self.transaction_screen.grid(row=0, column=0, sticky="nsew")
        self.import_transactions_screen.grid(row=0, column=0, sticky="nsew")


        self.show_welcome_screen()

    def show_welcome_screen(self):
        self.welcome_screen.tkraise()

    def show_transaction_screen(self):
        self.transaction_screen.tkraise()

    def show_import_transaction_screen(self):
        self.import_transactions_screen.tkraise()




# Main Menu
class Welcome(tk.Frame):
    # The parent needs to be passed in so that the new screen object is affiliated with the parent frame
    def __init__(self, parent, main_app):
        super().__init__(parent)

        self.main_app = main_app

        self.columnconfigure(0, weight=1)
        self.rowconfigure([0,1,2], weight=1)

        self.welcome_lbl = tk.Label(self, text="Welcome to Personal Finance", bg="blue")
        self.welcome_lbl.grid(row=0, column=0, sticky="nsew")
        
        self.transaction_btn = tk.Button(self, text="See Transactions", bg="orange", command=self.main_app.show_transaction_screen)
        self.transaction_btn.grid(row=1, column=0)

        self.import_transaction_btn = tk.Button(self, text="Import Transactions", bg="orange", command=self.main_app.show_import_transaction_screen)
        self.import_transaction_btn.grid(row=2, column=0)


class Import_Transactions(tk.Frame):
    # The parent needs to be passed in so that the new screen object is affiliated with the parent frame
    def __init__(self, parent, main_app):
        super().__init__(parent)

        self.main_app = main_app

        self.columnconfigure(0, weight=1)

        # Pass in application instance to function call to attach transaction file to the app
        self.import_btn = tk.Button(self, text="Select Transaction File for Upload", command=lambda: self.get_input_file(self.main_app))
        self.import_btn.grid(row=0, column=0, sticky="nsew")
        
        self.menu_btn = tk.Button(self, text="Main Menu", bg="orange", command=self.main_app.show_welcome_screen)
        self.menu_btn.grid(row=1, column=0, sticky="nsew")

    def get_input_file(self, app):
        # Attach the tansaction input file as an attribute to the main application
        app.input_file = filedialog.askopenfilename()
        fa.import_transactions(app.input_file)
        # Call Show Transactions Frame
        self.main_app.show_transaction_screen()
        




class Transactions(tk.Frame):
    # Parent Frame gets passed in
    def __init__(self, parent, main_app):
        super().__init__(parent)

        self.main_app = main_app

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=0)
        self.rowconfigure([0,3], weight=1)

        # This section of code creates a canvas widget and a scrollbar that will allow the user to scroll through the transactions listing if it exceeds the size of the window
        self.canvas = tk.Canvas(self)

        # Instantiate the scrollbar objects for each direction
        self.scrollbary = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        # self.scrollbarx = tk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)

        self.content_frame = tk.Frame(self.canvas, relief=tk.RIDGE, bg="blue")

        self.content_frame.columnconfigure([0,1,2,3,4,5,6], weight=1)
        self.content_frame.columnconfigure(7, weight=0)
        # self.content_frame.rowconfigure(0, weight=1)

        self.content_frame.bind("<Configure>", lambda event: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.content_window = self.canvas.create_window((0, 0), window=self.content_frame, anchor="nw")

        self.canvas.configure(yscrollcommand=self.scrollbary.set)
        # self.canvas.configure(xscrollcommand=self.scrollbarx.set)

        self.canvas.bind("<Configure>", lambda event: self.canvas.itemconfigure(self.content_window, width=event.width))




        current_cols, current_rows = self.grid_size()


        # self.scrollbarx.grid(row=current_rows, column=0, columnspan=current_cols, sticky="ew")


        transaction_lbl = tk.Label(self, text="Transactions")
        transaction_lbl.grid(row=0, column=0, sticky="nsew")

        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.scrollbary.grid(row=1, column=1, sticky="ns")

        self.menu_btn = tk.Button(self, text="Main Menu", bg="orange", command=self.main_app.show_welcome_screen)
        self.menu_btn.grid(row=2, column=0, sticky="nsew")

        self.transaction_btn = tk.Button(self, text="Query Transactions", bg="orange", command=self.query_transactions)
        self.transaction_btn.grid(row=3, column=0, sticky="nsew")

      
    def query_transactions(self):
        transactions = dbm.query_transactions("2025-01-01", "2026-12-31") 

        # Display the Transactions
        for row_i in range(0, len(transactions)):
            self.content_frame.rowconfigure(row_i, weight=1)

            for column_i in range(7):
                
                label = tk.Label(self.content_frame, text=f"Row {row_i}, Column {column_i}")
                label.grid(row=row_i, column=column_i)

