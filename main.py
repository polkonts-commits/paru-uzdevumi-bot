
import asyncio
import io
import json
import os
import random
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import discord
from discord import app_commands
from discord.ext import commands, tasks

TOKEN = os.getenv("DISCORD_TOKEN")
DATA_FILE = Path(os.getenv("DATA_FILE", "data.json"))
LATVIA_TZ = ZoneInfo("Europe/Riga")

TASKS = {
    "kopā": [
        ("Romantika", "Apskaujiet viens otru vismaz divdesmit sekundes, nesteidzoties."),
        ("Romantika", "Katrs pasakiet trīs lietas, ko šodien novērtējat otrā."),
        ("Romantika", "Atcerieties savu pirmo iespaidu vienam par otru un izstāstiet to vēlreiz."),
        ("Romantika", "Katrs pasakiet vienu kopīgu atmiņu, kuru gribētos piedzīvot vēlreiz."),
        ("Romantika", "Sarīkojiet viens otram piecu minūšu masāžu, ja abiem tas ir patīkami."),
        ("Romantika", "Noskūpstiet viens otru un pasakiet, kas jums šobrīd patīk jūsu attiecībās."),
        ("Iepazīšanās", "Uzdodiet viens otram jautājumu, kuru sen gribējāt uzdot."),
        ("Iepazīšanās", "Katrs nosauciet vienu vēlmi, ko gribētu kopā īstenot šajā mēnesī."),
        ("Iepazīšanās", "Pastāstiet, kas jums palīdz justies mīlētiem un novērtētiem."),
        ("Izaicinājums", "Izvēlieties dziesmu, kas raksturo jūsu attiecības, un paskaidrojiet izvēli."),
        ("Izaicinājums", "Izdomājiet spontānu randiņu, ko varat sarīkot tuvāko septiņu dienu laikā."),
        ("Humors", "Katrs atdariniet otru desmit sekundes — draudzīgi un bez aizvainojuma."),
        ("18+", "Ja abi vēlaties, vienojieties par kādu jaunu skūpstu vai pieskārienu, ko izmēģināt."),
        ("18+", "Katrs nosauciet vienu lietu, kas jums šķiet pievilcīga otrā."),
        ("18+", "Ja abi esat pilngadīgi un vēlaties, pārrunājiet, kādi romantiski žesti jums ir patīkami; attēlu sūtīšana nav nepieciešama."),
        ("18+", "Izrunājiet vienu intīmu vēlmi, ko abi labprāt apspriestu bez spiediena."),
        ("18+", "Ja abi piekrītat, sarīkojiet privātu sarunu par tuvību; neveiciet ierakstu, un nevienam nav pienākuma dalīties ar attēliem."),
        ("18+", "Sarunājiet viens otram romantisku vai juteklisku pārsteigumu, kas abiem ir patīkams."),
    ],
    "attālināti": [
        ("Romantika", "Nosūtiet viens otram balss ziņu ar patiesu komplimentu."),
        ("Romantika", "Sarīkojiet desmit minūšu videozvanu, kurā runājat tikai par patīkamām lietām."),
        ("Romantika", "Nosūtiet foto ar kaut ko, kas šodien lika jums atcerēties partneri."),
        ("Iepazīšanās", "Katrs pastāstiet vienu lietu par savu dienu, ko otrs vēl nezina."),
        ("Iepazīšanās", "Uzdodiet viens otram jautājumu un atbildiet godīgi."),
        ("Izaicinājums", "Nosūtiet viens otram dziesmu, kas atbilst jūsu šībrīža noskaņojumam."),
        ("Izaicinājums", "Vienlaikus noskatieties vienu īsu video un pēc tam apmainieties ar iespaidiem."),
        ("Humors", "Nosūtiet smieklīgu pašbildi vai emocijzīmi, kas raksturo jūsu dienu."),
        ("Humors", "Katrs nosūtiet trīs emocijzīmes, kas raksturo otru, un paskaidrojiet izvēli."),
        ("18+", "Ja abi esat pilngadīgi un vēlaties, pārrunājiet, kādu flirtu katrs labprāt saņemtu; personisku attēlu sūtīšana nav vajadzīga."),
        ("18+", "Veiciet privātu videozvanu un katrs nosauciet vienu romantisku vai juteklisku vēlmi, ko gribētu apspriest."),
        ("18+", "Ja abi skaidri piekrītat, sarīkojiet privātu flirtējošu sarunu bez ierakstīšanas; jebkurš var atteikties vai mainīt tēmu."),
        ("18+", "Nosūtiet partnerim flirtējošu ziņu, kas liek viņam pasmaidīt."),
        ("18+", "Pastāstiet viens otram, kāds randiņš jums šķistu īpaši romantisks vai juteklisks."),
    ],
}

MODE_LABELS = {
    "kopā": "🫂 Uzdevums kopā",
    "attālināti": "📱 Uzdevums attālināti",
    "random": "🎲 Nejauši — visi uzdevumi",
}


# Papildu uzdevumi — tos pievieno esošajai bibliotēkai, saglabājot režīmus.
TASKS["kopā"].extend([
    ("Romantika", "Katrs nosauciet vienu mazu ikdienas lietu, ko otrs dara un kas jums ir svarīga."),
    ("Romantika", "Turiet viens otra rokas un minūti runājiet par kaut ko, ko gaidāt nākotnē."),
    ("Romantika", "Izvēlieties kopīgu fotogrāfiju un pastāstiet, kāpēc tā jums ir īpaša."),
    ("Romantika", "Katrs nosauciet vienu veidu, kā partneris varētu jums palīdzēt grūtā dienā."),
    ("Romantika", "Sarīkojiet piecu minūšu randiņu bez telefoniem."),
    ("Romantika", "Katrs pasakiet vienu komplimentu par otra raksturu, nevis izskatu."),
    ("Romantika", "Izvēlieties vienu kopīgu tradīciju, ko gribētu ieviest."),
    ("Romantika", "Katrs pabeidziet teikumu: “Es jūtos tev vistuvāk, kad…”"),
    ("Iepazīšanās", "Pastāstiet par bērnības atmiņu, kuru partneris vēl nav dzirdējis."),
    ("Iepazīšanās", "Katrs nosauciet vienu prasmi, ko gribētu iemācīties kopā."),
    ("Iepazīšanās", "Kas ir viena lieta, ko cilvēki par jums bieži pārprot? Izstāstiet partnerim."),
    ("Iepazīšanās", "Katrs nosauciet trīs lietas, kas palīdz jums atpūsties."),
    ("Iepazīšanās", "Izrunājiet vienu sapni, kuru vēl neesat īstenojuši."),
    ("Iepazīšanās", "Katrs nosauciet vienu vērtību, kas jums attiecībās ir vissvarīgākā."),
    ("Izaicinājums", "Pagatavojiet vai izvēlieties viens otram nelielu uzkodu."),
    ("Izaicinājums", "Izvēlieties filmu vai seriālu nākamajam kopīgajam vakaram."),
    ("Izaicinājums", "Izdomājiet trīs lētus randiņus, ko varētu izmēģināt."),
    ("Izaicinājums", "Katrs izdomājiet vienu jautru aktivitāti, ko darīt nākamajā brīvajā dienā."),
    ("Izaicinājums", "Uztaisiet kopīgu selfiju, ja abiem tas ir patīkami."),
    ("Humors", "Katrs izdomājiet partnerim mīļu iesauku un paskaidrojiet, kāpēc."),
    ("Humors", "Izspēlējiet akmens–šķēres–papīrītis trīs kārtas; uzvarētājs izvēlas nākamo kopīgo dziesmu."),
    ("Humors", "Katrs pasakiet vienu smieklīgu lietu, ko darāt, kad neviens neskatās."),
    ("Humors", "Izdomājiet jūsu attiecībām filmas nosaukumu."),
    ("18+", "Ja abiem ir vēlme, vienojieties par skūpstu vai pieskārienu, kas abiem patīk."),
    ("18+", "Katrs nosauciet vienu lietu, kas jums palīdz justies iekārotiem un drošībā."),
    ("18+", "Izrunājiet, kas jums abiem ir patīkami flirtā un kādas ir jūsu robežas."),
    ("18+", "Ja abi piekrītat, uzrakstiet viens otram pikantu, bet ne pārāk atklātu ziņu."),
    ("18+", "Katrs nosauciet vienu romantisku fantāziju, ko labprāt apspriestu; nav pienākuma to īstenot."),
    ("18+", "Vienojieties par drošu vārdu vai signālu, ar kuru jebkurš var apturēt intīmu izaicinājumu."),
    ("18+", "Ja abi vēlaties, izvēlieties privātu komplimentu vai flirtējošas ziņas izaicinājumu; attēlu sūtīšana nav nepieciešama."),
    ("18+", "Sarunājiet intīmu randiņu, kurā abi varat jebkurā brīdī pateikt “nē” vai mainīt plānu."),
])

TASKS["attālināti"].extend([
    ("Romantika", "Nosūtiet viens otram balss ziņu, kurā pasakāt, ko šodien novērtējat partnerī."),
    ("Romantika", "Sarīkojiet virtuālu kafijas vai tējas pauzi videozvanā."),
    ("Romantika", "Nosūtiet foto ar skatu no vietas, kur pašlaik atrodaties."),
    ("Romantika", "Katrs uzrakstiet vienu teikumu par to, ko gribētu darīt, kad atkal būsiet kopā."),
    ("Romantika", "Izvēlieties vienu dziesmu un noklausieties to vienlaikus."),
    ("Romantika", "Nosūtiet partnerim trīs iemeslus, kāpēc šodien par viņu domājāt."),
    ("Iepazīšanās", "Katrs pastāstiet par vienu šīs dienas notikumu, kas jūs pārsteidza."),
    ("Iepazīšanās", "Uzdodiet jautājumu par partnera sapni vai mērķi un noklausieties atbildi."),
    ("Iepazīšanās", "Nosūtiet viens otram bērnības vai skolas laika atmiņu."),
    ("Iepazīšanās", "Katrs pasakiet, kas jums palīdz justies tuviem arī tad, kad esat tālu."),
    ("Izaicinājums", "Vienlaikus pagatavojiet vienu un to pašu dzērienu un sazvanieties."),
    ("Izaicinājums", "Izvēlieties vienu mazu mērķi, ko abi paveiksiet līdz rītdienai."),
    ("Izaicinājums", "Nosūtiet foto ar priekšmetu, kas jums atgādina par otru."),
    ("Izaicinājums", "Sarīkojiet piecu minūšu videozvanu bez citu lietu darīšanas paralēli."),
    ("Izaicinājums", "Katrs iesakiet otram vienu dziesmu, filmu vai grāmatu."),
    ("Humors", "Nosūtiet pašreizējās sejas izteiksmi, kas raksturo jūsu garastāvokli."),
    ("Humors", "Izdomājiet trīs smieklīgus vārdus, kas raksturo jūsu pāri."),
    ("Humors", "Nosūtiet viens otram mēmi, kas vislabāk raksturo jūsu attiecības."),
    ("Humors", "Katrs uzrakstiet īsu ziņu tā, it kā jūs būtu ziņu diktori."),
    ("18+", "Ja abi vēlaties, nosūtiet privātu flirtējošu ziņu un ļaujiet partnerim atbildēt savā tempā."),
    ("18+", "Sarunājiet privātu videozvanu un pastāstiet, kas jums šķiet pievilcīgs otrā."),
    ("18+", "Ja abiem ir ērti, pārrunājiet, kādas romantiskas ziņas katram patīk saņemt; foto nav jānosūta."),
    ("18+", "Katrs nosauciet vienu intīmu vēlmi, ko gribētu mierīgi pārrunāt."),
    ("18+", "Ja abi skaidri piekrītat, sarīkojiet privātu balss sarunu par romantiskām vēlmēm; neveiciet ierakstu un nepārsūtiet sarunas saturu."),
    ("18+", "Nosūtiet partnerim balss ziņu ar flirtējošu komplimentu."),
    ("18+", "Izrunājiet, kādas fotogrāfijas vai ziņas jums abiem ir patīkami saņemt un ko nevēlaties saņemt."),
    ("18+", "Izvēlieties attālinātu randiņu ar romantisku vai juteklisku noskaņu, kas abiem ir ērta."),
])


# Jauns uzdevumu papildinājums — dažādībai un mazāk atkārtojumiem.
TASKS["kopā"].extend([
    ("Komunikācija", "Katrs pabeidziet teikumu: “Man ir vieglāk tev pastāstīt par grūtībām, kad…”"),
    ("Komunikācija", "Vienojieties par vienu frāzi, ko lietot, kad vajadzīga pauze strīda laikā."),
    ("Komunikācija", "Katrs nosauciet vienu lietu, ko partneris var darīt, lai jūs labāk uzklausītu."),
    ("Komunikācija", "Piecas minūtes runājiet pārmaiņus: viens runā, otrs tikai klausās, pēc tam mainieties."),
    ("Komunikācija", "Katrs pasakiet vienu pateicību par kaut ko pavisam ikdienišķu."),
    ("Kopīga nākotne", "Izveidojiet sarakstu ar trim lietām, ko gribētu piedzīvot nākamajā gadā."),
    ("Kopīga nākotne", "Izvēlieties vienu kopīgu mērķi un nosauciet pirmo mazo soli tā sasniegšanai."),
    ("Kopīga nākotne", "Iedomājieties ideālu brīvdienu kopā un salīdziniet savas idejas."),
    ("Kopīga nākotne", "Katrs nosauciet vienu jaunu tradīciju, ko varētu ieviest katru mēnesi."),
    ("Atmiņas", "Pastāstiet par brīdi, kad partneris jūs patīkami pārsteidza."),
    ("Atmiņas", "Atrodiet kopīgu atmiņu, par kuru parasti nerunājat, un izstāstiet, ko tā jums nozīmē."),
    ("Atmiņas", "Katrs nosauciet vienu vietu, uz kuru gribētu aizbraukt kopā, un kāpēc."),
    ("Ikdiena", "Izvēlieties vienu mazu pienākumu, ko šonedēļ varētu atvieglot otram."),
    ("Ikdiena", "Katrs pasakiet, kas jums palīdz atgūt spēkus pēc smagas dienas."),
    ("Ikdiena", "Sarīkojiet desmit minūšu kārtības vai plānošanas sprintu, lai atbrīvotu laiku kopā būšanai."),
    ("Spēle", "Izdomājiet viens otram trīs jautājumus ar atbilžu variantiem un pārbaudiet, cik labi pazīstat viens otru."),
    ("Spēle", "Katrs uzzīmējiet otru trīsdesmit sekundēs un parādiet rezultātu."),
    ("Spēle", "Izvēlieties nejaušu priekšmetu tuvumā un izdomājiet tam smieklīgu kopīgu pielietojumu."),
    ("Spēle", "Spēlējiet “divas patiesības un viens izdomājums” par savu dzīvi."),
    ("Tuvība", "Katrs nosauciet vienu robežu un vienu lietu, kas palīdz justies droši attiecībās."),
    ("Tuvība", "Pajautājiet partnerim, kāds uzmanības apliecinājums viņam šonedēļ būtu vispatīkamākais."),
    ("Tuvība", "Ja abiem patīkami, pasēdiet apskāvušies klusumā vienu minūti."),
    ("18+", "Privāti pārrunājiet, kāda veida flirtu katrs šobrīd vēlas un kāda veida ne."),
    ("18+", "Katrs nosauciet vienu romantisku pieskārienu, kas jums patīk; nekas nav jāizmēģina bez abu piekrišanas."),
    ("18+", "Izveidojiet kopīgu “jā / varbūt / nē” sarakstu romantiskām vai intīmām idejām un pārrunājiet to bez spiediena."),
    ("18+", "Sarunājiet vakaru ar romantisku noskaņu, kurā jebkurš var mainīt domas vai pārtraukt aktivitāti."),
])

TASKS["attālināti"].extend([
    ("Komunikācija", "Nosūtiet partnerim ziņu: “Šodien es gribētu, lai tu zini…” un pabeidziet to godīgi."),
    ("Komunikācija", "Sazvanieties uz piecām minūtēm un katrs atkārtojiet vienu svarīgu domu, ko dzirdējāt no otra."),
    ("Komunikācija", "Katrs nosūtiet vienu jautājumu, kas palīdzētu labāk saprast otra pašreizējo noskaņojumu."),
    ("Komunikācija", "Vienojieties par vienu veidu, kā paziņot, ka esat aizņemts, bet vēlāk gribat sazināties."),
    ("Kopīga nākotne", "Katrs nosūtiet vienu ideju nākamajam randiņam un kopā izvēlieties vienu."),
    ("Kopīga nākotne", "Izveidojiet kopīgu trīs lietu sarakstu, ko gribat paveikt nākamajā mēnesī."),
    ("Kopīga nākotne", "Atrodiet vietu kartē, ko gribētu apmeklēt kopā, un nosūtiet viens otram saiti."),
    ("Atmiņas", "Nosūtiet vienu vecu foto vai aprakstiet atmiņu, kas jums liek pasmaidīt."),
    ("Atmiņas", "Katrs pastāstiet par brīdi, kad jutāties īpaši atbalstīti no partnera."),
    ("Atmiņas", "Nosūtiet dziesmu, kas atgādina par konkrētu kopīgu notikumu, un paskaidrojiet kāpēc."),
    ("Ikdiena", "Nosūtiet foto ar savu šodienas mazo uzvaru."),
    ("Ikdiena", "Katrs izvēlieties vienu mazu pašaprūpes darbību un vakarā pastāstiet, kā izdevās."),
    ("Ikdiena", "Sarīkojiet vienlaicīgu tējas vai kafijas pauzi un apmainieties ar vienu labu ziņu."),
    ("Spēle", "Spēlējiet attālināti “uzmini priekšmetu”: aprakstiet kaut ko sev blakus, nenosaucot tā vārdu."),
    ("Spēle", "Katrs nosūtiet trīs faktus par savu dienu, un partnerim jāuzmin, kurš ir svarīgākais."),
    ("Spēle", "Izveidojiet viens otram īsu viktorīnu par kopīgām atmiņām."),
    ("Spēle", "Nosūtiet piecu sekunžu audio ar kādu skaņu un ļaujiet otram uzminēt, kas tas ir."),
    ("Tuvība", "Pajautājiet partnerim, vai viņam šodien vairāk vajadzīgs padoms, uzklausīšana vai uzmundrinājums."),
    ("Tuvība", "Nosūtiet vienu konkrētu komplimentu par partnera rīcību vai rakstura īpašību."),
    ("Tuvība", "Katrs pabeidziet ziņā teikumu: “Es jūtos tev tuvu, kad tu…”"),
    ("18+", "Pirms flirtējošas vai pikantas ziņas nosūtīšanas pajautājiet, vai partnerim šobrīd tāds saturs ir vēlams."),
    ("18+", "Katrs nosauciet vienu romantisku ideju nākamajam randiņam, kuru abi varat brīvi pieņemt vai noraidīt."),
    ("18+", "Pārrunājiet, kā saglabāt privātumu, ja sūtāt viens otram personiskas ziņas vai attēlus."),
    ("18+", "Nosūtiet partnerim flirtējošu komplimentu bez prasības uzreiz atbildēt."),
    ("18+", "Kopīgi izveidojiet “jā / varbūt / nē” sarakstu intīmām idejām, katram atbildot tikai tik detalizēti, cik ērti."),
])



