import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import calendar
from pathlib import Path
from database import get_connection


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEANED_DIR = BASE_DIR / "data" / "cleaned"


st.set_page_config(
    page_title="FlightLens",
    layout="wide"
)


@st.cache_data(ttl=600)
def run_query(query, params=None):
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(query, params)

            columns = [col[0] for col in cursor.description]

            return pd.DataFrame(
                cursor.fetchall(),
                columns=columns
            )

    finally:
        conn.close()


st.sidebar.title("FlightLens")
st.sidebar.info("2015 US Flight Dataset")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Flight Analytics",
        "Data Cleaning Pipeline",
        "Database Explorer",
        "Notifications"
    ]
)



if page == "Overview":

    st.title("FlightLens")
    st.subheader("Flight Delay and Cancellation Analytics")

    st.write(
        "An interactive analysis of US flight records from 2015."
    )

    stats = run_query("""
        SELECT
            COUNT(*) AS total,
            SUM(cancelled) AS cancelled,
            SUM(diverted) AS diverted,
            COUNT(*) FILTER (
                WHERE arrival_status = 'Delayed'
            ) AS delayed,
            AVG(arrival_delay)::float AS average_delay
        FROM flights;
    """).iloc[0]

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Flights",
        f"{stats['total']:,.0f}"
    )

    col2.metric(
        "Cancelled",
        f"{stats['cancelled']:,.0f}"
    )

    col3.metric(
        "Diverted",
        f"{stats['diverted']:,.0f}"
    )

    col4.metric(
        "Delayed",
        f"{stats['delayed']:,.0f}"
    )

    col5.metric(
        "Avg. Arrival Delay",
        f"{stats['average_delay']:.2f} min"
    )

    st.divider()

    st.header("About FlightLens")

    st.write("""
    FlightLens processes historical aviation data using
    Python, Pandas, PostgreSQL, Parquet and Streamlit.

    The application transforms raw flight records into
    cleaned, structured and meaningful information.
    """)

    st.header("Project Objectives")

    st.markdown("""
    - Inspect and clean a large aviation dataset.
    - Identify and handle missing and inconsistent values.
    - Store structured data in PostgreSQL.
    - Analyze flight delays and cancellations.
    - Provide interactive visualizations and filtering.
    - Demonstrate the complete data processing pipeline.
    """)



