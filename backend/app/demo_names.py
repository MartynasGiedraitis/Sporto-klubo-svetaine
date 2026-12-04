"""Lithuanian Harry Potter character names; retain the existing coaches."""
EXTRA_NAMES = [
    ("Ronis", "Vizlis"), ("Hermiona", "Įkyrėlė"),
    ("Drakas", "Smirdžius"), ("Nevilis", "Nevėkšla"),
    ("Luna", "Geranorė"), ("Džinė", "Vizli"),
    ("Fredis", "Vizlis"), ("Džordžas", "Vizlis"),
    ("Albas", "Dumbldoras"), ("Severas", "Sneipas"),
    ("Rubėjus", "Hagridas"), ("Sirijus", "Blekas"),
]
DEMO_NAMES = {
    "member@pulse.lt": ("Haris", "Poteris"),
    "trainer@pulse.lt": ("Rocky", "Balboa"),
    "ieva@pulse.lt": ("Sarah", "Connor"),
    "admin@pulse.lt": ("Minerva", "Makgonagal"),
    **{f"demo{i:02}@pulse.lt": name for i, name in enumerate(EXTRA_NAMES, 1)},
}


def rename_demo_users():
    from .db import get_db, transaction
    def work(session):
        return sum(get_db().users.update_one(
            {"email": email}, {"$set": {"firstName": first, "lastName": last}},
            session=session,
        ).modified_count for email, (first, last) in DEMO_NAMES.items())
    return transaction(work)


if __name__ == "__main__":
    from .db import mongo_client
    try:
        print(f"Renamed accounts: {rename_demo_users()}")
    finally:
        mongo_client.close()
