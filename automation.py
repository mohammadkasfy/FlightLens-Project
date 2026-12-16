from apscheduler.schedulers.blocking import BlockingScheduler
from notifications import generate_notifications
from datetime import datetime


def run_automation():

    print(f"\nRunning automated check: {datetime.now():%Y-%m-%d %H:%M:%S}")

    try:

        generate_notifications()

        print("Automated check completed successfully.")

    except Exception as error:

        print(f"Automation error: {error}")


if __name__ == "__main__":

    scheduler = BlockingScheduler()

    scheduler.add_job(
        run_automation,
        trigger="interval",
        minutes=5,
        max_instances=1,
        coalesce=True
    )

    print("FlightLens Automation Started")
    print("Checking flight records every 5 minutes.")
    print("Press Ctrl+C to stop.")

    run_automation()

    try:

        scheduler.start()

    except (KeyboardInterrupt, SystemExit):

        print("\nFlightLens Automation Stopped.")