elif page == "Flight Analytics":

    st.title("Flight Analytics")

    airline_options = run_query("""
        SELECT airline_code, airline_name
        FROM airlines
        ORDER BY airline_name;
    """)

    airport_options = run_query("""
        SELECT airport_code, airport_name
        FROM airports
        ORDER BY airport_code;
    """)

    airline_names = dict(zip(
        airline_options["airline_code"],
        airline_options["airline_name"]
    ))

    airport_names = dict(zip(
        airport_options["airport_code"],
        airport_options["airport_name"]
    ))

    st.sidebar.divider()
    st.sidebar.header("Filters")

    selected_month = st.sidebar.selectbox(
        "Month",
        options=list(range(13)),
        format_func=lambda x:
            "All months" if x == 0
            else calendar.month_name[x]
    )

    selected_airline = st.sidebar.selectbox(
        "Airline",
        options=["All"] + list(airline_names.keys()),
        format_func=lambda x:
            "All airlines" if x == "All"
            else airline_names[x]
    )

    selected_origin = st.sidebar.selectbox(
        "Origin Airport",
        options=["All"] + list(airport_names.keys()),
        format_func=lambda x:
            "All airports" if x == "All"
            else f"{x} - {airport_names[x]}"
    )

    selected_destination = st.sidebar.selectbox(
        "Destination Airport",
        options=["All"] + list(airport_names.keys()),
        format_func=lambda x:
            "All airports" if x == "All"
            else f"{x} - {airport_names[x]}"
    )

    conditions = []
    params = []

    if selected_month != 0:
        conditions.append("f.month = %s")
        params.append(selected_month)

    if selected_airline != "All":
        conditions.append("f.airline = %s")
        params.append(selected_airline)

    if selected_origin != "All":
        conditions.append("f.origin_airport = %s")
        params.append(selected_origin)

    if selected_destination != "All":
        conditions.append("f.destination_airport = %s")
        params.append(selected_destination)

    where_clause = " AND ".join(conditions)

    if not where_clause:
        where_clause = "TRUE"

    params = tuple(params)

    stats = run_query(f"""
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(f.cancelled), 0) AS cancelled,
            COALESCE(SUM(f.diverted), 0) AS diverted,
            COUNT(*) FILTER (
                WHERE f.arrival_status = 'Delayed'
            ) AS delayed,
            AVG(f.arrival_delay)::float AS average_delay
        FROM flights f
        WHERE {where_clause};
    """, params).iloc[0]

    if stats["total"] == 0:
        st.warning("No flights match the selected filters.")
        st.stop()

    st.header("Filtered Flight Statistics")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Flights",
        f"{stats['total']:,.0f}"
    )

    col2.metric(
        "Cancelled",
        f"{stats['cancelled']:,.0f}"
    )

    col3.metric(
        "Diverted",
        f"{stats['diverted']:,.0f}"
    )

    col4.metric(
        "Delayed",
        f"{stats['delayed']:,.0f}"
    )

    average_delay = stats["average_delay"]

    col5.metric(
        "Avg. Arrival Delay",
        "N/A" if pd.isna(average_delay)
        else f"{average_delay:.2f} min"
    )

    cancellation_rate = (
        stats["cancelled"] / stats["total"]
    ) * 100

    st.metric(
        "Cancellation Rate",
        f"{cancellation_rate:.2f}%"
    )

    st.divider()

    st.header("Flight Delay Trends")

    time_column = "month" if selected_month == 0 else "day"

    monthly = run_query(f"""
        SELECT
            f.{time_column} AS period,
            AVG(f.arrival_delay)::float AS average_delay,
            PERCENTILE_CONT(0.5) WITHIN GROUP (
                ORDER BY f.arrival_delay
            ) AS median_delay
        FROM flights f
        WHERE {where_clause}
        GROUP BY f.{time_column}
        ORDER BY f.{time_column};
    """, params)

    if monthly["average_delay"].notna().any():

        fig, ax = plt.subplots(figsize=(10, 4))

        ax.plot(
            monthly["period"],
            monthly["average_delay"],
            marker="o",
            color="steelblue",
            label="Mean delay"
        )

        ax.plot(
            monthly["period"],
            monthly["median_delay"],
            marker="s",
            color="orange",
            label="Median delay"
        )

        ax.set_xlabel(
            "Month" if selected_month == 0 else "Day"
        )

        ax.set_ylabel("Arrival Delay (Minutes)")
        ax.set_title("Mean vs Median Arrival Delay")

        if selected_month == 0:
            ax.set_xticks(range(1, 13))
            ax.set_xticklabels(calendar.month_abbr[1:])

        ax.axhline(
            0,
            color="gray",
            linestyle="--"
        )

        ax.legend()
        ax.grid(alpha=0.2)

        fig.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        st.caption(
            "Mean and median delays help reveal the "
            "influence of unusually long delays."
        )

    else:
        st.info("No arrival delay measurements available.")

    st.divider()

    st.header("Airline Performance")

    airlines = run_query(f"""
        SELECT
            a.airline_name,
            AVG(f.arrival_delay)::float AS average_delay
        FROM flights f
        JOIN airlines a
            ON f.airline = a.airline_code
        WHERE {where_clause}
        GROUP BY a.airline_name
        ORDER BY average_delay;
    """, params)

    airlines = airlines.dropna(
        subset=["average_delay"]
    )

    if not airlines.empty:

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.barh(
            airlines["airline_name"],
            airlines["average_delay"],
            color="steelblue"
        )

        ax.set_xlabel("Average Arrival Delay (Minutes)")
        ax.set_title("Average Delay by Airline")

        ax.axvline(
            0,
            color="gray",
            linestyle="--"
        )

        ax.grid(axis="x", alpha=0.2)

        fig.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        st.caption(
            "Lower average arrival delays indicate "
            "better arrival punctuality among flights "
            "with recorded arrival delays."
        )

    else:
        st.info("No airline arrival delay data available.")

    st.divider()

    st.header("Flight Cancellation Reasons")

    cancellations = run_query(f"""
        SELECT
            f.cancellation_description AS reason,
            COUNT(*) AS total
        FROM flights f
        WHERE {where_clause}
            AND f.cancelled = 1
        GROUP BY f.cancellation_description
        ORDER BY total DESC;
    """, params)

    if not cancellations.empty:

        fig, ax = plt.subplots(figsize=(10, 4))

        ax.bar(
            cancellations["reason"],
            cancellations["total"],
            color="steelblue"
        )

        ax.set_xlabel("Cancellation Reason")
        ax.set_ylabel("Number of Flights")
        ax.set_title("Reasons for Flight Cancellations")

        ax.grid(axis="y", alpha=0.2)

        fig.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        st.dataframe(
            cancellations,
            hide_index=True
        )

    else:
        st.info("No cancelled flights match the filters.")



