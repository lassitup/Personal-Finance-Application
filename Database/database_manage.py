import sqlite3
import pandas as pd
# Application needs to create database if one doesn't exist



# -------------------------- Table Creation Functions ------------------------------------

def create_new_vendor_table():
    #TODO Change to absolute path instead of relative path
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()
    
    # if the table isn't already in the DB, create it
    # SQLite automatically auto increments primary key when not provided in insert
    # Create main vendor table
    cursor.execute("""
                CREATE TABLE IF NOT EXISTS Vendors 
                    (vendorID INTEGER PRIMARY KEY AUTOINCREMENT,
                    vendorName TEXT,
                    typeID INTEGER,
                    FOREIGN KEY (typeID) References vendorType(typeID),
                    UNIQUE(vendorName));""") 

     # Create vendor alias table
    cursor.execute("""
                CREATE TABLE IF NOT EXISTS Vendor_Alias 
                    (aliasID INTEGER PRIMARY KEY AUTOINCREMENT,
                    vendorAlias TEXT,
                    vendorID INTEGER,
                    FOREIGN KEY (vendorID) REFERENCES Vendors(vendorID),
                    UNIQUE(vendorAlias));    
                """) 
    con.close()


def create_card_table():
    #TODO Change to absolute path instead of relative path
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    # if the table isn't already in the DB, create it
    cursor.execute("""CREATE TABLE IF NOT EXISTS Cards 
                (cardID INTEGER PRIMARY KEY, 
                    cardName TEXT,
                    cardNumber TEXT,
                    UNIQUE (cardName, cardNumber));""")  # Don't want to exclude leading 0s
    con.close()


    # TODO: Will need ability to add in card name and tie to user - will do
def create_new_transaction_table():
    #TODO Change to absolute path instead of relative path
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    # if the table isn't already in the DB, create it
    cursor.execute("""CREATE TABLE IF NOT EXISTS Transactions 
                (id INTEGER PRIMARY KEY, 
                    cardID INT,
                    transactionDate TEXT,
                    aliasID INTEGER, 
                    amount REAL,
                    count INTEGER DEFAULT 0,
                    vendorID INTEGER,
                    FOREIGN KEY (cardID) REFERENCES Cards(cardID),
                    FOREIGN KEY (vendorID) REFERENCES Vendors(vendorID),
                    FOREIGN KEY (aliasID) REFERENCES Vendor_Alias(aliasID)
                    UNIQUE(transactionDate, aliasID, amount, count));""") 
    con.close()

def create_vendor_type_table():
    #TODO Change to absolute path instead of relative path
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    # if the table isn't already in the DB, create it
    cursor.execute("""CREATE TABLE IF NOT EXISTS VendorType 
                (typeID INTEGER PRIMARY KEY, 
                    description TEXT);""") 
    con.close()





# -------------------------- Table Populate Functions ------------------------------------

# Function to provide initial vendor types - user can choose from these or add new types for personalization
def populate_vendor_type_table():
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    # if the table isn't already in the DB, create it
    cursor.execute("""INSERT INTO vendorType (description)
                    VALUES
                        ("Restaurant"),
                        ("Grocery"),
                        ("Gas and Convenience"),
                        ("Retail"),
                        ("Clothing"),
                        ("Education"),
                        ("Software Subscription"),
                        ("Online Retail"),
                        ("Internet"),
                        ("Mortgage"),
                        ("Utilities"),
                        ("Streaming Subscription"),
                        ("Pharmacy"),
                        ("Home Improvement"),
                        ("Gifts"),
                        ("Travel"),
                        ("Vacation"),
                        ("Subscription"),
                        ("Other");""") 
    con.close()





# -------------------------- Data Query Functions ------------------------------------

def get_vendors():
    """ Returns a list of tuples containing all known vendors (ID, Name and Category) from DB """
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    # Query the master table to check if the vendor table as already been created - may be able to 
    # test this directly via SQL
    res = cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'Vendors';")
    master_table = res.fetchone()

    # check each returned table to see if Vendors is already included
    if master_table is not None and 'Vendors' in master_table:
        res = cursor.execute("SELECT * FROM Vendors")
        vendors = res.fetchall()
        con.close()
        return vendors
    con.close()
    return "Vendor table does not exist"


def get_vendor_aliases():
    """ Returns a dictionary of all known vendors aliases (alias name, vendor_id) from DB """
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    # Query the master table to check if the vendor table as already been created
    res = cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'Vendor_Alias';")
    master_table = res.fetchone()

    # check each returned table to see if Vendors is already included
    if master_table is not None and 'Vendor_Alias' in master_table:
        res = cursor.execute("SELECT vendorAlias, vendorID FROM Vendor_Alias")
        vendor_aliases = res.fetchall()
        con.close()
        alias_map = {alias[0]: alias[1] for alias in vendor_aliases}
        return alias_map
    
    con.close()
    return "Vendor Alias table does not exist"


