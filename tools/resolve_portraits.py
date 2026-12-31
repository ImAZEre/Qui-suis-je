#!/usr/bin/env python3
"""Resolve a stable remote portrait URL for every character in database.json.

Sources (same family as the app):
- Anime: Jikan, then AniList, then Wikipedia.
- History and celebrities: Wikipedia FR, then EN, then Wikidata image.

Images stay remote. Only URLs are written into the database.
"""

from __future__ import annotations

import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "app/src/main/assets/database.json"
CACHE_PATH = Path("/tmp/quisuisje-portrait-cache.json")
REPORT_PATH = Path("/tmp/quisuisje-portrait-report.json")

UA = "QuiSuisJe/1.0 (https://github.com/ImAZEre/Qui-suis-je; Android portrait resolver)"
ANILIST_GAP = 2.15
WIKI_GAP = 0.08

WORK_ALIASES = {
    "L'Attaque des Titans (Shingeki no Kyojin)": ["Shingeki no Kyojin", "Attack on Titan"],
    "Demon Slayer (Kimetsu no Yaiba)": ["Kimetsu no Yaiba", "Demon Slayer"],
    "Seven Deadly Sins": ["Nanatsu no Taizai", "The Seven Deadly Sins"],
    "Kuroko's Basketball": ["Kuroko no Basket"],
    "Hajime no Ippo": ["Hajime no Ippo"],
    "Captain Tsubasa": ["Captain Tsubasa"],
    "Inazuma Eleven": ["Inazuma Eleven"],
    "Pokémon": ["Pocket Monsters", "Pokemon"],
    "Digimon": ["Digimon Adventure", "Digimon Adventure:"],
    "Akira": ["Akira"],
    "Yu-Gi-Oh!": ["Yu-Gi-Oh! Duel Monsters", "Yu-Gi-Oh"],
    "Saint Seiya (Les Chevaliers du Zodiaque)": ["Saint Seiya"],
    "Sailor Moon": ["Bishoujo Senshi Sailor Moon", "Sailor Moon"],
    "Cardcaptor Sakura": ["Cardcaptor Sakura"],
    "Yu Yu Hakusho": ["Yu Yu Hakusho"],
    "Rurouni Kenshin (Kenshin le Vagabond)": ["Rurouni Kenshin"],
    "The Promised Neverland": ["Yakusoku no Neverland", "The Promised Neverland"],
    "Re:Zero": ["Re:Zero kara Hajimeru Isekai Seikatsu", "Re:Zero"],
    "Moi, quand je me réincarne en Slime": ["Tensei shitara Slime Datta Ken"],
    "The Rising of the Shield Hero": ["Tate no Yuusha no Nariagari"],
    "Fate Series": ["Fate/stay night", "Fate/Zero"],
    "Kaguya-sama: Love is War": ["Kaguya-sama wa Kokurasetai"],
    "Your Lie in April": ["Shigatsu wa Kimi no Uso"],
    "Frieren (Sousou no Frieren)": ["Sousou no Frieren", "Frieren"],
    "Les Carnets de l'Apothicaire": ["Kusuriya no Hitorigoto"],
    "Solo Leveling": ["Ore dake Level Up na Ken", "Solo Leveling"],
    "Bocchi the Rock!": ["Bocchi the Rock!"],
    "Détective Conan": ["Meitantei Conan", "Detective Conan"],
    "City Hunter (Nicky Larson)": ["City Hunter"],
    "Fist of the North Star (Ken le Survivant)": ["Hokuto no Ken", "Fist of the North Star"],
    "Ghost in the Shell": ["Koukaku Kidoutai", "Ghost in the Shell"],
    "Black Butler (Kuroshitsuji)": ["Kuroshitsuji", "Black Butler"],
    "Blue Exorcist": ["Ao no Exorcist", "Blue Exorcist"],
    "Magi: The Labyrinth of Magic": ["Magi"],
    "Parasyte (Kiseijuu)": ["Kiseijuu", "Parasyte"],
    "Erased (Boku dake ga Inai Machi)": ["Boku dake ga Inai Machi", "Erased"],
    "Mashle: Magic and Muscles": ["Mashle"],
    "Studios Ghibli (Personnages Iconiques)": [],
    "20th Century Boys": ["20th Century Boys", "20th Century Boys"],
    "Goodnight Punpun": ["Oyasumi Punpun"],
    "Dead Dead Demon's Dededede Destruction": ["Dead Dead Demon's Dededede Destruction"],
    "Chainsaw Man (Partie 2)": ["Chainsaw Man"],
    "Hell's Paradise (Jigokuraku)": ["Jigokuraku", "Hell's Paradise"],
    "Aku no Hana (Les Fleurs du Mal)": ["Aku no Hana"],
    "Chi no Wadachi (Les Liens du Sang)": ["Chi no Wadachi"],
    "Gunnm (Battle Angel Alita)": ["Gunnm", "Battle Angel Alita"],
    "Prince of Tennis": ["Tennis no Oujisama"],
    "Ace of Diamond": ["Diamond no Ace"],
    "Food Wars! (Shokugeki no Soma)": ["Shokugeki no Souma", "Food Wars"],
    "Saiki Kusuo no Psi-nan": ["Saiki Kusuo no Ψ-nan"],
    "Great Teacher Onizuka (GTO)": ["Great Teacher Onizuka", "GTO"],
    "Shonan Junai Gumi (Young GTO)": ["Shonan Junai Gumi"],
    "Kyo Kara Ore Wa!!": ["Kyou kara Ore wa!!"],
    "Blade of the Immortal": ["Mugen no Juunin"],
    "Lone Wolf and Cub": ["Kozure Ookami"],
    "Castlevania (Style Anime)": ["Castlevania"],
    "Goldorak (UFO Robot Grendizer)": ["UFO Robo Grendizer", "Goldorak"],
    "Mobile Suit Gundam: Iron-Blooded Orphans": ["Mobile Suit Gundam IRON-BLOODED ORPHANS"],
    "Mobile Suit Gundam: The Witch from Mercury": ["Mobile Suit Gundam: The Witch from Mercury"],
    "86 (Eighty-Six)": ["86", "Eighty Six"],
    "Full Metal Panic!": ["Full Metal Panic!"],
    "Space Battleship Yamato": ["Uchuu Senkan Yamato"],
    "Legend of the Galactic Heroes": ["Ginga Eiyuu Densetsu"],
    "Space Brothers (Uchuu Kyoudai)": ["Uchuu Kyoudai", "Space Brothers"],
    "Astra Lost in Space": ["Kanata no Astra"],
    "Zatch Bell! (Konjiki no Gash Bell)": ["Konjiki no Gash Bell!!", "Zatch Bell"],
    "MÄR (Märchen Awakens Romance)": ["MÄR"],
    "Flame of Recca": ["Rekka no Honoo"],
    "Seraph of the End (Owari no Seraph)": ["Owari no Seraph", "Seraph of the End"],
    "The Beginning After The End": ["The Beginning After the End"],
    "Wind Breaker (Manhwa)": ["Wind Breaker"],
    "Rent-A-Girlfriend": ["Kanojo Okarishimasu", "Rent-A-Girlfriend"],
    "The Quintessential Quintuplets": ["5-toubun no Hanayome"],
    "We Never Learn (Bokuben)": ["Bokutachi wa Benkyou ga Dekinai"],
    "My Dress-Up Darling": ["Sono Bisque Doll wa Koi wo Suru"],
    "Komi Can't Communicate": ["Komi-san wa Komyushou Desu"],
    "Don't Toy with Me, Miss Nagatoro": ["Ijiranaide Nagatoro-san"],
    "Uzaki-chan Wants to Hang Out!": ["Uzaki-chan wa Asobitai!"],
    "Teasing Master Takagi-san": ["Karakai Jouzu no Takagi-san"],
    "The Dangers in My Heart": ["Boku no Kokoro no Yabai Yatsu"],
    "Blue Box (Ao no Hako)": ["Ao no Hako", "Blue Box"],
    "A Sign of Affection": ["Yubisaki to Renren"],
    "Wotakoi: Love is Hard for Otaku": ["Wotaku ni Koi wa Muzukashii"],
    "Kimi ni Todoke (Sawako)": ["Kimi ni Todoke"],
    "Ao Haru Ride (Blue Spring Ride)": ["Ao Haru Ride"],
    "Ouran High School Host Club": ["Ouran Koukou Host Club"],
    "Maid Sama!": ["Kaichou wa Maid-sama!"],
    "Kamisama Kiss": ["Kamisama Hajimemashita"],
    "Yona of the Dawn (Akatsuki no Yona)": ["Akatsuki no Yona"],
    "Snow White with the Red Hair": ["Akagami no Shirayukihime"],
    "Gokinjo, une vie de quartier": ["Gokinjo Monogatari"],
    "Boys Over Flowers (Hana Yori Dango)": ["Hana Yori Dango"],
    "Say \"I Love You\"": ["Sukitte Ii na yo"],
    "My Love Story!! (Ore Monogatari!!)": ["Ore Monogatari!!"],
    "A Silent Voice (Koe no Katachi)": ["Koe no Katachi", "A Silent Voice"],
    "Your Name (Kimi no Na wa)": ["Kimi no Na wa", "Your Name"],
    "Weathering with You": ["Tenki no Ko"],
    "I Want to Eat Your Pancreas": ["Kimi no Suizou wo Tabetai"],
    "Rascal Does Not Dream of Bunny Girl Senpai": ["Seishun Buta Yarou"],
    "Oregairu": ["Yahari Ore no Seishun Love Comedy wa Machigatteiru"],
    "Monogatari Series": ["Bakemonogatari"],
    "Classroom of the Elite": ["Youkoso Jitsuryoku Shijou Shugi no Kyoushitsu e"],
    "Future Diary (Mirai Nikki)": ["Mirai Nikki", "Future Diary"],
    "Higurashi When They Cry": ["Higurashi no Naku Koro ni"],
    "To Your Eternity (Fumetsu no Anata e)": ["Fumetsu no Anata e"],
    "A Certain Magical Index": ["Toaru Majutsu no Index"],
    "A Certain Scientific Railgun": ["Toaru Kagaku no Railgun"],
    "Highschool of the Dead": ["Highschool of the Dead"],
    "The Eminence in Shadow": ["Kage no Jitsuryokusha ni Naritakute"],
    "Saga of Tanya the Evil": ["Youjo Senki"],
    "Grimgar of Fantasy and Ash": ["Hai to Gensou no Grimgar"],
    "Cautious Hero": ["Shinchou Yuusha"],
    "So I'm a Spider, So What?": ["Kumo desu ga Nani ka?"],
    "Tsukimichi: Moonlit Fantasy": ["Tsuki ga Michibiku Isekai Douchuu"],
    "Delicious in Dungeon (Gloutons & Dragons)": ["Dungeon Meshi", "Delicious in Dungeon"],
    "Witch Hat Atelier": ["Tongari Boushi no Atelier"],
    "The Ancient Magus' Bride": ["Mahoutsukai no Yome"],
    "Natsume's Book of Friends": ["Natsume Yuujinchou"],
    "Spice and Wolf": ["Ookami to Koushinryou"],
    "Maquia: When the Promised Flower Blooms": ["Sayonara no Asa ni Yakusoku no Hana wo Kazaro"],
    "Ranking of Kings (Ousama Ranking)": ["Ousama Ranking"],
    "Fairy Tail 100 Years Quest": ["Fairy Tail: 100 Years Quest"],
    "Saint Seiya: The Lost Canvas": ["Saint Seiya: The Lost Canvas"],
    "Beyblade": ["Bakuten Shoot Beyblade", "Beyblade"],
    "Yo-kai Watch": ["Youkai Watch", "Yo-kai Watch"],
    "Crayon Shin-chan": ["Crayon Shin-chan"],
    "Chibi Maruko-chan": ["Chibi Maruko-chan"],
    "Astro Boy": ["Tetsuwan Atom", "Astro Boy"],
    "Phoenix (Hi no Tori)": ["Hi no Tori", "Phoenix"],
    "Urusei Yatsura (Lamu)": ["Urusei Yatsura"],
    "Maison Ikkoku (Juliette je t'aime)": ["Maison Ikkoku"],
    "Touch (Théo ou la Batte de la Victoire)": ["Touch"],
    "Cat's Eye": ["Cat's Eye"],
    "Albator (Captain Harlock)": ["Uchuu Kaizoku Captain Harlock", "Captain Harlock"],
    "Galaxy Express 999": ["Ginga Tetsudou 999"],
    "Les Mystérieuses Cités d'Or": ["Mysterious Cities of Gold"],
    "Nadia, le secret de l'eau bleue": ["Fushigi no Umi no Nadia", "Nadia"],
    "Vision d'Escaflowne": ["Tenkuu no Escaflowne", "Escaflowne"],
    "Revolutionary Girl Utena": ["Shoujo Kakumei Utena"],
    "Rose of Versailles (Lady Oscar)": ["Versailles no Bara"],
    "Glass Mask": ["Glass no Kamen"],
    "BNA: Brand New Animal": ["BNA"],
    "Lucky Star": ["Lucky Star"],
    "Yuru Camp (Laid-Back Camp)": ["Yuru Camp"],
    "A Place Further than the Universe": ["Sora yori mo Tooi Basho"],
    "Love Live! School Idol Project": ["Love Live!"],
    "Idolmaster": ["THE iDOLM@STER"],
    "Beck: Mongolian Chop Squad": ["Beck"],
    "Kids on the Slope": ["Sakamichi no Apollon"],
    "Ping Pong the Animation": ["Ping Pong the Animation"],
    "Tatami Galaxy": ["Yojouhan Shinwa Taikei"],
    "FLCL (Fooly Cooly)": ["FLCL"],
    "Panty & Stocking with Garterbelt": ["Panty & Stocking with Garterbelt"],
    "Little Witch Academia": ["Little Witch Academia"],
    "March Comes in Like a Lion": ["3-gatsu no Lion"],
    "Blue Period": ["Blue Period"],
    "Hikaru no Go": ["Hikaru no Go"],
    "Chihayafuru": ["Chihayafuru"],
    "Initial D": ["Initial D"],
    "Wangan Midnight": ["Wangan Midnight"],
    "History's Strongest Disciple Kenichi": ["Shijou Saikyou no Deshi Kenichi"],
    "Record of Ragnarok": ["Shuumatsu no Valkyrie", "Record of Ragnarok"],
    "Kengan Ashura": ["Kengan Ashura"],
    "Yowamushi Pedal": ["Yowamushi Pedal"],
    "Ashita no Joe": ["Ashita no Joe"],
    "Megalo Box": ["Megalo Box"],
    "Eyeshield 21": ["Eyeshield 21"],
    "Sk8 the Infinity": ["SK8 the Infinity"],
    "Yuri!!! on Ice": ["Yuri!!! on Ice"],
    "Banana Fish": ["Banana Fish"],
    "Black Lagoon": ["Black Lagoon"],
    "Afro Samurai": ["Afro Samurai"],
    "Samurai Champloo": ["Samurai Champloo"],
    "Golden Kamuy": ["Golden Kamuy"],
    "Devilman": ["Devilman"],
    "Mazinger Z": ["Mazinger Z"],
    "Eureka Seven": ["Koukyoushihen Eureka Seven", "Eureka Seven"],
    "Darling in the Franxx": ["Darling in the Franxx"],
    "Guilty Crown": ["Guilty Crown"],
    "Patlabor": ["Kidou Keisatsu Patlabor"],
    "Planetes": ["Planetes"],
    "Edens Zero": ["Edens Zero"],
    "Shaman King": ["Shaman King"],
    "Ushio and Tora": ["Ushio to Tora"],
    "Pandora Hearts": ["Pandora Hearts"],
    "The Case Study of Vanitas": ["Vanitas no Carte"],
    "Tower of God": ["Kami no Tou", "Tower of God"],
    "The God of High School": ["The God of High School"],
    "Omniscient Reader's Viewpoint": ["Omniscient Reader"],
    "The Ancient Magus Bride": ["Mahoutsukai no Yome"],
    "Nana": ["Nana"],
    "Paradise Kiss": ["Paradise Kiss"],
    "Orange": ["Orange"],
    "Anohana": ["Ano Hi Mita Hana no Namae wo Bokutachi wa Mada Shiranai"],
    "Angel Beats!": ["Angel Beats!"],
    "Charlotte": ["Charlotte"],
    "Plastic Memories": ["Plastic Memories"],
    "Suzume": ["Suzume no Tojimari", "Suzume"],
    "Hyouka": ["Hyouka"],
    "Kakegurui": ["Kakegurui"],
    "Tomodachi Game": ["Tomodachi Game"],
    "Liar Game": ["Liar Game"],
    "Kaiji": ["Gyakkyou Burai Kaiji"],
    "Alice in Borderland": ["Alice in Borderland"],
    "Elfen Lied": ["Elfen Lied"],
    "Another": ["Another"],
    "Corpse Party": ["Corpse Party"],
    "Shiki": ["Shiki"],
    "Mieruko-chan": ["Mieruko-chan"],
    "Dark Gathering": ["Dark Gathering"],
    "Summer Time Rendering": ["Summer Time Render"],
    "High School DxD": ["High School DxD"],
    "Date A Live": ["Date A Live"],
    "Log Horizon": ["Log Horizon"],
    "Arifureta": ["Arifureta Shokugyou de Sekai Saikyou"],
    "Shangri-La Frontier": ["Shangri-La Frontier"],
    "Bofuri": ["Itai no wa Iya nano de Bougyoryoku ni Kyokufuri Shitai to Omoimasu"],
    "Goblin Slayer": ["Goblin Slayer"],
    "DanMachi": ["Dungeon ni Deai wo Motomeru no wa Machigatteiru Darou ka"],
    "Mushishi": ["Mushishi"],
    "Boruto": ["Boruto"],
    "Dragon Ball Super": ["Dragon Ball Super"],
    "Yu-Gi-Oh! GX": ["Yu-Gi-Oh! GX"],
    "Yu-Gi-Oh! 5D's": ["Yu-Gi-Oh! 5D's"],
    "Bakugan": ["Bakugan"],
    "Doraemon": ["Doraemon"],
    "Sazae-san": ["Sazae-san"],
    "Black Jack": ["Black Jack"],
    "Ranma 1/2": ["Ranma 1/2"],
    "Angel Heart": ["Angel Heart"],
    "Cobra": ["Space Adventure Cobra", "Cobra"],
    "Candy Candy": ["Candy Candy"],
    "Given": ["Given"],
    "Heartstopper": ["Heartstopper"],
    "Lycoris Recoil": ["Lycoris Recoil"],
    "Odd Taxi": ["Odd Taxi"],
    "Beastars": ["Beastars"],
    "Aggretsuko": ["Aggretsuko"],
    "Nichijou": ["Nichijou"],
    "Azumanga Daioh": ["Azumanga Daioh"],
    "Non Non Biyori": ["Non Non Biyori"],
    "Zombieland Saga": ["Zombieland Saga"],
    "Nodame Cantabile": ["Nodame Cantabile"],
    "Girls Band Cry": ["Girls Band Cry"],
    "Devilman Crybaby": ["Devilman Crybaby"],
    "Promare": ["Promare"],
    "Paprika": ["Paprika"],
    "Perfect Blue": ["Perfect Blue"],
    "Redline": ["Redline"],
    "Cyberpunk: Edgerunners": ["Cyberpunk: Edgerunners"],
    "Dandadan": ["Dandadan"],
    "Sakamoto Days": ["Sakamoto Days"],
    "Kaiju No. 8": ["Kaiju No. 8"],
    "Kingdom": ["Kingdom"],
    "Vinland Saga": ["Vinland Saga"],
    "Vagabond": ["Vagabond"],
    "Monster": ["Monster"],
    "Pluto": ["Pluto"],
    "Vivy: Fluorite Eye's Song": ["Vivy: Fluorite Eye's Song"],
    "Akudama Drive": ["Akudama Drive"],
    "Radiant": ["Radiant"],
    "Wakfu": ["Wakfu"],
    "Doukyusei": ["Doukyuusei"],
    "Sasaki and Miyano": ["Sasaki to Miyano"],
    "Horimiya": ["Horimiya"],
    "Oshi no Ko": ["Oshi no Ko"],
    "Clannad": ["Clannad"],
    "Toradora!": ["Toradora!"],
    "Fruits Basket": ["Fruits Basket"],
    "Violet Evergarden": ["Violet Evergarden"],
    "Steins;Gate": ["Steins;Gate"],
    "Mob Psycho 100": ["Mob Psycho 100"],
    "Haikyuu!!": ["Haikyuu!!"],
    "Blue Lock": ["Blue Lock"],
    "Tokyo Revengers": ["Tokyo Revengers"],
    "Jujutsu Kaisen": ["Jujutsu Kaisen"],
    "My Hero Academia": ["Boku no Hero Academia", "My Hero Academia"],
    "Spy x Family": ["Spy x Family"],
    "One Punch Man": ["One Punch Man"],
    "JoJo's Bizarre Adventure": ["JoJo no Kimyou na Bouken", "JoJo's Bizarre Adventure"],
    "Hunter x Hunter": ["Hunter x Hunter"],
    "Fullmetal Alchemist": ["Fullmetal Alchemist", "Hagane no Renkinjutsushi"],
    "Neon Genesis Evangelion": ["Neon Genesis Evangelion"],
    "Code Geass": ["Code Geass"],
    "Cowboy Bebop": ["Cowboy Bebop"],
    "Death Note": ["Death Note"],
    "Naruto": ["Naruto"],
    "One Piece": ["One Piece"],
    "Dragon Ball": ["Dragon Ball"],
    "Bleach": ["Bleach"],
}

