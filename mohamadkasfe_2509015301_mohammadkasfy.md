# Individual Contribution – FlightLens

**Course:** Advanced Programming with Python  
**Name:** Mohamad Kasfe 
**Project:** FlightLens

## My Contribution

My main responsibility in this project was data inspection, data cleaning, data processing and validation. I worked with a large dataset containing 5,819,079 flight records and prepared the data for database storage and visualization.

## Files I Worked On

### 1. inspect_data.py

I inspected the original dataset to understand its structure, data types, missing values and duplicate records.

### 2. inspect_advanced.py

I performed a more detailed inspection to identify numerical airport codes, negative delays, unusual time values and missing flight information.

### 3. clean.py

I implemented the first stage of data cleaning. This included standardizing column names, checking duplicates, converting dates, handling missing values and classifying flights based on their status.

### 4. inspect_airports.py

I inspected the airport dataset and identified missing geographical coordinates and inconsistencies in airport identifiers.

### 5. airport_mapping.py

I used official data from the Bureau of Transportation Statistics (BTS) to create a mapping between numerical airport identifiers and standard three-letter airport codes.

### 6. clean_stage2.py

I used the airport mapping to correct 972,330 numerical airport identifiers in the flight dataset.

### 7. normalize_times.py

I converted flight clock values into minutes since midnight and handled 5,703 values written as 2400.

### 8. inspect_remaining.py

I inspected the remaining missing values after the cleaning stages, including missing scheduled flight durations and airport coordinates.

### 9. finalize_data.py

I performed the final validation of the datasets and saved the cleaned flight, airline and airport information in Parquet format.

### 10. check_parquet.py

I checked the structure and dimensions of the Parquet dataset to ensure that the data was saved correctly.

### 11. preview_parquet.py

I created a small CSV preview of the Parquet dataset to make the cleaned records easier to inspect.

### 12. parquet_analysis.py

I implemented selective Parquet reading to load only the required rows and columns instead of loading the entire dataset.

I also used Pandas aggregation functions to calculate average delays, median delays, cancellation rates and airline statistics.

### 13. report/cleaning_report.md

I documented the data cleaning process, including the problems found in the original dataset, the methods used to solve them and the final results.

## Results Achieved

- Processed 5,819,079 flight records.
- Expanded the dataset from 31 to 54 columns.
- Corrected 972,330 airport identifiers.
- Normalized 5,703 midnight values.
- Validated airport and airline identifiers.
- Preserved meaningful missing values.
- Saved the cleaned datasets in Parquet format.
- Used vectorized Pandas operations for efficient data processing.
- Implemented selective reading and data aggregation.

## Conclusion

My contribution focused on preparing reliable and structured data for the FlightLens application. Through this project, I gained practical experience in handling large datasets, identifying data quality problems, applying data cleaning techniques and using Pandas and Parquet for efficient data processing.
