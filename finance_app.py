import pandas as pd
import vendor_trie as vt
import Database.database_manage as dbm
import helper_functions as hf


def initiate_database():
# TODO: Add function to establish the database
    dbm.create_new_vendor_table()
    dbm.create_card_table()
    dbm.create_new_transaction_table()
    dbm.create_vendor_type_table()
    dbm.populate_vendor_type_table()




# Display Main Screen - Eventually will have user login
    # For now - user will have option to select import or view transactions

def import_transactions(file):

    # transaction_df = pd.read_csv("transactions/test_amex_duplicates.csv")
    transaction_df = pd.read_csv(file)


    card_ID = hf.get_card_details()
    print(card_ID)

    # Allow user to determine the columns that match the transaction table
        # Display the Dataframe and the user selects the columns - 
        # The resulting dataframe will have the attribute names of the database fields


    transaction_table_fields = ["transactionDate", 
                                "description", 
                                "amount"]


    # Add index number to the columns to help clearly see the column indexes of the DF for user
    columns = transaction_df.columns
    updated_columns = {}
    for index in range(len(columns)):
        updated_column = f"{columns[index]} - {index}" 
        updated_columns[columns[index]] = updated_column

    transaction_df.rename(columns=updated_columns, inplace=True)


    print(transaction_df)

    # Holds positions of the columns containing the DB table fields needed
    index_selection = []
    for field in transaction_table_fields:
        # This will be a Tkinter Entry Widget - # TODO add validation checks
        selection = int(input(f"Select column containing {field}: "))
        index_selection.append(selection)

    # Create a new DF to hold only needed columns in order of DB fields
    transaction_df_updated = transaction_df.iloc[:, index_selection]

    # Update DF's column names to be consistent with DB table so we can join dfs
    transaction_df_updated.columns = transaction_table_fields

    # Covert all descriptions to lowercase for consistency and input into database
    transaction_df_updated["description"] =  transaction_df_updated["description"].str.lower().str.strip()

    transaction_df_updated["transactionDate"] = transaction_df_updated["transactionDate"].apply(hf.convert_date)
    print(transaction_df_updated)

    # Obtain the min and max date of in the transaction file DF
    max_date = transaction_df_updated["transactionDate"].max()
    min_date = transaction_df_updated["transactionDate"].min()

    db_transactions = pd.DataFrame(dbm.query_transactions(min_date, max_date),
                                   columns=["transactionDate", "aliasID", "amount", "count", "vendorID"] )

    print(db_transactions)
    # Mark transactions indicating if they are from database (prev loaded) or a new transaction before combining dfs
    

    # Convert DB tranx dates to Datetime object for appropriate comparisons of duplicates
    db_transactions["transactionDate"] = db_transactions["transactionDate"].apply(hf.convert_db_dates)
    
    db_transactions["source"] = "Database"
    transaction_df_updated["source"] = "Input File"

    # Database transactions are already loaded - this flags to not include in the insert
    db_transactions["to_load"] = False
    transaction_df_updated["to_load"] = True
    # Set initial counts for all transactions within file to 0
    transaction_df_updated["count"] = 0
    transaction_df_updated["vendorID"] = transaction_df_updated["description"].apply(hf.get_vendor_id)
    transaction_df_updated["aliasID"] = transaction_df_updated["description"].apply(dbm.get_alias_id)


    transaction_df_updated = transaction_df_updated.drop(columns="description")
    
    print(transaction_df_updated)

    
    new_and_prior_tranx_df = pd.concat([transaction_df_updated, db_transactions]).reset_index(drop=True)


    # Identify Potentially Duplicate Transactions 
    new_and_prior_tranx_df['duplicate'] = new_and_prior_tranx_df.duplicated(
        subset=["transactionDate", "aliasID", "amount"], 
        keep=False
        )


    print(new_and_prior_tranx_df)



    # new_and_prior_tranx_df["to_load"] = new_and_prior_tranx_df.apply(hf.check_duplicates, axis=1)

    # print(new_and_prior_tranx_df)
    validated_transactions = hf.check_duplicates(new_and_prior_tranx_df) 

    print(validated_transactions)

    # Exclude all true duplicate transactions and previously loaded Database Transactions
    transactions_to_insert = validated_transactions[validated_transactions["to_load"] == True]

    # Add the column identifying the associated card
    transactions_to_insert.insert(loc=0, column="cardID", value=card_ID)

    # Insert transactions in the database
    dbm.insert_transactions(transactions_to_insert)





    # Query transaction table for date range of input transactions

    # Identify duplicate transactions - Occurs after Database query and merge of data

    # Query Transaction Table on the card number

    # Inpsect and verify whether transaction is a true duplicate or an additional charge

# initiate_database()
# import_transactions()