CHARACTER_ALIASES = {
    "Livaï Ackerman": ["Levi", "Levi Ackerman", "Rivaille"],
    "Hange Zoë": ["Hange Zoe", "Hanji Zoe", "Hanji"],
    "Sacha (Ash Ketchum)": ["Satoshi", "Ash Ketchum", "Ash"],
    "Ondine (Misty)": ["Kasumi", "Misty"],
    "Pierre (Brock)": ["Takeshi", "Brock"],
    "Miaouss": ["Nyarth", "Meowth"],
    "Professeur Chen": ["Okido Yukinari", "Professor Oak"],
    "Téa Gardner": ["Anzu Mazaki", "Téa Gardner"],
    "Joey Wheeler": ["Katsuya Jonouchi", "Joey Wheeler"],
    "Seto Kaiba": ["Seto Kaiba"],
    "Yami Yugi": ["Yami Yuugi", "Yami Yugi"],
    "Son Goku": ["Gokuu Son", "Goku"],
    "Son Gohan": ["Gohan Son", "Gohan"],
    "Krilin": ["Kuririn", "Krillin"],
    "Freezer": ["Freeza", "Frieza"],
    "Majin Buu": ["Majin Buu", "Buu"],
    "Mr. Satan": ["Mr Satan"],
    "Princesse Mononoké (San)": ["San", "Princess Mononoke"],
    "Howl (Hauru)": ["Howl", "Hauru"],
    "Sophie Hatter": ["Sophie"],
    "Chihiro Ogino": ["Chihiro"],
    "Nausicaä": ["Nausicaa"],
    "Totoro": ["Totoro"],
    "Haute Elfe Archère": ["High Elf Archer", "Yousei Yunde"],
    "Nain Chaman": ["Dwarf Shaman"],
    "Homme-Lézard Prêtre": ["Lizard Priest"],
    "Goblin Slayer": ["Goblin Slayer"],
    "Prêtresse": ["Priestess", "Onna Shinkan"],
    "Vachère": ["Cow Girl", "Ushikai Musume"],
    "Fille de la Guilde": ["Guild Girl", "Uketsuke-jou"],
    "Turbo-Mémé": ["Turbo Granny", "Turbo Babaa"],
    "Ken Takakura (Okarun)": ["Okarun", "Ken Takakura"],
    "Bond Forger": ["Bond"],
    "Anya Forger": ["Anya Forger", "Anya"],
    "All Might": ["All Might", "Toshinori Yagi"],
    "Endeavor": ["Endeavor", "Enji Todoroki"],
    "L Lawliet": ["L", "L Lawliet"],
    "Mello": ["Mello", "Mihael Keehl"],
    "Near": ["Near", "Nate River"],
    "C.C.": ["C.C."],
    "Kallen Stadtfeld": ["Kallen Kouzuki", "Kallen Stadtfeld"],
    "Lelouch Lamperouge": ["Lelouch Lamperouge", "Lelouch vi Britannia"],
    "Pen Pen": ["Pen Pen", "Penpen"],
    "Asuka Langley Soryu": ["Asuka Langley Soryu", "Asuka Langley Souryuu"],
    "Shinji Ikari": ["Shinji Ikari"],
    "Mark Evans (Endou Mamoru)": ["Mamoru Endou", "Mark Evans"],
    "Axel Blaze (Gouenji Shuuya)": ["Shuuya Gouenji", "Axel Blaze"],
    "Jude Sharp (Kidou Yuuto)": ["Yuuto Kidou", "Jude Sharp"],
    "Shawn Froste (Fubuki Shirou)": ["Shirou Fubuki", "Shawn Froste"],
    "Ryo Saeba (Nicky Larson)": ["Ryo Saeba"],
    "Kaori Makimura (Laura)": ["Kaori Makimura"],
    "Umibozu (Mammouth)": ["Umibozu"],
    "Saeko Nogami (Hélène)": ["Saeko Nogami"],
    "Actarus (Duke Fleed)": ["Duke Fleed", "Actarus"],
    "Alcor (Koji Kabuto)": ["Kouji Kabuto", "Koji Kabuto"],
    "Arsène Lupin III": ["Arsene Lupin III", "Lupin III"],
    "Daisuke Jigen": ["Daisuke Jigen"],
    "Goemon Ishikawa XIII": ["Goemon Ishikawa"],
    "Inspecteur Zenigata": ["Kouichi Zenigata", "Zenigata"],
    "Albator (Harlock)": ["Harlock", "Captain Harlock"],
    "Tam (Hitomi Kisugi)": ["Hitomi Kisugi"],
    "Lum (Lamu)": ["Lum"],
    "Oscar François de Jarjayes": ["Oscar Francois de Jarjayes"],
    "Jeanne d'Arc": ["Jeanne d'Arc", "Jeanne"],
    "Gally (Alita)": ["Gally", "Alita"],
    "Edward Wong": ["Ed", "Edward Wong Hau Pepelu Tivrusky IV"],
    "Ein": ["Ein"],
    "Spike Spiegel": ["Spike Spiegel"],
    "Holo": ["Holo"],
    "Kraft Lawrence": ["Kraft Lawrence"],
    "Rimuru Tempest": ["Rimuru Tempest", "Rimuru"],
    "Ainz Ooal Gown": ["Ainz Ooal Gown", "Momonga"],
    "Saitama": ["Saitama"],
    "Genos": ["Genos"],
    "Tatsumaki": ["Tatsumaki"],
    "Fubuki": ["Fubuki"],
    "Boros": ["Boros"],
    "Kirito": ["Kirito", "Kazuto Kirigaya"],
    "Asuna Yuuki": ["Asuna Yuuki", "Asuna"],
    "Light Yagami": ["Light Yagami"],
    "Ryuk": ["Ryuk"],
    "Eren Yeager": ["Eren Yeager"],
    "Mikasa Ackerman": ["Mikasa Ackerman"],
    "Armin Arlert": ["Armin Arlert"],
    "Historia Reiss": ["Historia Reiss", "Krista Lenz"],
    "Tanjiro Kamado": ["Tanjirou Kamado", "Tanjiro Kamado"],
    "Nezuko Kamado": ["Nezuko Kamado"],
    "Zenitsu Agatsuma": ["Zenitsu Agatsuma"],
    "Inosuke Hashibira": ["Inosuke Hashibira"],
    "Kyojuro Rengoku": ["Kyoujurou Rengoku", "Kyojuro Rengoku"],
    "Satoru Gojo": ["Satoru Gojou", "Satoru Gojo"],
    "Yuji Itadori": ["Yuuji Itadori", "Yuji Itadori"],
    "Megumi Fushiguro": ["Megumi Fushiguro"],
    "Nobara Kugisaki": ["Nobara Kugisaki"],
    "Izuku Midoriya": ["Izuku Midoriya"],
    "Katsuki Bakugo": ["Katsuki Bakugou", "Katsuki Bakugo"],
    "Shoto Todoroki": ["Shouto Todoroki", "Shoto Todoroki"],
    "Ochaco Uraraka": ["Ochaco Uraraka"],
    "Manjiro Sano (Mikey)": ["Manjirou Sano", "Mikey"],
    "Ken Ryuguji (Draken)": ["Ken Ryuuguuji", "Draken"],
    "Koro-sensei": ["Koro-sensei"],
    "Shigeo Kageyama (Mob)": ["Shigeo Kageyama", "Mob"],
    "Dimple (Ekubo)": ["Ekubo", "Dimple"],
    "Hitori Gotoh (Bocchi)": ["Hitori Gotou", "Bocchi"],
    "Mao Mao": ["Maomao", "Mao Mao"],
    "Sung Jin-Woo": ["Sung Jin-Woo", "Jinwoo Sung"],
    "Conan Edogawa": ["Conan Edogawa"],
    "Kogoro Mouri": ["Kogorou Mouri", "Kogoro Mouri"],
    "Ai Haibara": ["Ai Haibara"],
    "Kaito Kid": ["Kaito Kid", "Kaito Kuroba"],
    "Shinichi Kudo": ["Shinichi Kudou", "Shinichi Kudo"],
    "Ran Mouri": ["Ran Mouri"],
    "Heiji Hattori": ["Heiji Hattori"],
    "Poséidon": ["Poseidon"],
    "Hadès": ["Hades"],
    "Jack l'Éventreur": ["Jack the Ripper"],
    "Bouddha": ["Buddha"],
    "Göll": ["Goll"],
    "Sasaki Kojiro": ["Sasaki Kojirou", "Kojiro Sasaki"],
    "Vénusia": ["Maria Grace Fleed"],
    "Actarus": ["Duke Fleed"],
    "Mu du Bélier": ["Mu"],
    "Saga des Gémeaux": ["Saga"],
    "Shaka de la Vierge": ["Shaka"],
    "Milo du Scorpion": ["Milo"],
    "Saori Kido (Athéna)": ["Saori Kido", "Athena"],
    "Seiya": ["Seiya"],
    "Shiryu": ["Shiryu"],
    "Hyoga": ["Hyoga"],
    "Shun": ["Shun"],
    "Ikki": ["Ikki"],
    "Usagi Tsukino": ["Usagi Tsukino"],
    "Chibiusa": ["Chibiusa"],
    "Kerobero": ["Kero", "Cerberus"],
    "Shaolan Li": ["Syaoran Li", "Shaoran Li"],
    "Kenshin Himura": ["Kenshin Himura"],
    "Inuyasha": ["Inuyasha"],
    "Kagome Higurashi": ["Kagome Higurashi"],
    "Natsu Dragneel": ["Natsu Dragneel"],
    "Lucy Heartfilia": ["Lucy Heartfilia"],
    "Erza Scarlet": ["Erza Scarlet"],
    "Happy": ["Happy"],
    "Ichigo Kurosaki": ["Ichigo Kurosaki"],
    "Faris NyanNyan": ["Rumiho Akiha", "Faris NyanNyan"],
    "Aqua Hoshino": ["Aquamarine Hoshino", "Aqua"],
    "Yuki Sohma": ["Yuki Souma"],
    "Kotaro Bokuto": ["Koutarou Bokuto", "Kotaro Bokuto"],
    "Jin Mori": ["Mo-Ri Jin", "Jin Mori"],
    "Candice White Adley": ["Candice White Adley"],
    "Candy White": ["Candice White Adley", "Candy"],
    "Haruka Tenoh": ["Haruka Tenou", "Haruka Tenoh"],
    "Michiru Kaioh": ["Michiru Kaiou", "Michiru Kaioh"],
    "Professeur Agasa": ["Hiroshi Agasa", "Agasa Hiroshi"],
    "Izzy Izumi": ["Koushiro Izumi", "Izzy Izumi"],
    "Joe Kido": ["Jou Kido", "Joe Kido"],
    "T.K. Takaishi": ["Takeru Takaishi"],
    "Jaden Yuki": ["Judai Yuki", "Jaden Yuki"],
    "Eto Yoshimura": ["Eto Yoshimura", "Sen Takatsuki"],
    "Zeref Dragneel": ["Zeref", "Zeref Dragneel"],
    "Pierrot Le Fou": ["Mad Pierrot", "Pierrot"],
    "Matahachi Hon'iden": ["Matahachi Honiden"],
    "Xavier Foster": ["Hiroto Kiyama", "Xavier Foster"],
    "Red": ["Red"],
    "Liz Thompson": ["Liz Thompson", "Liz"],
    "Patty Thompson": ["Patty Thompson", "Patty"],
    "Sœur Krone": ["Krone", "Sister Krone"],
    "Kurami Zell": ["Kurami Zell", "Kurami"],
    "Fiel Nirvalen": ["Fiel Nirvalen", "Fiel"],
    "Papagane": ["Papagane"],
    "Gorou Amemiya": ["Gorou Amemiya", "Goro Amemiya"],
    "Loumen": ["Loumen", "Luomen"],
    "Albert d'Andrésy": ["Albert", "Albert d Andresy"],
    "Mamo": ["Mamo"],
    "Colonel Shikishima": ["Shikishima", "Colonel Shikishima"],
    "Saito": ["Saito"],
    "Fyodor Dostoevsky": ["Fyodor Dostoyevsky", "Fyodor D", "Fyodor"],
    "Baldroy": ["Baldroy", "Bardroy"],
    "Orter Madl": ["Orter Madl", "Orter Mádl"],
    "Karyo Ten": ["Ka Ryo Ten", "Karyoten"],
    "Riboku": ["Ri Boku", "Riboku"],
    "Aza Toma": ["Touma Aza", "Aza Touma"],
    "Sosuke Yamazaki": ["Sousuke Yamazaki"],
    "Goro Shigeno": ["Gorou Shigeno"],
    "Jack Hanma": ["Jack Hanma"],
    "Brunehilde": ["Brunhilde", "Brunhild"],
    "Hikaru Ichijyo": ["Hikaru Ichijou", "Hikaru Ichijyo"],
    "Kiyo Takamine": ["Kiyo Takamine", "Kiyomaro Takamine"],
    "Shea Haulia": ["Shea Haulia", "Haulia Shea"],
    "Shuichi Natori": ["Shuichi Natori", "Natori Shuichi"],
    "Dan Kuso": ["Dan Kuso", "Dan"],
    "Kazama": ["Kazama Tooru", "Toru Kazama"],
    "Nene": ["Nene Sakurada", "Nene"],
    "Professeur Ochanomizu": ["Ochanomizu", "Professor Ochanomizu"],
    "Terry Grandchester": ["Terrence G. Grandchester", "Terry Grandchester"],
    "Anthony Brown": ["Anthony Brower", "Anthony Brown"],
    "Annie Britter": ["Annie Brighton", "Annie Britter"],
    "Charlie Spring": ["Charlie Spring"],
    "Yoo Mira": ["Mi-Ra Yu", "Mira Yoo"],
    "Sang Mandeok": ["Mandeok Sang"],
    "Yoo Sangah": ["Sangah Yoo", "Yoo Sangah"],
    "Ray Kon": ["Rei Kon", "Ray Kon"],
    "Gingka Hagane": ["Gingka Hagane"],
    "Marucho Marukura": ["Marucho", "Marukura Chouji"],
    "Drago": ["Drago"],
    "Boruto Code": ["Code"],
    "Tenma": ["Tenma"],
    "Sieg Hart": ["Sieg Hart", "Sieghart"],
    "Sherry Belmont": ["Sherry Belmont"],
    "Colombine": ["Colombina", "Colombine"],
    "Mitsuhide Rouan": ["Mitsuhide Rouen", "Mitsuhide Louen"],
    "Nao-chan": ["Nao"],
    "Mayor Rose": ["Rose"],
    "Director Ton": ["Ton", "Director Ton"],
    "Le Contrôleur": ["Conductor"],
    "Capitaine Nemo": ["Nemo", "Captain Nemo"],
    "Pichu": ["Pichu"],
    "Ito Ittosai": ["Ittousai Itou", "Ito Ittosai"],
    "Sojo": ["Genichi Soujou", "Soujou"],
    "Riyo": ["Riyou Reaper", "Riyo"],
    "Hikaru Ichijyo": ["Hikaru Ichijou"],
    "Jack Hanma": ["Hanma Jack", "Jack Hanma"],
    "Shea Haulia": ["Haulia Shea", "Shea"],
    "Gingka Hagane": ["Hagane Ginga", "Gingka Hagane"],
    "Aza Toma": ["Touma Aza", "Aza Choubei"],
    "Colombine": ["Colombina"],
    "Professeur Yumi": ["Yumi", "Professor Yumi"],
    "Dan Kuso": ["Dan Kuso"],
    "Drago": ["Dragonoid", "Drago"],
    "Rintaro Okabe": ["Rintarou Okabe"],
    "Hinata Hyuga": ["Hinata Hyuuga"],
    "Monkey D. Luffy": ["Luffy Monkey", "Monkey D. Luffy"],
    "Roronoa Zoro": ["Zoro Roronoa", "Roronoa Zoro"],
    "Tony Tony Chopper": ["Chopper Tony Tony", "Tony Tony Chopper"],
    "Nico Robin": ["Robin Nico", "Nico Robin"],
    "Portgas D. Ace": ["Ace"],
    "Trafalgar Law": ["Law"],
    "Boa Hancock": ["Hancock"],
    "Sanji": ["Sanji"],
    "Nami": ["Nami"],
}