# Papildinājums 2026-11: jauni uzdevumi abiem režīmiem.
# 18+ uzdevumi ir brīvprātīgi; tie neparedz pienākumu sūtīt attēlus vai veikt ierakstus.
TASKS["kopā"].extend([
    ("Romantika", "Izvēlieties dziesmu, kas jums abiem asociējas ar mierīgu vakaru, un noklausieties to, nesteidzoties."),
    ("Romantika", "Uzlieciet savu iecienīto dziesmu un padejojiet vienu dziesmu bez telefoniem, ja abiem tas patīk."),
    ("Iepazīšanās", "Katrs pastāstiet par kādu savu ieradumu, kura nozīmi otrs, iespējams, vēl nezina."),
    ("Iepazīšanās", "Aprakstiet, kā izskatās jūsu ideālā brīvā diena, ja nav nekādu pienākumu."),
    ("Komunikācija", "Pārrunājiet, kādā veidā katram ir vieglāk saņemt atgriezenisko saiti — sarunā, rakstiski vai pēc nelielas pauzes."),
    ("Komunikācija", "Katrs nosauciet vienu tēmu, par kuru gribētu biežāk parunāt, bet ikdienā tai neatliek laika."),
    ("Ikdiena", "Izvēlieties vienu sadzīves sīkumu, ko šonedēļ varētu padarīt ērtāku jums abiem."),
    ("Ikdiena", "Kopīgi izveidojiet vienkāršu vakara plānu, kas atstāj vismaz 15 minūtes mierīgai atpūtai."),
    ("Izaicinājums", "Dodieties īsā pastaigā pa ielu vai maršrutu, kuru ikdienā parasti neizvēlaties."),
    ("Izaicinājums", "No mājās pieejamajām sastāvdaļām izveidojiet jaunu uzkodu un dodiet tai nosaukumu."),
    ("Spēle", "Izvēlieties nejaušu burtu un divās minūtēs nosauciet pēc iespējas vairāk ar to saistītu vārdu; pēc tam mainieties."),
    ("Spēle", "Katrs izdomājiet trīs alternatīvus nosaukumus šodienas dienai un kopā izvēlieties smieklīgāko."),
    ("Atmiņas", "Katrs pastāstiet par kādu kopīgu brīdi, kurā smējāties tik ļoti, ka bija grūti apstāties."),
    ("Kopīga nākotne", "Izvēlieties vienu konkrētu datumu nākamajā mēnesī un ieplānojiet nelielu kopīgu notikumu."),
    ("Tuvība", "Pajautājiet, kā partneris vēlas, lai jūs reaģējat brīžos, kad viņš ir noguris un nevēlas daudz runāt."),
    ("Humors", "Izveidojiet 20 sekunžu reklāmu par savu pāri, izmantojot izdomātu saukli un pārspīlētu balsi."),
    ("18+", "Ja abi esat pilngadīgi un vēlaties, pārrunājiet, vai šobrīd ir piemērots brīdis intīmai sarunai un vai vide ir pietiekami privāta; sarunu var atlikt."),
    ("18+", "Ja abiem ir ērti, katrs nosauciet, vai šobrīd vairāk vēlaties flirtu, romantisku tuvību vai mierīgu kopā būšanu; jebkura atbilde ir pieņemama."),
    ("18+", "Vienojieties, ka personiskus attēlus vai ziņas nesaglabāsiet un nepārsūtīsiet bez to autora skaidras piekrišanas."),
    ("18+", "Ja abi esat pilngadīgi un piekrītat, ieplānojiet juteklisku vakaru bez foto vai video ierakstiem; jebkurš var jebkurā brīdī apstāties."),
])

TASKS["attālināti"].extend([
    ("Romantika", "Nosūtiet partnerim īsu balss ziņu par vienu mazu lietu, ko ar viņu gribēsiet izdarīt nākamajā tikšanās reizē."),
    ("Romantika", "Vienojieties par vienu brīdi, kad abi vienlaikus paskatīsieties ārā pa logu, un pēc tam pastāstiet, ko redzējāt."),
    ("Iepazīšanās", "Katrs aprakstiet, kāds būtu jūsu ideālais brīvais rīts bez steigas un pienākumiem."),
    ("Iepazīšanās", "Pastāstiet par vienu prasmi vai hobiju, ko pēdējā laikā esat vēlējušies izmēģināt."),
    ("Komunikācija", "Novērtējiet savu šībrīža enerģiju skalā no 1 līdz 5 un pasakiet, kāda saziņa jums šovakar būtu visērtākā."),
    ("Komunikācija", "Ja ir kāds jautājums, ko atliekat, pajautājiet, vai partnerim būtu ērti to pārrunāt tagad vai citā laikā."),
    ("Ikdiena", "Vienojieties par 30 minūšu laiku bez paziņojumiem un pēc tam apmainieties ar īsu ziņu par to, kā jutāties."),
    ("Ikdiena", "Nosūtiet partnerim vienu īsu ziņu par to, kas šodien izdevās labāk, nekā gaidījāt."),
    ("Izaicinājums", "Sarīkojiet vienlaicīgu mini degustāciju: katrs izvēlas mājās esošu dzērienu vai uzkodu un apraksta tā garšu."),
    ("Izaicinājums", "Videozvanā parādiet trīs priekšmetus vienā izvēlētā krāsā un izdomājiet tiem kopīgu stāstu."),
    ("Spēle", "Sāciet kopīgu stāstu: katrs pēc kārtas nosūta vienu teikumu, līdz stāstā ir vismaz astoņi teikumi."),
    ("Spēle", "Spēlējiet attālināti “20 jautājumi”: viens izvēlas priekšmetu, otrs mēģina to uzminēt ar jā/nē jautājumiem."),
    ("Atmiņas", "Katrs nosūtiet dziesmu no pusaudžu gadiem un pastāstiet, kādu atmiņu tā uzjundī."),
    ("Kopīga nākotne", "Atveriet kalendāru un rezervējiet konkrētu 20 minūšu laiku nākamajam attālinātajam randiņam."),
    ("Tuvība", "Nosūtiet ziņu, kurā skaidri pasakāt, ka partneris drīkst atbildēt sev ērtā laikā un nav jāsteidzas."),
    ("Humors", "Nosūtiet īsu laikapstākļu prognozi, kas humoristiski raksturo jūsu šībrīža garastāvokli."),
    ("18+", "Pirms videozvana ar romantisku vai juteklisku noskaņu vienojieties, vai abiem ir ērti ieslēgt kameru; atteikums ir pilnīgi pieņemams."),
    ("18+", "Ja abi esat pilngadīgi un vēlaties, sarīkojiet privātu flirtējošu balss zvanu; neveiciet ierakstu un nepārsūtiet sarunas saturu."),
    ("18+", "Katrs nosauciet vienu robežu attiecībā uz personisku attēlu sūtīšanu; foto nav jānosūta, un partnera atbilde jāpieņem bez pierunāšanas."),
    ("18+", "Vienojieties, ka ikviens var pārtraukt intīmu sarunu vai mainīt tēmu bez paskaidrojuma un bez negatīvas reakcijas."),
])


# Papildinājums 2026-12: jaunas idejas abiem režīmiem.
# 18+ uzdevumi ir tikai sarunām un brīvprātīgām aktivitātēm; attēlu/video sūtīšana nav nepieciešama.
TASKS["kopā"].extend([
    ("Romantika", "Katrs izvēlieties vienu mazu uzmanības žestu, ko gribētu saņemt biežāk, un pasakiet to partnerim."),
    ("Iepazīšanās", "Katrs nosauciet vienu situāciju, kurā jums visvieglāk sarunāties, un paskaidrojiet, kas to padara ērtu."),
    ("Komunikācija", "Pārrunājiet, kā pamanāt, ka saruna kļūst saspringta, un ko katrs vēlētos darīt, lai paņemtu pauzi."),
    ("Ikdiena", "Izvēlieties vienu ikdienas pienākumu, ko nākamreiz paveiksiet kopā, nevis sadalīsiet atsevišķi."),
    ("Spēle", "Katrs nosauciet piecus vārdus, kas raksturotu jūsu ideālu sestdienu; salīdziniet sarakstus."),
    ("Atmiņas", "Katrs izstāstiet par vietu, kur kopā esat bijuši un kuru labprāt apmeklētu vēlreiz, pievienojot vienu jaunu ideju šai vizītei."),
    ("Kopīga nākotne", "Izvēlieties vienu vietējo pasākumu, izstādi vai tirgu, ko varētu apmeklēt, un noskaidrojiet tā datumu."),
    ("Tuvība", "Katrs pasakiet, kāda veida palīdzība jums vislabāk noder, kad esat noguris: klusums, saruna vai praktisks atbalsts."),
    ("Humors", "Izdomājiet viens otram supervaroņa vārdu un vienu smieklīgu spēju, kas raksturo partneri."),
    ("Ikdiena", "Katrs pasakiet vienu lietu, kas šodien izdevās, un vienu lietu, ko rīt gribētu darīt citādi."),
    ("Spēle", "Izspēlējiet 60 sekunžu vārdu ķēdi, kur katrs nākamais vārds sākas ar iepriekšējā pēdējo burtu."),
    ("Komunikācija", "Katrs nosauciet vienu kopīgu noteikumu vai ieradumu, ko gribētu padarīt elastīgāku."),
    ("Romantika", "Uzrakstiet katrs pa vienam teikumam, ko otrs varētu izlasīt grūtā dienā, un samainieties ar lapiņām."),
    ("Izaicinājums", "Izvēlieties vienu nākamās nedēļas vakaru un ieplānojiet tajā 20 minūtes bez ekrāniem."),
    ("18+", "Ja abi esat pilngadīgi un vēlaties, katrs pasakiet, kāda veida romantiska vai intīma tuvība šobrīd būtu patīkama; arī atteikums ir pieņemama atbilde."),
    ("18+", "Pirms intīmas tēmas uzsākšanas vienojieties par signālu, ar kuru jebkurš var apturēt sarunu vai mainīt tēmu bez paskaidrojuma."),
    ("18+", "Katrs nosauciet vienu robežu attiecībā uz pieskārieniem vai tuvību un vienu veidu, kā partneris var to respektēt."),
    ("18+", "Ja abi piekrītat, ieplānojiet romantisku vakaru bez foto, video vai audio ierakstiem; jebkurš var mainīt plānu."),
])

TASKS["attālināti"].extend([
    ("Romantika", "Nosūtiet partnerim īsu tekstu ar vienu detaļu, ko gaidāt nākamajā klātienes tikšanās reizē."),
    ("Iepazīšanās", "Katrs aprakstiet vienu vietu savā ikdienas maršrutā, kur labprāt aizvestu partneri, kad būsiet kopā."),
    ("Komunikācija", "Pirms zvana katrs nosūtiet vienu tēmu, par kuru šodien vēlaties parunāt, un vienu tēmu, ko labāk atlikt."),
    ("Ikdiena", "Vienojieties par 15 minūšu laiku, kad abi noliksiet malā citus darbus, un pēc tam apmainieties ar vienu teikumu par sajūtām."),
    ("Spēle", "Katrs pievienojiet vienu teikumu kopīgai atmiņai, līdz jums ir izveidots sešu teikumu stāsts."),
    ("Izaicinājums", "Izvēlieties vienu tēmu un katrs atrodiet vienu interesantu faktu, ko vēlāk izstāstīt partnerim."),
    ("Humors", "Ierakstiet 10 sekunžu audio kā sporta komentētājs, aprakstot pavisam parastu ikdienas darbību."),
    ("Tuvība", "Pajautājiet, vai partnerim šobrīd vajadzīga saruna, klusums vai praktisks atbalsts; pieņemiet atbildi bez pierunāšanas."),
    ("Iepazīšanās", "Katrs nosūtiet vienu lietu, ko šodien gribētu, lai partneris pamana jūsu ikdienā."),
    ("Spēle", "Izvēlieties vienu emocijzīmi un izveidojiet no tās divu teikumu stāstu; partneris turpina ar nākamajiem diviem teikumiem."),
    ("Iepazīšanās", "Katrs uzrakstiet vienu jautājumu, uz kuru var atbildēt tikai ar piemēru no savas bērnības."),
    ("Ikdiena", "Nosūtiet viens otram foto ar priekšmetu, kas raksturo jūsu pašreizējo darba vai atpūtas vidi, neiekļaujot privātu informāciju."),
    ("Izaicinājums", "Vienlaikus klausieties vienu un to pašu dabas skaņu ierakstu un katrs aprakstiet, kādu vietu tas jums liek iztēloties."),
    ("Komunikācija", "Nosūtiet īsu ziņu, vai šovakar jums labāk derētu garāka saruna vai tikai īsa labas nakts ziņa."),
    ("18+", "Pirms pikantas vai intīmas ziņas nosūtīšanas pajautājiet, vai partneris šobrīd vēlas šādu sarunu; klusums nav piekrišana."),
    ("18+", "Katrs nosauciet, kāds saziņas veids romantiskā brīdī ir ērtāks — teksts, balss vai video; nekas nav jāieraksta."),
    ("18+", "Vienojieties, ka personiskas ziņas, attēlus un zvanu saturu neierakstīsiet un nepārsūtīsiet bez atsevišķas skaidras atļaujas."),
    ("18+", "Ja abi esat pilngadīgi un piekrītat, sarīkojiet flirtējošu attālinātu randiņu bez prasības sūtīt attēlus vai video; jebkurš var to pārtraukt."),
])


TASK_DEADLINE_HOURS = 24
TASK_ISSUE_HOUR = 9


def next_daily_task_time(now=None):
    """Nākamais fiksētais uzdevumu izsūtīšanas laiks: 09.00 pēc Latvijas laika."""
    now = now or datetime.now(LATVIA_TZ)
    scheduled = now.replace(hour=TASK_ISSUE_HOUR, minute=0, second=0, microsecond=0)
    if now >= scheduled:
        scheduled += timedelta(days=1)
    return scheduled


def parse_task_timestamp(value):
    """Pārvērš saglabātu ISO laiku Latvijas laika joslā."""
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=LATVIA_TZ)
    return parsed.astimezone(LATVIA_TZ)


def task_issued_at(pair):
    return parse_task_timestamp(pair.get("task_issued_at"))


def task_deadline_at(pair):
    # Grafiku nosaka nākamā fiksētā 09.00 robeža, nevis slīdošas 24 stundas.
    issued = task_issued_at(pair)
    if issued is not None:
        return next_daily_task_time(issued)
    saved_deadline = parse_task_timestamp(pair.get("task_deadline_at"))
    if saved_deadline is not None:
        return saved_deadline
    return None


def task_is_active(pair, now=None):
    """Aktīvs uzdevums pieņem atbildes līdz nākamajai fiksētajai izsūtīšanai."""
    if not pair.get("task_text"):
        return False
    now = now or datetime.now(LATVIA_TZ)
    deadline = task_deadline_at(pair)
    return deadline is None or now < deadline


def task_time_left(pair, now=None):
    now = now or datetime.now(LATVIA_TZ)
    deadline = task_deadline_at(pair)
    if deadline is None:
        return "termiņš tiks noteikts pēc datu migrācijas"
    remaining = max(0, int((deadline - now).total_seconds()))
    hours, remainder = divmod(remaining, 3600)
    minutes = remainder // 60
    return f"{hours} h {minutes} min"


def normalize_daily_task_text(task_text):
    """Normalizē uzdevuma tekstu, lai atšķirīgas atstarpes/reģistrs neradītu dublikātus."""
    if not isinstance(task_text, str):
        return ""
    return " ".join(task_text.split()).casefold()


def pair_has_adult_consent(pair):
    """18+ uzdevumiem vajadzīgs abu partneru atsevišķs pilngadības un piekrišanas apstiprinājums."""
    members = pair.get("members", [])
    consents = pair.get("adult_consent", {})
    if not isinstance(members, list) or len(members) != 2 or not isinstance(consents, dict):
        return False
    for member_id in members:
        consent = consents.get(str(member_id))
        if (
            not isinstance(consent, dict)
            or consent.get("adult_confirmed") is not True
            or consent.get("consented") is not True
        ):
            return False
    return True


def choose_task_for_pair(pair):
    """Izvēlas Daily uzdevumu bez atkārtošanas līdz attiecīgā režīma cikla beigām."""
    mode = pair.get("task_mode", "random")
    if mode not in TASKS and mode != "random":
        mode = "random"
        pair["task_mode"] = mode

    if mode == "random":
        available = [
            (category, task_text)
            for group in TASKS.values()
            for category, task_text in group
        ]
    else:
        available = list(TASKS[mode])

    # 18+ uzdevumi ir pieejami tikai pēc abu partneru atsevišķas piekrišanas.
    if not pair_has_adult_consent(pair):
        available = [item for item in available if item[0] != "18+"]

    # Atbalsta gan pašreizējo vēstures formātu, gan vecākus ierakstus,
    # kuros uzdevuma teksts var būt saglabāts ar citu atslēgu.
    history = pair.get("history", [])
    if not isinstance(history, list):
        history = []
    used_tasks = set()
    for entry in history:
        if isinstance(entry, dict):
            previous_text = entry.get("task") or entry.get("task_text") or entry.get("text")
        elif isinstance(entry, str):
            previous_text = entry
        else:
            previous_text = ""
        normalized = normalize_daily_task_text(previous_text)
        if normalized:
            used_tasks.add(normalized)

    current_text = pair.get("task_text", "")
    current_normalized = normalize_daily_task_text(current_text)
    if current_normalized:
        used_tasks.add(current_normalized)

    # Vispirms izmantojam tikai tos uzdevumus, kas šim pārim vēl nav bijuši.
    fresh_choices = [
        item for item in available
        if normalize_daily_task_text(item[1]) not in used_tasks
    ]
    if fresh_choices:
        return random.choice(fresh_choices)

    # Ja viss saraksts iziets, sākas jauns cikls, bet neatkārtojam
    # uzreiz pēdējo uzdevumu.
    next_cycle_choices = [
        item for item in available
        if normalize_daily_task_text(item[1]) != current_normalized
    ]
    choices = next_cycle_choices or available
    return random.choice(choices) if choices else (None, None)


def archive_current_task(pair, expired=False):
    if not pair.get("task_text"):
        return
    pair.setdefault("history", []).append({
        "date": pair.get("task_date", ""),
        "task": pair.get("task_text", ""),
        "category": pair.get("task_category", ""),
        "confirmations": list(pair.get("task_confirmations", [])),
        "proofs": dict(pair.get("task_proofs", {})),
        "completed": bool(pair.get("task_completed", False)),
        "issued_at": pair.get("task_issued_at", ""),
        "deadline_at": pair.get("task_deadline_at", ""),
        "expired": bool(expired and not pair.get("task_completed", False)),
    })


def assign_new_task(pair, now=None):
    """Piešķir uzdevumu, kas ir spēkā līdz nākamajai plkst. 09.00 izsūtīšanai."""
    now = now or datetime.now(LATVIA_TZ)
    category, task_text = choose_task_for_pair(pair)
    if not task_text:
        return False
    pair["task_category"] = category
    pair["task_text"] = task_text
    pair["task_date"] = now.date().isoformat()
    pair["task_sent_date"] = ""
    pair["task_sent_at"] = ""
    pair["task_issued_at"] = now.isoformat()
    pair["task_deadline_at"] = next_daily_task_time(now).isoformat()
    pair["task_completed"] = False
    pair["task_type"] = infer_task_type(task_text)
    pair["task_confirmations"] = []
    pair["task_proofs"] = {}
    pair["task_proofs_delivery"] = {}
    pair["voice_messages"] = {}
    pair["answers"] = {}
    pair["answers_submitted_date"] = ""
    pair["answer_dm_delivered"] = {}
    return True


def task_deadline_text(pair):
    deadline = task_deadline_at(pair)
    if deadline is None:
        return "⏳ **Atbilžu termiņš:** līdz nākamajai plkst. 09.00 uzdevuma izsūtīšanai."
    return f"⏳ **Atbildes pieņem līdz:** <t:{int(deadline.timestamp())}:F> (<t:{int(deadline.timestamp())}:R>)."


def load_data():
    if not DATA_FILE.exists():
        return {"pairs": {}}
    try:
        loaded = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if not isinstance(loaded, dict) or not isinstance(loaded.get("pairs"), dict):
            raise ValueError("Nederīga datu faila struktūra")
        return loaded
    except (json.JSONDecodeError, OSError, ValueError) as error:
        # Fail closed: do not start with empty data and accidentally overwrite
        # existing pair/history data if the persistent file is damaged.
        raise RuntimeError(
            f"Nevar droši ielādēt {DATA_FILE}; fails jāpārbauda vai jāatjauno no rezerves kopijas: {error}"
        ) from error


data = load_data()

# Premium dati tiek glabāti tajā pašā JSON failā, nepārveidojot esošos pāru ierakstus.
data.setdefault("premium_users", {})
data.setdefault("premium_gifts", {})


PREMIUM_MONTHLY_PRICE_EUR = 0.99


def premium_record_is_active(record, now=None):
    if not isinstance(record, dict):
        return False
    expires_at = parse_task_timestamp(record.get("expires_at"))
    now = now or datetime.now(LATVIA_TZ)
    return expires_at is not None and expires_at > now


def user_has_paid_premium(user_id):
    record = data.get("premium_users", {}).get(str(user_id))
    return premium_record_is_active(record)


def pair_streak_premium_is_active(pair, now=None):
    if not isinstance(pair, dict):
        return False
    expires_at = parse_task_timestamp(pair.get("streak_premium_until"))
    now = now or datetime.now(LATVIA_TZ)
    return expires_at is not None and expires_at > now


def apply_streak_premium_rewards(pair, now=None):
    """Piešķir pārim 5 Premium dienas par katru jaunu 10 dienu streak slieksni."""
    if not isinstance(pair, dict):
        return 0
    now = now or datetime.now(LATVIA_TZ)
    achieved_milestones = max(0, int(pair.get("streak", 0))) // 10
    awarded_milestones = max(0, int(pair.get("streak_premium_milestones", 0)))
    missing = max(0, achieved_milestones - awarded_milestones)
    if not missing:
        return 0
    previous_expiry = parse_task_timestamp(pair.get("streak_premium_until"))
    base = previous_expiry if previous_expiry and previous_expiry > now else now
    expiry = base + timedelta(days=5 * missing)
    pair["streak_premium_until"] = expiry.isoformat()
    pair["streak_premium_milestones"] = achieved_milestones
    pair["streak_premium_last_award"] = {
        "date": now.date().isoformat(),
        "milestones": missing,
        "days": 5 * missing,
        "expires_at": expiry.isoformat(),
    }
    return 5 * missing

