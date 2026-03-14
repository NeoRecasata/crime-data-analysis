import pandas as pd
import numpy as np
import calendar

df = pd.read_csv('data/Crime_Data_2010_2017.csv')

pd.set_option('display.max_columns', None)

# clean addresses -------------------------------------------------------------

# finds multiple spaces then replaces it with one space
df['Address'] = df['Address'].str.replace(r'\s+', ' ', regex=True)

# finds leading and trailing spaces then replaces it with no space
df['Address'] = df['Address'].str.replace(r'^[ \t]+|[ \t]+$', '', regex=True)

# clean time ------------------------------------------------------------------

# the original dataset time is in integer which does not have the right format
# for tableau's time format
# our desired format is hh:Nn which is a string

# convert the integer time to string
df['Time Occurred'] = df['Time Occurred'].astype(str)

# then add leading zeros
df['Time Occurred'] = df['Time Occurred'].str.zfill(4)

# add a colon every two characters
for index, value in df['Time Occurred'].items():
    # split the string in the middle
    hh = slice(0,2,1)
    Nn = slice(2,4,1)

    # build the time string
    formatted_time = ''.join((value[hh], ':', value[Nn]))

    # update the values
    df.at[index, 'Time Occurred'] = formatted_time

# create a new column joining Date Occurred and Time Occurred as 'Date and Time Occurred'
df['Date and Time Occurred'] = df[['Date Occurred', 'Time Occurred']].agg(' '.join, axis=1)

# clean location ----------------------------------------------------------------

# rename the column name from 'Location ' to 'Location'
df.rename(columns={'Location ':'Location'}, inplace=True)

# remove parenthesis
df['Location'] = df['Location'].str.replace(r'[\\(\\)]', '', regex=True)

# split lat and long into separate columns
df[['Latitude', 'Longitude']] = df['Location'].str.split(', ', 1, expand=True)

# drop 'Location' column
df.drop(['Location'], axis=1, inplace=True)


# dropping unnecessary columns ---------------------------------------------------

# some MO codes are vague
df.drop(['MO Codes'], axis=1, inplace=True)

# create additional columns -----------------------------------------------------

# Number of days between Date Occurred and Date Reported
df[['Date Occurred', 'Date Reported']] = df[['Date Occurred', 'Date Reported']].apply(pd.to_datetime)
df['Days Between Date Occurred and Date Reported'] = (df['Date Reported'] - df['Date Occurred']).dt.days

# Month Occurred
df['Month Occurred ID'] = pd.DatetimeIndex(df['Date Occurred']).month
df['Month Occurred'] = df['Month Occurred ID'].apply(lambda x: calendar.month_abbr[x])

# Age group
age_group_df = pd.read_csv('data/lookup/agegroup.csv')
df = df.merge(age_group_df, left_on='Victim Age', right_on='Age', how='left', suffixes=('Victim Age', 'Victim Age Group'))
df.drop(['Age'], axis=1, inplace=True)
# Rename age group to victim age group
df.rename(columns={'Age Group':'Victim Age Group'}, inplace=True)

# Time Category
time_category_df = pd.read_csv('data/lookup/time.csv')
df = df.merge(time_category_df, left_on='Time Occurred', right_on='Time Occurred', how='left')
df.drop(['Time Id'], axis=1, inplace=True)

#Victim descent
victime_descent_df = pd.read_csv('data/lookup/victimdescent.csv')
df = df.merge(victime_descent_df, left_on='Victim Descent', right_on='Victim Descent', how='left')
# Rename Descent Type to Victim Descent Type
df.rename(columns={'Descent Type':'Victim Descent Type'}, inplace=True)

# ------------------------- Rearrange Cols
column_names = ['DR Number', 'Date Reported', 'Date Occurred',
                'Month Occurred ID', 'Month Occurred',
                'Time Occurred', 'Time Category', 'Date and Time Occurred',
                'Days Between Date Occurred and Date Reported',
                'Area ID', 'Area Name', 'Reporting District', 'Crime Code',
                'Crime Code Description', 'Victim Age', 'Victim Age Group', 'Victim Sex',
                'Victim Descent', 'Victim Descent Type', 'Premise Code', 'Premise Description',
                'Weapon Used Code', 'Weapon Description', 'Status Code', 'Status Description',
                'Crime Code 1', 'Crime Code 2', 'Crime Code 3', 'Crime Code 4',
                'Address', 'Cross Street', 'Latitude', 'Longitude']
df = df.reindex(columns=column_names)

print(df.head())

df.to_csv('data/lapd_crime_dataset_cleaned.csv', index=False)

print('Dataset cleaning finished')