WIKI_TITLE_FIXES = {
    "Cléopâtre": ["Cléopâtre VII", "Cleopatra"],
    "Galilée": ["Galilée (savant)", "Galileo Galilei"],
    "Raphaël": ["Raphaël (peintre)", "Raphael"],
    "Barberousse": ["Frédéric Barberousse", "Frederick I, Holy Roman Emperor"],
    "Saint Louis": ["Louis IX", "Louis IX of France"],
    "Auguste": ["Auguste", "Augustus"],
    "Bouddha": ["Bouddha", "Gautama Buddha"],
    "Jésus de Nazareth": ["Jésus de Nazareth", "Jesus"],
    "Mahomet": ["Mahomet", "Muhammad"],
    "Zénobie": ["Zénobie", "Zenobia"],
    "Hammurabi": ["Hammurabi", "Hammurabi"],
    "Ragnar Lothbrok": ["Ragnar Lodbrok", "Ragnar Lodbrok"],
    "Leif Erikson": ["Leif Erikson", "Leif Erikson"],
    "Reine Victoria": ["Victoria (reine)", "Queen Victoria"],
    "François Ier": ["François Ier (roi de France)", "Francis I of France"],
    "Henri IV": ["Henri IV (roi de France)", "Henry IV of France"],
    "Henri VIII": ["Henri VIII", "Henry VIII"],
    "Élisabeth Ière": ["Élisabeth Ire (reine d'Angleterre)", "Elizabeth I"],
    "Marie Stuart": ["Marie Stuart (reine d'Écosse)", "Mary, Queen of Scots"],
    "Catherine de Médicis": ["Catherine de Médicis", "Catherine de' Medici"],
    "Louis XIV": ["Louis XIV", "Louis XIV"],
    "Louis XVI": ["Louis XVI", "Louis XVI"],
    "Napoléon III": ["Napoléon III", "Napoleon III"],
    "Pierre le Grand": ["Pierre Ier le Grand", "Peter the Great"],
    "Catherine II de Russie": ["Catherine II", "Catherine the Great"],
    "Guillaume le Conquérant": ["Guillaume le Conquérant", "William the Conqueror"],
    "Richard Cœur de Lion": ["Richard Cœur de Lion", "Richard I of England"],
    "Charles Martel": ["Charles Martel", "Charles Martel"],
    "Philippe Auguste": ["Philippe Auguste", "Philip II of France"],
    "Hugues Capet": ["Hugues Capet", "Hugh Capet"],
    "Soliman le Magnifique": ["Soliman le Magnifique", "Suleiman the Magnificent"],
    "Vlad l'Empaleur": ["Vlad l'Empaleur", "Vlad the Impaler"],
    "William Wallace": ["William Wallace", "William Wallace"],
    "Robert Bruce": ["Robert Ier (roi d'Écosse)", "Robert the Bruce"],
    "Gengis Khan": ["Gengis Khan", "Genghis Khan"],
    "Kubilaï Khan": ["Kubilai Khan", "Kublai Khan"],
    "Tamerlan": ["Tamerlan", "Timur"],
    "Alexandre le Grand": ["Alexandre le Grand", "Alexander the Great"],
    "Jules César": ["Jules César", "Julius Caesar"],
    "Néron": ["Néron", "Nero"],
    "Caligula": ["Caligula", "Caligula"],
    "Constantin Ier": ["Constantin Ier (empereur romain)", "Constantine the Great"],
    "Clovis Ier": ["Clovis Ier", "Clovis I"],
    "Toutânkhamon": ["Toutânkhamon", "Tutankhamun"],
    "Ramsès II": ["Ramsès II", "Ramesses II"],
    "Qin Shi Huang": ["Qin Shi Huang", "Qin Shi Huang"],
    "Sun Tzu": ["Sun Tzu", "Sun Tzu"],
    "Lao Tseu": ["Lao Tseu", "Laozi"],
    "Attila le Hun": ["Attila", "Attila"],
    "Boudicca": ["Boudica", "Boudica"],
    "Hypatie d'Alexandrie": ["Hypatie", "Hypatia"],
    "Darius Ier": ["Darius Ier", "Darius the Great"],
    "Xerxès Ier": ["Xerxès Ier", "Xerxes I"],
    "Léonidas Ier": ["Léonidas Ier", "Leonidas I"],
    "Cyrus le Grand": ["Cyrus le Grand", "Cyrus the Great"],
    "Hannibal Barca": ["Hannibal Barca", "Hannibal"],
    "Vercingétorix": ["Vercingétorix", "Vercingetorix"],
    "Marc Aurèle": ["Marc Aurèle", "Marcus Aurelius"],
    "Thomas d'Aquin": ["Thomas d'Aquin", "Thomas Aquinas"],
    "Avicenne": ["Avicenne", "Avicenna"],
    "Averroès": ["Averroès", "Averroes"],
    "Ibn Battuta": ["Ibn Battuta", "Ibn Battuta"],
    "Mansa Moussa": ["Mansa Moussa", "Mansa Musa"],
    "Haroun al-Rachid": ["Haroun ar-Rachid", "Harun al-Rashid"],
    "Rollon": ["Rollon", "Rollo"],
    "Mehmed II": ["Mehmed II", "Mehmed the Conqueror"],
    "Nicolas Copernic": ["Nicolas Copernic", "Nicolaus Copernicus"],
    "Fernand de Magellan": ["Fernand de Magellan", "Ferdinand Magellan"],
    "Vasco de Gama": ["Vasco de Gama", "Vasco da Gama"],
    "Hernán Cortés": ["Hernán Cortés", "Hernán Cortés"],
    "Miguel de Cervantes": ["Miguel de Cervantes", "Miguel de Cervantes"],
    "Jean-Sébastien Bach": ["Jean-Sébastien Bach", "Johann Sebastian Bach"],
    "Ludwig van Beethoven": ["Ludwig van Beethoven", "Ludwig van Beethoven"],
    "Georges Danton": ["Georges Danton", "Georges Danton"],
    "Jean-Paul Marat": ["Jean-Paul Marat", "Jean-Paul Marat"],
    "Maximilien de Robespierre": ["Maximilien de Robespierre", "Maximilien Robespierre"],
    "Olympe de Gouges": ["Olympe de Gouges", "Olympe de Gouges"],
    "Toussaint Louverture": ["Toussaint Louverture", "Toussaint Louverture"],
    "Chaka Zoulou": ["Chaka Zoulou", "Shaka"],
    "Napoléon Bonaparte": ["Napoléon Bonaparte", "Napoleon"],
    "Charles Darwin": ["Charles Darwin", "Charles Darwin"],
    "Léon Tolstoï": ["Léon Tolstoï", "Leo Tolstoy"],
    "Fiodor Dostoïevski": ["Fiodor Dostoïevski", "Fyodor Dostoevsky"],
    "Piotr Ilitch Tchaïkovski": ["Piotr Ilitch Tchaïkovski", "Pyotr Ilyich Tchaikovsky"],
    "Simón Bolívar": ["Simón Bolívar", "Simón Bolívar"],
    "Empereur Meiji": ["Mutsuhito", "Emperor Meiji"],
    "Samory Touré": ["Samory Touré", "Samori Ture"],
    "Béhanzin": ["Béhanzin", "Behanzin"],
    "Charles de Gaulle": ["Charles de Gaulle", "Charles de Gaulle"],
    "Franklin D. Roosevelt": ["Franklin Delano Roosevelt", "Franklin D. Roosevelt"],
    "Martin Luther King Jr.": ["Martin Luther King", "Martin Luther King Jr."],
    "Mère Teresa": ["Mère Teresa", "Mother Teresa"],
    "Che Guevara": ["Che Guevara", "Che Guevara"],
    "Mao Zedong": ["Mao Zedong", "Mao Zedong"],
    "Lénine": ["Vladimir Ilitch Lénine", "Vladimir Lenin"],
    "Joseph Staline": ["Joseph Staline", "Joseph Stalin"],
    "Mikhaïl Gorbatchev": ["Mikhaïl Gorbatchev", "Mikhail Gorbachev"],
    "Adolf Hitler": ["Adolf Hitler", "Adolf Hitler"],
    "Ho Chi Minh": ["Hô Chi Minh", "Ho Chi Minh"],
    "Patrice Lumumba": ["Patrice Lumumba", "Patrice Lumumba"],
    "Thomas Sankara": ["Thomas Sankara", "Thomas Sankara"],
    "Félix Houphouët-Boigny": ["Félix Houphouët-Boigny", "Félix Houphouët-Boigny"],
    "Léopold Sédar Senghor": ["Léopold Sédar Senghor", "Léopold Sédar Senghor"],
    "Haïlé Sélassié": ["Haïlé Sélassié", "Haile Selassie"],
    "Gamal Abdel Nasser": ["Gamal Abdel Nasser", "Gamal Abdel Nasser"],
    "Yasser Arafat": ["Yasser Arafat", "Yasser Arafat"],
    "Youri Gagarine": ["Youri Gagarine", "Yuri Gagarin"],
    "Frères Wright": ["Orville et Wilbur Wright", "Wright brothers"],
    "Mohamed Ali": ["Mohamed Ali", "Muhammad Ali"],
    "Pelé": ["Pelé", "Pelé"],
    "Princesse Diana": ["Diana Spencer", "Diana, Princess of Wales"],
    "Salvador Dalí": ["Salvador Dalí", "Salvador Dalí"],
    "Andy Warhol": ["Andy Warhol", "Andy Warhol"],
    "Brian Cox": ["Brian Cox (physicien)", "Brian Cox (physicist)"],
    "Chris Evans": ["Chris Evans (acteur)", "Chris Evans (actor)"],
    "Tom Holland": ["Tom Holland (acteur)", "Tom Holland"],
    "Drake": ["Drake (chanteur)", "Drake (musician)"],
    "Jul": ["Jul (rappeur)", "Jul (rapper)"],
    "Angèle": ["Angèle (chanteuse)", "Angèle (singer)"],
    "SCH": ["SCH (rappeur)", "SCH (rapper)"],
    "Ninho": ["Ninho (rappeur)", "Ninho (rapper)"],
    "Niska": ["Niska (rappeur)", "Niska"],
    "Gims": ["Gims", "Gims"],
    "Booba": ["Booba", "Booba"],
    "Damso": ["Damso", "Damso"],
    "BTS": ["BTS", "BTS"],
    "BLACKPINK": ["Blackpink", "Blackpink"],
    "Kanye West": ["Kanye West", "Kanye West"],
    "The Weeknd": ["The Weeknd", "The Weeknd"],
    "Dwayne Johnson": ["Dwayne Johnson", "Dwayne Johnson"],
    "Charles Leclerc": ["Charles Leclerc", "Charles Leclerc"],
    "Jon Jones": ["Jon Jones (combattant)", "Jon Jones"],
    "Ninja": ["Ninja (streamer)", "Ninja (gamer)"],
    "Cyprien": ["Cyprien (vidéaste)", "Cyprien"],
    "Norman": ["Norman Thavaud", "Norman Thavaud"],
    "Domingo": ["Pierre-Alexis Bizot", "Domingo (streamer)"],
    "Billy": ["RebeuDeter", "Billy (RebeuDeter)"],
    "Anyme": ["Anyme023", "Anyme"],
    "Roi Charles III": ["Charles III (roi du Royaume-Uni)", "Charles III"],
    "Prince William": ["William de Galles", "William, Prince of Wales"],
    "Kate Middleton": ["Catherine (princesse de Galles)", "Catherine, Princess of Wales"],
    "Prince Harry": ["Harry (duc de Sussex)", "Prince Harry, Duke of Sussex"],
    "Meghan Markle": ["Meghan Markle", "Meghan, Duchess of Sussex"],
    "Pape François": ["François (pape)", "Pope Francis"],
    "Dalaï-Lama": ["Tenzin Gyatso", "14th Dalai Lama"],
    "Benjamin Netanyahou": ["Benyamin Netanyahou", "Benjamin Netanyahu"],
    "Vladimir Poutine": ["Vladimir Poutine", "Vladimir Putin"],
    "Volodymyr Zelensky": ["Volodymyr Zelensky", "Volodymyr Zelenskyy"],
    "Alassane Ouattara": ["Alassane Ouattara", "Alassane Ouattara"],
    "Bassirou Diomaye Faye": ["Bassirou Diomaye Faye", "Bassirou Diomaye Faye"],
    "Ibrahim Traoré": ["Ibrahim Traoré", "Ibrahim Traoré"],
    "Magic System": ["Magic System", "Magic System"],
    "MrBeast": ["MrBeast", "MrBeast"],
    "PewDiePie": ["PewDiePie", "PewDiePie"],
    "IShowSpeed": ["IShowSpeed", "IShowSpeed"],
    "Squeezie": ["Squeezie", "Squeezie"],
    "Michou": ["Michou (vidéaste)", "Michou"],
    "Inoxtag": ["Inoxtag", "Inoxtag"],
    "Gotaga": ["Gotaga", "Gotaga"],
    "AmineMaTue": ["AmineMaTue", "AmineMaTue"],
    "Kameto": ["Kameto", "Kameto"],
    "Mister V": ["Mister V", "Mister V"],
    "Mcfly et Carlito": ["Mcfly et Carlito", "McFly & Carlito"],
    "Tibo InShape": ["Tibo InShape", "Tibo InShape"],
    "Léna Situations": ["Léna Situations", "Lena Situations"],
    "Joueur du Grenier": ["Joueur du Grenier", "Joueur du Grenier"],
    "Antoine Daniel": ["Antoine Daniel", "Antoine Daniel"],
    "MisterMV": ["MisterMV", "MisterMV"],
    "ZeratoR": ["ZeratoR", "ZeratoR"],
    "HugoDécrypte": ["HugoDécrypte", "HugoDécrypte"],
    "Dr Nozman": ["Dr Nozman", "Dr Nozman"],
    "Observateur Ébène": ["Observateur Ébène", "Observateur Ébène"],
    "Gohou Michel": ["Michel Gohou", "Michel Gohou"],
    "Digbeu Cravate": ["Digbeu Cravate", "Digbeu Cravate"],
    "Patrick Mahomes": ["Patrick Mahomes", "Patrick Mahomes"],
    "Hayao Miyazaki": ["Hayao Miyazaki", "Hayao Miyazaki"],
    "Hans Zimmer": ["Hans Zimmer", "Hans Zimmer"],
    "Cyril Lignac": ["Cyril Lignac", "Cyril Lignac"],
    "KSI": ["KSI (youtuber)", "KSI"],
    "xQc": ["xQc", "xQc"],
    "Pokimane": ["Pokimane", "Pokimane"],
    "Markiplier": ["Markiplier", "Markiplier"],
    "Kai Cenat": ["Kai Cenat", "Kai Cenat"],
    "Khaby Lame": ["Khaby Lame", "Khaby Lame"],
    "Stromae": ["Stromae", "Stromae"],
    "Aya Nakamura": ["Aya Nakamura", "Aya Nakamura"],
    "Orelsan": ["Orelsan", "Orelsan"],
    "Dadju": ["Dadju", "Dadju"],
    "Tayc": ["Tayc", "Tayc"],
    "Didi B": ["Didi B", "Didi B"],
    "Himra": ["Himra", "Himra"],
    "Rema": ["Rema (musician)", "Rema"],
    "Tems": ["Tems (singer)", "Tems"],
    "DJ Snake": ["DJ Snake", "DJ Snake"],
    "Burna Boy": ["Burna Boy", "Burna Boy"],
    "Wizkid": ["Wizkid", "Wizkid"],
    "Davido": ["Davido", "Davido"],
}

