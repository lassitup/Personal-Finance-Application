import pandas as pd
import vendor_trie as vt
import Database.database_manage as dbm
import helper_functions as hf

def initiate_database():
# TODO: Add function to establish the database
    dbm.create_new_vendor_table()
    dbm.create_new_transaction_table()




# Display Main Screen - Eventually will have user login
    # For now - user will have option to select import or view transactions

def import_transactions():

    transaction_df = pd.read_csv("transactions/test_amex_duplicates.csv")

    # Allow user to determine the columns that match the transaction table
        # Display the Dataframe and the user selects the columns - 
        # The resulting dataframe will have the attribute names of the database fields


    transaction_table_fields = ["transaction_date", 
                                "description", 
                                "amount"]


    # Add index number to the columns to help clearly see the column indexes of the DF for user
    columns = transaction_df.columns
    updated_columns = {}
    for index in range(len(columns)):
        updated_column = f"{columns[index]} - {index}" 
        updated_columns[columns[index]] = updated_column

    transaction_df.rename(columns=updated_columns, inplace=True)

    print(transaction_df.head(), "\n")

    # Holds positions of the columns containing the DB table fields needed
    index_selection = []
    for field in transaction_table_fields:
        # This will be a Tkinter Entry Widget - # TODO add validation checks
        selection = int(input(f"Select column containing {field}: "))
        index_selection.append(selection)

    # Create a new DF to hold only needed columns in order of DB fields
    transaction_df_updated = transaction_df.iloc[:, index_selection]

    # Update DF's column names to be consistent with DB table (clarity)
    transaction_df_updated.columns = transaction_table_fields

    transaction_df_updated["transaction_date"] = transaction_df_updated["transaction_date"].apply(hf.convert_date)
    print(transaction_df_updated)

    # Obtain the min and max date of in the transaction file DF
    max_date = transaction_df_updated["transaction_date"].max()
    min_date = transaction_df_updated["transaction_date"].min()

    db_transactions = pd.DataFrame(dbm.query_transactions(min_date, max_date),
                                   columns=["transaction_date", "description", "amount"] )

    
    new_and_prior_tranx_df = pd.concat([transaction_df_updated, db_transactions]).reset_index(drop=True)

    print(new_and_prior_tranx_df)

    # Query transaction table for date range of input transactions

    # Identify duplicate transactions - Occurs after Database query and merge of data
    # transaction_df['duplicate'] = transaction_df.duplicated(keep='first')

    # Query Transaction Table on the card number

    # Inpsect and verify whether transaction is a true duplicate or an additional charge

initiate_database()
import_transactions()