# Pastāvīgās Discord lomas par pāra sasniegtajiem streak sliekšņiem.
STREAK_ACHIEVEMENT_ROLES = [
    (10, "✨ Dzirkstele", discord.Colour.from_rgb(255, 182, 193)),
    (20, "💗 Sirds ritmā", discord.Colour.from_rgb(232, 90, 160)),
    (30, "🔗 Nešķiramie", discord.Colour.from_rgb(170, 100, 220)),
    (50, "👑 Zelta pāris", discord.Colour.from_rgb(230, 180, 55)),
    (75, "💎 Dimanta saikne", discord.Colour.from_rgb(90, 190, 220)),
    (100, "🏆 Leģendārais pāris", discord.Colour.from_rgb(245, 120, 55)),
    (200, "🔥 Mūžīgā dzirksts", discord.Colour.from_rgb(220, 65, 65)),
    (365, "🌌 Gada leģenda", discord.Colour.from_rgb(105, 95, 190)),
]


async def sync_pair_streak_roles(pair, guild):
    """Piešķir abiem partneriem bāzes un visas nopelnītās sasniegumu lomas."""
    if not isinstance(pair, dict) or guild is None:
        return
    member_ids = pair.get("members", [])
    if len(member_ids) != 2:
        return

    role_specs = [(0, "💞 Pāris", discord.Colour.from_rgb(190, 70, 120))]
    streak = max(0, int(pair.get("streak", 0)))
    role_specs.extend(
        spec for spec in STREAK_ACHIEVEMENT_ROLES if streak >= spec[0]
    )

    bot_member = guild.me
    if bot_member is None or not bot_member.guild_permissions.manage_roles:
        print(f"Nevar piešķirt pāra sasniegumu lomas serverī {guild.id}: trūkst Manage Roles.")
        return

    assigned_roles = []
    for _, role_name, colour in role_specs:
        role = discord.utils.get(guild.roles, name=role_name)
        if role is None:
            try:
                role = await guild.create_role(
                    name=role_name,
                    colour=colour,
                    mentionable=False,
                    reason="Pāru streak sasniegumu loma",
                )
            except discord.HTTPException as error:
                print(f"Neizdevās izveidot lomu {role_name}: {error}")
                return
        if role >= bot_member.top_role:
            print(f"Nevar piešķirt lomu {role_name}: bota augstākajai lomai jābūt virs tās.")
            return
        assigned_roles.append(role)

    for member_id in member_ids:
        member = guild.get_member(int(member_id))
        if member is None:
            try:
                member = await guild.fetch_member(int(member_id))
            except (discord.NotFound, discord.Forbidden, discord.HTTPException) as error:
                print(f"Neizdevās atrast pāra dalībnieku {member_id}: {error}")
                continue
        missing_roles = [role for role in assigned_roles if role not in member.roles]
        if missing_roles:
            try:
                await member.add_roles(
                    *missing_roles,
                    reason="Piešķirtas pāra streak sasniegumu lomas",
                )
            except discord.HTTPException as error:
                print(f"Neizdevās piešķirt sasniegumu lomas lietotājam {member_id}: {error}")


async def interaction_has_premium(interaction, pair=None):
    # Bota lietotnes īpašniekam vienmēr ir Unlimited — nav jāveic maksājums.
    if await bot.is_owner(interaction.user):
        return True
    if user_has_paid_premium(interaction.user.id):
        return True
    # Streak balva ir kopīga abiem pašreizējā pāra dalībniekiem.
    if pair_streak_premium_is_active(pair):
        return True
    # Pircēja pašreizējais partneris iegūst Premium piekļuvi tikai šajā pārī.
    if pair:
        for member_id in pair.get("members", []):
            if int(member_id) == int(interaction.user.id):
                continue
            if user_has_paid_premium(member_id):
                return True
            partner_member = (
                interaction.guild.get_member(int(member_id))
                if interaction.guild is not None
                else None
            )
            if partner_member is not None and await bot.is_owner(partner_member):
                return True
    return False


def premium_status_text(user_id):
    record = data.get("premium_users", {}).get(str(user_id))
    if not premium_record_is_active(record):
        return "Nav aktīva maksas abonementa."
    expires_at = parse_task_timestamp(record.get("expires_at"))
    return f"Aktīvs līdz <t:{int(expires_at.timestamp())}:F>."




def save_data():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(data, ensure_ascii=False, indent=2)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=DATA_FILE.parent, delete=False
        ) as temp_file:
            temp_file.write(content)
            temp_path = Path(temp_file.name)
        temp_path.replace(DATA_FILE)
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)


# Vienreizēja, idempotenta migrācija esošajiem pāriem: par pašreizējo streak
# tiek piešķirtas visas vēl neuzskaitītās 10 dienu sliekšņu balvas.
_streak_rewards_migrated = False
for _existing_pair in data.get("pairs", {}).values():
    if isinstance(_existing_pair, dict):
        if apply_streak_premium_rewards(_existing_pair):
            _streak_rewards_migrated = True
if _streak_rewards_migrated:
    save_data()


def today_string():
    return datetime.now(LATVIA_TZ).date().isoformat()


def get_pair_for_user(user_id, guild_id=None):
    """Atrod lietotāja pāri konkrētajā serverī; serveri ir savstarpēji izolēti."""
    target_id = int(user_id)
    for pair_id, pair in data["pairs"].items():
        if guild_id is not None and int(pair.get("guild_id", 0)) != int(guild_id):
            continue
        members = {int(member_id) for member_id in pair.get("members", [])}
        if target_id in members:
            return pair_id, pair
    return None, None


async def fetch_guild_channel(guild, channel_id):
    if guild is None or channel_id is None:
        return None
    channel = guild.get_channel(int(channel_id))
    if channel is not None:
        return channel
    try:
        return await guild.fetch_channel(int(channel_id))
    except (discord.NotFound, discord.Forbidden, discord.HTTPException):
        return None


def user_is_in_guild_pair(interaction, pair):
    return (
        interaction.guild_id is not None
        and int(interaction.guild_id) == int(pair.get("guild_id", 0))
        and int(interaction.user.id) in {
            int(member_id) for member_id in pair.get("members", [])
        }
    )


# Tiešiem bota pieminējumiem Discord nodrošina nepieciešamo ziņas informāciju
# arī bez Message Content Intent; neprasām plašāku piekļuvi visam čata saturam.
intents = discord.Intents.default()
# Balss ziņas saņemam bota DM; privātajām sarunām Message Content Intent nav jāieslēdz.

COMPLIMENTS_BY_CATEGORY = {
    "Smieklīgi": [
        "tev ir tāds leģendārs līmenis, ka pat lagam paliek kauns.",
        "ja labs garastāvoklis būtu sports, tu jau būtu čempions.",
        "tu vari ienākt istabā un likt pat Wi-Fi signālam kļūt stiprākam.",
        "tava harizma strādā arī tad, kad smadzenes ir pusdienu pārtraukumā.",
        "tu esi pierādījums, ka haoss reizēm var būt ļoti simpātisks.",
        "tev piemīt reta spēja likt parastai dienai izskatīties pēc komēdijas.",
        "ja slinkums būtu olimpiskais sporta veids, tu vismaz būtu labs komentētājs.",
        "tu esi kā pēdējais kartupelis uz šķīvja — visi priecājas, ka vēl esi.",
        "tava klātbūtne ir labāka par paziņojumu, ka rīt nav jāceļas agri.",
        "pat tava nejaušā ideja reizēm ir labāka par citu cilvēku plānu A.",
    ],
    "Draudzīgi": [
        "tu proti padarīt sarunu patīkamāku tikai ar savu klātbūtni.",
        "ir labi, ka esi šeit — tava klātbūtne tiešām kaut ko dod.",
        "tev piemīt spēja likt cilvēkiem justies pieņemtiem.",
        "tu esi cilvēks, ar kuru var parunāt arī tad, kad nav ko teikt.",
        "tava laipnība var izmainīt kādam visu dienu.",
        "tu esi pelnījis tikpat daudz atbalsta, cik pats dod citiem.",
        "tev ir laba sirds, un tas ir vairāk vērts, nekā dažreiz šķiet.",
        "ar tevi kopā pat ikdienišķas lietas kļūst mazliet foršākas.",
        "tu proti būt savējais, neizliekoties par kādu citu.",
        "pasaule kļūst mazliet labāka, kad cilvēki izturas cits pret citu kā tu.",
    ],
    "Nedaudz sarkastiski": [
        "neticami, bet šoreiz tev tiešām ir taisnība. Izbaudi šo reto mirkli.",
        "tev ir pārsteidzoši daudz potenciāla — dažreiz tas pat parādās.",
        "tu esi dzīvs pierādījums, ka brīnumi notiek arī bez instrukcijas.",
        "tava pašpārliecinātība ir iespaidīga, un dažreiz pat pamatota.",
        "tu neesi perfekts, bet konkurencei tas droši vien ir atvieglojums.",
        "tev ir talants izskatīties tā, it kā viss būtu kontrolēts. Gandrīz.",
        "tu esi gudrāks, nekā pats dažreiz ļauj citiem domāt.",
        "šodien tu izskaties pēc cilvēka, kurš patiešām izlasīja instrukciju. Lepojamies.",
        "tava ideja nav slikta. Es arī esmu pārsteigts.",
        "tu esi patīkami kaitinošs veidā, ko grūti izskaidrot.",
    ],
    "Motivējoši": [
        "tev nav jābūt perfektam — pietiek turpināt kustēties uz priekšu.",
        "tu jau esi ticis pāri dienām, par kurām domāji, ka netiksi galā.",
        "mazs solis joprojām ir progress. Turpini!",
        "tava neatlaidība ir svarīgāka par vienu neveiksmīgu mēģinājumu.",
        "tev ir tiesības sākt no jauna tik reižu, cik vajadzīgs.",
        "nepazemini savus sasniegumus tikai tāpēc, ka tie nāca ar piepūli.",
        "tu vari vairāk, nekā šī brīža nogurums tev liek domāt.",
        "nav jāuzvar visiem — šodien pietiek uzvarēt pašam savus šķēršļus.",
        "tu esi pelnījis lepoties ar sevi arī par mazajām uzvarām.",
        "turpini savā tempā. Arī lēns progress ir progress.",
    ],
    "Romantiski": [
        "kādam tu esi mīļākā ziņa, kas var parādīties telefonā.",
        "tava uzmanība var likt cilvēkam justies īpašam.",
        "tevī ir kaut kas tāds, ko nevar aizstāt ar nevienu citu.",
        "tu esi pelnījis attiecības, kurās vari būt pilnīgi tu pats.",
        "tavs smaids var kļūt par kāda cilvēka dienas labāko daļu.",
        "pat vienkāršs brīdis ar tevi var kļūt par skaistu atmiņu.",
        "tev ir savs veids, kā likt sirdij justies mazliet vieglāk.",
        "tu esi pelnījis maigumu, godīgumu un cilvēku, kurš izvēlas tevi arī ikdienā.",
        "tava īstā vērtība nav atkarīga no tā, cik bieži kāds to pasaka.",
        "tu vari būt kādam miers pēc garas dienas.",
    ],
    "Flirtējoši": [
        "vai šeit ir karsts, vai tu vienkārši ienāci čatā?",
        "tev vajadzētu brīdinājuma zīmi — tik daudz šarma var novērst uzmanību.",
        "tu neesi mans Wi-Fi, bet kaut kā mani pievelc.",
        "ja smaids būtu superjauda, tu jau sen būtu bīstams.",
        "tev ir tāds skatiens… pat ja es to redzu tikai savā iztēlē.",
        "es mēģināju izdomāt asprātīgu komplimentu, bet tu mani novērsi.",
        "tavs vārds čatā izskatās aizdomīgi labi.",
        "tu esi iemesls, kāpēc kāds varētu pārbaudīt paziņojumus mazliet biežāk.",
        "ja šarms dotu XP, tu jau būtu maksimālajā līmenī.",
        "uzmanīgi — ar tādu enerģiju tu vari nejauši kādam iepatikties.",
    ],
}


def random_compliment():
    category = random.choice(tuple(COMPLIMENTS_BY_CATEGORY))
    return category, random.choice(COMPLIMENTS_BY_CATEGORY[category])


class CoupleBot(commands.Bot):
    async def setup_hook(self):
        # Register persistent buttons and sync slash commands once per process,
        # rather than repeating both operations on every reconnect.
        self.add_view(TaskModeView())
        self.add_view(AnswerView())
        self.add_view(CreatePairView())
        self.add_view(PairManagementView())
        # Re-register every couple's persistent game controls after a bot restart.
        for pair_id, pair in data.get("pairs", {}).items():
            if pair.get("games", {}).get("choice"):
                self.add_view(CoupleChoiceGameView(pair_id))
        try:
            synced = await self.tree.sync()
            print(f"Sinhronizētas {len(synced)} Discord komandas")
        except discord.HTTPException as error:
            print(f"Komandu sinhronizācijas kļūda: {error}")


bot = CoupleBot(command_prefix="!", intents=intents)


@bot.event
async def on_message(message: discord.Message):
    # Ignorē bota ziņas, lai nepieļautu cilpas.
    if message.author.bot:
        return

    # Native Discord Voice Message saņemam bota DM, lai ieraksts netiktu publicēts pāra kanālā.
    if message.guild is None and message.attachments:
        message_flags = int(getattr(message.flags, "value", 0) or 0)
        is_native_voice = bool(message_flags & (1 << 13))
        if is_native_voice and len(message.attachments) == 1:
            candidates = []
            for candidate_pair_id, candidate_pair in data.get("pairs", {}).items():
                candidate_members = {
                    int(uid) for uid in candidate_pair.get("members", [])
                }
                if (
                    int(message.author.id) in candidate_members
                    and task_is_active(candidate_pair)
                    and (candidate_pair.get("task_type") or infer_task_type(
                        candidate_pair.get("task_text", "")
                    )) == "voice"
                ):
                    candidates.append((candidate_pair_id, candidate_pair))

            if len(candidates) != 1:
                response_text = (
                    "Atradu vairākus aktīvus balss uzdevumus dažādos serveros. "
                    "Lai ziņu varētu droši nogādāt pareizajam partnerim, vispirms "
                    "atstāj aktīvu balss uzdevumu tikai vienā pārī."
                    if len(candidates) > 1
                    else "Šobrīd tev nav aktīva balss ziņas uzdevuma. "
                    "Balss ziņu sūti šeit, bota privātajā sarunā, kad šāds uzdevums ir aktīvs."
                )
                try:
                    await message.author.send(response_text)
                except discord.HTTPException:
                    pass
            else:
                pair_id, pair = candidates[0]
                attachment = message.attachments[0]
                attachment_is_voice = (
                    attachment.is_voice_message()
                    if callable(getattr(attachment, "is_voice_message", None))
                    else bool(
                        getattr(attachment, "duration", None) is not None
                        and getattr(attachment, "waveform", None) is not None
                    )
                )
                if attachment_is_voice:
                    members = [int(uid) for uid in pair.get("members", [])]
                    partner_ids = [uid for uid in members if uid != int(message.author.id)]
                    sender_key = str(message.author.id)
                    task_key = task_progress_notice_key(pair)
                    voice_records = pair.setdefault("voice_messages", {})
                    existing = voice_records.get(sender_key)

                    if len(partner_ids) == 1 and not (
                        isinstance(existing, dict) and existing.get("task_key") == task_key
                    ):
                        try:
                            audio_bytes = await attachment.read()
                            recipient = await bot.fetch_user(partner_ids[0])
                            filename = Path(attachment.filename or "balss_zina.ogg").name
                            view = VoiceListenedView(
                                pair_id, message.author.id, partner_ids[0], task_key
                            )
                            await recipient.send(
                                f"🎙️ **Balss ziņa no tava partnera**\\n"
                                f"**Uzdevums:** {pair.get('task_text', '')}\\n"
                                "Kad noklausies, nospied **Noklausījos ❤️**. "
                                "Šī balss ziņa ir nosūtīta tikai tev.",
                                file=discord.File(io.BytesIO(audio_bytes), filename=filename),
                                view=view,
                                allowed_mentions=discord.AllowedMentions.none(),
                            )
                            voice_records[sender_key] = {
                                "task_key": task_key,
                                "filename": filename,
                                "sent_at": datetime.now(LATVIA_TZ).isoformat(),
                                "recipient_id": str(partner_ids[0]),
                                "source_message_id": str(message.id),
                            }
                            try:
                                save_data()
                            except OSError as error:
                                print(f"Balss ziņa nosūtīta, bet tās statuss netika saglabāts: {error}")
                            guild = bot.get_guild(int(pair.get("guild_id", 0)))
                            if guild is not None:
                                await notify_pair_task_progress(pair, guild)
                            try:
                                await message.author.send(
                                    "🔒 Tava Discord balss ziņa ir nosūtīta partnerim privātā DM."
                                )
                            except discord.HTTPException:
                                pass
                        except (discord.Forbidden, discord.HTTPException, OSError) as error:
                            print(f"Neizdevās privāti pārsūtīt Discord balss ziņu: {error}")
                            try:
                                await message.author.send(
                                    "Balss ziņu neizdevās nosūtīt partnerim. "
                                    "Pārbaudiet, vai partnerim ir atļautas privātās ziņas."
                                )
                            except discord.HTTPException:
                                pass
                    elif len(partner_ids) != 1:
                        try:
                            await message.author.send(
                                "Neizdevās noteikt vienu partneri. Pārbaudiet pāra iestatījumus."
                            )
                        except discord.HTTPException:
                            pass
                    else:
                        try:
                            await message.author.send(
                                "Tava balss ziņa šim uzdevumam jau ir nosūtīta partnerim."
                            )
                        except discord.HTTPException:
                            pass

    # Esošā komplimentu funkcija paliek nemainīta.
    if message.guild is not None and bot.user is not None and bot.user in message.mentions:
        category, compliment = random_compliment()
        try:
            await message.reply(
                f"✨ {message.author.mention}, {compliment}  _({category})_",
                mention_author=False,
                allowed_mentions=discord.AllowedMentions(
                    users=[message.author],
                    roles=False,
                    everyone=False,
                    replied_user=False,
                ),
            )
        except discord.HTTPException as error:
            print(f"Neizdevās nosūtīt komplimentu: {error}")

    await bot.process_commands(message)



class PartnerSelectView(discord.ui.View):
    """Ephemeral partner picker used by the button and slash command."""

    def __init__(self):
        super().__init__(timeout=300)
        self.add_item(PartnerSelect())


class PartnerSelect(discord.ui.UserSelect):
    def __init__(self):
        super().__init__(
            placeholder="Izvēlies partneri šajā serverī",
            min_values=1,
            max_values=1,
            custom_id="create_pair:partner_select",
        )

    async def callback(self, interaction: discord.Interaction):
        partner = self.values[0]
        if not isinstance(partner, discord.Member):
            await interaction.response.send_message(
                "Neizdevās atrast šo servera dalībnieku. Mēģini vēlreiz.",
                ephemeral=True,
            )
            return
        await send_pair_invite(interaction, partner)