THEME_HINTS = {
    "cinema": ["acteur", "actrice", "actor", "réalisateur"],
    "musique": ["chanteur", "chanteuse", "rappeur", "singer", "rapper"],
    "sport": ["footballeur", "joueur", "sportif", "athlete"],
    "internet": ["vidéaste", "youtubeur", "streamer", "humoriste"],
    "tech": ["entrepreneur", "informaticien", "scientifique"],
    "informatique": ["entrepreneur", "informaticien"],
    "public": ["personnalité", "politique"],
    "sciences-politique": ["scientifique", "politique"],
    "affaires": ["entrepreneur", "homme d'affaires"],
}


class Http:
    def __init__(self) -> None:
        self.last_anilist = 0.0
        self.last_wiki = 0.0
        self.jikan_ok: bool | None = None

    def request(self, url: str, data: bytes | None = None, headers: dict | None = None, timeout: int = 20):
        hdrs = {"User-Agent": UA, "Accept": "application/json"}
        if headers:
            hdrs.update(headers)
        req = urllib.request.Request(url, data=data, headers=hdrs)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, dict(resp.headers), resp.read()
        except urllib.error.HTTPError as exc:
            body = exc.read() if exc.fp else b""
            return exc.code, dict(exc.headers or {}), body
        except Exception as exc:
            return None, {}, str(exc).encode()

    def anilist(self, query: str, variables: dict | None = None) -> dict | None:
        for attempt in range(6):
            wait = ANILIST_GAP - (time.time() - self.last_anilist)
            if wait > 0:
                time.sleep(wait)
            payload = json.dumps({"query": query, "variables": variables or {}}).encode()
            status, headers, body = self.request(
                "https://graphql.anilist.co",
                data=payload,
                headers={"Content-Type": "application/json"},
            )
            self.last_anilist = time.time()
            if status == 429:
                retry = headers.get("Retry-After") or headers.get("retry-after") or "60"
                try:
                    delay = max(5, int(float(retry)))
                except ValueError:
                    delay = 60
                print(f"  AniList 429, sleep {delay}s", flush=True)
                time.sleep(delay)
                continue
            if status == 404:
                return {"data": None}
            if status != 200:
                time.sleep(2 + attempt)
                continue
            try:
                return json.loads(body.decode())
            except Exception:
                return None
        return None

    def wiki_get(self, url: str) -> dict | None:
        for attempt in range(5):
            wait = WIKI_GAP - (time.time() - self.last_wiki)
            if wait > 0:
                time.sleep(wait)
            status, headers, body = self.request(url)
            self.last_wiki = time.time()
            if status == 429:
                time.sleep(5 + attempt * 3)
                continue
            if status == 404:
                return None
            if status != 200:
                time.sleep(1 + attempt)
                continue
            try:
                return json.loads(body.decode())
            except Exception:
                return None
        return None

    def jikan_available(self) -> bool:
        if self.jikan_ok is not None:
            return self.jikan_ok
        status, _, _ = self.request(
            "https://api.jikan.moe/v4/characters?q=Luffy&limit=1",
            timeout=8,
        )
        self.jikan_ok = status == 200
        print(f"Jikan available: {self.jikan_ok} (status={status})", flush=True)
        return self.jikan_ok

    def jikan(self, query: str) -> str | None:
        if not self.jikan_available():
            return None
        url = "https://api.jikan.moe/v4/characters?q=" + urllib.parse.quote(query) + "&limit=5"
        for _ in range(3):
            status, _, body = self.request(url, timeout=12)
            if status == 429:
                time.sleep(2)
                continue
            if status != 200:
                return None
            try:
                data = json.loads(body.decode()).get("data") or []
            except Exception:
                return None
            for item in data:
                images = (item.get("images") or {}).get("jpg") or {}
                image = images.get("image_url") or images.get("large_image_url")
                if image and "questionmark" not in image:
                    return clean_url(image)
            return None
        return None


