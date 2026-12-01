import hashlib
import random

from .wordgame import LAUNCH

PER_DAY = 5
LETTERS = 'abcd'

# (question, [correct, wrong, wrong, wrong], explanation)
BANK = [
    ("Python proqramlaşdırma dilini kim yaradıb?", ["Guido van Rossum", "James Gosling", "Dennis Ritchie", "Bjarne Stroustrup"],
     "Guido van Rossum Python-u 1991-ci ildə təqdim edib."),
    ("C++ dilinin müəllifi kimdir?", ["Bjarne Stroustrup", "Guido van Rossum", "Linus Torvalds", "Ken Thompson"],
     "Bjarne Stroustrup C++-ı 1980-ci illərdə C dilinin davamı kimi yaradıb."),
    ("Java dilini kim yaradıb?", ["James Gosling", "Bill Gates", "Tim Berners-Lee", "Dennis Ritchie"],
     "James Gosling Java-nı Sun Microsystems-də yaradıb, dil 1995-ci ildə təqdim olunub."),
    ("HTML nəyin qısaltmasıdır?", ["HyperText Markup Language", "High Transfer Machine Language", "Hyperlink Text Management Logic", "Home Tool Markup Language"],
     "HTML veb səhifələrin quruluşunu təsvir edən işarələmə dilidir."),
    ("CPU nəyin qısaltmasıdır?", ["Central Processing Unit", "Computer Power Unit", "Central Program Utility", "Core Processing User"],
     "CPU kompüterin əsas hesablama prosessorudur."),
    ("1 bayt neçə bitdir?", ["8", "4", "16", "10"],
     "1 bayt 8 bitdən ibarətdir."),
    ("İkilik say sistemindəki 1010 ədədi onluq sistemdə neçədir?", ["10", "8", "12", "1010"],
     "1×8 + 0×4 + 1×2 + 0×1 = 10."),
    ("World Wide Web-i kim icad edib?", ["Tim Berners-Lee", "Steve Jobs", "Vint Cerf", "Mark Zuckerberg"],
     "Tim Berners-Lee Web-i 1989-cu ildə CERN-də işləyərkən təklif edib."),
    ("Linux nüvəsini kim yaradıb?", ["Linus Torvalds", "Richard Stallman", "Steve Wozniak", "Ken Thompson"],
     "Linus Torvalds Linux nüvəsini 1991-ci ildə tələbə ikən yazmağa başlayıb."),
    ("Git versiya nəzarət sistemini kim yaradıb?", ["Linus Torvalds", "Guido van Rossum", "Tim Berners-Lee", "Bill Gates"],
     "Linus Torvalds Git-i 2005-ci ildə Linux nüvəsinin inkişafı üçün yaradıb."),
    ("ChatGPT-ni hansı şirkət yaradıb?", ["OpenAI", "Google", "Microsoft", "Meta"],
     "ChatGPT OpenAI tərəfindən 2022-ci ilin sonunda istifadəyə verilib."),
    ("“Süni intellekt” termini ilk dəfə harada istifadə olunub?", ["1956-cı il Dartmouth konfransında", "1990-cı il CERN görüşündə", "1969-cu il ARPANET layihəsində", "2000-ci il Stanford seminarında"],
     "Termin John McCarthy və həmkarlarının 1956-cı il Dartmouth layihəsi ilə yayılıb."),
    ("Turinq testi nəyi yoxlayır?", ["Maşının insan kimi danışıb-düşündüyü təəssüratını yarada bilməsini", "Kompüterin sürətini", "Proqramdakı xətaların sayını", "Şəbəkənin təhlükəsizliyini"],
     "Alan Turinq 1950-ci ildə maşınların “düşünə bilib-bilmədiyini” yoxlamaq üçün bu testi təklif edib."),
    ("SQL əsasən nə üçün istifadə olunur?", ["Verilənlər bazası ilə işləmək üçün", "Veb səhifə dizaynı üçün", "Mobil tətbiq yaratmaq üçün", "Şəkil redaktəsi üçün"],
     "SQL verilənlər bazasında məlumatı sorğulamaq və dəyişmək üçün dildir."),
    ("Hansı məlumat strukturu LIFO (sonuncu gələn birinci çıxır) prinsipi ilə işləyir?", ["Stek (stack)", "Növbə (queue)", "Massiv (array)", "Qraf (graph)"],
     "Stekdə ən son əlavə olunan element ilk götürülür."),
    ("Növbə (queue) hansı prinsiplə işləyir?", ["FIFO: birinci gələn birinci çıxır", "LIFO: sonuncu gələn birinci çıxır", "Təsadüfi sıra ilə", "Əlifba sırası ilə"],
     "Növbədə elementlər əlavə olunduğu sıra ilə çıxarılır."),
    ("Sıralanmış massivdə ikili axtarışın (binary search) zaman mürəkkəbliyi nədir?", ["O(log n)", "O(n)", "O(n²)", "O(1)"],
     "Hər addımda axtarış sahəsi iki dəfə kiçilir."),
    ("Erasmus+ proqramını hansı qurum maliyyələşdirir?", ["Avropa İttifaqı", "BMT", "Dünya Bankı", "NATO"],
     "Erasmus+ Avropa İttifaqının təhsil, gənclər və idman proqramıdır."),
    ("Avropa Həmrəylik Korpusu (ESC) nə proqramıdır?", ["Gənclər üçün könüllülük proqramı", "Magistr təqaüdü", "İdman yarışı", "Startap fondu"],
     "ESC gənclərə Avropada könüllülük layihələrində iştirak imkanı verir."),
    ("Chevening təqaüdü hansı ölkənin hökumət təqaüdüdür?", ["Böyük Britaniya", "ABŞ", "Almaniya", "Kanada"],
     "Chevening Böyük Britaniyada bir illik magistr təhsili üçün təqaüddür."),
    ("Fulbright proqramı hansı ölkəyə aiddir?", ["ABŞ", "Fransa", "Avstraliya", "Yaponiya"],
     "Fulbright ABŞ hökumətinin beynəlxalq təhsil mübadiləsi proqramıdır."),
    ("DAAD hansı ölkənin akademik mübadilə xidmətidir?", ["Almaniya", "Avstriya", "Niderland", "İsveçrə"],
     "DAAD Almaniyanın Akademik Mübadilə Xidmətidir."),
    ("Stipendium Hungaricum hansı ölkənin təqaüd proqramıdır?", ["Macarıstan", "Polşa", "Çexiya", "Rumıniya"],
     "Stipendium Hungaricum Macarıstan hökumətinin xarici tələbələr üçün təqaüdüdür."),
    ("IELTS imtahanında ən yüksək bal neçədir?", ["9", "10", "100", "120"],
     "IELTS 0-dan 9-a qədər ballarla qiymətləndirilir."),
    ("TOEFL iBT imtahanında ən yüksək bal neçədir?", ["120", "100", "9", "990"],
     "TOEFL iBT-də dörd bölmənin hər biri 30 baldır."),
    ("“Hakaton” sözü hansı iki sözün birləşməsindən yaranıb?", ["hack + marathon", "hacker + action", "hard + contest", "hackle + aton"],
     "Hakaton qısa müddətdə komanda ilə intensiv layihə hazırlanan tədbirdir."),
    ("İlk ümumi təyinatlı elektron kompüterlərdən hansı 1945-ci ildə tamamlanıb?", ["ENIAC", "iPhone", "Commodore 64", "IBM PC"],
     "ENIAC ABŞ-da hazırlanıb və bir otağı dolduracaq qədər böyük idi."),
    ("Proqramlaşdırmada “bug” sözü hansı hadisə ilə məşhurlaşıb?", ["Kompüterin içində tapılan güvə", "Klaviaturadakı qırıq düymə", "Elektrik kəsilməsi", "Ekrandakı ləkə"],
     "1947-ci ildə Grace Hopper-in komandası Mark II kompüterinin relesində güvə tapıb."),
    ("Ada Lovelace nə ilə tanınır?", ["İlk kompüter proqramını yazan şəxs hesab olunur", "İnterneti icad edib", "İlk smartfonu hazırlayıb", "Python-u yaradıb"],
     "O, 1840-cı illərdə Babbage-in Analitik Mühərriki üçün alqoritm yazıb."),
    ("HTTP-də 404 kodu nə deməkdir?", ["Səhifə tapılmadı", "Server xətası", "Giriş qadağandır", "Uğurlu sorğu"],
     "404 serverin istənilən ünvanı tapmadığını bildirir."),
    ("Maşın öyrənməsində “overfitting” nədir?", ["Model öyrədildiyi məlumatı əzbərləyir, yeni məlumatda zəif işləyir", "Model çox yavaş öyrənir", "Məlumat bazası dolur", "Model heç nə öyrənmir"],
     "Overfitting-də model ümumi qanunauyğunluq əvəzinə nümunələrin özünü yadda saxlayır."),
    ("Cədvəl şəklində məlumatla işləmək üçün ən çox istifadə olunan Python kitabxanası hansıdır?", ["pandas", "pygame", "flask", "requests"],
     "pandas DataFrame strukturu ilə cədvəl məlumatını təhlil etməyə imkan verir."),
    ("Neyron şəbəkənin öyrədilməsində “epoch” nə deməkdir?", ["Bütün öyrətmə məlumatının bir dəfə tam keçilməsi", "Bir neyronun çəkisi", "Modelin ölçüsü", "Bir sorğunun cavab vaxtı"],
     "Model adətən bir neçə epoch ərzində öyrədilir."),
    ("Azərbaycanın milli internet domeni hansıdır?", [".az", ".aze", ".ab", ".azr"],
     ".az Azərbaycanın ölkə kodlu domenidir."),
    ("Excel-də ədədlərin orta qiymətini hansı funksiya hesablayır?", ["AVERAGE", "SUM", "COUNT", "MAX"],
     "AVERAGE seçilmiş xanaların ədədi ortasını qaytarır."),
    ("RAM kompüterdə nə üçün istifadə olunur?", ["İşləyən proqramların müvəqqəti məlumatını saxlamaq üçün", "Faylları həmişəlik saxlamaq üçün", "İnternetə qoşulmaq üçün", "Səsi gücləndirmək üçün"],
     "RAM-dakı məlumat kompüter söndükdə silinir."),
    ("Açıq mənbəli (open source) proqram nə deməkdir?", ["Mənbə kodu hamıya açıqdır və dəyişdirilə bilər", "Proqram hər zaman pulsuzdur, amma kodu gizlidir", "Proqram yalnız internetdə işləyir", "Proqramı yalnız bir şirkət istifadə edə bilər"],
     "Linux, Python və Firefox açıq mənbəli layihələrdir."),
    ("GPU ilkin olaraq nə üçün yaradılıb?", ["Qrafika hesablamaları üçün", "Mətn yazmaq üçün", "İnternet sürətini artırmaq üçün", "Batareyanı doldurmaq üçün"],
     "Bu gün GPU-lar paralel hesablama gücünə görə süni intellekt modellərinin öyrədilməsində də istifadə olunur."),
    ("Veb səhifələrin görünüşünü (rəng, şrift, düzülüş) hansı dil təyin edir?", ["CSS", "SQL", "Python", "C"],
     "HTML quruluşu, CSS isə görünüşü müəyyən edir."),
    ("JSON nədir?", ["Məlumat mübadiləsi üçün mətn formatı", "Proqramlaşdırma dili", "Verilənlər bazası", "Əməliyyat sistemi"],
     "JSON veb xidmətləri arasında məlumat ötürmək üçün geniş istifadə olunur."),
    ("Mur qanunu (Moore's law) nə deyir?", ["Mikrosxemdəki tranzistorların sayı təxminən iki ildən bir ikiqat artır", "Kompüterlər hər il ucuzlaşır", "İnternet istifadəçiləri hər il ikiqat artır", "Proqram xətaları zamanla azalır"],
     "Gordon Moore bu müşahidəni 1965-ci ildə irəli sürüb, 1975-də düzəldib."),
    ("LLM nəyin qısaltmasıdır?", ["Large Language Model", "Linear Learning Machine", "Long Logic Memory", "Language Learning Method"],
     "LLM böyük həcmdə mətn üzərində öyrədilmiş dil modelidir, məsələn GPT və Claude."),
]


def _rng(*parts):
    return random.Random(hashlib.sha256('|'.join(map(str, parts)).encode()).digest())


def builtin_questions(day):
    order = list(range(len(BANK)))
    _rng('aen-quiz-order').shuffle(order)
    start = ((day - LAUNCH).days * PER_DAY) % len(order)
    picked = [order[(start + k) % len(order)] for k in range(PER_DAY)]
    out = []
    for idx in picked:
        text, options, explanation = BANK[idx]
        positions = list(range(4))
        _rng('aen-quiz', day.isoformat(), idx).shuffle(positions)
        shown = [options[p] for p in positions]
        out.append({'text': text, 'options': shown, 'answer': positions.index(0), 'explanation': explanation})
    return out


def questions_for(day):
    from .models import DailyQuiz
    quiz = DailyQuiz.objects.filter(day=day).prefetch_related('questions').first()
    if quiz:
        items = [
            {
                'text': q.text,
                'options': [o for o in (q.option_a, q.option_b, q.option_c, q.option_d)],
                'answer': LETTERS.index(q.correct),
                'explanation': q.explanation,
            }
            for q in quiz.questions.all()
        ]
        if items:
            return items
    return builtin_questions(day)


def puzzle_number(day):
    return (day - LAUNCH).days + 1