class CreatePairView(discord.ui.View):
    """Persistent welcome-panel button."""

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Izveidot pāri",
        emoji="💞",
        style=discord.ButtonStyle.primary,
        custom_id="create_pair:start",
    )
    async def create_pair(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.guild is None:
            await interaction.response.send_message(
                "Šo pogu var izmantot tikai Discord serverī.", ephemeral=True
            )
            return
        if get_pair_for_user(interaction.user.id, interaction.guild_id)[0]:
            await interaction.response.send_message(
                "Tev šajā serverī jau ir aktīvs pāris. Izmanto /unpair, lai to noņemtu.",
                ephemeral=True,
            )
            return
        await interaction.response.send_message(
            "Izvēlies Discord servera dalībnieku, kuru uzaicināt pārī:",
            view=PartnerSelectView(),
            ephemeral=True,
        )


class PairInvite(discord.ui.View):
    def __init__(self, inviter, invitee):
        super().__init__(timeout=86400)
        self.inviter = inviter
        self.invitee = invitee

    @discord.ui.button(
        label="Pieņemt uzaicinājumu",
        style=discord.ButtonStyle.success,
        emoji="❤️",
    )
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.invitee.id:
            await interaction.response.send_message(
                "Šis uzaicinājums ir paredzēts citam cilvēkam.", ephemeral=True
            )
            return
        if interaction.guild is None:
            await interaction.response.send_message(
                "Šo darbību var veikt tikai Discord serverī.", ephemeral=True
            )
            return
        if (
            get_pair_for_user(self.inviter.id, interaction.guild.id)[0]
            or get_pair_for_user(self.invitee.id, interaction.guild.id)[0]
        ):
            await interaction.response.send_message(
                "Viens no jums šajā serverī jau ir savienots pārī.", ephemeral=True
            )
            return

        bot_member = interaction.guild.me
        if (
            bot_member is None
            or not bot_member.guild_permissions.manage_channels
            or not bot_member.guild_permissions.manage_roles
        ):
            await interaction.response.send_message(
                "Botam vajadzīgas Manage Channels un Manage Roles atļaujas, lai izveidotu pāra telpu un lomu.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        category = None
        couple_role = None
        created_channels = []
        try:
            couple_role = await interaction.guild.create_role(
                name=f"Pāris: {self.inviter.display_name} + {self.invitee.display_name}"[:100],
                mentionable=False,
                reason="Privātas pāra lomas izveide",
            )
            await self.inviter.add_roles(couple_role, reason="Pievienots pāra lomai")
            await self.invitee.add_roles(couple_role, reason="Pievienots pāra lomai")
            overwrites = {
                interaction.guild.default_role: discord.PermissionOverwrite(
                    view_channel=False
                ),
                couple_role: discord.PermissionOverwrite(
                    view_channel=True, send_messages=True, read_message_history=True
                ),
                bot_member: discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True,
                    manage_channels=True,
                    manage_messages=True,
                ),
            }
            category = await interaction.guild.create_category(
                f"💞 {self.inviter.display_name} + {self.invitee.display_name}",
                overwrites=overwrites,
                reason="Privātas pāra telpas izveide",
            )
            tasks_channel = await interaction.guild.create_text_channel(
                "💞-dienas-uzdevumi", category=category,
                reason="Pāra dienas uzdevumu kanāls",
            )
            created_channels.append(tasks_channel)
            history_channel = await interaction.guild.create_text_channel(
                "📚-uzdevumu-vesture", category=category,
                reason="Pāra uzdevumu vēstures kanāls",
            )
            created_channels.append(history_channel)

            pair_id = str(category.id)
            data["pairs"][pair_id] = {
                "guild_id": interaction.guild.id,
                "members": [self.inviter.id, self.invitee.id],
                "privacy_acknowledgements": [],
                "category_id": category.id,
                "role_id": couple_role.id,
                "tasks_channel_id": tasks_channel.id,
                "history_channel_id": history_channel.id,
                "task_date": "",
                "task_sent_date": "",
                "task_sent_at": "",
                "task_issued_at": "",
                "task_deadline_at": "",
                "task_text": "",
                "task_category": "",
                "task_mode": "random",
                "task_completed": False,
                "task_type": "general",
                "task_confirmations": [],
                "task_proofs": {},
                "completed_tasks": 0,
                "streak": 0,
                "last_completed_date": "",
                "answers": {},
                "history": [],
            }
            save_data()
            await sync_pair_streak_roles(data["pairs"][pair_id], interaction.guild)
            await tasks_channel.send(
                f"Sveicināti, {self.inviter.mention} un {self.invitee.mention}! ❤️\n"
                "Jūsu privātā pāra telpa ir gatava.\n\n"
                "Atbildes uzdevumiem tiek sūtītas katram partnerim privāti Discord DM. "
                "Ņemiet vērā, ka bots saglabā atbildes un uzdevumu vēsturi savā datu failā.\n\n"
                "Komandas:\n"
                "• /task — publicē šodienas uzdevumu\n"
                "• /task_mode — izvēlies kopā, attālināti vai nejauši\n"
                "• /18plus — abi partneri atsevišķi apstiprina vai atsauc 18+ uzdevumu piekrišanu\n"
                "• /answer — iesniedz rakstisku atbildi, ja uzdevumam tā noder\n"
                "• /task_proof — pievieno izvēles pierādījumu (foto uzdevumam attēlu)\n"
                "• Katrs nospiediet uzdevuma ziņā **Atzīmēt izpildītu**\n"
                "• /stats — apskati izpildītos uzdevumus un dienu sēriju\n"
                "• /unpair — noņem pāri pēc apstiprinājuma",
                view=TaskModeView()
            )
            await history_channel.send(
                "📚 Šeit glabāsies iepriekšējo uzdevumu un atbilžu vēsture."
            )
            await interaction.followup.send(
                "Pāris izveidots. Atbildes uz uzdevumiem tiek sūtītas privāti Discord DM; "
                "bots tās saglabā uzdevumu vēsturē.",
                ephemeral=True,
            )
            try:
                await self.inviter.send(
                    f"Jūsu pāris ar {self.invitee.display_name} ir izveidots. "
                    "Atbildes uz uzdevumiem tiks sūtītas privāti Discord DM."
                )
            except (discord.Forbidden, discord.HTTPException):
                pass
            self.stop()
        except (discord.HTTPException, OSError) as error:
            if category is not None:
                data["pairs"].pop(str(category.id), None)
            try:
                save_data()
            except OSError:
                pass
            for channel in reversed(created_channels):
                try:
                    await channel.delete(reason="Neizdevās pabeigt pāra telpas izveidi")
                except discord.HTTPException:
                    pass
            if category is not None:
                try:
                    await category.delete(reason="Neizdevās pabeigt pāra telpas izveidi")
                except discord.HTTPException:
                    pass
            if couple_role is not None:
                try:
                    await couple_role.delete(reason="Neizdevās pabeigt pāra telpas izveidi")
                except discord.HTTPException:
                    pass
            print(f"Pāra telpas izveides kļūda: {error}")
            await interaction.followup.send(
                "Neizdevās pilnībā izveidot pāra telpu. Pārbaudi bota atļaujas un mēģini vēlreiz.",
                ephemeral=True,
            )


class UnpairConfirmation(discord.ui.View):
    def __init__(self, pair_id, requester_id):
        super().__init__(timeout=60)
        self.pair_id = pair_id
        self.requester_id = requester_id

    @discord.ui.button(label="Jā, noņemt pāri", style=discord.ButtonStyle.danger)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.requester_id:
            await interaction.response.send_message(
                "Šo apstiprinājumu var izmantot tikai tā persona, kura sāka darbību.",
                ephemeral=True,
            )
            return
        pair = data["pairs"].get(self.pair_id)
        if not pair or not user_is_in_guild_pair(interaction, pair):
            await interaction.response.send_message(
                "Pāris nav atrasts vai šī darbība nav atļauta šajā serverī.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        guild = interaction.guild
        try:
            for channel_id in (
                pair.get("tasks_channel_id"),
                pair.get("history_channel_id"),
            ):
                channel = await fetch_guild_channel(guild, channel_id)
                if channel is not None:
                    await channel.delete(reason="Pāris noņemts ar /unpair")
            category = await fetch_guild_channel(guild, pair.get("category_id"))
            if category is not None:
                await category.delete(reason="Pāris noņemts ar /unpair")
            # Noņem tikai aktīvā pāra statusa lomu; nopelnītās sasniegumu
            # lomas paliek kā pastāvīgi apbalvojumi.
            base_role = discord.utils.get(guild.roles, name="💞 Pāris")
            if base_role is not None:
                for member_id in pair.get("members", []):
                    member = guild.get_member(int(member_id))
                    if member is None:
                        try:
                            member = await guild.fetch_member(int(member_id))
                        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                            member = None
                    if member is not None and base_role in member.roles:
                        try:
                            await member.remove_roles(
                                base_role, reason="Pāris atvienots ar /unpair"
                            )
                        except discord.HTTPException as error:
                            print(f"Neizdevās noņemt pāra statusa lomu {member_id}: {error}")
            role_id = pair.get("role_id")
            role = guild.get_role(int(role_id)) if role_id else None
            if role is not None:
                await role.delete(reason="Pāris noņemts ar /unpair")
            data["pairs"].pop(self.pair_id, None)
            save_data()
            await interaction.followup.send(
                "Pāris noņemts. Tā privātie kanāli un saglabātā bota vēsture ir dzēsti.",
                ephemeral=True,
            )
            self.stop()
        except (discord.HTTPException, OSError) as error:
            print(f"Pāra noņemšanas kļūda: {error}")
            await interaction.followup.send(
                "Pāri neizdevās pilnībā noņemt. Pārbaudi bota Manage Channels atļauju; saglabātie dati nav apzināti dzēsti.",
                ephemeral=True,
            )

    @discord.ui.button(label="Atcelt", style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.requester_id:
            await interaction.response.send_message(
                "Šo apstiprinājumu var izmantot tikai tā persona, kura sāka darbību.",
                ephemeral=True,
            )
            return
        await interaction.response.edit_message(
            content="Pāra noņemšana atcelta.", view=None
        )
        self.stop()


class PairManagementActions(discord.ui.View):
    """Private actions shown after opening the public pair panel."""

    def __init__(self, pair_id, requester_id):
        super().__init__(timeout=300)
        self.pair_id = pair_id
        self.requester_id = requester_id

    @discord.ui.button(
        label="Atvienot pāri",
        emoji="💔",
        style=discord.ButtonStyle.danger,
        custom_id="pair_management:unpair",
    )
    async def unpair(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.requester_id:
            await interaction.response.send_message(
                "Šo paneli var izmantot tikai persona, kura to atvēra.",
                ephemeral=True,
            )
            return
        pair = data["pairs"].get(self.pair_id)
        if not pair or not user_is_in_guild_pair(interaction, pair):
            await interaction.response.send_message(
                "Aktīvs pāris vairs nav atrasts šajā serverī.",
                ephemeral=True,
            )
            return
        await interaction.response.send_message(
            "Vai tiešām vēlies atvienot pāri? Tiks dzēsti pāra privātie kanāli un bota saglabātā vēsture.",
            view=UnpairConfirmation(self.pair_id, interaction.user.id),
            ephemeral=True,
        )


class PairManagementView(discord.ui.View):
    """Persistent public button that opens a user-specific private panel."""

    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Atvērt pāra paneli",
        emoji="💞",
        style=discord.ButtonStyle.primary,
        custom_id="pair_management:open",
    )
    async def open_panel(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.guild is None or interaction.guild_id is None:
            await interaction.response.send_message(
                "Šo pogu var izmantot tikai Discord serverī.",
                ephemeral=True,
            )
            return

        pair_id, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
        if not pair:
            await interaction.response.send_message(
                "Tev šajā serverī vēl nav pāra. Vari izveidot pāri un uzaicināt partneri.",
                view=CreatePairView(),
                ephemeral=True,
            )
            return

        if not user_is_in_guild_pair(interaction, pair):
            await interaction.response.send_message(
                "Neizdevās pārbaudīt pāra statusu. Mēģini vēlreiz.",
                ephemeral=True,
            )
            return

        partner_id = next(
            (int(member_id) for member_id in pair.get("members", [])
             if int(member_id) != int(interaction.user.id)),
            None,
        )
        partner = interaction.guild.get_member(partner_id) if partner_id else None
        partner_name = partner.display_name if partner else (f"<@{partner_id}>" if partner_id else "Nav atrasts")
        streak = int(pair.get("streak", 0))
        completed = int(pair.get("completed_tasks", 0))
        embed = discord.Embed(
            title="💞 Tavs pāra panelis",
            description=(
                f"**Partneris:** {partner_name}\n"
                f"**🔥 Uzdevumu sērija pēc kārtas:** {streak} dienas\n"
                f"**✅ Kopā izpildīti uzdevumi:** {completed}"
            ),
            color=discord.Color.from_rgb(190, 70, 120),
        )
        await interaction.response.send_message(
            embed=embed,
            view=PairManagementActions(pair_id, interaction.user.id),
            ephemeral=True,
            allowed_mentions=discord.AllowedMentions.none(),
        )


class TaskModeView(discord.ui.View):
    """Persistent mode selector posted in each couple's private task channel."""

    def __init__(self):
        super().__init__(timeout=None)

    async def set_mode(self, interaction: discord.Interaction, mode: str):
        _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
        if not pair or not user_is_in_guild_pair(interaction, pair):
            await interaction.response.send_message(
                "Šo izvēli var veikt tikai sava pāra privātajā serverī.",
                ephemeral=True,
            )
            return
        if interaction.channel_id != int(pair.get("tasks_channel_id", 0)):
            await interaction.response.send_message(
                "Režīmu vari mainīt sava pāra uzdevumu kanālā.",
                ephemeral=True,
            )
            return
        pair["task_mode"] = mode
        try:
            save_data()
        except OSError as error:
            print(f"Neizdevās saglabāt uzdevumu režīmu: {error}")
            await interaction.response.send_message(
                "Neizdevās saglabāt izvēli. Mēģini vēlreiz.",
                ephemeral=True,
            )
            return
        await interaction.response.send_message(
            f"Uzdevumu režīms nomainīts: **{MODE_LABELS[mode]}**. "
            "Izvēle paliks spēkā, līdz to nomainīsiet.",
            ephemeral=True,
        )

    @discord.ui.button(
        label="Kopā", emoji="🫂", style=discord.ButtonStyle.success,
        custom_id="task_mode:together",
    )
    async def together(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.set_mode(interaction, "kopā")

    @discord.ui.button(
        label="Attālināti", emoji="📱", style=discord.ButtonStyle.primary,
        custom_id="task_mode:remote",
    )
    async def remote(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.set_mode(interaction, "attālināti")

    @discord.ui.button(
        label="Nejauši — visi", emoji="🎲", style=discord.ButtonStyle.secondary,
        custom_id="task_mode:random",
    )
    async def random_mode(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.set_mode(interaction, "random")


class AnswerModal(discord.ui.Modal, title="Atbilde dienas uzdevumam"):
    answer_text = discord.ui.TextInput(
        label="Tava atbilde",
        placeholder="Uzraksti savu atbildi…",
        style=discord.TextStyle.paragraph,
        min_length=1,
        max_length=1000,
        required=True,
    )

    async def on_submit(self, interaction: discord.Interaction):
        await submit_answer(interaction, str(self.answer_text))


def infer_task_type(task_text: str) -> str:
    """Nosaka uzdevuma izpildes veidu pēc teksta."""
    text = task_text.casefold()
    if any(word in text for word in ("foto", "fotogrāf", "pašbild", "selfij", "attēlu", "bildi")):
        return "photo"
    if any(word in text for word in ("videozvan", "sazvan", "zvanā", "zvaniet", "zvanu")):
        return "call"
    if any(word in text for word in ("balss ziņ", "audio", "ierakstu")):
        return "voice"
    if any(word in text for word in ("nosūtiet", "nosūti", "nosūtīt")):
        return "message"
    return "general"


def completion_summary(pair: dict) -> str:
    confirmed = {str(uid) for uid in pair.get("task_confirmations", [])}
    members = {str(uid) for uid in pair.get("members", [])}
    return f"{len(confirmed.intersection(members))}/2"


def member_task_done(pair: dict, member_id: str) -> bool:
    """Katram partnerim pietiek vai nu ar atbildi, vai ar izpildes apstiprinājumu."""
    answers = pair.get("answers", {})
    submitted = (
        member_id in answers
        or pair.get("answers_submitted_date") == pair.get("task_date")
        and int(pair.get("answers_submitted_count", 0)) >= 2
    )
    confirmed = {str(uid) for uid in pair.get("task_confirmations", [])}
    return submitted or member_id in confirmed


def pair_task_done(pair: dict) -> bool:
    members = [str(uid) for uid in pair.get("members", [])]
    return len(members) == 2 and all(member_task_done(pair, uid) for uid in members)


def task_progress_notice_key(pair: dict) -> str:
    return str(
        pair.get("task_issued_at")
        or f"{pair.get('task_date', '')}|{pair.get('task_text', '')}"
    )


async def notify_pair_task_progress(pair: dict, guild, catch_up: bool = False):
    """Publicē pāra privātajā kanālā izpildes statusu, nedublējot paziņojumus."""
    members = [str(uid) for uid in pair.get("members", [])]
    if len(members) != 2 or not pair.get("task_text"):
        return
    if pair.get("task_completed"):
        done_members = set(members)
    else:
        done_members = {
            member_id for member_id in members
            if member_task_done(pair, member_id)
        }
    if not done_members:
        return

    channel = await fetch_guild_channel(guild, pair.get("tasks_channel_id"))
    if channel is None or not hasattr(channel, "send"):
        return

    task_key = task_progress_notice_key(pair)
    notice = pair.get("task_progress_notice")
    if not isinstance(notice, dict) or notice.get("task_key") != task_key:
        notice = {
            "task_key": task_key,
            "members_notified": [],
            "both_notified": False,
        }
        pair["task_progress_notice"] = notice

    notified = {str(uid) for uid in notice.get("members_notified", [])}
    mentions = " ".join(f"<@{uid}>" for uid in members)
    prefix = "ℹ️ Pēc bota atjauninājuma atjaunots statuss: " if catch_up else ""

    if len(done_members) == 2:
        if notice.get("both_notified"):
            return
        try:
            await channel.send(
                f"{prefix}{mentions}\n🎉 **Abi partneri jau ir izpildījuši šodienas uzdevumu!** ❤️",
                allowed_mentions=discord.AllowedMentions(users=True),
            )
        except discord.HTTPException as error:
            print(f"Neizdevās paziņot par abu partneru izpildi: {error}")
            return
        notice["members_notified"] = members
        notice["both_notified"] = True
    else:
        completed_member = next(iter(done_members))
        if completed_member in notified:
            return
        try:
            await channel.send(
                f"{prefix}{mentions}\n✅ <@{completed_member}> jau ir izpildījis savu šodienas uzdevuma daļu. "
                "Tagad gaidām otru partneri. ❤️",
                allowed_mentions=discord.AllowedMentions(users=True),
            )
        except discord.HTTPException as error:
            print(f"Neizdevās paziņot par uzdevuma izpildi pārim: {error}")
            return
        notice["members_notified"] = [completed_member]

    try:
        save_data()
    except OSError as error:
        print(f"Neizdevās saglabāt uzdevuma paziņojuma statusu: {error}")


def mark_task_completed(pair: dict, today: str) -> bool:
    """Atjauno streak un piešķir pāra Premium balvu par 10 dienu sliekšņiem."""
    if pair.get("task_completed") or not pair_task_done(pair):
        return False
    pair["task_completed"] = True
    pair["completed_tasks"] = int(pair.get("completed_tasks", 0)) + 1
    last_date = pair.get("last_completed_date", "")
    if last_date != today:
        continued_streak = False
        if last_date:
            try:
                previous_day = datetime.fromisoformat(last_date).date()
                current_day = datetime.fromisoformat(today).date()
                continued_streak = (current_day - previous_day).days == 1
            except ValueError:
                continued_streak = False
        if continued_streak:
            pair["streak"] = int(pair.get("streak", 0)) + 1
        else:
            # Pārtrūkstot sērijai, sākas jauns balvu cikls.
            pair["streak"] = 1
            pair["streak_premium_milestones"] = 0
        pair["last_completed_date"] = today
        apply_streak_premium_rewards(pair)
    return True


async def deliver_task_proofs_dm(pair: dict, reason: str) -> tuple[int, int]:
    """Nosūta visus uzdevuma pierādījumus abiem partneriem tikai DM, bez kanālu publicēšanas."""
    proofs = pair.get("task_proofs", {})
    members = [str(uid) for uid in pair.get("members", [])]
    if not proofs or not members:
        return 0, 0

    delivery = pair.setdefault("task_proofs_delivery", {})
    sent = 0
    failed = 0
    task_date = pair.get("task_date", today_string())
    for proof_owner, proof in proofs.items():
        if not isinstance(proof, dict):
            continue
        for recipient_id in members:
            delivery_key = f"{proof_owner}:{recipient_id}"
            if delivery.get(delivery_key) == "sent":
                continue
            try:
                recipient = await bot.fetch_user(int(recipient_id))
                filename = Path(str(proof.get("filename") or "pieradijums")).name
                file_path = Path(str(proof.get("file_path") or ""))
                message = (
                    f"💞 **Pāra uzdevuma pierādījums — {task_date}**\n"
                    f"**Uzdevums:** {pair.get('task_text', '')}\n"
                    f"**Iesniedza:** <@{proof_owner}>\n"
                    f"**Piegādes iemesls:** {reason}"
                )
                if proof.get("file_path") and file_path.is_file():
                    await recipient.send(
                        message,
                        file=discord.File(str(file_path), filename=filename),
                        allowed_mentions=discord.AllowedMentions.none(),
                    )
                elif proof.get("url"):
                    # Savietojamība ar pierādījumiem, kas tika pievienoti vecajā versijā.
                    await recipient.send(
                        f"{message}\nVecais pierādījums: {proof['url']}",
                        allowed_mentions=discord.AllowedMentions.none(),
                    )
                else:
                    raise FileNotFoundError(f"Nav pieejams pierādījuma fails: {file_path}")
                delivery[delivery_key] = "sent"
                sent += 1
                try:
                    save_data()
                except OSError as error:
                    print(f"Pierādījums nosūtīts, bet piegādes statuss nav saglabāts: {error}")
            except (discord.Forbidden, discord.HTTPException, OSError, ValueError) as error:
                failed += 1
                delivery[delivery_key] = "failed"
                print(f"Neizdevās nosūtīt uzdevuma pierādījumu DM lietotājam {recipient_id}: {error}")

    try:
        save_data()
    except OSError as error:
        print(f"Neizdevās saglabāt pierādījumu DM piegādes statusu: {error}")
    return sent, failed


async def confirm_task_completion(interaction: discord.Interaction):
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair or not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message("Šī darbība pieejama tikai sava pāra dalībniekiem.", ephemeral=True)
        return
    today = today_string()
    if not task_is_active(pair):
        await interaction.response.send_message("Šim uzdevumam termiņš ir beidzies. Gaidiet nākamo uzdevumu vai atveriet /task.", ephemeral=True)
        return
    confirmations = pair.setdefault("task_confirmations", [])
    user_key = str(interaction.user.id)
    if user_key in {str(uid) for uid in confirmations}:
        await interaction.response.send_message(
            f"Tavs izpildes apstiprinājums jau ir saglabāts ({completion_summary(pair)}).",
            ephemeral=True,
        )
        return
    confirmations.append(user_key)
    try:
        save_data()
    except OSError as error:
        confirmations.remove(user_key)
        print(f"Neizdevās saglabāt uzdevuma apstiprinājumu: {error}")
        await interaction.response.send_message("Apstiprinājumu neizdevās saglabāt. Mēģini vēlreiz.", ephemeral=True)
        return

    await notify_pair_task_progress(pair, interaction.guild)
    if mark_task_completed(pair, today):
        await sync_pair_streak_roles(pair, interaction.guild)
        sent_proofs, failed_proofs = await deliver_task_proofs_dm(
            pair, "abi partneri pabeidza uzdevumu ar atbildi vai apstiprinājumu"
        )
        if failed_proofs:
            print(f"Uzdevuma pierādījumu DM piegāde: {sent_proofs} nosūtīti, {failed_proofs} neizdevās.")
        history_channel = await fetch_guild_channel(interaction.guild, pair.get("history_channel_id"))
        if history_channel is not None and hasattr(history_channel, "send"):
            try:
                await history_channel.send(
                    f"✅ **Uzdevums izpildīts — {today}**\n"
                    f"**Uzdevums:** {pair.get('task_text', '')}\n"
                    f"**Veids:** {pair.get('task_type', 'general')}\n"
                    "Abi partneri apstiprināja izpildi. Pierādījumi netiek publicēti kanālos.",
                    allowed_mentions=discord.AllowedMentions.none(),
                )
            except discord.HTTPException as error:
                print(f"Uzdevums izpildīts, bet vēsturi neizdevās publicēt: {error}")
        try:
            save_data()
        except OSError as error:
            print(f"Neizdevās saglabāt uzdevuma izpildi: {error}")
        await interaction.response.send_message(
            f"🎉 Abi partneri pabeidza uzdevumu! Katram pietika ar atbildi vai izpildes apstiprinājumu. "
            f"Kopā izpildīti: {pair.get('completed_tasks', 0)}; sērija: {pair.get('streak', 0)} dienas.",
            ephemeral=True,
        )
        return
    await interaction.response.send_message(
        f"Apstiprinājums saglabāts. Uzdevumu pabeiguši **{sum(1 for uid in pair.get('members', []) if member_task_done(pair, str(uid)))} / 2** partneri "
        "(katram pietiek ar atbildi vai apstiprinājumu).",
        ephemeral=True,
    )


def build_daily_task_embed(pair: dict) -> discord.Embed:
    """Veido kompaktu, telefonā ērti lasāmu dienas uzdevuma kartīti."""
    mode_label = MODE_LABELS.get(
        pair.get("task_mode", "random"), MODE_LABELS["random"]
    )
    embed = discord.Embed(
        title="💞 ŠODIENAS PĀRA UZDEVUMS",
        description=(
            f"{pair.get('task_text', '')}\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "✨ **Kā piedalīties**\n"
            + (
                "Ieraksti Discord balss ziņu bota privātajā DM. Bots to pārsūtīs tikai partnerim.\n"
                if (pair.get("task_type") or infer_task_type(pair.get("task_text", ""))) == "voice"
                else "Katram partnerim pietiek **vai nu iesniegt atbildi, vai nospiest "
                     "„Atzīmēt izpildītu”**. Foto pievienošana ir brīvprātīga."
            )
        ),
        color=discord.Color.from_rgb(232, 67, 147),
    )
    if pair.get("task_category") == "18+":
        embed.description = (embed.description or "") + (
            "\n\n🔞 **18+ uzdevums** — tas ir brīvprātīgs. Jebkurš partneris var atteikties "
            "vai apstāties; neveidojiet un nepārsūtiet personiskus ierakstus bez atsevišķas skaidras piekrišanas."
        )
    embed.add_field(
        name="🏷️ Kategorija",
        value=pair.get("task_category", "Izaicinājums"),
        inline=True,
    )
    embed.add_field(name="🎯 Režīms", value=mode_label, inline=True)
    deadline = task_deadline_at(pair)
    if deadline is not None:
        embed.add_field(
            name="⏳ Termiņš",
            value=f"<t:{int(deadline.timestamp())}:F>\n<t:{int(deadline.timestamp())}:R>",
            inline=False,
        )
    embed.set_footer(text="Pāru Uzdevumi • Nākamais uzdevums plkst. 09.00 pēc Latvijas laika")
    return embed


async def redact_cancelled_adult_task_message(channel, old_task_text):
    """Paslēpj iepriekš publicēto 18+ uzdevumu pēc piekrišanas atsaukšanas."""
    if channel is None or not hasattr(channel, "history") or bot.user is None:
        return False
    try:
        async for message in channel.history(limit=100):
            if message.author.id != bot.user.id or not message.embeds:
                continue
            current_embed = message.embeds[0]
            if current_embed.title != "💞 ŠODIENAS PĀRA UZDEVUMS":
                continue
            if not (current_embed.description or "").startswith(old_task_text):
                continue
            cancelled_embed = discord.Embed(
                title="🔒 18+ UZDEVUMS ATCELTS",
                description=(
                    "Šis uzdevums vairs nav aktīvs, jo viens no partneriem atsauca piekrišanu. "
                    "Tas nav jāizpilda."
                ),
                color=discord.Color.dark_grey(),
            )
            await message.edit(
                embed=cancelled_embed,
                view=None,
                allowed_mentions=discord.AllowedMentions.none(),
            )
            return True
    except discord.HTTPException as error:
        print(f"Neizdevās atcelt iepriekšējo 18+ uzdevuma ziņu: {error}")
    return False


class AnswerView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Atbildēt", emoji="✍️", style=discord.ButtonStyle.primary, custom_id="daily_task:answer")
    async def answer_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
        if not pair or not user_is_in_guild_pair(interaction, pair):
            await interaction.response.send_message("Šī poga paredzēta tikai attiecīgā pāra dalībniekiem.", ephemeral=True)
            return
        if not task_is_active(pair):
            await interaction.response.send_message("Šī uzdevuma termiņš ir beidzies. Atveriet pašreizējo uzdevumu ar /task.", ephemeral=True)
            return
        if str(interaction.user.id) in pair.get("answers", {}):
            await interaction.response.send_message("Tava atbilde šodien jau ir saglabāta. Otrā atbilde vēl tiek gaidīta.", ephemeral=True)
            return
        await interaction.response.send_modal(AnswerModal())

    @discord.ui.button(label="Pievienot foto", emoji="📷", style=discord.ButtonStyle.secondary, custom_id="daily_task:add_photo")
    async def add_photo_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
        if not pair or not user_is_in_guild_pair(interaction, pair):
            await interaction.response.send_message(
                "Šī poga paredzēta tikai attiecīgā pāra dalībniekiem.", ephemeral=True
            )
            return
        await interaction.response.send_message(
            "🔒 Lai pievienotu foto, izmanto **/task_proof** un izvēlies failu. "
            "Pierādījums tiek saglabāts privāti un nosūtīts abu partneru DM pēc abu apstiprinājuma "
            "vai termiņa beigās plkst. 09.00. Discord pogas tieši neatver faila izvēlni.",
            ephemeral=True,
        )

    @discord.ui.button(label="Atzīmēt izpildītu", emoji="✅", style=discord.ButtonStyle.success, custom_id="daily_task:confirm")
    async def confirm_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await confirm_task_completion(interaction)

async def deliver_answers_privately(interaction: discord.Interaction, pair: dict, today: str) -> tuple[int, int]:
    """Nosūta katram partnerim otra atbildi DM; veiksmīgas piegādes netiek dublētas."""
    members = [str(member_id) for member_id in pair.get("members", [])]
    answers = pair.get("answers", {})
    if len(members) < 2 or any(member_id not in answers for member_id in members):
        return 0, len(members)

    delivered = pair.setdefault("answer_dm_delivered", {})
    delivered_today = {
        member_id for member_id in members if delivered.get(member_id) == today
    }
    failed = []
    for recipient_id in members:
        if recipient_id in delivered_today:
            continue
        partner_id = next((mid for mid in members if mid != recipient_id), None)
        if partner_id is None:
            failed.append(recipient_id)
            continue
        try:
            recipient = await bot.fetch_user(int(recipient_id))
            await recipient.send(
                f"💌 **Jūsu atbildes — {today}**\n"
                f"**Dienas uzdevums:** {pair.get('task_text', '')}\n\n"
                f"📝 **Tava atbilde:**\n{answers[recipient_id]}\n\n"
                f"💞 **Partnera atbilde:**\n{answers[partner_id]}",
                allowed_mentions=discord.AllowedMentions.none(),
            )
            delivered[recipient_id] = today
            delivered_today.add(recipient_id)
            # Save each successful delivery so a later retry does not duplicate it.
            save_data()
        except (discord.Forbidden, discord.HTTPException, OSError, ValueError) as error:
            print(f"Neizdevās nosūtīt atbildi DM lietotājam {recipient_id}: {error}")
            failed.append(recipient_id)

    if len(delivered_today) == len(members):
        # Keep only a non-sensitive completion marker; do not retain the answer text.
        pair["answers"] = {}
        pair["answers_submitted_date"] = today
        pair["answers_submitted_count"] = 2
        pair["answers_sent_date"] = today
        try:
            save_data()
        except OSError as error:
            print(f"Atbildes nosūtītas DM, bet nevarēja saglabāt pabeigšanas statusu: {error}")
        return len(delivered_today), 0

    try:
        save_data()
    except OSError as error:
        print(f"Neizdevās saglabāt DM piegādes statusu: {error}")
    return len(delivered_today), len(members) - len(delivered_today)


async def submit_answer(interaction: discord.Interaction, answer_text: str):
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair:
        await interaction.response.send_message(
            "Tev vēl nav izveidots pāris.", ephemeral=True
        )
        return
    if not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message(
            "Izmanto šo komandu savā pāra Discord serverī.", ephemeral=True
        )
        return
    today = today_string()
    if not task_is_active(pair):
        await interaction.response.send_message(
            "Vispirms palūdz dienas uzdevumu ar /task.", ephemeral=True
        )
        return

    answers = pair.setdefault("answers", {})
    user_key = str(interaction.user.id)
    submitted_today = pair.get("answers_submitted_date") == today
    if user_key in answers or submitted_today:
        await interaction.response.send_message(
            "Tava atbilde šodien jau ir saņemta. Atbildes netiek publicētas servera kanālos.",
            ephemeral=True,
        )
        return

    answers[user_key] = answer_text
    pair.setdefault("answer_dm_delivered", {}).pop(user_key, None)
    try:
        save_data()
    except OSError as error:
        answers.pop(user_key, None)
        print(f"Neizdevās saglabāt atbildi: {error}")
        await interaction.response.send_message(
            "Neizdevās saglabāt atbildi. Mēģini vēlreiz pēc brīža.",
            ephemeral=True,
        )
        return

    members = [str(member_id) for member_id in pair.get("members", [])]
    submitted_count = sum(1 for member_id in members if member_id in answers)
    completed_now = mark_task_completed(pair, today)
    if completed_now:
        await sync_pair_streak_roles(pair, interaction.guild)
    await notify_pair_task_progress(pair, interaction.guild)
    if submitted_count < 2:
        try:
            save_data()
        except OSError as error:
            print(f"Neizdevās saglabāt uzdevuma pabeigšanas statusu: {error}")
        if completed_now:
            sent_proofs, failed_proofs = await deliver_task_proofs_dm(
                pair, "abi partneri pabeidza uzdevumu ar atbildi vai apstiprinājumu"
            )
            if failed_proofs:
                print(f"Uzdevuma pierādījumu DM piegāde: {sent_proofs} nosūtīti, {failed_proofs} neizdevās.")
        done_count = sum(1 for member_id in members if member_task_done(pair, member_id))
        await interaction.response.send_message(
            f"Atbilde saglabāta privāti. Uzdevumu pabeiguši **{done_count}/2** partneri. "
            "Katram pietiek vai nu ar atbildi, vai ar pogu **Atzīmēt izpildītu**. "
            "Partnera atbilde netiks parādīta, kamēr abi nebūs iesnieguši atbildi.",
            ephemeral=True,
        )
        return

    await interaction.response.defer(ephemeral=True, thinking=True)
    if completed_now:
        sent_proofs, failed_proofs = await deliver_task_proofs_dm(
            pair, "abi partneri pabeidza uzdevumu ar atbildi vai apstiprinājumu"
        )
        if failed_proofs:
            print(f"Uzdevuma pierādījumu DM piegāde: {sent_proofs} nosūtīti, {failed_proofs} neizdevās.")
    delivered_count, pending_count = await deliver_answers_privately(interaction, pair, today)
    if pending_count:
        await interaction.followup.send(
            f"Abas atbildes ir saņemtas. Privāti nosūtītas {delivered_count}/2 partnera atbildes; "
            "otra piegāde vēl nav izdevusies. Pārbaudiet, vai abiem ir atļautas Discord privātās ziņas, "
            "un vēlāk izmantojiet /izvilkt_atbildes, lai mēģinātu vēlreiz. "
            "Atbilde paliek saglabāta līdz piegādei.",
            ephemeral=True,
        )
    else:
        await interaction.followup.send(
            "Abu partneru atbildes nosūtītas katram privātā Discord ziņā. "
            "Atbilžu teksts ir izņemts no aktīvajiem bota datiem; kopīgajā vēsturē tas netiek publicēts. "
            f"🎉 Kopā izpildīti: {pair.get('completed_tasks', 0)}; sērija: {pair.get('streak', 0)} dienas.",
            ephemeral=True,
        )


@bot.tree.command(
    name="izvilkt_atbildes",
    description="Atkārtoti mēģina nosūtīt abu partneru atbildes privātā ziņā",
)
async def izvilkt_atbildes(interaction: discord.Interaction):
    """Šī komanda nekad nepublicē atbilžu tekstu servera kanālos; tā tikai atkārto DM piegādi."""
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair or not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message(
            "Šo komandu var izmantot tikai sava pāra serverī.", ephemeral=True
        )
        return

    today = today_string()
    answers = pair.get("answers", {})
    members = [str(member_id) for member_id in pair.get("members", [])]
    if pair.get("answers_submitted_date") == today and not answers:
        await interaction.response.send_message(
            "Šodienas atbildes jau ir nosūtītas privāti. Tās netiek publicētas servera kanālos.",
            ephemeral=True,
        )
        return
    if len(members) < 2 or any(member_id not in answers for member_id in members):
        await interaction.response.send_message(
            "Vēl nav saņemtas abu partneru atbildes, vai trūkst saglabātas atbildes. "
            "Komanda neko nepublicēs servera kanālos.",
            ephemeral=True,
        )
        return

    await interaction.response.defer(ephemeral=True, thinking=True)
    delivered_count, pending_count = await deliver_answers_privately(interaction, pair, today)
    if pending_count:
        await interaction.followup.send(
            f"Privātā piegāde pabeigta {delivered_count}/2 partneriem. "
            "Atlikušā piegāde neizdevās; pārbaudiet Discord DM iestatījumus un mēģiniet vēlreiz.",
            ephemeral=True,
        )
    else:
        await interaction.followup.send(
            "Partnera atbildes ir nosūtītas privāti. Atbilžu teksts nav publicēts servera kanālā.",
            ephemeral=True,
        )


async def publish_automatic_daily_tasks():
    """Pārbauda ik minūti un izsūta uzdevumus pēc fiksēta grafika — plkst. 09.00."""
    now = datetime.now(LATVIA_TZ)
    today = now.date().isoformat()
    scheduled_today = now.replace(hour=TASK_ISSUE_HOUR, minute=0, second=0, microsecond=0)
    if now < scheduled_today:
        return

    for pair_id, pair in list(data.get("pairs", {}).items()):
        if not pair.get("task_text"):
            # Pirmais uzdevums tiek izveidots ar šodienas fiksēto 09.00 grafiku.
            if not assign_new_task(pair, scheduled_today):
                continue
            try:
                save_data()
            except OSError as error:
                print(f"Neizdevās saglabāt pirmo Daily uzdevumu pārim {pair_id}: {error}")
                continue
        else:
            deadline = task_deadline_at(pair)
            issued = task_issued_at(pair)
            if deadline is None:
                # Vecam uzdevumam bez laika zīmoga saglabājam pašu uzdevumu,
                # bet migrējam to uz nākamo fiksēto izsūtīšanas laiku.
                pair["task_issued_at"] = scheduled_today.isoformat()
                pair["task_deadline_at"] = next_daily_task_time(now).isoformat()
                if pair.get("task_sent_date") and not pair.get("task_sent_at"):
                    pair["task_sent_at"] = now.isoformat()
                deadline = task_deadline_at(pair)
            if deadline is not None and now >= deadline:
                if not pair.get("task_completed", False):
                    sent_proofs, failed_proofs = await deliver_task_proofs_dm(
                        pair, "uzdevuma termiņš beidzās plkst. 09.00"
                    )
                    if failed_proofs:
                        print(
                            f"Termiņa pierādījumu piegāde pārim {pair_id}: "
                            f"{sent_proofs} nosūtīti, {failed_proofs} neizdevās."
                        )
                archive_current_task(pair, expired=not pair.get("task_completed", False))
                if not assign_new_task(pair, scheduled_today):
                    continue
                # Vispirms droši saglabājam vēsturi un jauno uzdevumu.
                # Ja bots avarē vai kanāls nav pieejams, iepriekšējais Daily
                # netiks pazaudēts un jaunais netiks nejauši pārzīmēts.
                try:
                    save_data()
                except OSError as error:
                    print(f"Neizdevās saglabāt Daily vēsturi pārim {pair_id}: {error}")
                    continue
            elif pair.get("task_sent_at"):
                # Uzdevums vēl ir spēkā; pat abu agrīna izpilde nemaina 09.00 grafiku.
                continue

        guild = bot.get_guild(int(pair.get("guild_id", 0)))
        if guild is None:
            continue
        channel = await fetch_guild_channel(guild, pair.get("tasks_channel_id"))
        if channel is None or not hasattr(channel, "send"):
            continue
        if pair.get("task_sent_at"):
            continue

        mode_label = MODE_LABELS.get(pair.get("task_mode", "random"), MODE_LABELS["random"])
        try:
            await channel.send(
                embed=build_daily_task_embed(pair),
                view=AnswerView(),
            )
        except discord.HTTPException as error:
            print(f"Neizdevās nosūtīt automātisko uzdevumu pārim {pair_id}: {error}")
            continue

        pair["task_sent_date"] = today
        pair["task_sent_at"] = now.isoformat()
        pair["task_issued_at"] = scheduled_today.isoformat()
        pair["task_deadline_at"] = (scheduled_today + timedelta(days=1)).isoformat()
        try:
            save_data()
        except OSError as error:
            print(f"Uzdevums nosūtīts, bet piegādes statuss netika saglabāts pārim {pair_id}: {error}")


@tasks.loop(minutes=1)
async def daily_task_scheduler():
    await publish_automatic_daily_tasks()


@daily_task_scheduler.before_loop
async def before_daily_task_scheduler():
    await bot.wait_until_ready()


async def post_welcome_panel(guild: discord.Guild):
    embed = discord.Embed(
        title="💞 Izveidojiet savu pāri",
        description=(
            "**Mazie ikdienas soļi veido stiprākas attiecības! ❤️**\n\n"
            "Vēlaties labāk iepazīt viens otru, vairāk sarunāties un kopā radīt skaistas atmiņas? "
            "Bots palīdzēs to darīt katru dienu — arī tad, ja esat tālu viens no otra.\n\n"
            "**💗 Kā sākt?**\n"
            "1. Nospiediet **💞 Atvērt pāra paneli**.\n"
            "2. Ja jums vēl nav pāra, izvēlieties **Izveidot pāri**.\n"
            "3. Izvēlieties partneri un sagaidiet uzaicinājuma apstiprinājumu.\n"
            "4. Bots izveidos jūsu pārim privātu vietu.\n"
            "5. Ja jums jau ir pāris, panelī redzēsiet statistiku un atvienošanas iespēju.\n\n"
            "**🔐 Jūsu privātā vieta**\n"
            "💌 Ikdienas uzdevumi jums abiem.\n"
            "✍️ Atbildiet privāti; partnera atbilde tiks nosūtīta DM pēc abu atbilžu iesniegšanas.\n"
            "📚 Saglabājiet kopīgo uzdevumu vēsturi.\n"
            "❤️ Atklājiet viens otra domas un veidojiet ciešāku saikni.\n\n"
            "**Svarīgi:** katram lietotājam vienā serverī var būt tikai viens aktīvs pāris. "
            "Uzaicinājums jāapstiprina abiem partneriem.\n\n"
            "*Viens uzdevums dienā. Divi cilvēki. Vairāk tuvības.* 💞"
        ),
        color=discord.Color.from_rgb(190, 70, 120),
    )
    candidates = []
    if guild.system_channel is not None:
        candidates.append(guild.system_channel)
    candidates.extend(
        channel for channel in guild.text_channels if channel not in candidates
    )
    for channel in candidates:
        permissions = channel.permissions_for(guild.me)
        if permissions.view_channel and permissions.send_messages and permissions.embed_links:
            try:
                await channel.send(
                    embed=embed,
                    view=PairManagementView(),
                    allowed_mentions=discord.AllowedMentions.none(),
                )
                return
            except discord.HTTPException:
                continue


@bot.event
async def on_guild_join(guild: discord.Guild):
    await post_welcome_panel(guild)


async def sync_existing_task_progress_notifications():
    """Pēc atjauninājuma paziņo par šodienas uzdevumiem, kas jau ir izpildīti."""
    for pair_id, pair in list(data.get("pairs", {}).items()):
        if not pair.get("task_text") or not task_is_active(pair):
            continue
        members = [str(uid) for uid in pair.get("members", [])]
        if not members:
            continue
        if pair.get("task_completed") or any(
            member_task_done(pair, member_id) for member_id in members
        ):
            guild = bot.get_guild(int(pair.get("guild_id", 0)))
            if guild is None:
                continue
            await notify_pair_task_progress(pair, guild, catch_up=True)


@bot.event
async def on_ready():
    if not daily_task_scheduler.is_running():
        daily_task_scheduler.start()
    # Idempotenta lomu sinhronizācija: piešķir bāzes lomu un atjauno
    # visas pašreizējā streak nopelnītās lomas arī jau esošajiem pāriem.
    for existing_pair in list(data.get("pairs", {}).values()):
        guild = bot.get_guild(int(existing_pair.get("guild_id", 0)))
        if guild is not None:
            await sync_pair_streak_roles(existing_pair, guild)
    await sync_existing_task_progress_notifications()
    print(f"Bot: {bot.user} ir tiešsaistē")


async def send_pair_invite(interaction: discord.Interaction, partner: discord.Member):
    if interaction.guild is None:
        await interaction.response.send_message(
            "Šo darbību var izmantot tikai Discord serverī.", ephemeral=True
        )
        return
    if partner.bot or partner.id == interaction.user.id:
        await interaction.response.send_message(
            "Izvēlies citu cilvēku, nevis botu vai sevi.", ephemeral=True
        )
        return
    if (
        get_pair_for_user(interaction.user.id, interaction.guild_id)[0]
        or get_pair_for_user(partner.id, interaction.guild_id)[0]
    ):
        await interaction.response.send_message(
            "Viens no jums šajā serverī jau ir savienots pārī. Vispirms izmantojiet /unpair.",
            ephemeral=True,
        )
        return
    await interaction.response.send_message(
        f"{partner.mention}, {interaction.user.mention} aicina tevi izveidot pāra telpu. ❤️",
        view=PairInvite(interaction.user, partner),
        allowed_mentions=discord.AllowedMentions(users=True),
    )


@bot.tree.command(
    name="pair_invite",
    description="Uzaicini partneri izveidot privātu pāra telpu",
)
@app_commands.describe(partner="Cilvēks, kuru vēlies uzaicināt")
async def pair_invite(interaction: discord.Interaction, partner: discord.Member):
    await send_pair_invite(interaction, partner)


@bot.tree.command(
    name="izveidot-pari",
    description="Izveido pāri un uzaicini partneri",
)
async def izveidot_pari(interaction: discord.Interaction):
    if interaction.guild is None:
        await interaction.response.send_message(
            "Šo komandu var izmantot tikai Discord serverī.", ephemeral=True
        )
        return
    if get_pair_for_user(interaction.user.id, interaction.guild_id)[0]:
        await interaction.response.send_message(
            "Tev šajā serverī jau ir aktīvs pāris. Izmanto /unpair, lai to noņemtu.",
            ephemeral=True,
        )
        return
    await interaction.response.send_message(
        "Izvēlies Discord servera dalībnieku, kuru uzaicināt pārī:",
        view=PartnerSelectView(),
        ephemeral=True,
    )


@bot.tree.command(
    name="task",
    description="Parāda pašreizējo pāra uzdevumu vai izsniedz pirmo",
)
async def task(interaction: discord.Interaction):
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair:
        await interaction.response.send_message(
            "Vispirms izveido pāri ar /pair_invite.", ephemeral=True
        )
        return
    if not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message(
            "Izmanto šo komandu savā pāra Discord serverī.", ephemeral=True
        )
        return
    now = datetime.now(LATVIA_TZ)
    active = task_is_active(pair, now)
    if active and task_issued_at(pair) is None:
        # Esošais uzdevums paliek spēkā; sākam tā termiņa uzskaiti no migrācijas.
        pair["task_issued_at"] = now.isoformat()
        pair["task_deadline_at"] = (now + timedelta(hours=TASK_DEADLINE_HOURS)).isoformat()
        if pair.get("task_sent_date"):
            pair["task_sent_at"] = now.isoformat()
        try:
            save_data()
        except OSError as error:
            print(f"Neizdevās saglabāt esošā uzdevuma termiņu: {error}")

    if not active:
        if pair.get("task_text"):
            if not pair.get("task_completed", False):
                sent_proofs, failed_proofs = await deliver_task_proofs_dm(
                    pair, "uzdevuma termiņš beidzās plkst. 09.00"
                )
                if failed_proofs:
                    print(
                        f"/task termiņa pierādījumu piegāde: "
                        f"{sent_proofs} nosūtīti, {failed_proofs} neizdevās."
                    )
            archive_current_task(pair, expired=not pair.get("task_completed", False))
        if not assign_new_task(pair, now):
            await interaction.response.send_message(
                "Pašlaik nav pieejams neviens uzdevums.", ephemeral=True
            )
            return
        try:
            save_data()
        except OSError as error:
            print(f"Neizdevās saglabāt jauno uzdevumu: {error}")
            await interaction.response.send_message(
                "Neizdevās saglabāt uzdevumu. Esošie dati nav dzēsti; mēģini vēlreiz.",
                ephemeral=True,
            )
            return

    channel = await fetch_guild_channel(
        interaction.guild, pair.get("tasks_channel_id")
    )
    if channel is None or not hasattr(channel, "send"):
        await interaction.response.send_message(
            "Uzdevumu kanāls nav atrasts. Pārbaudi bota kanālu atļaujas.",
            ephemeral=True,
        )
        return

    # /task nedrīkst izsniegt jaunu uzdevumu pirms nākamās fiksētās plkst. 09.00 robežas.
    if pair.get("task_sent_at") or pair.get("task_sent_date"):
        await interaction.response.send_message(
            f"Pašreizējais uzdevums vēl ir spēkā.\n\n"
            f"**{pair.get('task_text', '')}**\n"
            f"{task_deadline_text(pair)}\n"
            f"Atlikušais laiks: **{task_time_left(pair, now)}**. "
            "Nākamais uzdevums tiks izsūtīts pēc fiksētā grafika — plkst. 09.00.",
            ephemeral=True,
        )
        return

    mode_label = MODE_LABELS.get(pair.get("task_mode", "random"), MODE_LABELS["random"])
    try:
        await channel.send(
            embed=build_daily_task_embed(pair),
            view=AnswerView(),
        )
    except discord.HTTPException as error:
        print(f"Neizdevās publicēt manuālo uzdevumu: {error}")
        await interaction.response.send_message(
            "Uzdevumu neizdevās nosūtīt. Mēģini vēlreiz pēc brīža.",
            ephemeral=True,
        )
        return

    pair["task_sent_date"] = now.date().isoformat()
    pair["task_sent_at"] = now.isoformat()
    try:
        save_data()
    except OSError as error:
        print(f"Uzdevums nosūtīts, bet piegādes statuss netika saglabāts: {error}")
    await interaction.response.send_message(
        "Uzdevums publicēts pāra privātajā kanālā. Atbildes pieņem līdz nākamajai plkst. 09.00 pēc Latvijas laika.", ephemeral=True
    )



@bot.tree.command(
    name="premium",
    description="Parāda Premium statusu un iespējas",
)
async def premium(interaction: discord.Interaction):
    is_owner = await bot.is_owner(interaction.user)
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    has_access = await interaction_has_premium(interaction, pair)
    embed = discord.Embed(
        title="💎 Pāru Uzdevumi Premium",
        description=(
            "**0,99 € / mēnesī** — plānotā abonementa cena.\n\n"
            "Premium paredzēts nejaušajiem uzdevumiem jebkurā laikā, papildu kategorijām "
            "un īpašiem pāru izaicinājumiem."
        ),
        color=discord.Color.from_rgb(232, 67, 147),
    )
    if is_owner:
        embed.add_field(name="👑 Tavs statuss", value="UNLIMITED — īpašnieka piekļuve bez maksas.", inline=False)
    elif has_access:
        embed.add_field(name="💎 Tavs statuss", value="Premium piekļuve ir aktīva.", inline=False)
    else:
        embed.add_field(name="Tavs statuss", value=premium_status_text(interaction.user.id), inline=False)
    if pair:
        pair_expiry = parse_task_timestamp(pair.get("streak_premium_until"))
        if pair_expiry and pair_expiry > datetime.now(LATVIA_TZ):
            embed.add_field(
                name="🔥 Pāra streak balva",
                value=f"Abi partneri saņem Premium līdz <t:{int(pair_expiry.timestamp())}:F>.",
                inline=False,
            )
    embed.add_field(
        name="🎁 Dāvināšana",
        value="Premium dāvanas būs pieejamas pēc maksājumu sistēmas pieslēgšanas.",
        inline=False,
    )
    embed.set_footer(text="Streak balvas ir kopīgas abiem pāra dalībniekiem.")
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(
    name="18plus",
    description="Apstiprini vai atsauc piekrišanu 18+ uzdevumiem",
)
@app_commands.describe(darbiba="Izvēlies, vai apstiprināt vai atsaukt piekrišanu")
@app_commands.choices(darbiba=[
    app_commands.Choice(name="Piekrist — pašapliecinu, ka esmu 18+", value="piekrist"),
    app_commands.Choice(name="Atsaukt piekrišanu", value="atsaukt"),
])
async def adult_consent(interaction: discord.Interaction, darbiba: str):
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair or not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message(
            "Šo komandu vari izmantot tikai sava pāra Discord serverī.",
            ephemeral=True,
        )
        return

    now = datetime.now(LATVIA_TZ)
    user_key = str(interaction.user.id)
    consents = pair.setdefault("adult_consent", {})

    if darbiba == "piekrist":
        consents[user_key] = {
            "adult_confirmed": True,
            "consented": True,
            "updated_at": now.isoformat(),
        }
        try:
            save_data()
        except OSError as error:
            print(f"Neizdevās saglabāt 18+ piekrišanu: {error}")
            await interaction.response.send_message(
                "Piekrišanu neizdevās saglabāt. Mēģini vēlreiz.",
                ephemeral=True,
            )
            return

        if pair_has_adult_consent(pair):
            await interaction.response.send_message(
                "🔞 Abi partneri ir atsevišķi pašapliecinājuši, ka ir vismaz 18 gadus veci, un piekrituši 18+ uzdevumiem. Vecums netiek neatkarīgi pārbaudīts. "
                "Tie var tikt atlasīti turpmākajos uzdevumos. Jebkurš no jums jebkurā brīdī var atsaukt piekrišanu.",
                ephemeral=True,
            )
        else:
            await interaction.response.send_message(
                "Tavs pašapliecinājums ir saglabāts. Vecums netiek neatkarīgi pārbaudīts. 18+ uzdevumi paliek izslēgti, līdz partneris pats "
                "izpilda /18plus un apstiprina savu pilngadību un piekrišanu.",
                ephemeral=True,
            )
        return

    consents[user_key] = {
        "adult_confirmed": False,
        "consented": False,
        "updated_at": now.isoformat(),
    }

    cancelled_current_task = False
    old_task_text = pair.get("task_text", "")
    if pair.get("task_category") == "18+" and not pair_has_adult_consent(pair):
        old_issued = task_issued_at(pair)
        old_deadline = task_deadline_at(pair)

        # Pēc piekrišanas atsaukšanas dzēšam šī 18+ uzdevuma privātos pierādījumus.
        proof_dir = (DATA_FILE.parent / "private_proofs").resolve()
        for proof in pair.get("task_proofs", {}).values():
            if isinstance(proof, dict) and proof.get("file_path"):
                try:
                    proof_path = Path(proof["file_path"]).resolve()
                    if proof_path.parent == proof_dir:
                        proof_path.unlink(missing_ok=True)
                except OSError as error:
                    print(f"Neizdevās dzēst atceltā 18+ uzdevuma privāto pierādījumu: {error}")
        pair["task_proofs"] = {}
        pair["task_proofs_delivery"] = {}

        archive_current_task(pair, expired=False)
        if pair.get("history"):
            pair["history"][-1]["cancelled_by_adult_consent"] = True
        cancelled_current_task = assign_new_task(pair, old_issued or now)
        if cancelled_current_task and old_deadline is not None:
            pair["task_deadline_at"] = old_deadline.isoformat()

    try:
        save_data()
    except OSError as error:
        print(f"Neizdevās saglabāt 18+ piekrišanas atsaukšanu: {error}")
        await interaction.response.send_message(
            "Piekrišanas atsaukšanu neizdevās saglabāt. Mēģini vēlreiz.",
            ephemeral=True,
        )
        return

    if cancelled_current_task:
        channel = await fetch_guild_channel(
            interaction.guild,
            pair.get("tasks_channel_id"),
        )
        if channel is not None and hasattr(channel, "send"):
            redacted = await redact_cancelled_adult_task_message(channel, old_task_text)
            if not redacted:
                try:
                    await channel.send(
                        "🔒 Iepriekšējais 18+ uzdevums ir atcelts, jo viens no partneriem atsauca piekrišanu. "
                        "Tas nav jāizpilda. Zemāk ir parasts uzdevums.",
                        allowed_mentions=discord.AllowedMentions.none(),
                    )
                except discord.HTTPException as error:
                    print(f"Neizdevās publicēt 18+ uzdevuma atcelšanas paziņojumu: {error}")
            try:
                await channel.send(
                    embed=build_daily_task_embed(pair),
                    view=AnswerView(),
                    allowed_mentions=discord.AllowedMentions.none(),
                )
                pair["task_sent_date"] = today_string()
                pair["task_sent_at"] = now.isoformat()
                save_data()
            except (discord.HTTPException, OSError) as error:
                print(f"Neizdevās publicēt aizvietojošo uzdevumu pēc 18+ piekrišanas atsaukšanas: {error}")

    await interaction.response.send_message(
        "Piekrišana 18+ uzdevumiem ir atsaukta. Turpmāk tie netiks atlasīti, kamēr abi partneri "
        "no jauna atsevišķi neapstiprinās pilngadību un piekrišanu."
        + (
            " Pašreizējais 18+ uzdevums ir atcelts un aizstāts ar parastu uzdevumu."
            if cancelled_current_task else ""
        ),
        ephemeral=True,
    )


@bot.tree.command(
    name="random_quest",
    description="Pieprasi papildu nejaušu pāra uzdevumu (Premium)",
)
@app_commands.describe(kategorija="Izvēles uzdevumu kategorija")
@app_commands.choices(kategorija=[
    app_commands.Choice(name="Nejauša kategorija", value="Nejauši"),
    app_commands.Choice(name="Romantika", value="Romantika"),
    app_commands.Choice(name="Iepazīšanās", value="Iepazīšanās"),
    app_commands.Choice(name="Humors", value="Humors"),
    app_commands.Choice(name="Izaicinājums", value="Izaicinājums"),
    app_commands.Choice(name="Komunikācija", value="Komunikācija"),
    app_commands.Choice(name="Kopīga nākotne", value="Kopīga nākotne"),
    app_commands.Choice(name="Atmiņas", value="Atmiņas"),
    app_commands.Choice(name="Ikdiena", value="Ikdiena"),
    app_commands.Choice(name="Spēle", value="Spēle"),
    app_commands.Choice(name="Tuvība", value="Tuvība"),
    app_commands.Choice(name="18+", value="18+"),
])
async def random_quest(
    interaction: discord.Interaction,
    kategorija: str = "",
):
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair or not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message(
            "Šo komandu vari izmantot tikai sava pāra Discord serverī.",
            ephemeral=True,
        )
        return
    if not await interaction_has_premium(interaction, pair):
        await interaction.response.send_message(
            "🎲 Nejaušie uzdevumi ir Premium funkcija. Izmanto /premium, lai apskatītu piekļuves iespējas.",
            ephemeral=True,
        )
        return

    mode = pair.get("task_mode", "random")
    adult_enabled = pair_has_adult_consent(pair)
    if kategorija == "18+" and not adult_enabled:
        await interaction.response.send_message(
            "🔒 18+ uzdevumi ir bloķēti. Abiem partneriem atsevišķi jāapstiprina pilngadība un piekrišana ar /18plus.",
            ephemeral=True,
        )
        return
    groups = [TASKS[mode]] if mode in TASKS else list(TASKS.values())
    available = [
        (category, task_text)
        for group in groups
        for category, task_text in group
        if (kategorija == "Nejauši" or not kategorija or category == kategorija)
        and (category != "18+" or adult_enabled)
    ]
    if not available:
        await interaction.response.send_message(
            "Šajā režīmā izvēlētajai kategorijai pašlaik nav uzdevumu.",
            ephemeral=True,
        )
        return

    category, task_text = random.choice(available)
    embed = discord.Embed(
        title="🎲 PREMIUM — NEJAUŠAIS UZDEVUMS",
        description=(
            f"{task_text}\n\n"
            "Šis ir papildu uzdevums — tas neaizstāj jūsu ikdienas uzdevumu "
            "un nemaina plkst. 09.00 izsūtīšanas grafiku."
        ),
        color=discord.Color.from_rgb(232, 67, 147),
    )
    if category == "18+":
        embed.description += (
            "\n\n🔞 **18+ uzdevums** — tas ir brīvprātīgs. Jebkurš partneris var atteikties "
            "vai apstāties; neveidojiet un nepārsūtiet personiskus ierakstus bez atsevišķas skaidras piekrišanas."
        )
    embed.add_field(name="🏷️ Kategorija", value=category, inline=True)
    embed.add_field(name="🎯 Režīms", value=MODE_LABELS.get(mode, MODE_LABELS["random"]), inline=True)
    embed.set_footer(text="Pāru Uzdevumi Premium")
    channel = await fetch_guild_channel(interaction.guild, pair.get("tasks_channel_id"))
    if channel is None or not hasattr(channel, "send"):
        await interaction.response.send_message(
            "Nevaru atrast jūsu privāto pāra uzdevumu kanālu.",
            ephemeral=True,
        )
        return
    try:
        await channel.send(embed=embed, allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException as error:
        print(f"Neizdevās publicēt Premium nejaušo uzdevumu: {error}")
        await interaction.response.send_message(
            "Uzdevumu neizdevās publicēt. Mēģini vēlreiz.",
            ephemeral=True,
        )
        return
    await interaction.response.send_message(
        "🎲 Nejaušais Premium uzdevums publicēts jūsu privātajā pāra kanālā.",
        ephemeral=True,
    )


@bot.tree.command(
    name="premium_grant",
    description="Piešķir Premium testa piekļuvi lietotājam (tikai bota īpašniekam)",
)
@app_commands.describe(lietotajs="Lietotājs, kuram piešķirt testa Premium", dienas="Piekļuves ilgums dienās")
async def premium_grant(
    interaction: discord.Interaction,
    lietotajs: discord.User,
    dienas: app_commands.Range[int, 1, 3650] = 30,
):
    if not await bot.is_owner(interaction.user):
        await interaction.response.send_message(
            "Šī testa komanda pieejama tikai bota īpašniekam.",
            ephemeral=True,
        )
        return
    now = datetime.now(LATVIA_TZ)
    key = str(lietotajs.id)
    previous = data.get("premium_users", {}).get(key, {})
    previous_expiry = parse_task_timestamp(previous.get("expires_at")) if isinstance(previous, dict) else None
    base = previous_expiry if previous_expiry and previous_expiry > now else now
    expiry = base + timedelta(days=int(dienas))
    data.setdefault("premium_users", {})[key] = {
        "expires_at": expiry.isoformat(),
        "source": "owner_test_grant",
        "granted_by": str(interaction.user.id),
    }
    try:
        save_data()
    except OSError as error:
        print(f"Neizdevās saglabāt Premium testa piekļuvi: {error}")
        await interaction.response.send_message(
            "Premium testa piekļuvi neizdevās saglabāt.",
            ephemeral=True,
        )
        return
    await interaction.response.send_message(
        f"Piešķirta testa Premium piekļuve lietotājam {lietotajs.mention} līdz <t:{int(expiry.timestamp())}:F>.",
        ephemeral=True,
        allowed_mentions=discord.AllowedMentions.none(),
    )




# Pāru spēles — pirmais posms: "Ko tu izvēlētos?"
CHOICE_QUESTIONS = [
    ("Nedēļu bez telefona 📵", "Nedēļu bez televizora 📺"),
    ("Romantisks ceļojums 🌅", "Traks piedzīvojums 🏕️"),
    ("Vakars mājās 🏡", "Spontāns izbrauciens 🚗"),
    ("Vienmēr zināt patiesību 💬", "Vienmēr spēt lasīt domas 🧠"),
    ("Dzīvot pie jūras 🌊", "Dzīvot kalnos 🏔️"),
    ("Kopā gatavot vakariņas 🍝", "Kopā pasūtīt ēdienu 🍕"),
    ("Saņemt pārsteigumu 🎁", "Pašam izvēlēties dāvanu 🛍️"),
    ("Atgriezties pirmajā randiņā ❤️", "Ieraudzīt sevi pēc 20 gadiem 🔮"),
    ("Dejot lietū 🌧️", "Skatīties zvaigznēs ✨"),
    ("Vienu garu atvaļinājumu 🏖️", "Vairākas īsas brīvdienas 🧳"),
    ("Vienmēr izvēlēties filmu 🎬", "Vienmēr izvēlēties mūziku 🎵"),
    ("Lasīt partnera domas uz dienu 🤔", "Ļaut partnerim lasīt tavējās uz dienu 😅"),

    ("Dzīvot pilsētā 🏙️", "Dzīvot laukos 🌳"),
    ("Būt piecām minūtēm agrāk ⏰", "Ierasties tieši laikā 🎯"),
    ("Spēt lidot 🪽", "Spēt teleportēties ✨"),
    ("Nedēļu ēst tikai saldu 🍰", "Nedēļu ēst tikai sāļu 🍟"),
    ("Ceļot pagātnē 🕰️", "Ceļot nākotnē 🚀"),
    ("Mājās turēt suni 🐶", "Mājās turēt kaķi 🐱"),
    ("Liela māja ārpus pilsētas 🏡", "Mazs dzīvoklis centrā 🌆"),
    ("Katru dienu redzēt saullēktu 🌅", "Katru dienu sagaidīt saulrietu 🌇"),
    ("Vienmēr izvēlēties piedzīvojumu 🎢", "Vienmēr izvēlēties komfortu 🛋️"),
    ("Atcerēties katru sapni 💭", "Nekad neatcerēties sliktus sapņus 🌙"),
    ("Gadu bez sociālajiem tīkliem 📵", "Gadu bez seriāliem 📺"),
    ("Būt ļoti slavenam ⭐", "Būt pilnīgi anonīmam 🕶️"),
    ("Miljons šodien 💶", "10 miljoni pēc desmit gadiem 💰"),
    ("Vienmēr klausīties mīļāko dziesmu 🎧", "Katru dienu atklāt jaunu mūziku 🎶"),
    ("Dzīvot bez kafijas ☕", "Dzīvot bez šokolādes 🍫"),
    ("Kruīzs pa okeānu 🚢", "Ceļojums ar kemperi 🚐"),
    ("Runāt ar dzīvniekiem 🐾", "Runāt visās valodās 🌍"),
    ("Vienmēr būt labā noskaņojumā 😁", "Vienmēr būt pilnīgi mierīgam 😌"),
    ("Brīvdienas pie ezera 🛶", "Brīvdienas meža namiņā 🌲"),
    ("Dāvana bez iemesla 🎁", "Ar roku rakstīta vēstule 💌"),
    ("Kopā skatīties šausmu filmu 👻", "Kopā skatīties romantisku komēdiju 💞"),
    ("Plānot katru ceļojuma detaļu 🗺️", "Doties ceļā bez plāna 🎒"),
    ("Vienmēr gatavot mājās 🍳", "Vienmēr izmēģināt jaunu restorānu 🍽️"),
    ("Būt izcilam dejotājam 💃", "Būt izcilam dziedātājam 🎤"),
    ("Mēnesi bez interneta 🌐", "Mēnesi bez auto 🚗"),
    ("100 mazas dāvanas 🎀", "Viens liels pārsteigums 💎"),
    ("Nakts zem zvaigznēm ✨", "Nakts greznā viesnīcā 🏨"),
    ("Vienmēr zināt partnera domas 🤔", "Vienmēr zināt partnera sajūtas ❤️"),
    ("Kopā apgūt valodu 📚", "Kopā apgūt sporta veidu 🏸"),
    ("Pašam izvēlēties visus randiņus ❤️", "Ļaut partnerim izvēlēties visus randiņus 😉"),
    ("Dzīvot siltā valstī ☀️", "Izbaudīt četrus gadalaikus 🍂"),
    ("Vienmēr saņemt godīgu padomu 💬", "Vienmēr saņemt atbalstu bez padoma 🤗"),
    ("Atgriezties bērnībā uz dienu 🧸", "Piedzīvot dienu pēc 30 gadiem 🔮"),
    ("Uzvarēt visās galda spēlēs 🎲", "Vienmēr uzminēt partnera izvēli 🧠"),
    ("Kopā būvēt māju 🧱", "Kopā apceļot pasauli 🌍"),
    ("Nedēļu dzīvot teltī 🏕️", "Nedēļu pieczvaigžņu viesnīcā 🏩"),
    ("Spontāns randiņš 🎉", "Rūpīgi izplānots randiņš 🗓️"),
    ("Brokastis gultā 🥐", "Vakariņas sveču gaismā 🕯️"),
    ("Kopā apmeklēt koncertu 🎸", "Kopā apmeklēt sporta spēli 🏟️"),
    ("Izvēlēties filmu 🎬", "Izvēlēties uzkodas 🍿"),
    ("Apstādināt laiku uz stundu ⏸️", "Pagarināt katru dienu par stundu ⌛"),
    ("Samainīties lomām ar partneri 🔄", "Redzēt pasauli partnera acīm 👀"),
    ("Māja ar baseinu 🏊", "Māja ar lielu dārzu 🌷"),
    ("Pārsteiguma skūpsts 😘", "Negaidīts apskāviens 🤗"),
    ("Kopā gatavot sarežģītu maltīti 👨‍🍳", "Kopā pasūtīt visu, ko kārojas 🍔"),
    ("Atcerēties jubilejas 📅", "Atcerēties katru kopīgo joku 😂"),
    ("Romantisks randiņš Parīzē 🗼", "Piedzīvojums Islandē 🧊"),
    ("Gadu bez strīdiem 🤝", "Gadu bez pārpratumiem 💬"),
    ("Katru vakaru runāt stundu 🌙", "Katru rītu kopā dzert kafiju ☕"),
    ("Visu darīt kopā 🫶", "Daudz atsevišķu hobiju 🎨"),
    ("Komplimenti par izskatu 😍", "Komplimenti par raksturu 💗"),
    ("Vakars bez ekrāniem 🕯️", "Vakars ar videospēlēm 🎮"),
    ("Kopā apgūt tango 💃", "Kopā apgūt salsu 🕺"),
    ("Vienmēr izvēlēties jūru 🌊", "Vienmēr izvēlēties kalnus 🏔️"),
    ("Būt ļoti pacietīgam 🧘", "Būt ļoti drosmīgam 🦁"),
    ("Katru mēnesi jauns ceļojums ✈️", "Katru mēnesi jauns hobijs 🧩"),
    ("Ziņa “Es tevi mīlu” ❤️", "Ziņa “Es jau nāku mājās” 🏠"),
    ("Noskatīties seriālu vienā nedēļas nogalē 📺", "Skatīties vienu sēriju katru vakaru 🍿"),
    ("Vienmēr dalīties ar desertu 🍨", "Katram savs deserts 🍰"),
    ("Dzīvot bez ziemas ❄️", "Dzīvot bez vasaras ☀️"),
    ("Būt izcilam pavāram 🍲", "Būt izcilam fotogrāfam 📸"),
    ("Katru dienu mazs uzmanības apliecinājums 🌹", "Reizi mēnesī liels romantisks pārsteigums 💝"),
    ("Vienmēr zināt pareizo atbildi 🧠", "Vienmēr uzdot pareizo jautājumu ❓"),
    ("Kopā doties pārgājienā 🥾", "Kopā braukt ar velosipēdiem 🚴"),
    ("Runāt dziesmu tekstos 🎵", "Sazināties tikai ar emocijzīmēm 😄"),
    ("Atvērt kopīgu kafejnīcu ☕", "Veidot kopīgu ceļojumu blogu ✍️"),
    ("Vienmēr pirmajam samierināties 🤍", "Vienmēr pirmajam pateikt “piedod” 🫂"),
    ("Sapņu mājas interjers 🛋️", "Sapņu dārzs 🌻"),
    ("Katru gadu atgriezties īpašā vietā 📍", "Katru gadu atklāt jaunu vietu 🧭"),
    ("Ideāla diena bez plāniem 🌤️", "Ideāla diena ar pilnu programmu 🎯"),
    ("Spēt uzreiz aizmigt 😴", "Vienmēr pamosties mundram 🌞"),
    ("Vienmēr uzvarēt strīdos 🏆", "Vienmēr atrast kompromisu 🤝"),
    ("Kopā mācīties fotografēt 📷", "Kopā mācīties gatavot 🍜"),
    ("Mīļa ziņa darba dienas vidū 💌", "Apskāviens uzreiz pēc darba 🫂"),
    ("Nedēļa bez pienākumiem 🏖️", "Nedēļa ar neierobežotu budžetu 💳"),
    ("Dzīvot blakus labākajiem draugiem 🏘️", "Dzīvot pilnīgā privātumā 🌲"),
    ("Piedzīvojumu filma 🎬", "Dokumentālā filma 🎥"),
    ("Eksperts visos sporta veidos 🏅", "Eksperts visos mūzikas žanros 🎼"),
    ("Katru dienu saņemt ziedu 🌷", "Katru dienu saņemt balss ziņu 🎙️"),
    ("Atrakciju parks 🎡", "Mierīga spa diena 🧖"),
    ("Vienmēr pirmajam pamosties 🌅", "Vienmēr pēdējam iet gulēt 🌙"),
    ("Piedzīvot otru pirmo skūpstu 💋", "Piedzīvot vēl vienu pirmo randiņu 🥰"),
    ("Vienmēr zināt, kur ir atslēgas 🔑", "Nekad nezaudēt telefonu 📱"),
    ("Gadu pie okeāna 🏝️", "Gadu lielā Eiropas pilsētā 🏛️"),
    ("Kopā uzrakstīt dziesmu 🎼", "Kopā uzņemt īsfilmu 🎞️"),
    ("Partneris izvēlas tavu apģērbu 👕", "Vienmēr pats izvēlēties apģērbu 👗"),
    ("Sarunas līdz rītam 🌌", "Klusums, baudot otra klātbūtni 🕯️"),
    ("Kopā izveidot 100 vēlmju sarakstu 📝", "Kopā īstenot vienu lielu sapni 🚀"),
]

def choice_game_embed(pair):
    game = pair.setdefault("games", {}).setdefault("choice", {})
    question = game.get("question")
    if not question:
        question = random.choice(CHOICE_QUESTIONS)
        game["question"] = list(question)
        game["choices"] = {}
    choices = game.setdefault("choices", {})
    members = [str(uid) for uid in pair.get("members", [])]
    submitted = len([uid for uid in members if uid in choices])
    embed = discord.Embed(
        title="🤔 Ko tu izvēlētos?",
        description=f"**A:** {question[0]}\n**B:** {question[1]}\n\n"
                    f"Atbildiet abi, izvēloties vienu variantu. Atbildes atklāsies tikai pēc abu izvēles.\n"
                    f"**Atbildējuši:** {submitted}/2",
        color=discord.Color.from_rgb(93, 120, 220),
    )
    if len(members) == 2 and all(uid in choices for uid in members):
        first, second = choices[members[0]], choices[members[1]]
        matched = first == second
        game["last_result"] = "match" if matched else "different"
        embed.add_field(
            name="🔓 Atbildes atklātas",
            value=(
                f"**<@{members[0]}>:** {'A' if first == 'A' else 'B'}\n"
                f"**<@{members[1]}>:** {'A' if second == 'A' else 'B'}\n\n"
                + ("❤️ Jūs izvēlējāties vienādi! Pāris saņem 1 punktu." if matched
                   else "😄 Šoreiz izvēles atšķīrās — pārrunājiet, kāpēc!")
            ),
            inline=False,
        )
    rounds = int(game.get("rounds", 0))
    matches = int(game.get("matches", 0))
    embed.set_footer(text=f"Kopā izspēlētas kārtas: {rounds} • Vienādas izvēles: {matches}")
    return embed


class CoupleChoiceGameView(discord.ui.View):
    """Persistent game buttons; remain usable after restarts."""

    def __init__(self, pair_id):
        super().__init__(timeout=None)
        self.pair_id = str(pair_id)
        for child in self.children:
            if isinstance(child, discord.ui.Button):
                if child.label == "Izvēlos A":
                    child.custom_id = f"couple_choice:{self.pair_id}:a"
                elif child.label == "Izvēlos B":
                    child.custom_id = f"couple_choice:{self.pair_id}:b"
                elif child.label == "Nākamais jautājums":
                    child.custom_id = f"couple_choice:{self.pair_id}:next"

    async def _get_pair(self, interaction):
        pair_id, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
        if (
            pair is None
            or str(pair_id) != self.pair_id
            or not user_is_in_guild_pair(interaction, pair)
            or interaction.channel_id != int(pair.get("tasks_channel_id", 0))
        ):
            await interaction.followup.send(
                "Šo spēli var izmantot tikai sava pāra privātajā uzdevumu kanālā.",
                ephemeral=True,
            )
            return None
        return pair

    async def _choose(self, interaction, option):
        # Acknowledge the component interaction immediately; Discord otherwise expires it in ~3 seconds.
        await interaction.response.defer(thinking=False)
        pair = await self._get_pair(interaction)
        if pair is None:
            return
        game = pair.setdefault("games", {}).setdefault("choice", {})
        choices = game.setdefault("choices", {})
        user_key = str(interaction.user.id)
        members = [str(uid) for uid in pair.get("members", [])]
        if len(members) != 2 or user_key not in members:
            await interaction.followup.send(
                "Neizdevās pārbaudīt pāra dalībniekus.", ephemeral=True
            )
            return
        if len(choices) == 2 and all(uid in choices for uid in members):
            await interaction.followup.send(
                "Šī kārta jau ir noslēgusies. Nospiediet “Nākamais jautājums”.",
                ephemeral=True,
            )
            return

        choices[user_key] = option
        completed = all(uid in choices for uid in members)
        if completed and not game.get("round_counted"):
            game["rounds"] = int(game.get("rounds", 0)) + 1
            if choices[members[0]] == choices[members[1]]:
                game["matches"] = int(game.get("matches", 0)) + 1
            game["round_counted"] = True

        try:
            save_data()
        except OSError as error:
            choices.pop(user_key, None)
            print(f"Neizdevās saglabāt pāra spēles atbildi: {error}")
            await interaction.followup.send(
                "Atbildi neizdevās saglabāt. Mēģini vēlreiz.",
                ephemeral=True,
            )
            return

        await interaction.edit_original_response(
            embed=choice_game_embed(pair),
            view=self,
        )
        if not completed:
            await interaction.followup.send(
                "Tava izvēle saglabāta privāti. Gaidām partnera atbildi. ❤️",
                ephemeral=True,
            )

    @discord.ui.button(label="Izvēlos A", style=discord.ButtonStyle.primary, emoji="🅰️")
    async def choose_a(self, interaction, button):
        await self._choose(interaction, "A")

    @discord.ui.button(label="Izvēlos B", style=discord.ButtonStyle.primary, emoji="🅱️")
    async def choose_b(self, interaction, button):
        await self._choose(interaction, "B")

    @discord.ui.button(label="Nākamais jautājums", style=discord.ButtonStyle.success, emoji="➡️")
    async def next_question(self, interaction, button):
        await interaction.response.defer(thinking=False)
        pair = await self._get_pair(interaction)
        if pair is None:
            return
        game = pair.setdefault("games", {}).setdefault("choice", {})
        choices = game.setdefault("choices", {})
        members = [str(uid) for uid in pair.get("members", [])]
        if len(members) != 2 or not all(uid in choices for uid in members):
            await interaction.followup.send(
                "Vispirms abiem partneriem jāizvēlas atbilde.",
                ephemeral=True,
            )
            return
        previous = tuple(game.get("question", []))
        options = [item for item in CHOICE_QUESTIONS if tuple(item) != previous]
        game["question"] = list(random.choice(options or CHOICE_QUESTIONS))
        game["choices"] = {}
        game["round_counted"] = False
        game.pop("last_result", None)
        try:
            save_data()
        except OSError as error:
            print(f"Neizdevās saglabāt nākamo pāra spēles kārtu: {error}")
            await interaction.followup.send(
                "Neizdevās sākt nākamo kārtu. Mēģini vēlreiz.",
                ephemeral=True,
            )
            return
        await interaction.edit_original_response(
            embed=choice_game_embed(pair),
            view=self,
        )


@bot.tree.command(
    name="speles",
    description="Atver pāra kopīgo spēļu centru",
)
async def speles(interaction: discord.Interaction):
    # Defer the slash command before channel fetch / file I/O to meet Discord's 3-second deadline.
    await interaction.response.defer(ephemeral=True, thinking=True)
    pair_id, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair or not user_is_in_guild_pair(interaction, pair):
        await interaction.followup.send(
            "Spēles pieejamas tikai aktīva pāra dalībniekiem sava pāra serverī.",
            ephemeral=True,
        )
        return
    channel = await fetch_guild_channel(
        interaction.guild,
        pair.get("tasks_channel_id"),
    )
    if channel is None or not hasattr(channel, "send"):
        await interaction.followup.send(
            "Neizdevās atrast pāra privāto uzdevumu kanālu.",
            ephemeral=True,
        )
        return

    game = pair.setdefault("games", {}).setdefault("choice", {})
    if not game.get("question"):
        game["question"] = list(random.choice(CHOICE_QUESTIONS))
        game["choices"] = {}
        game["round_counted"] = False
    try:
        save_data()
        await channel.send(
            embed=choice_game_embed(pair),
            view=CoupleChoiceGameView(pair_id),
            allowed_mentions=discord.AllowedMentions.none(),
        )
    except (OSError, discord.HTTPException) as error:
        print(f"Neizdevās atvērt pāru spēļu centru: {error}")
        await interaction.followup.send(
            "Spēļu centru neizdevās atvērt. Pārbaudi bota kanāla atļaujas un mēģini vēlreiz.",
            ephemeral=True,
        )
        return
    await interaction.followup.send(
        "🎮 Spēļu centrs atvērts jūsu privātajā pāra kanālā.",
        ephemeral=True,
    )


AURA_SCAN_STEPS = [
    "🔎 Skenēju apkārtējās vides enerģiju...",
    "⚡ Uztveru harizmas un haosa svārstības...",
    "🌌 Salīdzinu auras frekvenci ar Visuma datubāzi...",
    "🧪 Pārbaudu, vai tuvumā nav konstatēts leģendārs līmenis...",
]

AURA_TITLES = [
    ("😈", "Haosa magnēts", "Tavs haoss ir tik stabils, ka to varētu izmantot kā enerģijas avotu."),
    ("🧊", "Ledus nervi", "Pat termometrs tavā klātbūtnē sāk šaubīties par sevi."),
    ("🧠", "Ģēnijs ar traucējumiem", "Idejas ir. Loģika reizēm paņem brīvdienu."),
    ("🦇", "Nakts valdnieks", "Tava enerģija aktivizējas tieši tad, kad citi jau guļ."),
    ("🌀", "Dzīvais haoss", "Neviens nezina, kas notiks tālāk. Ieskaitot tevi."),
    ("👑", "Galvenais boss", "Pat nejaušība pirms tevis divreiz pārbauda savus gājienus."),
    ("🐸", "Leģendārais dīvainis", "Reta kombinācija. Zinātne pagaidām atsakās komentēt."),
    ("💀", "Staigājošā katastrofa", "Brīdinājuma sistēma nostrādāja, bet jau bija par vēlu."),
    ("✨", "Harizmas magnāts", "Tava klātbūtne palielina telpas spilgtumu par aizdomīgiem 17%."),
    ("🛡️", "Miera nesatricināmais", "Pat drāma tavā tuvumā sāk runāt klusāk."),
    ("🚀", "Neapturamais", "Plāns var nebūt skaidrs, bet kustība ir iespaidīga."),
    ("🎭", "Noslēpumainā personība", "Pat tava aura nezina, ko tu izdarīsi nākamajā sekundē."),
    ("🐉", "Pūķa režīms", "Iekšējā jauda pārsniedz drošības instrukcijā norādīto."),
    ("🧲", "Uzmanības gravitācija", "Notikumi kaut kā vienmēr atrod ceļu pie tevis."),
    ("🧨", "Kontrolētais sprādziens", "Viss it kā mierīgi. Līdz brīdim, kad vairs nav."),
    ("🦄", "Vienradža frekvence", "Tik reta aura, ka skeneris uz brīdi apjuka."),
]

RARE_AURA_TITLES = [
    ("🌠", "Kosmiskais izņēmums", "Šādu auru skeneris redz tikai īpašos gadījumos."),
    ("👁️", "Visuma favorīts", "Sistēma pieprasa atkārtotu pārbaudi. Rezultāts joprojām tas pats."),
    ("🔥", "Mītiskais haosa pavēlnieks", "Pat nejaušības ģenerators uz mirkli apklusa."),
]


@bot.tree.command(
    name="es",
    description="Noskenē tavu auru un piešķir nejaušu titulu",
)
async def es(interaction: discord.Interaction):
    await interaction.response.defer(thinking=True)

    score = random.randint(-250, 1500)
    if random.random() < 0.01:
        icon, title, verdict = random.choice(RARE_AURA_TITLES)
        rarity = "🌟 MĪTISKS ATRADUMS — 1% iespēja"
    else:
        icon, title, verdict = random.choice(AURA_TITLES)
        rarity = random.choice([
            "Parasts", "Neparasts", "Rets", "Ļoti rets"
        ])

    embed = discord.Embed(
        title="🔮 Auras skeneris",
        description=f"**Mērķis:** {interaction.user.mention}\n\n{AURA_SCAN_STEPS[0]}",
        color=discord.Color.from_rgb(151, 92, 220),
    )
    embed.set_footer(text="Auras laboratorija • Rezultāti ir nejauši un izklaidei")
    await interaction.edit_original_response(embed=embed)

    for step in AURA_SCAN_STEPS[1:]:
        await asyncio.sleep(5.0)
        embed.description = (
            f"**Mērķis:** {interaction.user.mention}\n\n"
            + "\n".join(AURA_SCAN_STEPS[:AURA_SCAN_STEPS.index(step) + 1])
        )
        await interaction.edit_original_response(embed=embed)

    await asyncio.sleep(5.0)
    embed.title = "🔮 Auras skenēšana pabeigta"
    embed.description = (
        f"**Mērķis:** {interaction.user.mention}\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"⚡ **Auras punkti:** {score:+,}\n"
        f"🎖️ **Retums:** {rarity}\n\n"
        f"# {icon} {title}\n"
        f"*{verdict}*"
    )
    embed.color = discord.Color.from_rgb(245, 166, 35) if rarity.startswith("🌟") else discord.Color.from_rgb(151, 92, 220)
    embed.set_footer(text="Auras laboratorija • Izmēģini vēlreiz — rezultāts katru reizi mainās")
    await interaction.edit_original_response(embed=embed)


@bot.tree.command(
    name="kompliments",
    description="Nosūta izvēlētai personai publisku komplimentu",
)
@app_commands.describe(
    lietotajs="Persona, kurai veltīt komplimentu",
    kategorija="Izvēlies komplimenta noskaņu",
)
@app_commands.choices(
    kategorija=[
        app_commands.Choice(name="🎲 Nejaušs", value="Nejauši"),
        app_commands.Choice(name="😂 Smieklīgi", value="Smieklīgi"),
        app_commands.Choice(name="🤝 Draudzīgi", value="Draudzīgi"),
        app_commands.Choice(name="😏 Nedaudz sarkastiski", value="Nedaudz sarkastiski"),
        app_commands.Choice(name="💪 Motivējoši", value="Motivējoši"),
        app_commands.Choice(name="❤️ Romantiski", value="Romantiski"),
        app_commands.Choice(name="😉 Flirtējoši", value="Flirtējoši"),
    ],
)
async def kompliments(
    interaction: discord.Interaction,
    lietotajs: discord.Member,
    kategorija: app_commands.Choice[str],
):
    if interaction.guild is None:
        await interaction.response.send_message(
            "Šo komandu var izmantot tikai Discord serverī.",
            ephemeral=True,
        )
        return

    selected_category = kategorija.value
    if selected_category == "Nejauši":
        selected_category = random.choice(tuple(COMPLIMENTS_BY_CATEGORY))

    compliment = random.choice(COMPLIMENTS_BY_CATEGORY[selected_category])
    embed = discord.Embed(
        title="💌 Tev ir kompliments!",
        description=compliment,
        color=discord.Color.from_rgb(232, 67, 147),
    )
    embed.set_footer(text=f"Kategorija: {selected_category}")

    try:
        await interaction.response.send_message(
            content=f"✨ {lietotajs.mention}",
            embed=embed,
            allowed_mentions=discord.AllowedMentions(
                users=[lietotajs],
                roles=False,
                everyone=False,
            ),
        )
    except discord.HTTPException as error:
        print(f"Neizdevās nosūtīt publisku komplimentu: {error}")
        if not interaction.response.is_done():
            await interaction.response.send_message(
                "Komplimentu neizdevās nosūtīt. Mēģini vēlreiz.",
                ephemeral=True,
            )


@bot.tree.command(
    name="task_mode",
    description="Izvēlies uzdevumus kopā, attālināti vai nejauši",
)
async def task_mode(interaction: discord.Interaction):
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair or not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message(
            "Vispirms izveido pāri ar /pair_invite un izmanto sava pāra serveri.",
            ephemeral=True,
        )
        return
    current_mode = pair.get("task_mode", "random")
    await interaction.response.send_message(
        f"Pašreizējais režīms: **{MODE_LABELS.get(current_mode, MODE_LABELS['random'])}**\n"
        "Izvēlieties režīmu. Tas paliks spēkā, līdz to nomainīsiet.",
        view=TaskModeView(),
        ephemeral=True,
    )


@bot.tree.command(
    name="answer",
    description="Iesniedz savu atbildi dienas uzdevumam privāti",
)
@app_commands.describe(teksts="Tava atbilde uz šodienas uzdevumu")
async def answer(
    interaction: discord.Interaction,
    teksts: app_commands.Range[str, 1, 1000],
):
    await submit_answer(interaction, str(teksts))



class VoiceListenedView(discord.ui.View):
    """Partnera privāts balss ziņas noklausīšanās apstiprinājums."""

    def __init__(self, pair_id: str, sender_id: int, recipient_id: int, task_key: str):
        super().__init__(timeout=86400)
        self.pair_id = str(pair_id)
        self.sender_id = int(sender_id)
        self.recipient_id = int(recipient_id)
        self.task_key = str(task_key)

    @discord.ui.button(label="Noklausījos ❤️", style=discord.ButtonStyle.success)
    async def listened(self, interaction: discord.Interaction, button: discord.ui.Button):
        if int(interaction.user.id) != self.recipient_id:
            await interaction.response.send_message("Šis apstiprinājums ir paredzēts tikai saņēmējam.", ephemeral=True)
            return
        pair = data.get("pairs", {}).get(self.pair_id)
        if not pair or not task_is_active(pair) or task_progress_notice_key(pair) != self.task_key:
            await interaction.response.send_message("Šis balss uzdevums vairs nav aktīvs.", ephemeral=True)
            return
        voice_records = pair.setdefault("voice_messages", {})
        sender_key = str(self.sender_id)
        sender_record = voice_records.get(sender_key)
        if not isinstance(sender_record, dict) or sender_record.get("task_key") != self.task_key:
            await interaction.response.send_message(
                "Balss ziņas ieraksts vairs nav pieejams.", ephemeral=True
            )
            return
        sender_record["listened_at"] = datetime.now(LATVIA_TZ).isoformat()
        sender_record["listened_by"] = str(self.recipient_id)
        confirmations = pair.setdefault("task_confirmations", [])
        if sender_key not in {str(uid) for uid in confirmations}:
            confirmations.append(sender_key)
        completed_now = mark_task_completed(pair, today_string())
        guild = bot.get_guild(int(pair.get("guild_id", 0)))
        if completed_now and guild is not None:
            await sync_pair_streak_roles(pair, guild)
        try:
            save_data()
        except OSError as error:
            print(f"Neizdevās saglabāt balss ziņas noklausīšanās apstiprinājumu: {error}")
            await interaction.response.send_message("Apstiprinājumu neizdevās saglabāt. Mēģini vēlreiz.", ephemeral=True)
            return
        guild = bot.get_guild(int(pair.get("guild_id", 0)))
        if guild is not None:
            await notify_pair_task_progress(pair, guild)
        if completed_now:
            await deliver_task_proofs_dm(pair, "abi partneri pabeidza balss ziņas uzdevumu")
        button.disabled = True
        await interaction.response.edit_message(content="❤️ Apstiprināts — balss ziņa ir noklausīta.", view=self)


@bot.tree.command(name="task_proof", description="Pievieno izvēles pierādījumu šodienas uzdevumam")
@app_commands.describe(fails="Izvēles attēls, audio vai cits pierādījums")
async def task_proof(interaction: discord.Interaction, fails: discord.Attachment):
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair or not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message("Šo komandu vari izmantot tikai sava pāra dalībnieks.", ephemeral=True)
        return
    if not task_is_active(pair):
        await interaction.response.send_message("Šim uzdevumam termiņš ir beidzies. Gaidiet nākamo uzdevumu vai atveriet /task.", ephemeral=True)
        return
    task_type = pair.get("task_type") or infer_task_type(pair.get("task_text", ""))
    if task_type == "photo" and not (fails.content_type or "").startswith("image/"):
        await interaction.response.send_message("Šim foto uzdevumam pievieno attēla failu.", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True, thinking=True)
    proofs = pair.setdefault("task_proofs", {})
    user_key = str(interaction.user.id)
    old_proof = proofs.get(user_key)
    proof_dir = DATA_FILE.parent / "private_proofs"
    safe_filename = Path(fails.filename or "pieradijums").name
    unique_name = f"{user_key}_{int(datetime.now(LATVIA_TZ).timestamp())}_{safe_filename}"
    proof_path = proof_dir / unique_name
    try:
        proof_dir.mkdir(parents=True, exist_ok=True)
        proof_path.write_bytes(await fails.read())
    except (discord.HTTPException, OSError) as error:
        print(f"Neizdevās saglabāt privāto pierādījumu: {error}")
        await interaction.followup.send(
            "Pierādījumu neizdevās saglabāt privāti. Mēģini vēlreiz.",
            ephemeral=True,
        )
        return

    proofs[user_key] = {
        "file_path": str(proof_path),
        "filename": safe_filename,
        "content_type": fails.content_type or "",
        "uploaded_at": datetime.now(LATVIA_TZ).isoformat(),
    }
    pair.setdefault("task_proofs_delivery", {})
    # Ja to pašu dalībnieka pierādījumu nomaina, atiestatām tikai šī faila piegādes statusus.
    for recipient_id in pair.get("members", []):
        pair["task_proofs_delivery"].pop(f"{user_key}:{recipient_id}", None)
    try:
        save_data()
    except OSError as error:
        if old_proof is None:
            proofs.pop(user_key, None)
        else:
            proofs[user_key] = old_proof
        try:
            proof_path.unlink(missing_ok=True)
        except OSError:
            pass
        print(f"Neizdevās saglabāt uzdevuma pierādījuma statusu: {error}")
        await interaction.followup.send(
            "Pierādījums netika saglabāts datu failā. Mēģini vēlreiz.",
            ephemeral=True,
        )
        return
    await interaction.followup.send(
        "🔒 Pierādījums saglabāts privāti. Tas netiek ievietots Discord kanālos; "
        "abi partneri to saņems DM, kad abi apstiprinās izpildi vai kad termiņš beigsies plkst. 09.00.",
        ephemeral=True,
    )


@bot.tree.command(
    name="izvilkt_bildes",
    description="Parāda informāciju par privātu pierādījumu piegādi",
)
async def izvilkt_bildes(interaction: discord.Interaction):
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair or not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message(
            "Šo komandu var izmantot tikai sava pāra serverī.", ephemeral=True
        )
        return
    count = sum(
        1 for proof in pair.get("task_proofs", {}).values()
        if isinstance(proof, dict) and (proof.get("file_path") or proof.get("url"))
    )
    await interaction.response.send_message(
        f"🔒 Saglabāti pierādījumi: **{count}**. Šī komanda tos vairs nepublicē kanālos. "
        "Pierādījumi tiek nosūtīti abu partneru DM pēc abu apstiprinājuma vai termiņa beigās plkst. 09.00.",
        ephemeral=True,
    )


@bot.tree.command(
    name="setup",
    description="Publicē serverī pāru izveides sveiciena ziņojumu",
)
@app_commands.checks.has_permissions(manage_guild=True)
async def setup_welcome(interaction: discord.Interaction):
    if interaction.guild is None:
        await interaction.response.send_message(
            "Šo komandu var izmantot tikai Discord serverī.", ephemeral=True
        )
        return
    embed = discord.Embed(
        title="💞 Izveidojiet savu pāri",
        description=(
            "**Mazie ikdienas soļi veido stiprākas attiecības! ❤️**\n\n"
            "Vēlaties labāk iepazīt viens otru, vairāk sarunāties un kopā radīt skaistas atmiņas? "
            "Bots palīdzēs to darīt katru dienu — arī tad, ja esat tālu viens no otra.\n\n"
            "**💗 Kā sākt?**\n"
            "1. Nospiediet **💞 Atvērt pāra paneli**.\n"
            "2. Ja jums vēl nav pāra, izvēlieties **Izveidot pāri**.\n"
            "3. Izvēlieties partneri un sagaidiet uzaicinājuma apstiprinājumu.\n"
            "4. Bots izveidos jūsu pārim privātu vietu.\n"
            "5. Ja jums jau ir pāris, panelī redzēsiet statistiku un atvienošanas iespēju.\n\n"
            "**🔐 Jūsu privātā vieta**\n"
            "💌 Ikdienas uzdevumi jums abiem.\n"
            "✍️ Atbildiet privāti; partnera atbilde tiks nosūtīta DM pēc abu atbilžu iesniegšanas.\n"
            "📚 Saglabājiet kopīgo uzdevumu vēsturi.\n"
            "❤️ Atklājiet viens otra domas un veidojiet ciešāku saikni.\n\n"
            "**Svarīgi:** katram lietotājam vienā serverī var būt tikai viens aktīvs pāris. "
            "Uzaicinājums jāapstiprina abiem partneriem.\n\n"
            "*Viens uzdevums dienā. Divi cilvēki. Vairāk tuvības.* 💞"
        ),
        color=discord.Color.from_rgb(190, 70, 120),
    )
    await interaction.response.send_message(
        embed=embed,
        view=PairManagementView(),
        allowed_mentions=discord.AllowedMentions.none(),
    )


@bot.tree.command(
    name="help",
    description="Parāda pāru uzdevumu bota komandu sarakstu",
)
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="💞 Pāru uzdevumu bots — palīdzība",
        description="Komandas, kas palīdz izmantot pāru uzdevumu botu.",
        color=discord.Color.from_rgb(190, 70, 120),
    )
    embed.add_field(
        name="/izveidot-pari",
        value="Atver partnera izvēli un uzaicina viņu izveidot pāri. Pieejama arī poga sveiciena ziņojumā.",
        inline=False,
    )
    embed.add_field(
        name="/pair_invite",
        value="Alternatīva komanda partnera uzaicināšanai tieši.",
        inline=False,
    )
    embed.add_field(
        name="/setup",
        value="Servera administratoram publicē pāra izveides sveiciena ziņojumu.",
        inline=False,
    )
    embed.add_field(
        name="/task",
        value="Parāda pašreizējo uzdevumu un tā termiņu; ja pienācis laiks, izsniedz nākamo.",
        inline=False,
    )
    embed.add_field(
        name="/premium",
        value="Parāda Premium iespējas un piekļuves statusu.",
        inline=False,
    )
    embed.add_field(
        name="/random_quest",
        value="Premium lietotāji var pieprasīt papildu nejaušu uzdevumu jebkurā laikā.",
        inline=False,
    )
    embed.add_field(
        name="/speles",
        value="Atver pāra spēļu centru. Pašlaik pieejama spēle “Ko tu izvēlētos?”; pārējās spēles tiks pievienotas nākamajos posmos.",
        inline=False,
    )
    embed.add_field(
        name="/es",
        value="Noskenē tavu auru, izrāda skenēšanas procesu un piešķir nejaušus auras punktus un titulu.",
        inline=False,
    )
    embed.add_field(
        name="/kompliments",
        value="Atzīmē servera dalībnieku un izvēlies komplimenta kategoriju. Kompliments tiek publicēts kopējā kanālā.",
        inline=False,
    )
    embed.add_field(
        name="/task_mode",
        value="Ļauj izvēlēties uzdevumu režīmu: kopā, attālināti vai nejauši.",
        inline=False,
    )
    embed.add_field(
        name="/18plus",
        value="Katrs partneris atsevišķi pašapliecina 18+ statusu un piekrīt 18+ uzdevumiem vai atsauc piekrišanu.",
        inline=False,
    )
    embed.add_field(
        name="/answer",
        value="Iesniedz atbildi privāti. Kad abi atbildējuši, partnera atbilde tiek nosūtīta Discord DM, nevis publicēta servera kanālā.",
        inline=False,
    )
    embed.add_field(
        name="🎙️ Balss ziņas uzdevumi",
        value="Ieraksti un nosūti Discord balss ziņu bota privātajā DM. Bots to automātiski pārsūtīs tikai partnerim; partneris apstiprina noklausīšanos.",
        inline=False,
    )
    embed.add_field(
        name="/task_proof",
        value="Saglabā izvēles pierādījumu privāti. Abi partneri to saņem DM pēc abu izpildes apstiprinājuma vai termiņa beigās plkst. 09.00.",
        inline=False,
    )
    embed.add_field(
        name="/izvilkt_atbildes",
        value="Atkārtoti mēģina privāti nosūtīt abu partneru atbildes, ja iepriekšējā DM piegāde neizdevās.",
        inline=False,
    )
    embed.add_field(
        name="/izvilkt_bildes",
        value="Parāda privāto pierādījumu piegādes kārtību; foto netiek publicēti kanālos.",
        inline=False,
    )
    embed.add_field(
        name="/stats",
        value="Parāda pāra uzdevumu izpildes statistiku.",
        inline=False,
    )
    embed.add_field(
        name="/unpair",
        value="Sāk pāra atvienošanas procesu.",
        inline=False,
    )
    embed.add_field(
        name="/help",
        value="Parāda šo palīdzības sarakstu.",
        inline=False,
    )
    embed.set_footer(text="Jauns uzdevums tiek izsūtīts katru dienu plkst. 09.00 pēc Latvijas laika.")
    await interaction.response.send_message(
        embed=embed,
        ephemeral=True,
        allowed_mentions=discord.AllowedMentions.none(),
    )


@bot.tree.command(
    name="stats",
    description="Parāda pāra uzdevumu statistiku",
)
async def stats(interaction: discord.Interaction):
    _, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair or not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message(
            "Vispirms izveido pāri ar /pair_invite un izmanto sava pāra serveri.",
            ephemeral=True,
        )
        return
    completed = int(pair.get("completed_tasks", 0))
    streak = int(pair.get("streak", 0))
    last_date = pair.get("last_completed_date") or "Pagaidām nav"
    answers = pair.get("answers", {})
    answer_count = 2 if pair.get("answers_submitted_date") == today_string() else len(answers)
    confirmations = completion_summary(pair)
    await interaction.response.send_message(
        f"📊 **Jūsu pāra statistika**\n"
        f"✅ Kopā izpildīti uzdevumi: **{completed}**\n"
        f"🔥 Pašreizējā dienu sērija: **{streak}**\n"
        f"📅 Pēdējais izpildītais uzdevums: **{last_date}**\n"
        f"✍️ Šodien iesniegtās atbildes: **{answer_count}/2**\n"
        f"☑️ Šodien izpildi apstiprinājuši: **{confirmations}**"
        + (
            f"\n💎 Pāra streak Premium līdz: <t:{int(parse_task_timestamp(pair.get('streak_premium_until')).timestamp())}:F>"
            if pair_streak_premium_is_active(pair) else ""
        ),
        ephemeral=True,
    )


@bot.tree.command(
    name="unpair",
    description="Noņem pāri un tā privātos kanālus",
)
async def unpair(interaction: discord.Interaction):
    pair_id, pair = get_pair_for_user(interaction.user.id, interaction.guild_id)
    if not pair:
        await interaction.response.send_message(
            "Tev nav aktīva pāra, ko noņemt.", ephemeral=True
        )
        return
    if not user_is_in_guild_pair(interaction, pair):
        await interaction.response.send_message(
            "Šo pāri vari noņemt tikai tā Discord serverī.", ephemeral=True
        )
        return
    await interaction.response.send_message(
        "Vai tiešām noņemt pāri? Tiks dzēsti abi privātie kanāli, kategorija un bota saglabātā uzdevumu/atbilžu vēsture.",
        view=UnpairConfirmation(pair_id, interaction.user.id),
        ephemeral=True,
    )


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit(
            "Trūkst DISCORD_TOKEN vides mainīgā. Iestati Discord bota tokenu un palaid programmu vēlreiz."
        )
    bot.run(TOKEN)