def clean_url(url: str | None) -> str | None:
    if not url or url == "null":
        return None
    url = url.strip()
    if not url.startswith("http"):
        return None
    if "anilist.co" in url and "default" in url:
        return None
    parsed = urllib.parse.urlsplit(url)
    # Drop tracking query params from Wikimedia thumbnails.
    if "wikimedia.org" in parsed.netloc or "wikipedia.org" in parsed.netloc:
        url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))
    return url


def strip_period(text: str) -> str:
    return text[:-1].rstrip() if text.endswith(".") else text


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.lower()
    text = text.replace("œ", "oe").replace("æ", "ae")
    text = text.replace("-", "")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def fold_romaji(text: str) -> str:
    text = norm(text)
    for src, dst in (("ou", "o"), ("uu", "u"), ("oo", "o"), ("aa", "a"), ("ee", "e"), ("ii", "i"), ("oh", "o")):
        text = text.replace(src, dst)
    return text


def tokens(text: str) -> set[str]:
    folded = fold_romaji(text)
    return {tok for tok in folded.split() if len(tok) > 1}


def name_variants(name: str) -> list[str]:
    variants = []
    raw = strip_period(name).strip()
    variants.append(raw)
    before = raw.split(" (")[0].strip()
    if before:
        variants.append(before)
    inside = ""
    if "(" in raw and ")" in raw:
        inside = raw[raw.find("(") + 1 : raw.rfind(")")].strip()
        if inside:
            variants.append(inside)
    for alias in CHARACTER_ALIASES.get(raw, []) + CHARACTER_ALIASES.get(before, []):
        variants.append(alias)
    # unique preserve order
    out = []
    seen = set()
    for item in variants:
        key = item.lower()
        if item and key not in seen:
            seen.add(key)
            out.append(item)
    return out


