# top genres from top artists

import os
from collections import Counter
from dotenv import load_dotenv
from .api import LastFM

load_dotenv()

API_KEY = os.getenv("API_KEY")
USERNAME = os.getenv("USERNAME", "")


def main():
    print("top genres")

    if not API_KEY:
        print("error: set API_KEY in .env")
        return

    username = USERNAME if USERNAME else input("username: ").strip()
    if not username:
        print("error: username required")
        return

    api = LastFM(API_KEY)
    limit = 50

    print(f"fetching {limit} artists for {username}")
    
    try:
        artists = api.user.get_top_artists(username, limit=limit)
    except Exception as e:
        print(f"error: {e}")
        return

    if not artists:
        print("error: no artists found")
        return

    print(f"{len(artists)} artists found")

    genre_counter = Counter()
    genre_plays = Counter()

    print("analyzing genres...")

    for artist in artists:
        artist_name = artist.get("name", "")
        playcount = int(artist.get("playcount", 0))
        
        try:
            tags = api.artist.get_top_tags(artist_name)
        except:
            continue

        for tag in tags[:3]:
            tag_name = tag.get("name", "").lower()
            if tag_name:
                genre_counter[tag_name] += 1
                genre_plays[tag_name] += playcount

    print("\ntop 10 genres (by artists):")
    for i, (genre, count) in enumerate(genre_counter.most_common(10), 1):
        plays = genre_plays[genre]
        print(f"{i:2}. {genre:<25} {count} artists, {plays:,} plays")

    print("\ntop 10 genres (by plays):")
    for i, (genre, plays) in enumerate(genre_plays.most_common(10), 1):
        count = genre_counter[genre]
        print(f"{i:2}. {genre:<25} {plays:,} plays, {count} artists")


if __name__ == "__main__":
    main()