elif page == "Data Cleaning Pipeline":

    st.title("Data Cleaning Pipeline")

    st.write("""
    This page demonstrates how the original flight
    dataset was inspected, cleaned, transformed,
    and stored in PostgreSQL.
    """)

    st.header("1. Original Dataset")

    col1, col2, col3 = st.columns(3)

    col1.metric("Original Records", "5,819,079")
    col2.metric("Original Columns", "31")
    col3.metric("Columns With Missing Values", "18")

    st.subheader("Raw Data Preview")

    if (RAW_DIR / "flights.csv").exists():

        raw_preview = pd.read_csv(
            RAW_DIR / "flights.csv",
            nrows=20
        )

        st.dataframe(
            raw_preview,
            hide_index=True
        )

    else:
        st.warning("The original CSV file was not found.")

    st.divider()

    st.header("2. Missing Values")

    missing = pd.DataFrame({
        "Column": [
            "Tail Number",
            "Departure Time",
            "Departure Delay",
            "Taxi Out",
            "Wheels Off",
            "Scheduled Time",
            "Elapsed Time",
            "Air Time",
            "Wheels On",
            "Taxi In",
            "Arrival Time",
            "Arrival Delay",
            "Cancellation Reason",
            "Air System Delay",
            "Security Delay",
            "Airline Delay",
            "Late Aircraft Delay",
            "Weather Delay"
        ],

        "Missing Values": [
            14721,
            86153,
            86153,
            89047,
            89047,
            6,
            105071,
            105071,
            92513,
            92513,
            92513,
            105071,
            5729195,
            4755640,
            4755640,
            4755640,
            4755640,
            4755640
        ]
    })

    missing["Percentage"] = (
        missing["Missing Values"] / 5819079 * 100
    ).round(2)

    st.dataframe(
        missing,
        hide_index=True
    )

    st.write("""
    Missing values were investigated before making
    cleaning decisions.

    All missing arrival delays were associated with
    cancelled or diverted flights. These values were
    preserved instead of replacing them with zero,
    which would affect the accuracy of the analysis.
    """)

    st.divider()

    st.header("3. Cleaning Operations")

    cleaning_steps = [

        (
            "Column Names",
            "Standardized column names to lowercase."
        ),

        (
            "Duplicate Records",
            "Checked for duplicate records. No duplicates were found."
        ),

        (
            "Flight Dates",
            "Combined year, month and day into a date column."
        ),

        (
            "Missing Tail Numbers",
            "Preserved missing values and added a Boolean flag."
        ),

        (
            "Missing Arrival Delays",
            "Preserved NULL values for cancelled and diverted flights."
        ),

        (
            "Cancellation Reasons",
            "Converted letter codes into readable descriptions."
        ),

        (
            "Flight Status",
            "Classified flights as completed, cancelled or diverted."
        ),

        (
            "Arrival Status",
            "Classified flights as early, on time, delayed, cancelled or diverted."
        ),

        (
            "Negative Delays",
            "Preserved negative values because they represent early arrivals or departures."
        ),

        (
            "Extreme Delays",
            "Flagged arrival delays of 360 minutes or more."
        ),

        (
            "Airport Identifiers",
            "Converted numerical airport identifiers into standard airport codes."
        ),

        (
            "Time Normalization",
            "Converted HHMM clock values into minutes since midnight."
        ),

        (
            "Midnight Rollover",
            "Normalized 2400 to zero minutes and preserved rollover flags."
        ),

        (
            "Missing Scheduled Durations",
            "Preserved six missing durations without inventing values."
        ),

        (
            "Missing Airport Coordinates",
            "Flagged three airports with missing coordinates."
        ),

        (
            "Missing Delay Causes",
            "Preserved missing values where delay causes were not reported."
        ),

        (
            "Data Validation",
            "Verified airline codes, airport codes, dates and duplicate records."
        )
    ]

    for number, (title, description) in enumerate(
        cleaning_steps,
        start=1
    ):
        with st.expander(f"{number}. {title}"):
            st.write(description)

    st.divider()

    st.header("4. Airport Identifier Correction")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Origin Codes Corrected",
        "486,165"
    )

    col2.metric(
        "Destination Codes Corrected",
        "486,165"
    )

    col3.metric(
        "Remaining Numeric Codes",
        "0"
    )

    airport_comparison = run_query("""
        SELECT
            flight_date,
            original_origin_airport,
            origin_airport,
            original_destination_airport,
            destination_airport
        FROM flights
        WHERE numeric_origin_code = TRUE
        LIMIT 20;
    """)

    st.dataframe(
        airport_comparison,
        hide_index=True
    )

    st.write("""
    The original numerical airport identifiers were
    corrected using official October 2015 aviation
    records.

    Original values were retained for comparison.
    A total of 972,330 airport identifier values
    were corrected.
    """)

    st.divider()

    st.header("5. Time Normalization")

    st.metric(
        "Midnight Rollovers Normalized",
        "5,703"
    )

    time_comparison = run_query("""
        SELECT
            flight_date,
            arrival_time,
            arrival_time_minutes,
            arrival_time_rollover
        FROM flights
        WHERE arrival_time_rollover = TRUE
        LIMIT 20;
    """)

    st.dataframe(
        time_comparison,
        hide_index=True
    )

    st.write("""
    The value 2400 represents midnight at the end
    of a day.

    It was normalized to zero minutes, while a
    Boolean flag preserved the rollover information.

    The original clock values were retained.
    """)

    st.divider()

    st.header("6. Missing Scheduled Durations")

    st.metric("Missing Scheduled Durations", "6")

    missing_durations = run_query("""
        SELECT
            flight_date,
            airline,
            flight_number,
            origin_airport,
            destination_airport,
            scheduled_time,
            flight_status
        FROM flights
        WHERE scheduled_time_missing = TRUE;
    """)

    st.dataframe(
        missing_durations,
        hide_index=True
    )

    st.write("""
    Five of these flights were cancelled and one
    was diverted.

    Missing durations were preserved because
    replacing them with estimated values could
    introduce inaccurate information.
    """)

    st.divider()

    st.header("7. Missing Airport Coordinates")

    st.metric("Airports With Missing Coordinates", "3")

    missing_coordinates = run_query("""
        SELECT
            airport_code,
            airport_name,
            city,
            state,
            latitude,
            longitude
        FROM airports
        WHERE coordinates_missing = TRUE;
    """)

    st.dataframe(
        missing_coordinates,
        hide_index=True
    )

    st.write("""
    Missing geographical coordinates were preserved
    instead of assigning incorrect locations.
    """)

    st.divider()

    st.header("8. Final Cleaned Dataset")

    col1, col2, col3 = st.columns(3)

    col1.metric("Final Records", "5,819,079")
    col2.metric("Final Columns", "54")
    col3.metric("Invalid Dates", "0")

    cleaned_preview = run_query("""
        SELECT
            flight_date,
            airline,
            origin_airport,
            destination_airport,
            arrival_delay,
            flight_status,
            arrival_status
        FROM flights
        ORDER BY flight_id
        LIMIT 20;
    """)

    st.dataframe(
        cleaned_preview,
        hide_index=True
    )

    st.write("""
    The final dataset contains 23 additional columns
    created during cleaning and transformation.

    All original flight records were retained.
    """)

    st.divider()

    st.header("9. Parquet Optimization")

    csv_path = RAW_DIR / "flights.csv"
    parquet_path = CLEANED_DIR / "flights_final.parquet"

    if csv_path.exists() and parquet_path.exists():

        csv_size = (
            csv_path.stat().st_size / (1024 ** 2)
        )

        parquet_size = (
            parquet_path.stat().st_size / (1024 ** 2)
        )

        reduction = (
            1 - parquet_size / csv_size
        ) * 100

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "CSV Size",
            f"{csv_size:.2f} MiB"
        )

        col2.metric(
            "Parquet Size",
            f"{parquet_size:.2f} MiB"
        )

        col3.metric(
            "Size Reduction",
            f"{reduction:.2f}%"
        )

        fig, ax = plt.subplots(figsize=(7, 3))

        ax.barh(
            ["Original CSV", "Cleaned Parquet"],
            [csv_size, parquet_size],
            color=["gray", "steelblue"]
        )

        ax.set_xlabel("File Size (MiB)")
        ax.set_title("CSV vs Parquet Storage")

        fig.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

        st.write("""
        Parquet is a column-oriented storage format
        that supports compression and selective
        column reading.

        This comparison uses the actual file sizes,
        even though the cleaned dataset contains
        more columns than the original dataset.
        """)

    else:
        st.warning(
            "The CSV or Parquet file was not found."
        )

    st.divider()

    st.header("10. PostgreSQL Integration")

    database_counts = run_query("""
        SELECT 'Flights' AS dataset, COUNT(*) AS records
        FROM flights

        UNION ALL

        SELECT 'Airlines', COUNT(*)
        FROM airlines

        UNION ALL

        SELECT 'Airports', COUNT(*)
        FROM airports;
    """)

    st.dataframe(
        database_counts,
        hide_index=True
    )

    st.write("""
    The cleaned datasets were imported into PostgreSQL
    using the COPY command and batch processing.

    Database indexes were created to improve the
    performance of analytical queries and filtering.
    """)