def work_queries(title: str) -> list[str]:
    queries = []
    queries.extend(WORK_ALIASES.get(title, []))
    queries.append(title)
    if "(" in title and ")" in title:
        inside = title[title.find("(") + 1 : title.rfind(")")].strip()
        before = title.split(" (")[0].strip()
        queries.append(inside)
        queries.append(before)
    out = []
    seen = set()
    for item in queries:
        key = item.lower().strip()
        if item and key not in seen:
            seen.add(key)
            out.append(item.strip())
    return out


def candidate_names(node: dict) -> list[str]:
    name = node.get("name") or {}
    values = [name.get("full"), name.get("native")]
    values.extend(name.get("alternative") or [])
    return [v for v in values if v]


def best_name_score(queries: list[str], names: list[str]) -> int:
    best = 0
    for query in queries:
        q_norm = fold_romaji(query)
        q_tokens = tokens(query)
        if not q_norm:
            continue
        for cand in names:
            c_norm = fold_romaji(cand)
            c_tokens = tokens(cand)
            if not c_norm:
                continue
            if q_norm == c_norm:
                return 100
            if q_tokens and q_tokens == c_tokens:
                best = max(best, 96)
            elif q_tokens and c_tokens and q_tokens <= c_tokens and len(q_tokens) >= 2:
                best = max(best, 88)
            elif q_tokens and c_tokens and c_tokens <= q_tokens and len(c_tokens) >= 2:
                best = max(best, 84)
            elif q_tokens and c_tokens and len(q_tokens & c_tokens) >= 2:
                best = max(best, 78)
            elif q_norm in c_norm or c_norm in q_norm:
                # Avoid short accidental contains, e.g. Manji / Manjirou.
                if min(len(q_norm), len(c_norm)) >= 5:
                    best = max(best, 70)
            elif q_tokens and c_tokens and q_tokens & c_tokens and min(len(q_tokens), len(c_tokens)) == 1:
                only = next(iter(q_tokens if len(q_tokens) == 1 else c_tokens))
                if len(only) >= 4 and (q_tokens <= c_tokens or c_tokens <= q_tokens):
                    best = max(best, 74)
    return best


