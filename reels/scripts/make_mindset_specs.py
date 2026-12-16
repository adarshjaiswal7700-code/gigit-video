#!/usr/bin/env python3
"""Writes the specs for the mindset series (reels 018-035): motivation, consistency, discipline.
Run once: python3 scripts/make_mindset_specs.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
base = json.load(open(os.path.join(HERE, "017-business-mindset-16x9.json")))
for k in ("lines", "marquee", "title", "id", "audio_from", "cards", "badge"):
    base.pop(k, None)


def L(tts, cap, hl):
    return {"tts": tts, "cap": cap, "hl": hl}


def V(header, old, strike, new, new_at, in_at=None, mark="check"):
    c = {"type": "versus", "header": header, "old": old, "strike": strike, "new": new, "new_at": new_at, "mark": mark}
    if in_at:
        c["in_at"] = in_at
    return c


def C(header, big, big_at, pill, strike_at="mat"):
    return {"header": header, "big": big, "big_at": big_at, "strike_at": strike_at, "pill": pill}


def F(h4, h5, chips, curve="equity", top=None):
    f = {"h4": h4, "h5": h5, "curve": curve, "chips": chips}
    if top:
        f["top"] = top
    return f


DAY = lambda a, b: {"from": a, "to": b, "kind": "int", "prefix": "DAY "}
R = []

R.append(("018-feeling-decision", "Motivation feeling hai, discipline decision", [
    L("[warm] Motivation एक feeling है, discipline एक decision है!",
      "Motivation ek feeling hai, discipline ek decision hai.", ["decision"]),
    L("[warm] Feeling रोज़ बदलती है, कभी आती है कभी चली जाती है,",
      "Feeling roz badalti hai, kabhi aati hai kabhi chali jaati hai,", ["badalti"]),
    L("लेकिन decision तुम्हें हर दिन उठने की वजह देता है।",
      "lekin decision tumhe har din uthne ki wajah deta hai.", ["har", "din"]),
    L("[warm] Mood के भरोसे काम मत छोड़ो!", "Mood ke bharose kaam mat chhodo.", ["mood"]),
    L("[warm] एक बार decide करो,", "Ek baar decide karo,", ["decide"]),
    L("फिर रोज़ बस show up करो!", "phir roz bas show up karo.", ["show", "up"])], [
    V("KISPE BHAROSA KARO?", "FEELING", "discipline", "DECISION", "decision"),
    {"type": "meter", "header": "AAJ KA MOTIVATION", "from": 90, "to": 15, "kind": "pct", "bar": False, "color": "red",
     "start": "roz", "end": "jaati", "footer": [["MOOD", "ink"], ["UP & DOWN", "red"]], "footer_at": "kabhi"},
    {"type": "dots", "header": "DECISION = HAR DIN", "n": 7, "from": "har", "to": "deta", "pattern": "c",
     "footer": [["{n}/7", "red"], ["DIN", "ink"]]},
    C("MOOD KE BHAROSE", "KAAM CHHODNA", "kaam", "MAT CHHODO"),
    F("DECIDE", "SHOW UP DAILY", [["DECIDE", "phir"], ["SHOW UP", "show"], ["REPEAT", "karo"]], top=DAY(1, 90))]))

R.append(("019-consistency-jeetti", "Roz ki consistency jeetti hai", [
    L("[warm] एक दिन की मेहनत नहीं, रोज़ की consistency जीतती है!",
      "Ek din ki mehnat nahi, roz ki consistency jeetti hai.", ["consistency"]),
    L("[warm] एक दिन दस घंटे पढ़ना आसान है,", "Ek din das ghante padhna aasaan hai,", ["das", "ghante"]),
    L("लेकिन रोज़ एक घंटा पढ़ना साल में तीन सौ पैंसठ घंटे बनाता है।",
      "lekin roz ek ghanta padhna saal mein teen sau painsath ghante banata hai.", ["roz", "teen", "sau", "painsath"]),
    L("[warm] Zero वाला दिन मत आने दो!", "Zero wala din mat aane do.", ["zero"]),
    L("[warm] थोड़ा करो, पर रोज़ करो,", "Thoda karo, par roz karo,", ["roz"]),
    L("consistency ही तुम्हारी superpower है!", "consistency hi tumhari superpower hai.", ["superpower"])], [
    V("KYA JEETTA HAI?", "EK DIN KI MEHNAT", "nahi", "ROZ KI CONSISTENCY", "roz", in_at="din"),
    {"type": "meter", "header": "SIRF 1 DIN", "from": 0, "to": 10, "kind": "int", "suffix": " GHANTE",
     "start": "das", "end": "aasaan", "footer": [["1 DIN", "ink"], ["PHIR?", "red"]], "footer_at": "aasaan"},
    {"type": "meter", "header": "ROZ 1 GHANTA x 365", "from": 0, "to": 365, "kind": "int", "suffix": " GHANTE",
     "color": "red", "start": "saal", "end": "banata", "footer": [["1 SAAL", "ink"], ["365 GHANTE", "red"]],
     "footer_at": "banata"},
    C("KAAM KA", "ZERO DAY", "zero", "MAT AANE DO"),
    F("THODA, ROZ", "SUPERPOWER", [["ROZ", "consistency"], ["1 GHANTA", "superpower"], ["365", "hai"]],
      curve="compound", top={"from": 0, "to": 365, "kind": "int", "suffix": " HRS"})]))

R.append(("020-discipline-azaadi", "Discipline bandhan nahi, azaadi hai", [
    L("[warm] Discipline तुम्हें बांधता नहीं, आज़ाद करता है!",
      "Discipline tumhe baandhta nahi, azaad karta hai.", ["azaad"]),
    L("[warm] जो आज अपने खर्चे control करता है,", "Jo aaj apne kharche control karta hai,", ["control"]),
    L("कल वही अपनी मर्ज़ी की ज़िंदगी जीता है।", "kal wahi apni marzi ki zindagi jeeta hai.", ["marzi"]),
    L("[warm] आज के आराम के लिए कल मत बेचो!", "Aaj ke aaram ke liye kal mat becho.", ["kal"]),
    L("[warm] आज थोड़ा दर्द सह लो,", "Aaj thoda dard seh lo,", ["dard"]),
    L("कल पूरी आज़ादी मिलेगी!", "kal poori azaadi milegi.", ["azaadi"])], [
    V("DISCIPLINE KYA HAI?", "BANDHAN", "nahi", "AZAADI", "azaad", in_at="tumhe"),
    {"type": "checklist", "header": "AAJ KA DISCIPLINE", "rows": [["KHARCHE", "CONTROL", "kharche"],
     ["NEEND", "10 BAJE", "control"], ["PHONE", "LIMIT", "karta"]], "footer": [["AAJ", "ink"], ["CONTROL", "red"]]},
    {"type": "chart", "header": "KAL KI ZINDAGI", "path": "rise", "color": "red",
     "footer": [["MARZI KI", "red"], ["ZINDAGI", "ink"]], "footer_at": "marzi"},
    C("AAJ KA AARAM", "KAL BECHNA", "kal", "MAT BECHO"),
    F("AAJ DARD", "KAL AZAADI", [["SABR", "kal"], ["CONTROL", "poori"], ["AZAADI", "milegi"]], curve="compound",
      top={"from": 0, "to": 100, "kind": "pct", "prefix": "+"})]))

R.append(("021-chhoti-aadatein", "Badi success chhoti aadaton se", [
    L("[warm] बड़ी success बड़ी छलांग से नहीं, छोटी आदतों से आती है!",
      "Badi success badi chalaang se nahi, chhoti aadaton se aati hai.", ["chhoti", "aadaton"]),
    L("[warm] रोज़ सिर्फ एक percent better बनो,", "Roz sirf ek percent better bano,", ["ek", "percent"]),
    L("तो एक साल में तुम सैंतीस गुना बेहतर हो जाओगे।", "toh ek saal mein tum saintees guna behtar ho jaoge.",
      ["saintees", "guna"]),
    L("[warm] छोटी आदत को छोटा मत समझो!", "Chhoti aadat ko chhota mat samjho.", ["aadat"]),
    L("[warm] आज एक छोटा कदम लो,", "Aaj ek chhota kadam lo,", ["kadam"]),
    L("कल वही बड़ी जीत बनेगा!", "kal wahi badi jeet banega.", ["jeet"])], [
    V("SUCCESS KAISE AATI HAI?", "BADI CHALAANG", "nahi", "CHHOTI AADATEIN", "chhoti"),
    {"type": "dots", "header": "ROZ +1%", "n": 7, "from": "roz", "to": "bano", "pattern": "f",
     "footer": [["+1%", "red"], ["ROZ", "ink"]]},
    {"type": "chart", "header": "1 SAAL", "path": "compound", "color": "red",
     "footer": [["37X", "red"], ["BEHTAR", "ink"]], "footer_at": "saintees"},
    C("CHHOTI AADAT", "BEKAAR HAI?", "chhota", "MAT SAMJHO"),
    F("1% DAILY", "BADI JEET", [["1%", "kal"], ["DAILY", "badi"], ["365", "banega"]], curve="compound",
      top={"from": 1, "to": 37.8, "kind": "x"})]))

R.append(("022-abhi-shuru", "Perfect time nahi, abhi shuru karo", [
    L("[warm] Perfect time का इंतज़ार नहीं, अभी शुरू करो!", "Perfect time ka intezaar nahi, abhi shuru karo.", ["abhi"]),
    L("[warm] कल से, Monday से, नए साल से,", "Kal se, Monday se, naye saal se,", ["monday"]),
    L("ये सब बस बहाने हैं जो सालों तक चलते हैं।", "ye sab bas bahane hain jo saalon tak chalte hain.", ["bahane"]),
    L("[warm] Ready होने का wait मत करो!", "Ready hone ka wait mat karo.", ["ready"]),
    L("[warm] शुरू करो, सीखते जाओ,", "Shuru karo, seekhte jao,", ["shuru"]),
    L("ready तुम रास्ते में हो जाओगे!", "ready tum raste mein ho jaoge.", ["raste"])], [
    V("KAB SHURU KARE?", "PERFECT TIME", "nahi", "ABHI", "abhi", in_at="time"),
    {"type": "dots", "header": "KAB SE?", "n": 3, "from": "kal", "to": "naye", "pattern": "x",
     "footer": [["BAHANE", "ink"], ["{x}", "red"]]},
    {"type": "meter", "header": "INTEZAAR MEIN GAYE", "from": 0, "to": 3, "kind": "int", "suffix": " SAAL",
     "color": "red", "start": "bahane", "end": "chalte", "footer": [["KAAM", "ink"], ["ZERO", "red"]],
     "footer_at": "saalon"},
    C("READY HONE KA", "WAIT", "wait", "MAT KARO"),
    F("SHURU KARO", "RASTE MEIN SEEKHO", [["START", "ready"], ["SEEKHO", "raste"], ["GROW", "jaoge"]],
      top=DAY(1, 100))]))

R.append(("023-comfort-zone", "Comfort zone aaram deta hai, growth nahi", [
    L("[warm] Comfort zone आराम देता है, growth नहीं!", "Comfort zone aaram deta hai, growth nahi.", ["growth"]),
    L("[warm] जब तक डर लगता है, समझो तुम सीख रहे हो,", "Jab tak dar lagta hai, samjho tum seekh rahe ho,",
      ["dar", "seekh"]),
    L("और जब सब आसान लगे, तो अगला level उठाओ।", "aur jab sab aasaan lage, toh agla level uthao.", ["agla", "level"]),
    L("[warm] आराम को आदत मत बनाओ!", "Aaram ko aadat mat banao.", ["aaram"]),
    L("[warm] रोज़ थोड़ा uncomfortable रहो,", "Roz thoda uncomfortable raho,", ["uncomfortable"]),
    L("वही तुम्हें strong बनाएगा!", "wahi tumhe strong banayega.", ["strong"])], [
    V("COMFORT ZONE DETA HAI", "GROWTH", "nahi", "SIRF AARAM", "nahi", in_at="zone", mark="alert"),
    {"type": "meter", "header": "DAR KA MATLAB", "from": 0, "to": 100, "kind": "pct", "suffix": " SEEKH RAHE",
     "color": "red", "start": "dar", "end": "seekh", "footer": [["GROWTH", "ink"], ["ON", "red"]], "footer_at": "seekh"},
    {"type": "chart", "header": "NEXT LEVEL", "path": "rise", "color": "ink",
     "markers": [{"at": "aasaan", "label": "EASY"}], "footer": [["AGLA", "ink"], ["LEVEL", "red"]], "footer_at": "agla"},
    C("AARAM KO", "AADAT", "aadat", "MAT BANAO"),
    F("UNCOMFORTABLE", "STRONG", [["DAR", "wahi"], ["SEEKHO", "strong"], ["GROW", "banayega"]], curve="compound",
      top={"from": 0, "to": 100, "kind": "pct", "prefix": "+"})]))

R.append(("024-phone-sapne", "Tumhara time phone nahi, sapne deserve karte hain", [
    L("[warm] तुम्हारा time phone नहीं, तुम्हारे सपने deserve करते हैं!",
      "Tumhara time phone nahi, tumhare sapne deserve karte hain.", ["sapne"]),
    L("[warm] रोज़ चार घंटे scroll करते हो,", "Roz chaar ghante scroll karte ho,", ["chaar", "ghante"]),
    L("मतलब साल के दो महीने सिर्फ phone को दे देते हो।", "matlab saal ke do mahine sirf phone ko de dete ho.",
      ["do", "mahine"]),
    L("[warm] Notifications के गुलाम मत बनो!", "Notifications ke gulaam mat bano.", ["gulaam"]),
    L("[warm] Phone को दूर रखो,", "Phone ko door rakho,", ["door"]),
    L("focus अपने आप पास आएगा!", "focus apne aap paas aayega.", ["focus"])], [
    V("TUMHARA TIME KISKA?", "PHONE", "nahi", "TUMHARE SAPNE", "sapne", in_at="time"),
    {"type": "meter", "header": "SCREEN TIME", "from": 0, "to": 4, "kind": "int", "suffix": " GHANTE / DIN",
     "color": "red", "start": "roz", "end": "scroll", "footer": [["ROZ", "ink"], ["4 GHANTE", "red"]], "footer_at": "scroll"},
    {"type": "dots", "header": "1 SAAL = 12 MAHINE", "n": 12, "from": "saal", "to": "phone", "pattern": "xxcccccccccc",
     "footer": [["PHONE KO", "ink"], ["{x} MAHINE", "red"]]},
    C("NOTIFICATIONS KE", "GULAAM", "gulaam", "MAT BANO"),
    F("PHONE DOOR", "FOCUS PAAS", [["FOCUS", "focus"], ["DEEP WORK", "paas"]],
      top={"from": 0, "to": 1460, "kind": "int", "suffix": " HRS"})]))

R.append(("025-khud-se-vaada", "Pehle khud se kiye vaade nibhao", [
    L("[warm] दुनिया से किए वादे नहीं, खुद से किए वादे पहले निभाओ!",
      "Duniya se kiye vaade nahi, khud se kiye vaade pehle nibhao.", ["khud"]),
    L("[warm] Alarm बजता है और तुम snooze दबा देते हो,", "Alarm bajta hai aur tum snooze daba dete ho,", ["snooze"]),
    L("हर snooze खुद से तोड़ा हुआ एक छोटा वादा है।", "har snooze khud se toda hua ek chhota vaada hai.",
      ["toda", "vaada"]),
    L("[warm] खुद से झूठ मत बोलो!", "Khud se jhooth mat bolo.", ["jhooth"]),
    L("[warm] जो बोलो वो करो,", "Jo bolo vo karo,", ["karo"]),
    L("confidence वहीं से आता है!", "confidence wahin se aata hai.", ["confidence"])], [
    V("PEHLE KAUNSA VAADA?", "DUNIYA SE", "nahi", "KHUD SE", "khud"),
    {"type": "dots", "header": "ALARM 6:00 BAJE", "n": 3, "from": "snooze", "to": "ho", "pattern": "x",
     "footer": [["SNOOZE", "ink"], ["{x}X", "red"]]},
    {"type": "meter", "header": "KHUD PE BHAROSA", "from": 100, "to": 40, "kind": "pct", "bar": False, "color": "red",
     "start": "har", "end": "vaada", "footer": [["SELF TRUST", "ink"], ["KAM", "red"]], "footer_at": "toda"},
    C("KHUD SE", "JHOOTH", "jhooth", "MAT BOLO"),
    F("JO BOLO, WO KARO", "CONFIDENCE", [["VAADA", "confidence"], ["ACTION", "wahin"], ["TRUST", "aata"]],
      top={"from": 40, "to": 100, "kind": "pct"})]))

R.append(("026-bamboo-sabr", "Mehnat kabhi bekaar nahi jaati", [
    L("[warm] मेहनत का result तुरंत नहीं दिखता, पर बेकार कभी नहीं जाता!",
      "Mehnat ka result turant nahi dikhta, par bekaar kabhi nahi jaata.", ["bekaar"]),
    L("[warm] Bamboo का बीज पाँच साल तक ज़मीन के नीचे जड़ बनाता है,",
      "Bamboo ka beej paanch saal tak zameen ke neeche jad banata hai,", ["paanch", "saal"]),
    L("फिर सिर्फ छह हफ्ते में अस्सी feet ऊँचा हो जाता है।", "phir sirf chhe hafte mein assi feet ooncha ho jaata hai.",
      ["assi", "feet"]),
    L("[warm] बीच में हार मत मानो!", "Beech mein haar mat maano.", ["haar"]),
    L("[warm] जड़ें मज़बूत करो,", "Jadein mazboot karo,", ["mazboot"]),
    L("growth अपना time लेकर आएगी!", "growth apna time lekar aayegi.", ["growth"])], [
    V("MEHNAT KA RESULT", "TURANT", "nahi", "BEKAAR KABHI NAHI", "bekaar", in_at="ka"),
    {"type": "dots", "header": "ZAMEEN KE NEECHE", "n": 5, "from": "paanch", "to": "jad", "pattern": "f",
     "footer": [["SAAL", "ink"], ["{n}/5", "red"]]},
    {"type": "chart", "header": "SIRF 6 HAFTE", "path": "compound", "color": "red",
     "footer": [["80 FEET", "red"], ["OONCHA", "ink"]], "footer_at": "assi"},
    C("BEECH MEIN", "HAAR", "haar", "MAT MAANO"),
    F("JADEIN", "GROWTH", [["SABR", "growth"], ["MEHNAT", "time"], ["TIME", "aayegi"]], curve="compound",
      top={"from": 0, "to": 80, "kind": "int", "suffix": " FT"})]))

R.append(("027-akele-mein", "Asli discipline tab, jab koi dekh nahi raha", [
    L("[warm] असली discipline तब है, जब कोई देख नहीं रहा!", "Asli discipline tab hai, jab koi dekh nahi raha.",
      ["koi", "dekh"]),
    L("[warm] सबके सामने मेहनत करना आसान है,", "Sabke saamne mehnat karna aasaan hai,", ["aasaan"]),
    L("पर रात के ग्यारह बजे अकेले काम करना ही असली test है।",
      "par raat ke gyaarah baje akele kaam karna hi asli test hai.", ["akele", "test"]),
    L("[warm] तालियों के लिए काम मत करो!", "Taaliyon ke liye kaam mat karo.", ["taaliyon"]),
    L("[warm] चुपचाप मेहनत करो,", "Chupchaap mehnat karo,", ["chupchaap"]),
    L("result खुद शोर मचाएगा!", "result khud shor machayega.", ["shor"])], [
    V("ASLI DISCIPLINE KAB?", "SABKE SAAMNE", "nahi", "AKELE MEIN", "raha", in_at="discipline"),
    {"type": "meter", "header": "LOG DEKH RAHE HAIN", "from": 0, "to": 1200, "kind": "int", "suffix": " VIEWS",
     "start": "sabke", "end": "aasaan", "footer": [["MEHNAT", "ink"], ["AASAAN", "red"]], "footer_at": "aasaan"},
    {"type": "checklist", "header": "RAAT 11 BAJE", "rows": [["VIEWS", "0", "raat"], ["TAALIYAN", "0", "akele"],
     ["KAAM", "JAARI", "kaam"]], "footer": [["ASLI", "ink"], ["TEST", "red"]], "footer_at": "test"},
    C("TAALIYON KE LIYE", "KAAM", "kaam", "MAT KARO"),
    F("CHUPCHAAP", "RESULT BOLEGA", [["SILENT", "result"], ["WORK", "shor"], ["WIN", "machayega"]], curve="compound",
      top={"from": 0, "to": 100, "kind": "pct", "prefix": "+"})]))

R.append(("028-streak", "Aadat ke liye talent nahi, streak chahiye", [
    L("[warm] आदत बनाने के लिए talent नहीं, streak चाहिए!", "Aadat banane ke liye talent nahi, streak chahiye.",
      ["streak"]),
    L("[warm] पहले दिन आसान लगता है, सातवें दिन बहाना मिलता है,",
      "Pehle din aasaan lagta hai, saatve din bahana milta hai,", ["bahana"]),
    L("पर इक्कीस दिन टिक गए तो आदत बन जाती है।", "par ikkees din tik gaye toh aadat ban jaati hai.",
      ["ikkees", "aadat"]),
    L("[warm] Chain कभी मत तोड़ो!", "Chain kabhi mat todo.", ["chain"]),
    L("[warm] एक दिन miss हो जाए,", "Ek din miss ho jaaye,", ["miss"]),
    L("तो अगले दिन ज़रूर वापस आओ!", "toh agle din zaroor wapas aao.", ["wapas"])], [
    V("AADAT KAISE BANE?", "TALENT", "nahi", "STREAK", "streak"),
    {"type": "dots", "header": "PEHLA HAFTA", "n": 7, "from": "pehle", "to": "bahana", "pattern": "ccccccx",
     "footer": [["DAY 7", "ink"], ["BAHANA", "red"]], "footer_at": "bahana"},
    {"type": "dots", "header": "21 DIN", "n": 21, "from": "ikkees", "to": "ban", "pattern": "c",
     "footer": [["{n}/21", "red"], ["DIN", "ink"]], "tag": {"text": "AADAT", "at": "aadat"}},
    C("STREAK KI", "CHAIN", "chain", "MAT TODO"),
    F("MISS HUA?", "WAPAS AAO", [["NEVER MISS 2", "agle"], ["STREAK", "zaroor"]], top=DAY(1, 66))]))

R.append(("029-apna-kal", "Compare apne kal se karo", [
    L("[warm] Compare दूसरों से नहीं, अपने कल से करो!", "Compare doosron se nahi, apne kal se karo.", ["kal"]),
    L("[warm] Instagram पे सबकी highlight reel दिखती है,", "Instagram pe sabki highlight reel dikhti hai,",
      ["highlight"]),
    L("उनके पीछे के साल की मेहनत नहीं दिखती।", "unke peeche ke saal ki mehnat nahi dikhti.", ["mehnat"]),
    L("[warm] अपनी journey को छोटा मत समझो!", "Apni journey ko chhota mat samjho.", ["journey"]),
    L("[warm] कल से थोड़ा better,", "Kal se thoda better,", ["better"]),
    L("बस यही असली जीत है!", "bas yahi asli jeet hai.", ["jeet"])], [
    V("COMPARE KISSE?", "DOOSRON SE", "nahi", "APNE KAL SE", "apne", in_at="doosron"),
    {"type": "checklist", "header": "INSTAGRAM PE DIKHTA", "rows": [["CAR", "NEW", "instagram"],
     ["TRIP", "DUBAI", "sabki"], ["LIFE", "PERFECT", "highlight"]], "footer": [["SIRF", "ink"], ["HIGHLIGHTS", "red"]],
     "footer_at": "reel"},
    {"type": "meter", "header": "PEECHE KI MEHNAT", "from": 0, "to": 7, "kind": "int", "suffix": " SAAL",
     "start": "peeche", "end": "nahi", "footer": [["DIKHTI", "ink"], ["NAHI", "red"]], "footer_at": "nahi"},
    C("APNI JOURNEY", "KAM HAI?", "chhota", "MAT SAMJHO"),
    F("KAL SE BETTER", "ASLI JEET", [["APNA KAL", "bas"], ["APNI RACE", "asli"]],
      top={"from": 0, "to": 100, "kind": "pct", "prefix": "+"})]))

R.append(("030-failure-lesson", "Failure end nahi, lesson hai", [
    L("[warm] Failure कहानी का end नहीं, एक lesson है!", "Failure kahani ka end nahi, ek lesson hai.", ["lesson"]),
    L("[warm] Thomas Edison हज़ार बार fail हुए,", "Thomas Edison hazaar baar fail hue,", ["hazaar"]),
    L("पर हर बार उन्होंने एक नया तरीका सीखा।", "par har baar unhone ek naya tareeka seekha.", ["naya", "tareeka"]),
    L("[warm] गिरने से मत डरो!", "Girne se mat daro.", ["girne"]),
    L("[warm] गिर के उठो,", "Gir ke utho,", ["utho"]),
    L("हर बार पहले से strong बनो!", "har baar pehle se strong bano.", ["strong"])], [
    V("FAILURE KYA HAI?", "THE END", "nahi", "LESSON", "lesson", in_at="kahani"),
    {"type": "dots", "header": "ATTEMPTS", "n": 10, "from": "hazaar", "to": "hue", "pattern": "x",
     "footer": [["FAIL", "ink"], ["1000X", "red"]]},
    {"type": "chart", "header": "HAR FAIL = SEEKH", "path": "rise", "color": "red",
     "footer": [["NAYA", "ink"], ["TAREEKA", "red"]], "footer_at": "naya"},
    C("GIRNE SE", "DARNA", "girne", "MAT DARO"),
    F("GIRO, UTHO", "STRONG BANO", [["FAIL", "har"], ["LEARN", "pehle"], ["RISE", "strong"]],
      top={"from": 0, "to": 100, "kind": "pct", "prefix": "+"})]))

R.append(("031-subah-jeeto", "Din ki shuruaat apne goals se", [
    L("[warm] दिन की शुरुआत phone से नहीं, अपने goals से करो!", "Din ki shuruaat phone se nahi, apne goals se karo.",
      ["goals"]),
    L("[warm] उठते ही पानी, थोड़ी exercise और दिन का plan,", "Uthte hi paani, thodi exercise aur din ka plan,",
      ["exercise", "plan"]),
    L("बस पहले एक घंटे ने पूरा दिन set कर दिया।", "bas pehle ek ghante ne pura din set kar diya.", ["pura", "din"]),
    L("[warm] सुबह को scroll में मत उड़ाओ!", "Subah ko scroll mein mat udaao.", ["scroll"]),
    L("[warm] सुबह तुम्हारी है,", "Subah tumhari hai,", ["tumhari"]),
    L("तो दिन भी तुम्हारा होगा!", "toh din bhi tumhara hoga.", ["din"])], [
    V("SUBAH SABSE PEHLE?", "PHONE", "nahi", "APNE GOALS", "goals", in_at="shuruaat"),
    {"type": "checklist", "header": "MORNING ROUTINE", "rows": [["PAANI", "1 GLASS", "paani"],
     ["EXERCISE", "20 MIN", "exercise"], ["PLAN", "TOP 3", "plan"]], "footer": [["SUBAH", "ink"], ["JEETI", "red"]]},
    {"type": "meter", "header": "PEHLA 1 GHANTA", "from": 0, "to": 100, "kind": "pct", "suffix": " SET",
     "color": "red", "start": "pehle", "end": "set", "footer": [["PURA DIN", "ink"], ["SET", "red"]], "footer_at": "set"},
    C("SUBAH KO", "SCROLL", "scroll", "MAT UDAAO"),
    F("SUBAH TUMHARI", "DIN TUMHARA", [["PAANI", "toh"], ["MOVE", "din"], ["PLAN", "hoga"]], top=DAY(1, 30))]))

R.append(("032-bahane-results", "Ya bahane, ya results", [
    L("[warm] या तो बहाने बना लो, या results, दोनों एक साथ नहीं!",
      "Ya toh bahane bana lo, ya results, dono ek saath nahi.", ["results"]),
    L("[warm] Time नहीं है, पैसे नहीं हैं, mood नहीं है,", "Time nahi hai, paise nahi hain, mood nahi hai,",
      ["time", "paise", "mood"]),
    L("ये सब सच हो सकते हैं, पर तुम्हें रोकते भी यही हैं।",
      "ye sab sach ho sakte hain, par tumhe rokte bhi yahi hain.", ["rokte"]),
    L("[warm] बहानों को अपना boss मत बनाओ!", "Bahano ko apna boss mat banao.", ["boss"]),
    L("[warm] जो है उसी से शुरू करो,", "Jo hai usi se shuru karo,", ["shuru"]),
    L("results बहानों से ज़्यादा बोलते हैं!", "results bahano se zyada bolte hain.", ["results"])], [
    V("CHUNO EK", "BAHANE", "nahi", "RESULTS", "results", in_at="bahane"),
    {"type": "dots", "header": "AAJ KE BAHANE", "n": 3, "from": "time", "to": "mood", "pattern": "x",
     "footer": [["BAHANE", "ink"], ["{x}", "red"]]},
    {"type": "meter", "header": "PROGRESS", "from": 60, "to": 0, "kind": "pct", "bar": False, "color": "red",
     "start": "par", "end": "yahi", "footer": [["PROGRESS", "ink"], ["RUKA", "red"]], "footer_at": "rokte"},
    C("BAHANO KO", "BOSS", "boss", "MAT BANAO"),
    F("JO HAI, SHURU", "RESULTS BOLTE", [["NO EXCUSE", "results"], ["ACTION", "zyada"]],
      top={"from": 0, "to": 100, "kind": "pct", "prefix": "+"})]))

R.append(("033-energy", "Success energy se bhi aati hai", [
    L("[warm] Success सिर्फ दिमाग से नहीं, energy से भी आती है!", "Success sirf dimaag se nahi, energy se bhi aati hai.",
      ["energy"]),
    L("[warm] सात घंटे की नींद, पानी और थोड़ी walk,", "Saat ghante ki neend, paani aur thodi walk,", ["neend", "walk"]),
    L("यही तुम्हारी productivity की असली battery है।", "yahi tumhari productivity ki asli battery hai.", ["battery"]),
    L("[warm] Health को last priority मत बनाओ!", "Health ko last priority mat banao.", ["health"]),
    L("[warm] Body का ध्यान रखो,", "Body ka dhyan rakho,", ["body"]),
    L("body तुम्हारे सपनों का ध्यान रखेगी!", "body tumhare sapno ka dhyan rakhegi.", ["sapno"])], [
    V("SUCCESS KA FUEL", "SIRF DIMAAG", "nahi", "ENERGY BHI", "energy", in_at="sirf"),
    {"type": "checklist", "header": "DAILY ENERGY", "rows": [["NEEND", "7 GHANTE", "neend"], ["PAANI", "3 LITRE", "paani"],
     ["WALK", "30 MIN", "walk"]], "footer": [["BODY", "ink"], ["CHARGED", "red"]]},
    {"type": "meter", "header": "BATTERY", "from": 20, "to": 100, "kind": "pct", "color": "red",
     "start": "yahi", "end": "battery", "footer": [["FULL", "ink"], ["CHARGE", "red"]], "footer_at": "battery"},
    C("HEALTH KO", "LAST PRIORITY", "last", "MAT BANAO"),
    F("BODY", "SAPNE", [["NEEND", "body"], ["PAANI", "sapno"], ["WALK", "rakhegi"]],
      top={"from": 20, "to": 100, "kind": "pct"})]))

R.append(("034-process-focus", "Result nahi, process pe focus", [
    L("[warm] Focus result पे नहीं, process पे रखो!", "Focus result pe nahi, process pe rakho.", ["process"]),
    L("[warm] Goal है दस किलो कम करना,", "Goal hai das kilo kam karna,", ["goal"]),
    L("पर रोज़ की walk और सही खाना ही असली काम है।", "par roz ki walk aur sahi khana hi asli kaam hai.",
      ["walk", "khana"]),
    L("[warm] Scale पे रोज़ नज़र मत रखो!", "Scale pe roz nazar mat rakho.", ["scale"]),
    L("[warm] Process संभालो,", "Process sambhalo,", ["process"]),
    L("result खुद संभल जाएगा!", "result khud sambhal jaayega.", ["result"])], [
    V("FOCUS KAHAN?", "RESULT", "nahi", "PROCESS", "process", in_at="result"),
    {"type": "meter", "header": "GOAL", "from": 0, "to": 10, "kind": "int", "prefix": "-", "suffix": " KG",
     "start": "das", "end": "karna", "footer": [["TARGET", "ink"], ["-10 KG", "red"]], "footer_at": "kam"},
    {"type": "checklist", "header": "ROZ KA PROCESS", "rows": [["WALK", "45 MIN", "walk"], ["KHANA", "GHAR KA", "khana"],
     ["NEEND", "7 GHANTE", "asli"]], "footer": [["PROCESS", "ink"], ["DONE", "red"]], "footer_at": "kaam"},
    C("ROZ ROZ", "SCALE CHECK", "scale", "MAT RAKHO"),
    F("PROCESS", "RESULT", [["WALK", "result"], ["KHANA", "khud"], ["NEEND", "jaayega"]],
      top={"from": 0, "to": 10, "kind": "int", "prefix": "-", "suffix": " KG"})]))

R.append(("035-ruko-mat", "Jeetne wale bas rukte nahi", [
    L("[warm] जीतने वाले अलग नहीं होते, बस वो रुकते नहीं!", "Jeetne waale alag nahi hote, bas vo rukte nahi.", ["rukte"]),
    L("[warm] सौ लोग शुरू करते हैं, दस लोग टिकते हैं,", "Sau log shuru karte hain, das log tikte hain,",
      ["das", "tikte"]),
    L("और एक इंसान end तक पहुँचता है।", "aur ek insaan end tak pahunchta hai.", ["end"]),
    L("[warm] थक जाओ तो रुको, पर हार मत मानो!", "Thak jao toh ruko, par haar mat maano.", ["ruko"]),
    L("[warm] धीरे चलो, पर चलते रहो,", "Dheere chalo, par chalte raho,", ["chalte"]),
    L("finish line तुम्हारा wait कर रही है!", "finish line tumhara wait kar rahi hai.", ["finish", "line"])], [
    V("JEETNE WAALE KAUN?", "ALAG LOG", "nahi", "JO RUKTE NAHI", "rukte", in_at="waale"),
    {"type": "meter", "header": "SHURU KIYA", "from": 100, "to": 10, "kind": "int", "suffix": " LOG", "bar": False,
     "color": "red", "start": "sau", "end": "tikte", "footer": [["TIKE", "ink"], ["SIRF 10", "red"]], "footer_at": "tikte"},
    {"type": "chart", "header": "END TAK", "path": "rise", "color": "red",
     "footer": [["1 INSAAN", "ink"], ["FINISH", "red"]], "footer_at": "end"},
    C("THAK GAYE?", "QUIT", "haar", "MAT MAANO"),
    F("CHALTE RAHO", "FINISH LINE", [["KEEP GOING", "finish"], ["NEVER QUIT", "wait"]], top=DAY(1, 365))]))

assert len(R) == 18
for n, (slug, title, lines, cards) in enumerate(R, 1):
    rid = f"{slug}-16x9"
    marquee = [cards[0]["new"], cards[1]["header"], cards[2]["header"], cards[3]["big"], cards[4]["h4"],
               cards[4]["h5"], "AJEX"]
    d = {"id": rid, "audio_from": rid, "title": title + " (16:9 premium, mindset series)", "premium": True,
         "badge": f"AJEX · MINDSET #{n:02d}", "end_line": "FOLLOW FOR DAILY MOTIVATION",
         "marquee": marquee, **base, "lines": lines, "cards": cards, "renderer": "reel_auto.py"}
    d["premium"] = True
    for l in lines:
        a, b = len(l["tts"].replace("[warm] ", "").split()), len(l["cap"].split())
        assert a == b, (rid, l["cap"], a, b)
    json.dump(d, open(os.path.join(HERE, f"{rid}.json"), "w"), ensure_ascii=False, indent=2)
    print("ok", rid)
