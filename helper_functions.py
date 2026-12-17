# Finance Application Helper Functions
import datetime as dt
import Database.database_manage as dbm
import vendor_trie as vt


def convert_date(date):
    # Function to convert a string date to date object
    #TODO Look into better ways to perform this

    paren_pos1 = date.index("/")
    paren_pos2 = date.rindex("/")
    
    # Extract day, month and year
    day = int(date[paren_pos1+1: paren_pos2])
    month = int(date[:paren_pos1])
    year = date[paren_pos2+1:]
    # Determine if the year value provided is 2 or 4 characters
    if len(year) == 2:
        #Im only concerned with future tranx right now
        year = int(year)
        year += 2000
    else:
        year = int(year)
    
    date = dt.date(year, month, day)
    return date


def convert_db_dates(db_date):
    year = int(db_date[:4])
    month = int(db_date[5:7])
    day = int(db_date[8:])
    return dt.date(year,month,day)



# def check_duplicates(df_transaction):
#      # Check if the transaction is a duplicate, if it is, was it from the database?
#      # If so, return 
#      # If it's a new tranx, if it's a valid *true* duplicate expense, 
#      # query the database for the highest count of the tranx - incremenet and add to df record
#     """
#         if the tranx is from the db and has a count, we can ignore - it's already been reviewed
#         Only the new transactions need to be reviewed and sourced from the iput file
#     """
#     # Think through situations where there are multiple of the same transx in a df but all are new - none previously in the DB
#     # That will impact our counts because we would need to pull the most recent count from the DF instead of the DB
#     # load these separately? 
#     print(df_transaction)
#     # Transaction already in database
#     if df_transaction["source"] == "Database":
#             return False
#     decision = input("(D)uplicate or (V)alid Transaction: ").lower().strip()
#     # TODO implement validation

#     if decision == "d":
#         return False
    
def check_duplicates(transaction_df):  
        

    # Group transactions where the date, amount and description are the same - allow user to view all identical transactions for duplicates
    grouped_df = transaction_df.groupby(by=["transactionDate", "description", "amount"])
    
    for name, group in grouped_df:
        # Max count currently included in the group
        max_count = group["count"].max()
        # First check if all transacations sourced from the database - we can ignore these since all of these in the group are already in the database
        if "Input File" in group["source"].array and group.shape[0] > 1:
            print(group)

            # Once GUI implemented - this will contain entry boxes for the user to select which are valid
            for tranx in range(len(group)):
                # TODO - Impelement input validation
                # when the transaction is marked as not a duplicate, continue to the next iteration - I want to keep
                # the original in the table so the user can review all transactions for decision purposes
                # Also database sourced transactions are skipped - to determination needed
                if not group["duplicate"].iloc[tranx] or group["source"].iloc[tranx] == "Database":
                    continue
                print(group.iloc[tranx])
                selection = input(f"(D)uplicate or (V)alid Transaction for transaction {tranx + 1}: ").lower()
                if selection == "d":
                    transaction_df.loc[group.index[tranx], ["to_load"]] = False
                else:
                    # Find max count in sub-DF
                    max_count += 1
                    print(group)
                    transaction_df.loc[group.index[tranx], ["count"]] = max_count
    print(transaction_df)






def get_vendor_id(vendor_name):
    """ Function that returns the vendor ID affiliated with a known vendor alias - if the alias is unknown,The user is prompted to provided an alias and select the type of vendor. The database is updated with the new vendor details """
    # Vendors can have various names - each alias has a FK reference to single Vendor ID
    
    # Extract know vendor aliases from the database
    vendor_aliases = dbm.get_vendor_aliases()
    vendorTrie = vt.VendorTrie()
    vendorTrie.populate_trie_from_db("vendors")

    # Test if the vendor name is already in the database
    if vendor_name.lower().strip() not in vendor_aliases:
        print(f"Transaction Description: {vendor_name}")
        # prompt user to provide or select a vendor eventually from Trie - Will be Tkinter entry widget
        provided_name  = input("Provide A Vendor Name: ").lower().strip()

        is_word, vendor_id, vendor_type = vendorTrie.search(provided_name)

        if not is_word:
            # enter both vendor and alias into the database
            vendor_type = input("Provide A Vendor Category: ").lower().strip()
            # TODO add check here similar to vendor name - add a new trie and allow user to select or add new

            # Insert the new vendor into the vendor table 
            dbm.insert_vendor(provided_name, vendor_type)
            vendor_details = dbm.get_vendor(provided_name)
            vendor_id = vendor_details[0][0]
            # vendorTrie.insert(vendor_name, vendor_type, vendor_id)

            # Add new alias to the database
            dbm.insert_vendor_alias(vendor_name.lower().strip(), vendor_id)

        # Add new alias to the vendor_alias dictionary with the related vendor number
        # vendor_aliases[tranx[2].lower().strip()] = vendor_id
    # Assign the vendor id asigned to the already known alias to the transaction
    else:
        vendor_id = vendor_aliases[vendor_name.lower().strip()]

    return vendor_id