elif page == "Database Explorer":

    st.title("Database Explorer")

    st.write(
        "Browse, search and export records stored in PostgreSQL."
    )

    selected_table = st.selectbox(
        "Select Table",
        ["Flights", "Airlines", "Airports"]
    )

    if selected_table == "Flights":

        col1, col2 = st.columns(2)

        with col1:

            flight_number = st.text_input(
                "Flight Number"
            )

            flight_status = st.selectbox(
                "Flight Status",
                [
                    "All",
                    "Completed",
                    "Cancelled",
                    "Diverted"
                ]
            )

        with col2:

            filter_date = st.checkbox(
                "Filter by Date"
            )

            selected_date = st.date_input(
                "Flight Date",
                value=pd.Timestamp("2015-01-01").date(),
                min_value=pd.Timestamp("2015-01-01").date(),
                max_value=pd.Timestamp("2015-12-31").date(),
                disabled=not filter_date
            )

        record_limit = st.selectbox(
            "Number of Records",
            [20, 50, 100, 500, 1000]
        )

        conditions = []
        params = []

        if flight_number.strip():

            if flight_number.strip().isascii() and flight_number.strip().isdigit() and len(flight_number.strip()) <= 9:
                conditions.append("flight_number = %s")
                params.append(int(flight_number))
            else:
                st.warning("Enter a valid flight number.")
                st.stop()

        if flight_status != "All":
            conditions.append("flight_status = %s")
            params.append(flight_status)

        if filter_date:
            conditions.append("flight_date = %s")
            params.append(selected_date)

        where_clause = " AND ".join(conditions)

        if not where_clause:
            where_clause = "TRUE"

        params.append(record_limit)

        results = run_query(f"""
            SELECT
                flight_id,
                flight_date,
                airline,
                flight_number,
                origin_airport,
                destination_airport,
                departure_delay,
                arrival_delay,
                distance,
                flight_status,
                arrival_status
            FROM flights
            WHERE {where_clause}
            ORDER BY flight_id
            LIMIT %s;
        """, tuple(params))

    elif selected_table == "Airlines":

        results = run_query("""
            SELECT *
            FROM airlines
            ORDER BY airline_name;
        """)

    else:

        results = run_query("""
            SELECT *
            FROM airports
            ORDER BY airport_code;
        """)

    st.divider()

    st.metric(
        "Displayed Records",
        f"{len(results):,}"
    )

    if results.empty:

        st.warning("No matching records found.")

    else:

        st.dataframe(
            results,
            hide_index=True
        )

        csv_data = results.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="Download Results as CSV",
            data=csv_data,
            file_name=f"{selected_table.lower()}_results.csv",
            mime="text/csv"
        )


