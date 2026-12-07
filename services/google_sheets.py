
import json
import gspread

from google.oauth2.service_account import Credentials

from config.settings import (
    GOOGLE_SHEET_ID,
    GOOGLE_CREDENTIALS_PATH,
    GOOGLE_CREDENTIALS_JSON,
    MENU_SHEET,
    INVENTORY_SHEET,
    ORDERS_SHEET
)


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets"
]


def connect_google_sheets():

    # Cloud environment
    if GOOGLE_CREDENTIALS_JSON:

        credentials_info = json.loads(
            GOOGLE_CREDENTIALS_JSON
        )

        credentials = Credentials.from_service_account_info(
            credentials_info,
            scopes=SCOPES
        )

    # Local development environment
    else:

        credentials = Credentials.from_service_account_file(
            str(GOOGLE_CREDENTIALS_PATH),
            scopes=SCOPES
        )

    client = gspread.authorize(credentials)

    spreadsheet = client.open_by_key(
        GOOGLE_SHEET_ID
    )

    return spreadsheet


def get_worksheet(sheet_name):

    spreadsheet = connect_google_sheets()

    return spreadsheet.worksheet(sheet_name)


def get_menu_data():

    worksheet = get_worksheet(MENU_SHEET)

    return worksheet.get_all_records()


def get_inventory_data():

    worksheet = get_worksheet(INVENTORY_SHEET)

    return worksheet.get_all_records()


def get_orders_data():

    worksheet = get_worksheet(ORDERS_SHEET)

    return worksheet.get_all_records(
        numericise_ignore=["all"]
    )
