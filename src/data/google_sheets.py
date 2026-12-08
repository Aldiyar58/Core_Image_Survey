"""Read-only access to the spreadsheet."""
import gspread

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
REQUIRED_KEY_FIELDS = ["private_key", "client_email", "token_uri"]


class DataLoadError(RuntimeError):
    """Loading failed; the message is safe to show in the UI."""


def fetch_raw(spreadsheet_id: str, account_info: dict[str, str]) -> dict[str, list[list[str]]]:
    """Return every tab as a list of rows of display strings."""
    missing = [f.upper() for f in REQUIRED_KEY_FIELDS if not account_info.get(f)]
    if missing:
        raise DataLoadError(
            f"Service account settings are missing: {', '.join(missing)}. See README, 'Google access'.")
    try:
        client = gspread.service_account_from_dict(account_info, scopes=SCOPES)
        book = client.open_by_key(spreadsheet_id)
        return {tab.title: tab.get_all_values() for tab in book.worksheets()}
    except Exception as error:
        # Only the exception type is exposed: messages may quote the key.
        raise DataLoadError(
            f"Could not read the spreadsheet ({type(error).__name__}). Check the service account variables "
            "in .env / Streamlit secrets, that the sheet is shared with the service account, the Sheets API "
            "is enabled and the network is up."
        ) from None
