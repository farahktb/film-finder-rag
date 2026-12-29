"""Interface texts in English (default), French and Arabic."""
import re

LANGUAGES = {"en": "English", "fr": "Français", "ar": "العربية"}

T = {
    "en": {
        "search": "Search", "collection": "The collection", "language": "Language",
        "title": "Has your story been filmed before?",
        "idea_label": "Write your idea on the screen, in English, French or Arabic",
        "placeholder": "A young drummer enters a music school and meets a teacher who…",
        "from": "Released from", "to": "to", "find": "Find similar films", "try": "Try one:",
        "empty": "Write a story idea first.", "searching": "Searching 5,000 films…",
        "no_film": "No film found for these years. Try a wider range.",
        "your_idea": "Your idea", "change": "Change the idea",
        "close": "One film comes very close", "not_close": "No film is really close to your idea",
        "pending": "These films are the closest", "comparing": "Comparing the films with your idea. This can take a minute.",
        "closest_film": "Closest film", "directed": "Directed by {name}", "wikipedia": "Read the plot on Wikipedia",
        "shares": "What it shares", "differs": "What differs", "distinctive": "What makes your idea different",
        "others": "Other results", "excerpt": "See excerpt",
        "loglines": "Take it elsewhere with three loglines", "write": "Write three loglines", "more": "Write three more",
        "writing": "Writing…", "busy": "Gemini is busy or the free limit is reached. Try again in a minute.",
        "error": "Something went wrong: {text}", "retry": "Try again",
        "stats_title": "Half of the films were released since 1990",
        "stats_note": "Films per decade, after cleaning. The 2010s stop in 2017.",
        "raw": "films in the original Wikipedia dataset", "clean": "left after removing duplicates and very short plots",
        "selected": "searchable in Film Finder today", "genres_title": "Drama and comedy lead by far",
        "source": "Source: Wikipedia Movie Plots on Kaggle, text under CC BY-SA 4.0. A film with several genres counts once in each.",
        "run_cleaning": "Run the cleaning step first.", "decade": "{year}s",
    },
    "fr": {
        "search": "Recherche", "collection": "La collection", "language": "Langue",
        "title": "Votre histoire a-t-elle déjà été filmée ?",
        "idea_label": "Écrivez votre idée sur l'écran, en français, en anglais ou en arabe",
        "placeholder": "Un jeune batteur entre dans une école de musique et rencontre un professeur qui…",
        "from": "Sortis de", "to": "à", "find": "Trouver des films proches", "try": "Essayez :",
        "empty": "Écrivez d'abord une idée d'histoire.", "searching": "Recherche parmi 5 000 films…",
        "no_film": "Aucun film trouvé pour ces années. Élargissez la période.",
        "your_idea": "Votre idée", "change": "Modifier l'idée",
        "close": "Un film s'en approche beaucoup", "not_close": "Aucun film n'est vraiment proche de votre idée",
        "pending": "Voici les films les plus proches", "comparing": "Comparaison des films avec votre idée. Cela peut prendre une minute.",
        "closest_film": "Film le plus proche", "directed": "Réalisé par {name}", "wikipedia": "Lire le résumé sur Wikipédia",
        "shares": "Points communs", "differs": "Différences", "distinctive": "Ce qui rend votre idée différente",
        "others": "Autres résultats", "excerpt": "Voir l'extrait",
        "loglines": "Emmenez-la ailleurs en trois loglines", "write": "Écrire trois loglines", "more": "En écrire trois autres",
        "writing": "Écriture…", "busy": "Gemini est saturé ou la limite gratuite est atteinte. Réessayez dans une minute.",
        "error": "Un problème est survenu : {text}", "retry": "Réessayer",
        "stats_title": "La moitié des films sont sortis depuis 1990",
        "stats_note": "Films par décennie, après nettoyage. Les années 2010 s'arrêtent en 2017.",
        "raw": "films dans le jeu de données Wikipédia d'origine", "clean": "après suppression des doublons et des résumés très courts",
        "selected": "consultables dans Film Finder aujourd'hui", "genres_title": "Le drame et la comédie dominent largement",
        "source": "Source : Wikipedia Movie Plots sur Kaggle, textes sous licence CC BY-SA 4.0. Un film de plusieurs genres compte une fois dans chacun.",
        "run_cleaning": "Lancez d'abord l'étape de nettoyage.", "decade": "{year}",
    },
    "ar": {
        "search": "البحث", "collection": "المجموعة", "language": "اللغة",
        "title": "هل صُوِّرت قصتك من قبل؟",
        "idea_label": "اكتب فكرتك على الشاشة بالعربية أو الفرنسية أو الإنجليزية",
        "placeholder": "عازف طبول شاب يدخل معهدًا موسيقيًا ويلتقي أستاذًا…",
        "from": "صدرت من", "to": "إلى", "find": "ابحث عن أفلام مشابهة", "try": "جرّب فكرة:",
        "empty": "اكتب فكرة قصة أولًا.", "searching": "جارٍ البحث في 5,000 فيلم…",
        "no_film": "لا يوجد فيلم في هذه السنوات. جرّب مدة أوسع.",
        "your_idea": "فكرتك", "change": "تغيير الفكرة",
        "close": "فيلم واحد قريب جدًا من فكرتك", "not_close": "لا يوجد فيلم قريب فعلًا من فكرتك",
        "pending": "هذه أقرب الأفلام", "comparing": "تجري مقارنة الأفلام بفكرتك. قد يستغرق ذلك دقيقة.",
        "closest_film": "أقرب فيلم", "directed": "إخراج {name}", "wikipedia": "اقرأ القصة على ويكيبيديا",
        "shares": "ما يتشابه", "differs": "ما يختلف", "distinctive": "ما يميز فكرتك",
        "others": "نتائج أخرى", "excerpt": "عرض المقتطف",
        "loglines": "خذ فكرتك إلى مكان آخر بثلاث loglines", "write": "اكتب ثلاث loglines", "more": "اكتب ثلاثًا أخرى",
        "writing": "جارٍ الكتابة…", "busy": "خدمة Gemini مزدحمة أو بلغت الحد المجاني. حاول بعد دقيقة.",
        "error": "حدث خطأ: {text}", "retry": "إعادة المحاولة",
        "stats_title": "نصف الأفلام صدر منذ عام 1990",
        "stats_note": "عدد الأفلام في كل عقد بعد التنظيف. يتوقف العقد الأخير عند 2017.",
        "raw": "فيلم في بيانات ويكيبيديا الأصلية", "clean": "بعد حذف المكرر والقصص القصيرة جدًا",
        "selected": "فيلم يمكن البحث فيه اليوم", "genres_title": "الدراما والكوميديا في الصدارة بفارق كبير",
        "source": "المصدر: Wikipedia Movie Plots على Kaggle، والنصوص برخصة CC BY-SA 4.0. الفيلم متعدد الأنواع يُحسب مرة في كل نوع.",
        "run_cleaning": "شغّل خطوة التنظيف أولًا.", "decade": "{year}",
    },
}

