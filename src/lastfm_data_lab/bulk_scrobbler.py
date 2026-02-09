import csv
import random
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from .api import LastFM

load_dotenv()

API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")

CSV_FILE = ""
START_DATE = datetime(2021, 1, 1)
END_DATE = datetime(2023, 12, 31, 23, 59, 59)
BATCH_SIZE = 50
DELAY_BETWEEN_BATCHES = 1


def load_session(api: LastFM) -> str:
    try:
        session_key = open("lastfm_session.txt", "r").read().strip()
        if session_key:
            print(f"session loaded: {session_key[:10]}...")
            api.authenticate(session_key)
            return session_key
    except FileNotFoundError:
        pass
    
    session_key = api.authenticate()
    open("lastfm_session.txt", "w").write(session_key)
    return session_key


def test_scrobble(api: LastFM):
    import time
    timestamp = int(time.time()) - 300
    timestamp_old = 1609515577

    print("\ntest scrobbles:")

    tests = [
        ("radiohead/creep (recent)", "Radiohead", "Creep", timestamp, "Pablo Honey"),
        ("bjork/hyperballad (recent)", "Bjork", "Hyperballad", timestamp - 600, "Post"),
        ("bjork/joga (2021)", "Bjork", "Joga", timestamp_old, "Homogenic")
    ]

    for label, artist, track, ts, album in tests:
        print(f"  {label}")
        result = api.track.scrobble(artist, track, ts, album)
        print_test_result(result)


def print_test_result(result):
    if "scrobbles" in result:
        accepted = result["scrobbles"].get("@attr", {}).get("accepted", 0)
        ignored = result["scrobbles"].get("@attr", {}).get("ignored", 0)
        print(f"    ok: {accepted}, ignored: {ignored}")

        if ignored > 0:
            scrobble = result["scrobbles"].get("scrobble", {})
            code = scrobble.get("ignoredMessage", {}).get("code", "0")
            error_codes = {"1": "artist", "2": "track", "3": "ts old", "4": "ts new", "5": "limit"}
            print(f"    err: {error_codes.get(code, f'code {code}')}")
    else:
        print(f"    {result}")


def load_csv(filename: str) -> list:
    tracks = []
    with open(filename, "r", encoding="utf-8") as f:
        for row in csv.reader(f):
            if len(row) < 2:
                continue
            track = {"artist": row[0].strip('"'), "track": row[1].strip('"')}
            if len(row) >= 3:
                track["album"] = row[2].strip('"')
            if len(row) >= 4:
                try:
                    track["timestamp"] = int(row[3].strip('"'))
                except:
                    pass
            if len(row) >= 5:
                try:
                    track["duration"] = int(row[4].strip('"'))
                except:
                    pass
            tracks.append(track)
    return tracks


def generate_timestamps(tracks: list) -> list:
    total_seconds = int((END_DATE - START_DATE).total_seconds())
    timestamps = sorted([int((START_DATE + timedelta(seconds=random.randint(0, total_seconds))).timestamp()) for _ in range(len(tracks))])
    for track, ts in zip(tracks, timestamps):
        track["timestamp"] = ts
    return tracks


def main():
    print("bulk scrobbler")

    if not API_KEY or not API_SECRET:
        print("error: set API_KEY and API_SECRET in .env")
        print("get credentials: https://www.last.fm/api/account/create")
        return

    api = LastFM(API_KEY, API_SECRET)
    load_session(api)
    test_scrobble(api)

    print(f"\nloading {CSV_FILE}")
    tracks = load_csv(CSV_FILE)
    print(f"{len(tracks)} tracks loaded")

    tracks_sem_ts = [t for t in tracks if "timestamp" not in t]
    if tracks_sem_ts:
        print(f"{len(tracks_sem_ts)} tracks without ts, generating...")
        tracks = generate_timestamps(tracks)
    else:
        print(f"timestamps from csv")

    print(f"\nready: {len(tracks)} scrobbles")
    print(f"first: {tracks[0]['artist']} - {tracks[0]['track']} @ {datetime.fromtimestamp(tracks[0]['timestamp'])}")
    print(f"last: {tracks[-1]['artist']} - {tracks[-1]['track']} @ {datetime.fromtimestamp(tracks[-1]['timestamp'])}")

    confirm = input("\ncontinue? (y/n): ").lower()
    if confirm != "y":
        return

    total_batches = (len(tracks) + BATCH_SIZE - 1) // BATCH_SIZE
    accepted = 0
    ignored = 0

    print(f"\nsending {total_batches} batches...")

    for i in range(0, len(tracks), BATCH_SIZE):
        batch = tracks[i:i + BATCH_SIZE]
        batch_num = (i // BATCH_SIZE) + 1

        try:
            result = api.track.scrobble_batch(batch)

            if "scrobbles" in result:
                scrobbles = result["scrobbles"]
                if "@attr" in scrobbles:
                    batch_accepted = int(scrobbles["@attr"].get("accepted", 0))
                    batch_ignored = int(scrobbles["@attr"].get("ignored", 0))
                    accepted += batch_accepted
                    ignored += batch_ignored

                if batch_num == 1 and batch_ignored > 0:
                    print(f"  batch {batch_num}/{total_batches}: {batch_accepted} ok, {batch_ignored} ignored")
                    scrobble_list = scrobbles.get("scrobble", [])
                    if isinstance(scrobble_list, dict):
                        scrobble_list = [scrobble_list]

                    error_codes = {"1": "artist", "2": "track", "3": "ts old", "4": "ts new", "5": "limit"}

                    for s in scrobble_list[:5]:
                        code = str(s.get("ignoredMessage", {}).get("code", "0"))
                        if code != "0":
                            track_name = s.get("track", {}).get("#text", "?")
                            reason = error_codes.get(code, f"code {code}")
                            print(f"    {track_name}: {reason}")
                elif batch_ignored > 0:
                    print(f"  batch {batch_num}/{total_batches}: {batch_accepted} ok, {batch_ignored} ignored")
                else:
                    print(f"  batch {batch_num}/{total_batches}: ok ({batch_accepted})")
            else:
                print(f"  batch {batch_num}/{total_batches}: {result}")

        except Exception as e:
            print(f"  batch {batch_num}/{total_batches}: error: {e}")

        if i + BATCH_SIZE < len(tracks):
            import time
            time.sleep(DELAY_BETWEEN_BATCHES)

    print(f"\nresult: {accepted} ok, {ignored} ignored, {accepted + ignored} total")


if __name__ == "__main__":
    main()
