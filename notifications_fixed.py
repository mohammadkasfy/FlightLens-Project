import os
import smtplib
import ssl
from email.message import EmailMessage
from database import get_connection

import ezgmail # ****************

ezgmail.init() # ****************

def send_email(message):
    recipient = "mohammadkasfy@gmail.com"
    ezgmail.send(
    recipient,
    "FlightLens Notification",
    message,
    )
    print("Email sent.")



# def send_email(message):

#     sender = os.getenv("EMAIL_SENDER")
#     receiver = os.getenv("EMAIL_RECEIVER")
#     password = os.getenv("EMAIL_PASSWORD")
#     port = int(os.getenv("EMAIL_PORT", "465"))

#     if not all([sender, receiver, password]):
#         raise ValueError("Email configuration is incomplete.")

#     email = EmailMessage()
#     email["Subject"] = "FlightLens Notification"
#     email["From"] = sender
#     email["To"] = receiver

#     email.set_content(message)

#     with smtplib.SMTP_SSL(
#         "smtp.gmail.com",
#         port,
#         timeout=30,
#         context=ssl.create_default_context()
#     ) as server:

#         server.login(sender, password)
#         server.send_message(email)

#     print("Email sent successfully!")


def generate_notifications():

    conn = get_connection()
    messages = []

    try:

        with conn.cursor() as cursor:

            cursor.execute("""
                ALTER TABLE notifications
                ADD COLUMN IF NOT EXISTS email_sent
                BOOLEAN DEFAULT FALSE;
            """)

            cursor.execute("""
                SELECT
                    month,
                    COUNT(*) AS total_flights,
                    SUM(cancelled) AS cancelled_flights,
                    SUM(cancelled) * 100.0 / COUNT(*) AS cancellation_rate
                FROM flights
                GROUP BY month
                HAVING SUM(cancelled) * 100.0 / COUNT(*) > 3
                ORDER BY month;
            """)

            for month, total, cancelled, rate in cursor.fetchall():

                message = (
                    f"High cancellation rate in month {month}: "
                    f"{rate:.2f}% ({cancelled:,} out of "
                    f"{total:,} flights)."
                )

                messages.append(message)

            cursor.execute("""
                SELECT
                    a.airline_name,
                    AVG(f.arrival_delay) AS average_delay
                FROM flights f
                JOIN airlines a
                    ON f.airline = a.airline_code
                GROUP BY a.airline_name
                HAVING AVG(f.arrival_delay) > 15
                ORDER BY average_delay DESC;
            """)

            for airline, delay in cursor.fetchall():

                message = (
                    f"High average arrival delay for {airline}: "
                    f"{delay:.2f} minutes."
                )

                messages.append(message)

            new_notifications = 0

            for message in messages:

                cursor.execute("""
                    INSERT INTO notifications (message)
                    SELECT %s
                    WHERE NOT EXISTS (
                        SELECT 1
                        FROM notifications
                        WHERE message = %s
                    );
                """, (message, message))

                if cursor.rowcount > 0:

                    new_notifications += 1
                    print(message)

            conn.commit()

            print(
                f"New notifications created: {new_notifications}"
            )

            cursor.execute("""
                SELECT notification_id, message
                FROM notifications
                WHERE email_sent = FALSE
                ORDER BY notification_id;
            """)

            pending_emails = cursor.fetchall()

            for notification_id, message in pending_emails:

                try:

                    send_email(message)

                    cursor.execute("""
                        UPDATE notifications
                        SET email_sent = TRUE
                        WHERE notification_id = %s;
                    """, (notification_id,))

                    conn.commit()

                except Exception as error:

                    conn.rollback()
                    print(f"Email failed: {error}")

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


if __name__ == "__main__":

    generate_notifications()