def get_vendor_types():
    """ Returns a lsit of tuples of all known vendors types from DB """
    # TODO: need to clean this up to remove duplicates (can use a set)

    # extract all vendors from DB
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    # Query the master table to check if the vendor table as already been created
    res = cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'Vendors';")
    master_table = res.fetchone()

    # check each returned table to see if Vendors is already included
    if master_table is not None and 'Vendors' in master_table:
        res = cursor.execute("SELECT * FROM vendorType")
        vendorTypes = res.fetchall()
        print(vendorTypes)
        type_map = {type[1]: type[0] for type in vendorTypes}
        con.close()
        return type_map
    
    con.close()
    return "Vendor table does not exist"


def get_vendor(vendor_name):
    # extract all vendors from DB
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    # Query the master table to check if the vendor table as already been created
    res = cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'Vendors';")
    master_table = res.fetchone()

    # check each returned table to see if Vendors is already included
    if master_table is not None and 'Vendors' in master_table:
        # need to add condition if vendor isn't found (try/except)?
        res = cursor.execute("SELECT * FROM Vendors WHERE vendorName=?;", (vendor_name,))
        vendor = res.fetchall()
        con.close()
        return vendor
    con.close()
    return "Vendor table does not exist"


def query_transactions(date_min=None, date_max=None):
    # Extract transactions
    # Optional Parameters to specify date range
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()
    sql_query = """
                SELECT `transactionDate`, `aliasID`, `amount`, `count`, `vendorID`
                FROM Transactions 
                WHERE transactionDate 
                BETWEEN ? AND ?
                """
    res = cursor.execute(
                        sql_query, (date_min, date_max)
                        )
    transactions = res.fetchall()
    con.close()
    return transactions


def get_cards():
    # Extract all card details

    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    res = cursor.execute(
                        """
                            SELECT *
                            FROM Cards
                        """
                        )
    cards = res.fetchall()
    con.close()
    return cards

def get_alias_id(description):
    con = sqlite3.connect('Database/personal_finance_db.db')
    cursor = con.cursor()

    res = cursor.execute(
                        """
                            SELECT aliasID
                            FROM Vendor_Alias
                            WHERE vendorAlias = ?;
                        """, (description,)
                        )
    aliasID = res.fetchone()
    con.close()
    return aliasID[0]



# -------------------------- Data Insert Functions ------------------------------------

# def insert_transactions_from_file(transaction_list, vendor_trie, vendor_aliases):
    """ 
    function handles entering transactions, vendors and vendor aliases

    """

    # Determine if Transaction Table exists, if not create it before loading transactions
    create_new_transaction_table()

    
    for tranx in transaction_list:

        # Vendor Determination Portion

        # TODO: going to need a second trie instance for vendor types user can select from
        if tranx[2].lower().strip() not in vendor_aliases:
            print(tranx)
            # prompt user to select or provide a vendor
            vendor_name = input("Provide Vendor Name: ").lower().strip()
            is_word, vendor_id, vendor_type = vendor_trie.search(vendor_name)
            if not is_word:
                # enter both vendor and alias into the database
                vendor_type = input("Provide Vendor Type: ").lower().strip()
                insert_vendor(vendor_name, vendor_type)
                vendor_details = get_vendor(vendor_name)
                vendor_id = vendor_details[0][0]
                vendor_trie.insert(vendor_name, vendor_type, vendor_id)

                # Add new alias to the database
                insert_vendor_alias(tranx[2].lower().strip(), vendor_id)

            # Add new alias to the vendor_alias dictionary with the related vendor number
            vendor_aliases[tranx[2].lower().strip()] = vendor_id
        # Assign the vendor id asigned to the already known alias to the transaction
        else:
            vendor_id = vendor_aliases[tranx[2].lower().strip()]

        # Transaction DB Load Portion

        con = sqlite3.connect('Database/personal_finance_db.db')
        cursor = con.cursor()
        # After we've identified the appropriate vendor, load the transaction the the DB
        try:
            # In order to use default values, we have to specify the columns we're inserting into in SQL
            cursor.execute("INSERT INTO Transactions (cardIssuer, transactionDate, description, amount, vendorID) VALUES(?, ?, ?, ?, ?);", (tranx[0], tranx[1], tranx[2], tranx[3], vendor_id))
        except sqlite3.Error as er:
            # Check for specific SQL error code for the unique constraint being violated
            if er.sqlite_errorcode == 2067:
                # Have user review the transaction and reenter it into the DB if it's a valid duplicate
                print(tranx)
                decision = input("(D)uplicate or (V)alid Transaction: ")
                if decision.lower() == 'd':
                    # TODO:Do I need to commit / close here? Need to think through when to open and close connections appropriately
                    con.commit()
                    con.close()
                    #Ignore transaction and move on if duplicate
                    continue
                else:
                    # Query all records that are 'duplicates' then find the current max value for count of these records and then increment the max value in the 'count' field by 1 for new record
                    res = cursor.execute("SELECT count FROM transactions WHERE transaction_date=? AND description=? AND amount=?", (tranx[1], tranx[2], tranx[3]))
                    duplicates = res.fetchall()
                    # Max compares tuples within the list lexographically to find the largest
                    max_count = max(duplicates)[0]
                    try:
                        cursor.execute("INSERT INTO transactions (card_issuer, transaction_date, description, amount, count, vendor_id) VALUES(?, ?, ?, ?, ?, ?)", (tranx[0], tranx[1], tranx[2],tranx[3], max_count + 1, vendor_id))
                    except sqlite3.Error as er2:
                        # TODO: Need to determine how to gracefully handle the errors
                        print("Database Load Error Encountered")
            else:
                # TODO: Need to determine how to gracefully handle the errors
                print("Database Load Error Encountered")
            #print(er.sqlite_errorname)
            #print(er.sqlite_errorcode)
        con.commit()
        con.close()

    


