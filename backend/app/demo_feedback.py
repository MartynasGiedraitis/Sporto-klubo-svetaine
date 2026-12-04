"""Varied humorous comments for the generated demo reviews."""
COMMENTS = [
    "Treniruotė buvo kaip gyvas Tinderis: daug akių kontakto, bet galiausiai porą radau tik su hanteliu.",
    "Atėjau dėl preso, pasilikau dėl žmogaus ant gretimo kilimėlio.",
    "Po pritūpimų laiptai tapo mano asmeniniu Voldemortu.",
    "Treneris sakė „dar vieną“. Melavo gražiau už mano buvusį.",
    "Prakaitavau taip, lyg Hermiona būtų paprašiusi parodyti namų darbus.",
    "Mano kardio šiandien buvo bandymas nepavėluoti į treniruotę.",
    "Tikėjausi jogos ramybės, gavau derybas su savo pakinkliais.",
    "Hantelis į mane žiūrėjo. Aš į hantelį. Chemija buvo, jėgų ne.",
    "Penki balai už trenerį, vienas už mano sprendimą prieš tai suvalgyti kebabą.",
    "Čia ne treniruotė, o Hogvartso egzaminas kojoms.",
    "Lentą laikiau tiek, kad spėjau permąstyti visas gyvenimo klaidas.",
    "Po treniruotės šluota būtų pravertusi: pėsčiomis namo grįžti buvo ambicinga.",
    "Treneris liepė įtempti pilvą. Įtempiau atmosferą.",
    "Atėjau pasportuoti, išėjau kaip naujagimis elnias ant ledo.",
    "Muzika gera, kompanija gera, mano ištvermė kažkur pakeliui pasimetė.",
    "Raumenys pabudo. Deja, labai pikti.",
    "Burtažodis „Accio presas“ neveikia. Pasirodo, dar reikia judėti.",
    "Užsirašiau į funkcinę. Dabar funkcionuoju tik nuo kavos iki sofos.",
    "Per apšilimą supratau, kad mano kūnas turi neatrastų nustatymų.",
    "Pritūpiau už save, už draugą ir už visus nesuvalgytus cepelinus.",
    "Gera treniruotė. Rytoj į tualetą sėsiu su garso efektais.",
    "Mano sportinis laikrodis paklausė, ar man viskas gerai. Man irgi įdomu.",
    "Trenerio „lengvas tempas“ ir mano „lengvas tempas“ gyvena skirtingose galaktikose.",
    "Tempimo metu pasiekiau vidinę ramybę. Kojų pirštų vis dar nepasiekiau.",
    "Su partneriu susidirbom puikiai: jis skaičiavo, aš kentėjau.",
    "Po šitos treniruotės net Sneipas pasakytų: neblogai.",
    "Salėje palikau prakaitą, orumą ir kažkur gertuvę.",
    "Pradžioje buvau Grifų Gūžta, pabaigoje norėjau tik į lovą.",
    "Kvėpuoti nepamiršau. Tiesą sakant, tai buvo pagrindinė mano veikla.",
    "Treniruotė tokia intensyvi, kad telefonas pats pasiūlė išsikviesti taksi.",
    "Daugiau flirtavau su vandens pertraukėlėmis nei su žmonėmis.",
    "Treneris motyvuoja taip, kad net mano tinginys pradėjo lankyti reguliariai.",
    "Kojų diena buvo vakar, bet mano kojos oficialų skundą pateikė šiandien.",
    "Būčiau davęs penkis balus, bet rankos dar dreba nuo atsispaudimų.",
    "Čia radau viską: gerą nuotaiką, naujų draugų ir raumenį, apie kurį nežinojau.",
    "Po treniruotės jaučiuosi kaip Haris po kvidičo: gyvas, bet su klausimais.",
]


def refresh_demo_feedback():
    from .db import get_db, transaction
    from .demo_names import DEMO_NAMES
    def work(session):
        db = get_db()
        users = [u["_id"] for u in db.users.find({"email": {"$in": list(DEMO_NAMES)}, "role": "member"}, session=session)]
        bookings = [b["_id"] for b in db.bookings.find({"userId": {"$in": users}}, session=session)]
        reviews = list(db.reviews.find({"bookingId": {"$in": bookings}}, session=session).sort("_id", 1))
        for i, review in enumerate(reviews):
            db.reviews.update_one({"_id": review["_id"]}, {"$set": {"comment": COMMENTS[i % len(COMMENTS)]}}, session=session)
        return len(reviews)
    return transaction(work)


if __name__ == "__main__":
    from .db import mongo_client
    from .demo_names import rename_demo_users
    try:
        print(f"Renamed: {rename_demo_users()}; refreshed reviews: {refresh_demo_feedback()}")
    finally:
        mongo_client.close()