GENRES = {
    "drama": ("Drama", "Drame", "دراما"), "comedy": ("Comedy", "Comédie", "كوميديا"),
    "action": ("Action", "Action", "أكشن"), "romance": ("Romance", "Romance", "رومانسية"),
    "horror": ("Horror", "Horreur", "رعب"), "thriller": ("Thriller", "Thriller", "إثارة"),
    "western": ("Western", "Western", "ويسترن"), "crime": ("Crime", "Policier", "جريمة"),
    "adventure": ("Adventure", "Aventure", "مغامرة"), "musical": ("Musical", "Comédie musicale", "موسيقي"),
    "science fiction": ("Science fiction", "Science-fiction", "خيال علمي"), "family": ("Family", "Famille", "عائلي"),
    "fantasy": ("Fantasy", "Fantastique", "فانتازيا"),
}


def genre(name: str, lang: str) -> str:
    """Translated genre, the dataset's own word if we have none, or nothing when it is unknown."""
    if not name or name == "unknown":
        return ""
    column = list(LANGUAGES).index(lang)
    if name in GENRES:
        return GENRES[name][column]
    parts = [p.strip() for p in name.replace("/", ",").split(",") if p.strip()]
    if len(parts) > 1 and all(p in GENRES for p in parts):  # "drama, romance"
        return ("، " if lang == "ar" else ", ").join(GENRES[p][column] for p in parts)
    return name.capitalize()


FRENCH = set("le la les un une des du de et en est dans qui que pour avec sur son sa ses au aux par ne pas se il elle "
             "leur leurs ce cette ces mais ou où d l qu s n".split())
ENGLISH = set("the a an and of to in is who that for with on his her their he she it by not from at as but or this into "
              "when has have be are was".split())


def detect_language(text: str) -> str:
    """Language of a story idea: Arabic by its script, French or English by their most common words."""
    letters = re.findall(r"[^\W\d_]", text)
    if letters and sum("\u0600" <= c <= "\u06ff" for c in letters) > len(letters) / 2:
        return "ar"
    words = re.findall(r"[^\W\d_]+", text.lower())
    french = sum(w in FRENCH for w in words) + len(re.findall(r"[éèêàùçœîôû]", text.lower()))
    return "fr" if french > sum(w in ENGLISH for w in words) else "en"
