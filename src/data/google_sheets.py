"""Read-only access to the spreadsheet."""
import gspread

SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]
REQUIRED_KEY_FIELDS = ["private_key", "client_email", "token_uri"]


class DataLoadError(RuntimeError):
    """Loading failed; the message is safe to show in the UI."""


# One authorised HTTP client per set of credentials, kept for the process: its OAuth token (valid 1 h, refreshed
# by google-auth) cost ~2 s to fetch, which every refresh used to pay again.
_clients: dict[tuple, object] = {}


def reset_client() -> None:
    _clients.clear()


def _http(account_info: dict[str, str]):
    key = tuple(sorted(account_info.items()))
    if key not in _clients:
        _clients.clear()  # credentials changed: drop the old client
        _clients[key] = gspread.service_account_from_dict(account_info, scopes=SCOPES).http_client
    return _clients[key]


def _a1_tab(title: str) -> str:
    """A whole-tab A1 range; a quote inside the title is doubled."""
    return "'" + title.replace("'", "''") + "'"


def fetch_raw(spreadsheet_id: str, account_info: dict[str, str]) -> dict[str, list[list[str]]]:
    """Return every tab as a list of rows of display strings.

    Two API calls: tab titles only, then all tabs in one batch (one call per tab took ~8 s on the real sheet).
    Rows may be shorter than the header: the API drops trailing empty cells; the loader pads them.
    """
    missing = [f.upper() for f in REQUIRED_KEY_FIELDS if not account_info.get(f)]
    if missing:
        raise DataLoadError(
            f"Service account settings are missing: {', '.join(missing)}. See README, 'Google access'.")
    try:
        http = _http(account_info)
        meta = http.fetch_sheet_metadata(spreadsheet_id, params={"fields": "sheets.properties.title"})
        titles = [sheet["properties"]["title"] for sheet in meta.get("sheets", [])]
        if not titles:
            return {}
        ranges = http.values_batch_get(spreadsheet_id, [_a1_tab(t) for t in titles])["valueRanges"]
        return {title: part.get("values", []) for title, part in zip(titles, ranges)}
    except Exception as error:
        reset_client()  # the next attempt starts from a fresh connection
        # Only the exception type is exposed: messages may quote the key.
        raise DataLoadError(
            f"Could not read the spreadsheet ({type(error).__name__}). Check the service account variables "
            "in .env / Streamlit secrets, that the sheet is shared with the service account, the Sheets API "
            "is enabled and the network is up."
        ) from None