elif page == "Notifications":

    from notifications import generate_notifications

    st.title("Notifications")

    st.write(
        "Analytical alerts generated from historical flight records."
    )

    if st.button("Run Notification Check"):

        try:

            with st.spinner("Checking flight records..."):

                generate_notifications()

            st.success("Notification check completed.")

        except Exception as error:

            st.error(f"Notification check failed: {error}")

    conn = get_connection()

    try:

        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT notification_id, message, created_at, is_read
                FROM notifications
                ORDER BY created_at DESC, notification_id DESC;
            """)

            alerts = pd.DataFrame(
                cursor.fetchall(),
                columns=[col[0] for col in cursor.description]
            )

    finally:

        conn.close()

    unread = alerts[~alerts["is_read"].fillna(False).astype(bool)]

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Notifications", len(alerts))
    col2.metric("Unread", len(unread))
    col3.metric("Read", len(alerts) - len(unread))

    st.divider()

    if alerts.empty:

        st.info("No notifications have been generated.")

    else:

        show_unread = st.checkbox("Show unread only")

        displayed = unread if show_unread else alerts

        st.dataframe(displayed, hide_index=True)

        if not unread.empty:

            selected = st.selectbox(
                "Select notification to mark as read",
                options=unread["notification_id"].tolist(),
                format_func=lambda x: f"Notification {x}"
            )

            if st.button("Mark as Read"):

                conn = get_connection()

                try:

                    with conn.cursor() as cursor:

                        cursor.execute("""
                            UPDATE notifications
                            SET is_read = TRUE
                            WHERE notification_id = %s;
                        """, (int(selected),))

                    conn.commit()

                except Exception as error:

                    conn.rollback()
                    st.error(f"Update failed: {error}")

                else:

                    st.rerun()

                finally:

                    conn.close()

    st.caption(
        "Scheduled checks run every five minutes while automation.py is active. "
        "Refresh this page to see newly stored alerts. Email delivery is pending configuration."
    )
