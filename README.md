# FlightLens

### Advanced Programming with Python

## 1. Project Overview

FlightLens is a Python application that analyzes flight delays and cancellations in the United States during 2015.

We worked with a dataset containing 5,819,079 flight records. The main purpose of the project is to inspect, clean, process and store large amounts of data in a database and display the results through an interactive web dashboard.

## 2. Technologies Used

- Python – Main programming language.
- Pandas – Data cleaning, processing and analysis.
- PostgreSQL – Database storage.
- Psycopg2 – Connecting Python to PostgreSQL.
- Matplotlib – Graphs and data visualization.
- Streamlit – Interactive web interface.
- PyArrow – Reading and writing Parquet files.
- APScheduler – Automated notification checks.
- Python-dotenv – Managing environment variables.
- VS Code – Development environment.

## 3. Data Sources

The main dataset was collected from Kaggle. Additional data from the Bureau of Transportation Statistics (BTS) was used to correct airport identifiers.

- Kaggle: https://www.kaggle.com/datasets/usdot/flight-delays
- BTS: https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2015_10.zip

The original dataset contains 5,819,079 flight records and 31 columns. After cleaning and adding additional information, the final dataset contains 54 columns.

## 4. File Explanations

### inspect_data.py

This file performs the initial inspection of the dataset. It checks the number of rows and columns, data types, missing values and duplicate records.

### inspect_advanced.py

This file performs a more detailed inspection of the dataset. It identifies numerical airport codes, negative delays, missing values, unusual time formats and extreme delay values.

### clean.py

This file performs the first stage of data cleaning. It standardizes column names, checks for duplicate records, converts dates, handles missing values and classifies flights according to their status.

The results are saved in a Parquet file for the next cleaning stage.

### inspect_airports.py

This file inspects the airport dataset. It checks airport codes, missing coordinates, duplicate records and the structure of the airport information.

### airport_mapping.py

This file uses official BTS data to create a mapping between numerical airport identifiers and three-letter airport codes.

The mapping is checked for missing values and conflicting identifiers before being saved.

### clean_stage2.py

This file uses the airport mapping to replace numerical airport identifiers with their corresponding three-letter codes.

A total of 972,330 origin and destination airport identifiers were corrected.

### normalize_times.py

This file converts flight clock values into minutes since midnight.

It also handles values written as 2400 by converting them to zero minutes and recording the midnight rollover separately.

A total of 5,703 midnight values were identified.

### inspect_remaining.py

This file checks the remaining missing values after the previous cleaning stages.

It identifies flights with missing scheduled durations and airports with missing geographical coordinates.

### finalize_data.py

This file performs the final validation of the cleaned datasets. It checks airport codes, airline codes, duplicate records and invalid dates.

The final flight, airport and airline datasets are saved in Parquet format.

### check_parquet.py

This file checks whether the Parquet dataset was saved correctly by reading the file and displaying its structure and dimensions.

### preview_parquet.py

This file reads a small portion of the Parquet dataset and saves it as a CSV file, making it easier to inspect the cleaned records.

### parquet_analysis.py

This file demonstrates selective reading from Parquet files.

Instead of loading the entire dataset, it reads only the required columns and records for February 2015.

Pandas aggregation functions are then used to calculate average delays, median delays, cancellation rates and other statistics for each airline.

### database.py

This file establishes the connection between Python and PostgreSQL.

The database connection information is loaded from environment variables to avoid storing passwords directly in the source code.

### schema.sql

This file defines the database structure.

It creates four tables:

- flights
- airlines
- airports
- notifications

Primary keys and foreign keys are used to organize the relationships between the tables.

### setup_database.py

This file executes the SQL commands from schema.sql to create the required tables in PostgreSQL.

### load_data.py

This file imports the cleaned Parquet datasets into PostgreSQL.

The flight records are processed in batches of 100,000 records to reduce memory usage during the import.

### optimize_database.py

This file checks the imported database records and creates indexes on frequently searched columns.

These indexes help improve the performance of database queries.

### app.py

This file contains the main Streamlit web application.

The application consists of five pages:

- Overview – Displays general flight statistics.
- Analytics – Displays interactive filters and graphs.
- Data Cleaning Pipeline – Shows the original dataset and the different cleaning stages.
- Database Explorer – Allows searching, viewing and exporting database records.
- Notifications – Displays analytical alerts stored in PostgreSQL.

### notifications.py

This file analyzes the database and generates notifications when cancellation rates or average arrival delays exceed specific thresholds.

The notifications are stored in PostgreSQL, and duplicate alerts are checked before insertion.

Email delivery was attempted but is not currently operational.

### automation.py

This file uses APScheduler to automatically run notification checks every five minutes while the script is running.

### requirements.txt

This file contains the external Python libraries required to run the project.

### .env

This file stores database connection information and other private configuration values.

It is not uploaded to GitHub for security reasons.

### .env.example

This file provides an example of the environment variables required to configure the project without exposing private credentials.

### .gitignore

This file prevents private configuration files, large datasets and unnecessary temporary files from being uploaded to GitHub.

### report/cleaning_report.md

This file contains the complete data cleaning report. It explains the problems found in the original dataset, the cleaning methods used and the final results.

### README.md

This file provides an overview of the project, explains the purpose of each file and contains instructions for setting up and running the application.

## 5. Dataset Folders

### data/raw/

Contains the original datasets before cleaning, including the flight records, airport information, airline information and additional BTS data.

### data/cleaned/

Contains the datasets produced during the different cleaning stages and the final Parquet files.

The full datasets are not included directly in the GitHub repository because of their large file sizes.

Full dataset download: [Insert Google Drive link here]

## 6. Data Cleaning Results

| Description | Result |
|---|---:|
| Original flight records | 5,819,079 |
| Final flight records | 5,819,079 |
| Original columns | 31 |
| Final columns | 54 |
| Airport identifiers corrected | 972,330 |
| Midnight values normalized | 5,703 |
| Duplicate records found | 0 |
| Invalid dates after validation | 0 |
| Airlines | 14 |
| Airports | 322 |

Missing values were not automatically replaced with zero because some values were unavailable due to flight cancellations or diversions. Preserving these values prevents incorrect analytical results.

## 7. Installation

Install the required Python libraries:

```bash
python -m pip install -r requirements.txt
```

Create a PostgreSQL database named flightlens.

Create a .env file in the main project folder:

```env
DB_HOST=localhost
DB_NAME=flightlens
DB_USER=postgres
DB_PASSWORD=your_password
DB_PORT=5432
```

Download the original datasets and place them inside the data/raw folder. Rename the extracted BTS CSV file to bts_october_2015.csv.

## 8. Running the Data Cleaning Pipeline

Run the following scripts in order:

```bash
python clean.py
python airport_mapping.py
python clean_stage2.py
python normalize_times.py
python finalize_data.py
```

## 9. Database Setup

```bash
python setup_database.py
python load_data.py
python optimize_database.py
```

## 10. Running the Application

Start the Streamlit dashboard:

```bash
python -m streamlit run app.py
```

To start automated notification checks, open a separate terminal and run:

```bash
python automation.py
```

To demonstrate selective Parquet reading:

```bash
python parquet_analysis.py
```

## 11. Conclusion

Through this project, we learned how to work with large and messy datasets, perform data cleaning using Pandas, store information in PostgreSQL and present analytical results through an interactive web application.

We also used Parquet files, database indexing and vectorized operations to improve data processing efficiency.

## 12. Errors and bugs

We tried to upload the "token.json" and "credentials.json" files to github, but its giving an error, saying that its not safe. So we are unable to provide these 2 files regarding the notifications part.