def work_matches(queries: list[str], media_titles: list[str]) -> bool:
    q_norms = [norm(q) for q in queries if norm(q)]
    t_norms = [norm(t) for t in media_titles if t]
    for q in q_norms:
        q_tokens = set(q.split())
        for t in t_norms:
            if not t:
                continue
            if q == t or q in t or t in q:
                return True
            t_tokens = set(t.split())
            shared = {tok for tok in (q_tokens & t_tokens) if len(tok) >= 4}
            if shared:
                return True
    return False


def load_cache() -> dict:
    if CACHE_PATH.exists():
        try:
            return json.loads(CACHE_PATH.read_text())
        except Exception:
            return {}
    return {}


def save_cache(cache: dict) -> None:
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False))


MEDIA_QUERY = """
query ($s: String) {
  Page(perPage: 5) {
    media(search: $s) {
      id
      type
      title { romaji english native }
      characters(page: 1, perPage: 25, sort: [ROLE, RELEVANCE]) {
        pageInfo { hasNextPage currentPage }
        edges { role node { id name { full alternative native } image { large } } }
      }
    }
  }
}
"""

MEDIA_PAGE_QUERY = """
query ($id: Int, $page: Int) {
  Media(id: $id) {
    characters(page: $page, perPage: 25, sort: [ROLE, RELEVANCE]) {
      pageInfo { hasNextPage currentPage }
      edges { role node { id name { full alternative native } image { large } } }
    }
  }
}
"""

CHAR_QUERY = """
query ($s: String) {
  Page(perPage: 8) {
    characters(search: $s) {
      id
      name { full alternative native }
      image { large }
      media(perPage: 6) { nodes { title { romaji english native } } }
    }
  }
}
"""


def _work_cache_entry(cache: dict, title: str) -> dict:
    key = f"work::{title}"
    raw = cache.get(key)
    if isinstance(raw, list):
        return {"id": None, "edges": raw, "pages": 4, "hasNext": False}
    if isinstance(raw, dict):
        return raw
    return {}


def fetch_work_characters(http: Http, title: str, cache: dict, pages: int = 1) -> list[dict]:
    key = f"work::{title}"
    entry = _work_cache_entry(cache, title)
    if entry.get("edges") is not None and entry.get("pages", 0) >= pages:
        return entry["edges"]
    if entry.get("edges") is not None and not entry.get("hasNext", True):
        return entry["edges"]

    characters = list(entry.get("edges") or [])
    media_id = entry.get("id")
    fetched_pages = int(entry.get("pages") or 0)
    has_next = bool(entry.get("hasNext", True))

    if not characters and media_id is None and fetched_pages == 0:
        queries = work_queries(title)
        chosen = None
        for query in queries:
            data = http.anilist(MEDIA_QUERY, {"s": query})
            media = (((data or {}).get("data") or {}).get("Page") or {}).get("media") or []
            ranked = []
            for item in media:
                titles = [
                    (item.get("title") or {}).get("romaji"),
                    (item.get("title") or {}).get("english"),
                    (item.get("title") or {}).get("native"),
                ]
                titles = [t for t in titles if t]
                score = 2 if item.get("type") == "ANIME" else 1
                if work_matches(queries, titles):
                    score += 5
                ranked.append((score, item, titles))
            ranked.sort(key=lambda row: row[0], reverse=True)
            if ranked and ranked[0][0] >= 6:
                chosen = ranked[0][1]
                break
            if ranked and chosen is None and ranked[0][0] >= 3:
                chosen = ranked[0][1]
        if chosen:
            media_id = chosen.get("id")
            characters.extend(((chosen.get("characters") or {}).get("edges")) or [])
            page_info = (chosen.get("characters") or {}).get("pageInfo") or {}
            fetched_pages = 1
            has_next = bool(page_info.get("hasNextPage"))
        else:
            fetched_pages = 1
            has_next = False

    while has_next and fetched_pages < pages and media_id:
        fetched_pages += 1
        data = http.anilist(MEDIA_PAGE_QUERY, {"id": media_id, "page": fetched_pages})
        block = (((data or {}).get("data") or {}).get("Media") or {}).get("characters") or {}
        characters.extend(block.get("edges") or [])
        has_next = bool((block.get("pageInfo") or {}).get("hasNextPage"))

    cache[key] = {"id": media_id, "edges": characters, "pages": fetched_pages, "hasNext": has_next}
    save_cache(cache)
    return characters