def insert_vendor(vendor, typeID, con=None):
    # enter new vendor into DB
    # if we are already provided a DB connection, use the provided connection
    db_con = con
    if db_con is None:
        db_con = sqlite3.connect('Database/personal_finance_db.db')

    cursor = db_con.cursor()
    # Query the master table to ensure vendor table exists
    res = cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'Vendors';")
    master_table = res.fetchone()

    # check each returned table to see if Vendors is already included
    if master_table is not None and 'Vendors' in master_table:
        try:
            cursor.execute("INSERT INTO Vendors (vendorName, typeID) VALUES (?, ?);", (vendor, typeID))
        except sqlite3.Error as er:
            # Check for specific SQL error code for the unique constraint being violated
            if er.sqlite_errorcode == 2067:
                print("Vendor already exists in the database")
            else:
                # Need to determine how to gracefull hanndled the errors
                print("Database Load Error Encountered")

    # if we are already provided a DB connection, we don't want to commit / close the connection independently here
    if con is None:
        db_con.commit()
        db_con.close()



def insert_vendor_alias(alias, vendor_id, con=None):
    # enter new vendor alias into DB
    # if we are already provided a DB connection, use the provided connection
    db_con = con
    if db_con is None:
        db_con = sqlite3.connect('Database/personal_finance_db.db')

    cursor = db_con.cursor()
    # Query the master table to ensure vendor table exists
    res = cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'Vendor_Alias';")
    master_table = res.fetchone()

    # Should be able to use SQL iF EXISTS
    # check each returned table to see if Vendors is already included
    if master_table is not None and 'Vendor_Alias' in master_table:
        try:
            cursor.execute("INSERT INTO Vendor_Alias (vendorAlias, vendorID) VALUES (?, ?);", (alias, vendor_id))
        except sqlite3.Error as er:
            # Check for specific SQL error code for the unique constraint being violated
            if er.sqlite_errorcode == 2067:
                print("Vendor Alias already exists in the database")
            else:
                # Need to determine how to gracefull hanndled the errors
                print("Database Load Error Encountered")

    # if we are already provided a DB connection, we don't want to commit / close the connection independently here
    if con is None:
        db_con.commit()
        db_con.close()


def insert_vendor_type(typeDescription):
    # enter new vendor into DB
    db_con = sqlite3.connect('Database/personal_finance_db.db')

    cursor = db_con.cursor()
    # Query the master table to ensure vendor table exists
    res = cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'VendorType';")
    master_table = res.fetchone()

    # check each returned table to see if Vendors is already included
    if master_table is not None and 'VendorType' in master_table:
        try:
            cursor.execute("INSERT INTO VendorType (description) VALUES (?);", (typeDescription,))
        except sqlite3.Error as er:
            # Check for specific SQL error code for the unique constraint being violated
            if er.sqlite_errorcode == 2067:
                print("Category already exists in the database")
            else:
                # Need to determine how to gracefully hanndled the errors
                print("Database Load Error Encountered")

    db_con.commit()
    db_con.close()

def insert_transactions(transaction_df):
    print(transaction_df)
    db_con = sqlite3.connect('Database/personal_finance_db.db')
    # Change transaction table to point to aliasID for description instead 
    df_to_insert = transaction_df[["cardID", "transactionDate", "aliasID", "amount", "count", "vendorID"]]
    df_to_insert.to_sql(name="Transactions", con=db_con, if_exists="append", index=False)
    print(df_to_insert)

def insert_card(card_name, card_number):
    db_con = sqlite3.connect('Database/personal_finance_db.db')

    cursor = db_con.cursor()
    # Query the master table to ensure vendor table exists
    res = cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'Cards';")
    master_table = res.fetchone()

    # check each returned table to see if Vendors is already included
    if master_table is not None and 'Cards' in master_table:
        try:
            cursor.execute("INSERT INTO Cards (cardName, cardNumber) VALUES (?, ?);", (card_name, card_number))
        except sqlite3.Error as er:
            # Check for specific SQL error code for the unique constraint being violated
            if er.sqlite_errorcode == 2067:
                print("Card already exists in the database")
            else:
                # Need to determine how to gracefully hanndled the errors
                print("Database Load Error Encountered")

    db_con.commit()
    db_con.close()