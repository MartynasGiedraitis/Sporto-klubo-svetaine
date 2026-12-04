"""Additional repeatable demo fixtures: python -m app.seed_extra."""
from datetime import timedelta
from zoneinfo import ZoneInfo
from .seed import seed
from .db import get_db, transaction, mongo_client
from .common import now, timestamps
from .security import hash_password
from .events import record_event
from .training import booking_snapshot
from .demo_names import EXTRA_NAMES
from .demo_feedback import COMMENTS


def seed_extra():
    seed()
    db = get_db()
    password = hash_password("Sportas123!")
    anchor = now().astimezone(ZoneInfo("Europe/Vilnius")).replace(hour=12, minute=0, second=0, microsecond=0)
    coaches = list(db.users.find({"role": "trainer", "isActive": True}).sort("email", 1))
    rooms = list(db.rooms.find({"isActive": True}).sort("name", 1))
    plans = list(db.membership_plans.find({"isActive": True}).sort("durationDays", 1))
    names = EXTRA_NAMES

    def work(session):
        if db.users.find_one({"email": "demo01@pulse.lt"}, session=session):
            return "Papildomi duomenys jau sukurti."
        def insert(collection, data):
            item = timestamps(data)
            db[collection].insert_one(item, session=session)
            return item
        def emit(kind, payload, date):
            event = record_event(kind, payload, session)
            db.events.update_one({"_id": event["_id"]}, {"$set": {"occurredAt": date}}, session=session)
        members = []
        for i, (first, last) in enumerate(names):
            user = insert("users", {"email": f"demo{i+1:02}@pulse.lt", "firstName": first, "lastName": last, "birthYear": 1990+i, "role": "member", "passwordHash": password, "isActive": True, "bookingVersion": 0, "scheduleVersion": 0})
            plan = plans[i % len(plans)]
            purchased = anchor-timedelta(days=24-i)
            membership = insert("memberships", {"userId": user["_id"], "planId": plan["_id"], "startsAt": purchased, "expiresAt": purchased+timedelta(days=plan["durationDays"]), "purchasedAt": purchased, "pricePaid": plan["price"], "planNameSnapshot": plan["name"], "status": "active"})
            emit("membership_purchased", {"membershipId": str(membership["_id"]), "userId": str(user["_id"]), "planId": str(plan["_id"]), "planName": plan["name"], "pricePaid": plan["price"]}, purchased)
            members.append((user, membership))
        counts = {"sessions": 0, "bookings": 0, "reviews": 0}
        for day in range(-14, 8):
            coach, room = coaches[day % len(coaches)], rooms[day % len(rooms)]
            start = anchor+timedelta(days=day)
            end = start+timedelta(hours=1)
            if db.training_sessions.find_one({"status": {"$ne": "cancelled"}, "startsAt": {"$lt": end}, "endsAt": {"$gt": start}, "$or": [{"trainerId": coach["_id"]}, {"roomId": room["_id"]}]}, session=session):
                continue
            training = insert("training_sessions", {"title": ["Demo: funkcinė jėga", "Demo: mobilumas", "Demo: ištvermė"][day % 3], "type": ["Funkcinė", "Mobilumas", "Ištvermė"][day % 3], "trainerId": coach["_id"], "roomId": room["_id"], "startsAt": start, "endsAt": end, "capacity": room["capacity"], "description": "Demonstracinė treniruotė analitikos peržiūrai.", "status": "completed" if day < 0 else "scheduled", "bookedCount": 0, "scheduleVersion": 0})
            active = 0
            for i, (user, membership) in enumerate(members):
                if (i+day) % 4 == 0 or membership["startsAt"] > start or membership["expiresAt"] < end:
                    continue
                cancelled = (i+day) % 7 == 0
                status = "cancelled" if cancelled else ("no_show" if (i+day) % 5 == 0 else "attended") if day < 0 else "registered"
                booked = max(membership["startsAt"], start-timedelta(days=2))
                booking = insert("bookings", {"userId": user["_id"], "sessionId": training["_id"], "membershipId": membership["_id"], "status": status, "bookedAt": booked, "lifecycleVersion": 1, "attendanceVersion": 1 if status in ("attended", "no_show") else 0})
                payload = booking_snapshot(booking, training, session)
                emit("booking_created", {**payload, "attendanceVersion": 0}, booked)
                if cancelled:
                    db.bookings.update_one({"_id": booking["_id"]}, {"$set": {"cancelledAt": start-timedelta(hours=2)}}, session=session)
                    emit("booking_cancelled", {**payload, "reason": "member_cancelled"}, start-timedelta(hours=2))
                else:
                    active += 1
                if status in ("attended", "no_show"):
                    db.bookings.update_one({"_id": booking["_id"]}, {"$set": {"attendanceMarkedAt": end, "attendanceMarkedBy": coach["_id"]}}, session=session)
                    emit("attendance_marked", {**payload, "status": status}, end)
                if status == "attended" and (i+day) % 2 == 0:
                    rating = 3+(i+day) % 3
                    review = insert("reviews", {"bookingId": booking["_id"], "sessionId": training["_id"], "userId": user["_id"], "trainerId": coach["_id"], "rating": rating, "comment": COMMENTS[counts["reviews"] % len(COMMENTS)]})
                    emit("review_created", {**payload, "reviewId": str(review["_id"]), "rating": rating}, end+timedelta(hours=1))
                    counts["reviews"] += 1
                counts["bookings"] += 1
            db.training_sessions.update_one({"_id": training["_id"]}, {"$set": {"bookedCount": active}}, session=session)
            counts["sessions"] += 1
        return {"members": len(members), "memberships": len(members), **counts}
    print(transaction(work))


if __name__ == "__main__":
    try:
        seed_extra()
    finally:
        mongo_client.close()
