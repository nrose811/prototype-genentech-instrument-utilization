from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from ts_data_app_instrument_tracking.main import main

if __name__ == "__main__":
    main()