def match_in_work(character_name: str, edges: list[dict]) -> str | None:
    queries = name_variants(character_name)
    best = (0, None)
    for edge in edges:
        node = edge.get("node") or {}
        image = clean_url(((node.get("image") or {}).get("large")))
        if not image:
            continue
        score = best_name_score(queries, candidate_names(node))
        if edge.get("role") == "MAIN":
            score += 1
        if score > best[0]:
            best = (score, image)
    if best[0] >= 74:
        return best[1]
    return None


def search_anilist_character(http: Http, character_name: str, work_title: str) -> str | None:
    queries = name_variants(character_name)
    work_q = work_queries(work_title)
    anthology = work_title.startswith("Studios Ghibli")
    for query in queries:
        data = http.anilist(CHAR_QUERY, {"s": query})
        chars = (((data or {}).get("data") or {}).get("Page") or {}).get("characters") or []
        best = (0, None)
        for node in chars:
            image = clean_url(((node.get("image") or {}).get("large")))
            if not image:
                continue
            score = best_name_score(queries, candidate_names(node))
            media_titles = []
            for media in ((node.get("media") or {}).get("nodes") or []):
                title = media.get("title") or {}
                media_titles.extend([title.get("romaji"), title.get("english"), title.get("native")])
            if anthology or work_matches(work_q, [t for t in media_titles if t]):
                score += 12
            elif score < 96:
                score -= 20
            if score > best[0]:
                best = (score, image)
        if best[0] >= 80:
            return best[1]
    return None


def wikipedia_summary(http: Http, lang: str, title: str) -> tuple[str | None, str | None, str | None]:
    encoded = urllib.parse.quote(title.replace(" ", "_"), safe="()'!*:/,")
    data = http.wiki_get(f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{encoded}")
    if not data:
        return None, None, None
    page_type = data.get("type")
    thumb = clean_url((data.get("thumbnail") or {}).get("source"))
    original = clean_url((data.get("originalimage") or {}).get("source"))
    wikibase = data.get("wikibase_item")
    return page_type, thumb or original, wikibase


def wikipedia_search(http: Http, lang: str, query: str) -> list[str]:
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "list": "search",
            "srsearch": query,
            "srlimit": 5,
            "srnamespace": 0,
        }
    )
    data = http.wiki_get(f"https://{lang}.wikipedia.org/w/api.php?{params}")
    hits = (((data or {}).get("query") or {}).get("search")) or []
    return [hit.get("title") for hit in hits if hit.get("title")]


def wikidata_image(http: Http, item_id: str | None) -> str | None:
    if not item_id:
        return None
    data = http.wiki_get(f"https://www.wikidata.org/wiki/Special:EntityData/{item_id}.json")
    entity = ((data or {}).get("entities") or {}).get(item_id) or {}
    claims = (entity.get("claims") or {}).get("P18") or []
    if not claims:
        return None
    filename = (((claims[0].get("mainsnak") or {}).get("datavalue") or {}).get("value"))
    if not filename:
        return None
    quoted = urllib.parse.quote(filename.replace(" ", "_"))
    return f"https://commons.wikimedia.org/wiki/Special:FilePath/{quoted}?width=500"


def wiki_titles_for(name: str, wiki_title: str, extra: list[str] | None = None) -> list[str]:
    titles = []
    seeds = []
    for raw in [wiki_title, name, name.split(" (")[0]]:
        cleaned = strip_period(raw).strip()
        if cleaned:
            seeds.append(cleaned)
    # Prefer explicit disambiguation fixes before the short ambiguous title.
    for seed in seeds:
        titles.extend(WIKI_TITLE_FIXES.get(seed, []))
        titles.append(seed)
    if extra:
        titles.extend(extra)
    out = []
    seen = set()
    for title in titles:
        key = title.lower()
        if title and key not in seen:
            seen.add(key)
            out.append(title)
    return out


BAD_IMAGE_MARKERS = (
    "logo",
    "characters",
    "character_list",
    "group",
    "cover",
    "poster",
    "wikipe-tan",
    "remplacez",
    "placeholder",
    "disambig",
)


def image_looks_usable(url: str | None) -> bool:
    if not url:
        return False
    lowered = urllib.parse.unquote(url).lower()
    return not any(marker in lowered for marker in BAD_IMAGE_MARKERS)


def resolve_anime_wikipedia(http: Http, name: str, work_title: str) -> str | None:
    queries = name_variants(name)
    titles = []
    for query in queries:
        titles.extend(wiki_titles_for(query, query))
    for lang in ("en", "fr"):
        for title in titles:
            page_type, image, item = wikipedia_summary(http, lang, title)
            if page_type == "disambiguation":
                continue
            if image_looks_usable(image) and best_name_score(queries, [title]) >= 74:
                return image
            image = wikidata_image(http, item)
            if image_looks_usable(image) and best_name_score(queries, [title]) >= 74:
                return image
        for query in queries[:2]:
            for found in wikipedia_search(http, lang, f"{query} {work_title.split(' (')[0]}"):
                if best_name_score(queries, [found]) < 74:
                    continue
                page_type, image, item = wikipedia_summary(http, lang, found)
                if page_type == "disambiguation":
                    continue
                if image_looks_usable(image):
                    return image
                image = wikidata_image(http, item)
                if image_looks_usable(image):
                    return image
    return None


def resolve_wikipedia(http: Http, name: str, wiki_title: str, hints: list[str] | None = None) -> str | None:
    titles = wiki_titles_for(name, wiki_title)
    for lang in ("fr", "en"):
        for title in titles:
            page_type, image, item = wikipedia_summary(http, lang, title)
            if page_type == "disambiguation":
                continue
            if image_looks_usable(image):
                return image
            if item:
                image = wikidata_image(http, item)
                if image_looks_usable(image):
                    return image
    search_queries = [strip_period(name)]
    if hints:
        search_queries.extend(f"{strip_period(name)} {hint}" for hint in hints[:2])
    for lang in ("fr", "en"):
        for query in search_queries:
            for found in wikipedia_search(http, lang, query):
                page_type, image, item = wikipedia_summary(http, lang, found)
                if page_type == "disambiguation":
                    continue
                # Keep search hits that still look like the person.
                if best_name_score(name_variants(name), [found, strip_period(name)]) < 70 and norm(strip_period(name).split(" (")[0]) not in norm(found):
                    continue
                if image_looks_usable(image):
                    return image
                image = wikidata_image(http, item)
                if image_looks_usable(image):
                    return image
    return None


def resolve_anime(http: Http, cache: dict, work_title: str, character: dict) -> str | None:
    name = character["name"]
    edges = fetch_work_characters(http, work_title, cache, pages=1)
    image = match_in_work(name, edges)
    if image:
        return image
    edges = fetch_work_characters(http, work_title, cache, pages=6)
    image = match_in_work(name, edges)
    if image:
        return image
    image = search_anilist_character(http, name, work_title)
    if image:
        return image
    for query in name_variants(name):
        image = http.jikan(query)
        if image:
            return image
    # Do not fall back to a loose Wikipedia search for anime characters:
    # short names often resolve to logos, places, or unrelated people.
    return None


def iter_characters(database: dict):
    for work in database["anime"]["works"]:
        for character in work["characters"]:
            yield "anime", work["title"], character, None
    for period in database["history"]["periods"]:
        for character in period["characters"]:
            yield "history", period["title"], character, None
    for theme in database["celebrities"]["themes"]:
        for character in theme["characters"]:
            yield "celebrity", theme["title"], character, theme["id"]


def main() -> None:
    database = json.loads(DB_PATH.read_text(encoding="utf-8"))
    cache = load_cache()
    http = Http()
    http.jikan_available()

    resolved = 0
    missing = []
    total = 0
    started = time.time()

    for kind, group, character, theme_id in iter_characters(database):
        total += 1
        # Clean trailing periods left by the source lists.
        character["name"] = strip_period(character["name"])
        character["imageQuery"] = strip_period(character.get("imageQuery") or character["name"])
        character["wikiTitle"] = strip_period(character.get("wikiTitle") or character["name"])

        cache_key = f"char::{character['id']}"
        if cache_key in cache and cache[cache_key]:
            character["imageUrl"] = cache[cache_key]
            resolved += 1
            continue
        if character.get("imageUrl"):
            cache[cache_key] = character["imageUrl"]
            resolved += 1
            continue

        if kind == "anime":
            url = resolve_anime(http, cache, group, character)
        else:
            hints = THEME_HINTS.get(theme_id or "", [])
            url = resolve_wikipedia(http, character["name"], character["wikiTitle"], hints)
            if not url:
                # Last alternate already used elsewhere in the app: AniList, then Jikan.
                url = search_anilist_character(http, character["name"], character["name"])
            if not url:
                for query in name_variants(character["name"]):
                    url = http.jikan(query)
                    if url:
                        break

        if url:
            character["imageUrl"] = url
            cache[cache_key] = url
            resolved += 1
        else:
            character.pop("imageUrl", None)
            missing.append({"id": character["id"], "name": character["name"], "kind": kind, "group": group})
            cache[cache_key] = ""
        if total % 25 == 0:
            save_cache(cache)
            DB_PATH.write_text(json.dumps(database, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            elapsed = time.time() - started
            print(
                f"progress {total} resolved={resolved} missing={len(missing)} elapsed={elapsed:.0f}s last={character['name']}",
                flush=True,
            )

    save_cache(cache)
    DB_PATH.write_text(json.dumps(database, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report = {
        "total": total,
        "withImageUrl": resolved,
        "missing": missing,
        "missingCount": len(missing),
        "jikanAvailable": http.jikan_ok,
    }
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("total", "withImageUrl", "missingCount", "jikanAvailable")}, indent=2))
    print(f"report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
