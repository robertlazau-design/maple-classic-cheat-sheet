# Forgotten Hollow quests: research notes (Dec 2, 2026)

Research behind the 8 Hollow walkthroughs added Dec 2 (A Light In The Dark, Winter in the Hollow, Myra's Wish, The Hearthkeeper, The Lantern Rite, The Lonely Light, Light Fingers, A Thief's Choice). The entries themselves live in `maple-classic-cheat-sheet/data/questguides.json`.

Tags: [official] Nexon or a Nexon relay, [multi] two or more independent sources agree, [single] one source, [anecdote] player report.

## How to read NiaDB right now (important)

- NiaDB serves different cached copies of the same quest page per language. The English pages (`/quest-tracker/<id>`) are often the **pre-Nov 18 (test) data**; the Korean (`/ko/`) and sometimes Spanish (`/es/`) pages carry the **live data and a "Nov 18 patch" change list**. Example: Old Friends (10603) shows 7,706 EXP with no item in EN/ES/zh-cn, but 12,300 EXP + Topwear HP Scroll: Intermediate in KO, which matches maplestory-classic.com.
- NiaDB **reused quest IDs** in the live data. Stale EN pages show 10612 = Nyroth's Fragile Hope, 10613 = Matters of the Heart, 10614 = A Memory of Iron, 10615 = A Heart of Stillness and Wood, 10616 = The Sage's Burden. Live (KO) pages show 10612 = Stores Before the Frost, 10613 = Something to Trade, 10614 = Supplies for the Hollow, 10615 = A Night of Lights. (KO 10616 still showed The Sage's Burden, so even KO can be stale.) The site's Echoes of the Abyss / A Fragile Sanctuary entries use 10617-10620, which match the live IDs.
- maplestory-classic.com (MC) quest pages read client data and agree with NiaDB's live numbers, but MC lists **every quest's end NPC as its start NPC** (a template default). Where MC and NiaDB disagree on the turn-in NPC, NiaDB's quest text and Metaroad agree with each other, so I followed NiaDB.
- maplestory.quest was unreachable (curl: proxy 403; WebFetch: robots.txt unreachable). mapleclassic.wiki: permission prompt timed out. u4n.com not used.

## Quest-line map (live data)

After Welcome to the Hollow (10611) the line branches [multi] (NiaDB KO 10612, 10623, 10640; MC arc labels):
- A Light In The Dark: Stores Before the Frost (10612) → Something to Trade (10613), Lv40, Myen
- Winter in the Hollow: Supplies for the Hollow (10614, Rowen) → A Night of Lights (10615, Zelya), Lv45
- Myra's Wish: Old Friends (10603) → Myra's Old Friend (10604), Lv49
- The Hearthkeeper (10621-10623, Lv50) → The Lantern Rite (10624-10626, Lv53) → Light Fingers (10627-10629, Lv55) → A Thief's Choice (10630-10635, Lv55). NiaDB counts these as steps 6-20 of one 20-step line.
- The Lonely Light: Rot at the Door (10636) → … → What Rots Below (10640), Lv55, only needs Welcome to the Hollow
- A Step Toward Home: single quest, Lv42, Zelya, after Natural Adhesive [single] (MC)
- Torin (Cave Fairy Department Store) and Sylka (Bygone Days): MC says "not tied to any quest we know of" [single]

## The Hearthkeeper (Lv50)

- Embers in the Garden: Tamya, Hanging Gardens of Rot; defeat 60 Duskmanders; 12,900 EXP, 1,579 mesos, 15 White Potions, 2 Return Scrolls to Forgotten Hollow [multi] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10621 ; MC https://maplestory-classic.com/quests/embers-in-the-garden ; 60 Duskmanders also in Metaroad https://metaroad.gg/maplestory-classic/walkthroughs/maplestory-classic-forgotten-hollow-walkthrough)
- Nov 18 patch: White Potions 30 → 15 [single] (NiaDB KO 10621 change list); Metaroad (test) still says 30
- Words Nobody Taught: Tamya → Daniel the Scholar (Precipice of Darkness), carry Hearthkeeper's Journal; 12,900 EXP, 1,579 mesos, 30 Blue Potions [multi] (NiaDB KO/ES https://meowdb.com/msclassic/ko/quest-tracker/10622 ; MC https://maplestory-classic.com/quests/words-nobody-taught ; turn-in to Daniel also Metaroad)
- Nov 18 patch: Blue Potions 25 → 30 [single] (NiaDB ES/KO 10622)
- Boughs for the Lanterns: Daniel → Jaime (Decayed Tunnel III); 30 Giant Tree's Boughs (Myewood drop); 12,900 EXP, 1,579 mesos, 3 Sap of Ancient Tree [multi] (NiaDB KO/ES https://meowdb.com/msclassic/ko/quest-tracker/10623 ; MC https://maplestory-classic.com/quests/boughs-for-the-lanterns ; turn-in to Jaime also Metaroad)
- Nov 18 patch added "defeat 60 Myewoods" and changed the reward from a Greater earring scroll of your choice to 3 Sap of Ancient Tree [single] (NiaDB ES/KO 10623)
- Tamya stands in Hanging Gardens of Rot [multi] (NiaDB; MC https://maplestory-classic.com/npcs/tamya). MC also lists her in Collision of Ice and Fire; MC's two map pages have identical monsters (21 Glowshroom, 29 Aqumander, 19 Rafflesia), portals (Forgotten Dungeon Tunnel, Primeval Forest II) and route (village → Primeval Forest I → II → hidden portal) [single] (https://maplestory-classic.com/maps/hanging-gardens-of-rot , https://maplestory-classic.com/maps/collision-of-ice-and-fire)
- Duskmander busiest maps: Forbidden Entrance 12, Decayed Tunnel I 11, Perilous Descent II 11 [single] (MC); NiaDB quest text says Perilous Descent II and III [single]
- Myewood: Lingering Regret 21, Decayed Tunnel III 5 [single] (MC https://maplestory-classic.com/maps/lingering-regret)
- Giant Tree's Bough has a Free Market price on MC (tradeable) [single] (MC a-ward-for-the-door)

## The Lantern Rite (Lv53)

- Charms Gone Gray: Jaime, Decayed Tunnel III; 30 Decayed Charms (Rotten Mushroom drop); 15,600 EXP, 1,667 mesos, 15 Elixirs; Lv53 [multi] (NiaDB KO/ES https://meowdb.com/msclassic/ko/quest-tracker/10624 ; MC https://maplestory-classic.com/quests/charms-gone-gray)
- Nov 18 patch: added "defeat 60 Rotten Mushrooms", added Someone Else's Grave as a charm map, Lv 55 → 53, EXP 16,200 → 15,600, mesos 1,725 → 1,667 [single] (NiaDB KO/ES 10624)
- The Dilapidated Tomb: Jaime → Daniel; carry Elda's Name-Charm; defeat 60 Sporewoods; 15,600 EXP, 1,667 mesos, 15 Mana Elixirs [multi for numbers] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10625 ; MC https://maplestory-classic.com/quests/the-dilapidated-tomb). 60 Sporewoods also in Metaroad [multi]. Nov 18: Mana Elixir 10 → 15 [single] (NiaDB)
- The Last Lantern: Daniel → Tamya; carry Elda's Last Message; 15,600 EXP, 1,667 mesos, Hearthkeeper's Lantern [multi] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10626 ; MC https://maplestory-classic.com/quests/the-last-lantern). Turn-in to Tamya also Metaroad [multi]
- Nov 18: the choice of Greater Bottomwear HP scroll / Greater Cape ACC scroll / 20 Elixirs was replaced by the Hearthkeeper's Lantern [single] (NiaDB KO 10626)
- Hearthkeeper's Lantern is furniture, NPC sell 10 mesos, listed on the Free Market [single] (MC https://maplestory-classic.com/items/hearthkeepers-lantern)
- Rotten Mushroom spawns: Another Sanctuary 15, Precipice of Darkness 15, Dilapidated Tomb 13, Someone Else's Grave 4. Sporewood: Dilapidated Tomb 8, Another Sanctuary 7 [single] (MC map pages: https://maplestory-classic.com/maps/precipice-of-darkness , /maps/dilapidated-tomb , /maps/another-sanctuary , /maps/someone-else-s-grave)
- Routes: village → The End of Fleeting Light → Forbidden Entrance → (hidden portal) Perilous Descent I → II → III → Decayed Tunnel I → II → III → Lingering Regret → Precipice of Darkness → Dilapidated Tomb → (hidden portal) Another Sanctuary [single] (MC map pages)

## Myra's Wish (Lv49)

- Old Friends: Myra, Lingering Regret; 12,300 EXP, 1,535 mesos, Topwear HP Scroll: Intermediate [multi] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10603 ; MC https://maplestory-classic.com/quests/old-friends)
- Old Friends kill counts: 50 Myewoods [multi] (NiaDB all copies; Metaroad). 50 Sporewoods [single] (NiaDB KO); 30 in Metaroad and older NiaDB copies. See Contradictions.
- Myra's Old Friend: Myra → Grendel the Really Old (Magic Library); carry Ominous Rotten Branch; 12,300 EXP, 1,535 mesos, 15 Mana Elixirs [multi] (NiaDB ES https://meowdb.com/msclassic/es/quest-tracker/10604 ; MC https://maplestory-classic.com/quests/myra-s-old-friend ; turn-in to Grendel also Metaroad)
- Myra's map is Lingering Regret [multi] (NiaDB; MC; Metaroad)

## The Lonely Light (Lv55, includes What Rots Below)

- Rot at the Door: Glimmer, Rotten House; defeat 60 Rotten Mushrooms (quest text: Someone Else's Grave); 16,200 EXP, 1,725 mesos, 10 Pure Water [multi for numbers] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10636 ; MC https://maplestory-classic.com/quests/rot-at-the-door). Count 60 [single] (NiaDB)
- A Light Against the Rot: 50 Charms of the Undead (Zombie Mushroom); quiz answer Zombie Mushroom; 16,200 EXP, 1,725 mesos, 5 Speed Potions [multi] (NiaDB KO 10637; MC https://maplestory-classic.com/quests/a-light-against-the-rot). Quiz answer [single] (NiaDB)
- A Ward for the Door: 30 Giant Tree's Boughs, Glimmer → Myen; 16,200 EXP, 1,725 mesos, 5 Dexterity Potions [multi for numbers] (NiaDB KO 10638; MC https://maplestory-classic.com/quests/a-ward-for-the-door). Turn-in to Myen [single] (NiaDB)
- Glowspore Ward: Myen → Glimmer, carry Glowspore Ward; 11,340 EXP, 1,207 mesos, 10 Pure Water [multi] (NiaDB KO 10639; MC https://maplestory-classic.com/quests/glowspore-ward)
- What Rots Below: defeat Rotten Mushmom, bring 1 Rotten Mushmom Cap; 16,200 EXP, 1,725 mesos, one of Cape STR/DEX/INT/LUK Scroll: Chaos at 25% each [multi] (NiaDB ES/KO https://meowdb.com/msclassic/es/quest-tracker/10640 ; MC https://maplestory-classic.com/quests/what-rots-below)
- Rotten House: hidden street off Someone Else's Grave; route village → End of Fleeting Light → Forbidden Entrance → PD I → II → III → Decayed Tunnel I → (hidden) Someone Else's Grave → (hidden) Rotten House [single] (MC https://maplestory-classic.com/maps/rotten-house)
- Zombie Mushroom (Lv24) drops Charm of the Undead; Hollow spawns: Perilous Descent I 7, Precipice of Darkness 6, The Valley of Death 6, Perilous Descent II 5, Forbidden Entrance 4, Someone Else's Grave 2; Ant Tunnel III 61 [single] (MC https://maplestory-classic.com/monsters/zombie-mushroom)
- Boss tips (Lv60, 86,400 HP, ~1-1.5 h respawn, weak to holy and fire, resists poison) come from the site's existing `guides.json` bosses entry (source there: NiaDB monsters/700003)

## Light Fingers (Lv55)

- Missing Pieces: Myen → Alston (Kerning City, hidden rooftop above the internet cafe); needs The Last Lantern; 11,340 EXP, 1,207 mesos, 10 Elixirs, 15 Meat [multi] (NiaDB ES https://meowdb.com/msclassic/es/quest-tracker/10627 ; MC https://maplestory-classic.com/quests/missing-pieces). Rooftop location and turn-in NPC [single] (NiaDB quest text)
- No Questions Asked: Alston; 20 Alston's Ledger Pages from Golden Stirges (Primeval Forest II, Forgotten Entrance I); 16,200 EXP, 1,725 mesos, 15 Mana Elixirs [multi] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10628 ; MC https://maplestory-classic.com/quests/no-questions-asked). The stale EN NiaDB page lists no rewards.
- The Girl on the Rooftop: Alston → Whitney (rooftop above the Hair Salon); 11,340 EXP, 1,207 mesos, Shoes Jump Scroll: Greater or Shoes Speed Scroll: Greater, 50% each [multi] (NiaDB https://meowdb.com/msclassic/quest-tracker/10629 ; MC https://maplestory-classic.com/quests/the-girl-on-the-rooftop)

## A Thief's Choice (Lv55)

All EXP/mesos/items below agree between NiaDB and MC [multi]; turn-in NPCs and map hints come from NiaDB quest text [single].
- Medicine Money: Whitney → Daniel; 11,340 / 1,207 / 15 Meat (https://meowdb.com/msclassic/es/quest-tracker/10630 ; https://maplestory-classic.com/quests/medicine-money)
- Buying Time: Daniel → Whitney; 25 Untainted Mushroom Caps from Rotten Mushrooms in Precipice of Darkness; 16,200 / 1,725 / 15 Lemons (https://meowdb.com/msclassic/quest-tracker/10631 ; https://maplestory-classic.com/quests/buying-time). MC's item page names no drop source [single for source]
- Word from the Hideout: Whitney → Dark Lord (Thieves' Hideout); 11,340 / 1,207 / 15 Blue Potions (https://meowdb.com/msclassic/quest-tracker/10632 ; https://maplestory-classic.com/quests/word-from-the-hideout)
- A Rival's Gambit: Dark Lord → Alston; 11,340 / 1,207 / 15 Salad (https://meowdb.com/msclassic/quest-tracker/10633 ; https://maplestory-classic.com/quests/a-rival-s-gambit)
- Two Thieves, One Plan: Alston → Whitney; defeat 60 Raffles in Forgotten Entrance II and III; 16,200 / 1,725 / 3 Dexterity Potions (https://meowdb.com/msclassic/quest-tracker/10634 ; https://maplestory-classic.com/quests/two-thieves-one-plan). Count 60 [single] (NiaDB)
- An Uneasy Truce: Whitney → Myen; carry Myen's Ward Scrolls; 16,200 / 1,725 / one of 1H Sword, 1H Axe, 1H Blunt Weapon, Dagger Attack Scroll: Chaos at 25% each (https://meowdb.com/msclassic/quest-tracker/10635 ; https://maplestory-classic.com/quests/an-uneasy-truce)

## A Light In The Dark (Lv40)

- Stores Before the Frost: Myen (village); 30 Glowing Mushroom Spores; 8,280 EXP, 1,272 mesos, 15 White + 15 Blue Potions [multi] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10612 ; MC https://maplestory-classic.com/quests/stores-before-the-frost). Defeat 50 Glowshrooms [single] (NiaDB)
- Something to Trade: Myen → Arwen the Fairy (Ellinia); carry Glowspore Lamp + 30 Raffle Petals; 8,280 EXP, 1,272 mesos; Topwear or Bottomwear DEF Scroll: Chaos, 50% each [multi for numbers] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10613 ; MC https://maplestory-classic.com/quests/something-to-trade). Turn-in to Arwen [single] (NiaDB)
- Glowing Mushroom Spore is used by Stores Before the Frost (30) [single] (NiaDB item https://meowdb.com/msclassic/ko/item-db/398)
- Myen is in the Forgotten Hollow village map [multi] (NiaDB; MC https://maplestory-classic.com/npcs/myen)

## Winter in the Hollow (Lv45)

- Supplies for the Hollow: Rowen the Fairy (Ellinia), needs Something to Trade; carry Winter Supply Bundle; 10,400 EXP, 1,418 mesos, 3 Return Scrolls to Forgotten Hollow [multi] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10614 ; MC https://maplestory-classic.com/quests/supplies-for-the-hollow). Defeat 50 Aqumanders (Forgotten Entrance I, Primeval Forest III) [single] (NiaDB). Turn-in: see Contradictions
- A Night of Lights: Zelya (Cave Fairy Sanctuary); 30 Echopus Legs + 20 Golden Stirge Wings; 10,400 EXP, 1,418 mesos, Pansy Earrings + Standing Glowspore Lamp [multi] (NiaDB KO https://meowdb.com/msclassic/ko/quest-tracker/10615 ; MC https://maplestory-classic.com/quests/a-night-of-lights). Defeat 50 Echopus + 50 Golden Stirge, turn-in Myen [single] (NiaDB)
- Pansy Earrings: Lv45, +5 MP, +35 magic DEF, 5 slots, also drops from Echopus [single] (MC https://maplestory-classic.com/items/pansy-earrings)
- Standing Glowspore Lamp: housing furniture, tradeable [single] (NiaDB https://meowdb.com/msclassic/ko/item-db/5654)
- Echopus: Lingering Regret 16, Perilous Descent I 13, The Faded Canopy 12. Golden Stirge: Forgotten Entrance I 6, Primeval Forest II 6, Decayed Tunnel II 4. Aqumander: Hanging Gardens of Rot 29, Forgotten Entrance I 11, Primeval Forest I 9 [single] (MC quest pages)

## Contradictions

1. **Test vs live numbers (Metaroad vs NiaDB/MC).** Metaroad's walkthrough (Nov 18) says it was built from the test version. Live data differs: Hearthkeeper (White Potions 30 → 15, Blue Potions 25 → 30, Boughs reward earring choice → 3 Sap of Ancient Tree, +60 Myewoods); Lantern Rite (Lv55 → 53, 16,200 → 15,600 EXP, 1,725 → 1,667 mesos, Mana Elixir 10 → 15, final scroll choice → Hearthkeeper's Lantern, +60 Rotten Mushrooms); Myra's Wish (7,706/5,394 EXP → 12,300 each; mesos 1,433/1,003 → 1,535 each; Old Friends gains a Topwear HP Scroll: Intermediate). **Chose:** live numbers (NiaDB KO change lists + MC agree). The caller's brief (Lantern Rite 16,200 EXP and a scroll choice; Hearthkeeper earring scroll) is out of date.
2. **Old Friends Sporewood count:** 50 (NiaDB KO, newest) vs 30 (Metaroad; NiaDB EN/ES/zh-cn stale copies). MC gives no count. **Chose 50**, flagged in unknowns.
3. **Tamya's map:** Hanging Gardens of Rot (NiaDB, MC) vs Collision of Ice and Fire (Metaroad, MC). MC's two map pages are identical, so likely one map with two names. **Chose** Hanging Gardens of Rot, mention the other name.
4. **Turn-in NPCs:** MC lists the start NPC as the end NPC for every quest. NiaDB quest text (with dialogue) and Metaroad disagree with MC on Words Nobody Taught (Daniel), Boughs (Jaime), Myra's Old Friend (Grendel), The Last Lantern (Tamya). **Chose NiaDB** throughout, including the single-source cases (A Ward for the Door → Myen, Something to Trade → Arwen, A Night of Lights → Myen, and all of A Thief's Choice).
5. **Supplies for the Hollow turn-in:** NiaDB data says Myen; MC says Rowen; a NiaDB user comment ("shiestythief") says Zelya [anecdote]. **Chose Myen** with a "try Zelya" fallback in the step.
6. **Duskmander maps:** NiaDB quest text says Perilous Descent II and III; MC busiest maps Forbidden Entrance, Decayed Tunnel I, Perilous Descent II; Metaroad (test) Precipice of Darkness 14, Forbidden Entrance 12, Perilous Descent II 11; MC's Precipice page shows 9. **Chose** MC's busiest list plus Perilous Descent III.
7. **Rotten Mushroom map for Rot at the Door:** NiaDB quest text points to Someone Else's Grave (only 4 spawns per MC). **Listed** the bigger maps first and flagged that kills elsewhere should count (unconfirmed).
8. **NiaDB EN rewards for No Questions Asked:** EN page shows no rewards (stale); KO and MC show 16,200 EXP, 1,725 mesos, 15 Mana Elixirs. **Chose KO/MC.**

## Flags for existing site content (not changed)

- **The Road Home** (existing walkthrough) looks stale. MC: Zelya's Map and Natural Adhesive pay 7,990 EXP and 1,228 mesos each (site: 5,062 / 1,140), and the third quest is now **A Step Toward Home** (Lv42, Zelya: 75 Aqumanders + 25 Echopus, 9,060 EXP, 1,330 mesos, random Greater earring scroll) instead of The Road Back Home (site: 50 Aqumanders + 50 Echopus) [single] (https://maplestory-classic.com/quests/a-step-toward-home , https://maplestory-classic.com/npcs/zelya). Needs a NiaDB check before changing.
- **Echoes of the Abyss**: NiaDB's 10612 (Nyroth's Fragile Hope, the Rafflesia Petals step) now holds Stores Before the Frost in live data, so the petal step the site's unknowns mention is probably gone. Not verified further.
- guides.json cards for The Road Home (10,124 EXP) and Echoes of the Abyss (16,644 EXP, "Rafflesia petals") disagree with their own walkthroughs.

## Icons the build will need

No GMS icon IDs were verified (maplestory.io isn't reachable from the sandbox). These names will show the 📦 fallback until icons or emoji keys are added: Hearthkeeper's Lantern, Standing Glowspore Lamp, Pansy Earrings, Speed Potion, Hearthkeeper's Journal, Decayed Charm, Elda's Name-Charm, Elda's Last Message, Ominous Rotten Branch, Glowspore Ward, Glowspore Lamp, Glowing Mushroom Spore, Giant Tree's Bough, Untainted Mushroom Cap, Myen's Ward Scrolls, Winter Supply Bundle, Echopus Leg, Golden Stirge Wing, Rotten Mushmom Cap, Alston's Ledger Page (the existing "Ledger" emoji key covers this one). Scroll names with "Scroll:" get the stand-in scroll icon automatically. Suggested emoji keys: "Lantern" 🏮, "Lamp" 💡, "Charm" 🧿.

## Not documented, and why

- **Echoes of the Past**: no source maps this Nexon line name to quests. It may be Nexon's name for the Nyroth/Jaime/Daniel chain the site already has (Echoes of the Abyss + A Fragile Sanctuary). Unverified.
- **A Step Toward Home**: one quest, found only on MC; NiaDB ID not found (10616 still shows stale data, 10605/10606 failed to load). Better handled as a fix to the existing The Road Home walkthrough.
- **Torin, Sylka, Luma**: no quests found (MC NPC pages).
- NiaDB 10605, 10606 and 10641 would not load in any language, so any quests there are unknown.
