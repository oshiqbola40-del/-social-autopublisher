from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow


SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
CLIENT_FILE = "credentials/youtube.json"
TOKEN_FILE = "credentials/youtube-token.json"


def main() -> None:
    if not Path(CLIENT_FILE).exists():
        raise SystemExit("credentials/youtube.json fayli topilmadi")

    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_FILE, SCOPES)
    credentials = flow.run_local_server(port=0)
    Path(TOKEN_FILE).parent.mkdir(parents=True, exist_ok=True)
    Path(TOKEN_FILE).write_text(credentials.to_json())
    print("YouTube authorization complete")


if __main__ := __name__ == "__main__":
    main()
