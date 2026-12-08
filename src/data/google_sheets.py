"""Read-only access to the spreadsheet."""
from pathlib import Path

import gspread

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]


class DataLoadError(RuntimeError):
    """Loading failed; the message is safe to show in the UI."""


def fetch_raw(spreadsheet_id: str, key_file: Path) -> dict[str, list[list[str]]]:
    """Return every tab as a list of rows of display strings."""
    if not Path(key_file).is_file():
        raise DataLoadError("Service account key file was not found. See README, 'Google access'.")
    try:
        client = gspread.service_account(filename=str(key_file), scopes=SCOPES)
        book = client.open_by_key(spreadsheet_id)
        return {tab.title: tab.get_all_values() for tab in book.worksheets()}
    except Exception as error:
        # Only the exception type is exposed: messages may quote key file content.
        raise DataLoadError(
            f"Could not read the spreadsheet ({type(error).__name__}). Check that the key file is valid JSON, "
            "the sheet is shared with the service account, the Sheets API is enabled and the network is up."
        ) from None
