# Finance Application Helper Functions
import datetime as dt


def convert_date(date):
        # Function to convert a string date to date object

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