---
schema: manual-tasks/v1
title: "Opgaver til dig: hent kilder, som forskningen ikke selv kan nå"
updated: "2026-12-11"
upload_url: "https://github.com/sloev/tree_private/upload/main/Ingest_me"
naming: "EFTERNAVN_Fornavn-Fornavn_begivenhedÅrstal_kilde.ext, fx GEDDE_Caroline-Frideriche-Wilhelmine_bapt1775_AO.jpg. Ingen mellemrum, én begivenhed pr. fil, og behold kildeforkortelsen (AO = Arkivalieronline, DA = Digitalarkivet, NB = Nasjonalbiblioteket, RA = Rigsarkivet, FS = FamilySearch)."
groups:
  - id: ao
    title: "Arkivalieronline (danske kirkebøger, folketællinger og godsarkiver)"
    how: "Gratis og uden login. Åbn linket, vælg sogn → kildetype → år, bladr til opslaget og gem billedet (højreklik → Gem billede, eller download-knappen). Skriv billednummeret (bsid) i filnavnet, så henvisningen kan genfindes."
  - id: da
    title: "Digitalarkivet (norske kirkebøger og tællinger)"
    how: "Uden login. Søg i browseren, åbn personposten eller billedet, og gem enten billedet eller kopiér /view/-linket. Et søgelink virker ikke for forskningen; et /view/-link gør."
  - id: nb
    title: "Nasjonalbiblioteket (nb.no)"
    how: "Uden login, men nogle bøger kan kun ses fra en norsk IP-adresse. Åbn bogen, søg efter ordet, og gem et skærmbillede af hele siden med sidetallet synligt."
  - id: tryk
    title: "Trykte værker, der ikke er frit tilgængelige"
    how: "Scan eller fotografér de nævnte sider (bibliotek, fjernlån eller medlemsadgang). Hele opslaget med sidetal."
  - id: ra
    title: "Rigsarkivet: læsesal eller bestilt reproduktion"
    how: "Kræver bestilling på sa.dk (login med MitID) og læsesal eller betalt reproduktion. Tag dem sidst."
tasks:
  # ---------- Arkivalieronline ----------
  - id: ao-gaardsted-skifter
    group: ao
    title: "Gårdsted: tre godsskifter og et fæstebrev, der giver Claus Gaardsteds forældre"
    why: "Beviser i originalen, at Claus Gaardsted var søn af ladefoged Christen Christensen Gårdsted og Kirsten Jensdatter. I dag hviler det på trykte registre."
    persons: ["p72"]
    url: "https://arkivalieronline.rigsarkivet.dk/da/"
    login: "Nej"
    fetch:
      - "Isgård gods, skifteprotokol 1762–1812, fol. 35 (skifte 7.9.1768 efter Maren Sørensdatter i Bjødstrup)"
      - "Isgård gods, skifteprotokol 1762–1812, fol. 106 (skifte 27.1.1775 efter Maren Jensdatter i Bjødstrup)"
      - "Rolsøgård gods, skifteprotokol 1778–1818, fol. 39 (skifte 14.5.1787 efter Niels Jensen Degn i Vrinners)"
      - "Isgård gods, fæsteprotokol, 1750, Dejret (Christen Christensen Gårdsted, forhen ladefoged ved Rolsøgård)"
    filename: "GAARDSTED_Claus_skifte1775_AO.jpg (og tilsvarende skifte1768, skifte1787, faeste1750)"
  - id: ao-gaardsted-kirkebog
    group: ao
    title: "Gårdsted: Tved og Rosmus kirkebøger"
    why: "Dåb og vielse bag Gårdsted-linjen; afgør også, hvem Mette i Attrup var."
    persons: ["p72", "p37"]
    url: "https://arkivalieronline.rigsarkivet.dk/da/"
    login: "Nej"
    fetch:
      - "Tved kirkebog ca. 1748–51: vielse Christen Christensen × Kirsten Jensdatter; dåb Claus ca. 1751"
      - "Tved (eller Agri) kirkebog 1764: begravelse Christen Christensen, foged i Dejret"
      - "Rosmus kirkebog 1781–82: dåb Jens, søn af Hans Pedersen i Attrup"
      - "Rosmus kirkebog: vielse 6.7.1811 (Jens Hansen × Mette)"
    filename: "GAARDSTED_Christen_vielse1750_AO.jpg, HANSEN_Jens_bapt1781_AO.jpg, HANSEN_Jens_vielse1811_AO.jpg"
  - id: ao-gaardsted-ft
    group: ao
    title: "Gårdsted: to folketællingssider"
    why: "Navnet på drengen i Bogensholm 1801 er læst som \"Jonna??\" af indtasteren; vi tror, det er Jochum (f. 1792)."
    persons: ["p72", "p36"]
    url: "https://arkivalieronline.rigsarkivet.dk/da/"
    login: "Nej"
    fetch:
      - "FT-1801 Randers amt, Mols herred, Vistoft sogn, side 136 (Bogensholm, Claus Gaardsted)"
      - "FT-1787 Randers amt, Øster Lisbjerg herred, Skødstrup sogn, Vosnæsgaard (Claus Gaarsted, forpagter)"
    filename: "GAARDSTED_Claus_FT1801_Vistoft_AO.jpg, GAARDSTED_Claus_FT1787_Skoedstrup_AO.jpg"
  - id: ao-langeland-ft
    group: ao
    title: "Larsen-linjen på Langeland: folketællingsbilleder"
    why: "Tællingerne er i dag kun læst som DDD-transskription. Billederne gør leddene synlige på siden."
    persons: ["a1008", "a1010", "a505", "a252", "a254", "a508"]
    url: "https://arkivalieronline.rigsarkivet.dk/da/"
    login: "Nej"
    fetch:
      - "FT-1787 Svendborg amt, Langelands Sønder herred, Lindelse sogn, Hennetved: husstand 134 (Christen Nielsen) og 143 (Niels Jeppesen)"
      - "FT-1801 Lindelse sogn: Hennetved by husstand 3 og Herslev by husstand 14 (Mads Madsen, Anne Katrine Nielsdatter)"
      - "FT-1801 Humble sogn, Kædeby, husstand 24 (Mads Hansen)"
      - "FT-1834 Skrøbelev sogn, Gamle Skrøbelev, husstand 33 (Christen Jørgensen)"
      - "FT-1834 Magleby sogn, Søndenbro by, husstand C 44 (Claus Madsen)"
    filename: "NIELSEN_Christen_FT1787_Lindelse_AO.jpg (én fil pr. husstand)"
  - id: ao-langeland-kb
    group: ao
    title: "Larsen-linjen på Langeland: kirkebøger"
    why: "Dåb, vielse og begravelse er de led, der stadig mangler original."
    persons: ["a252", "a504", "a505", "a254", "p126", "p127"]
    url: "https://arkivalieronline.rigsarkivet.dk/da/"
    login: "Nej"
    fetch:
      - "Lindelse: dåb 1792–94 (Christen, søn af Jørgen Christensen); begravelse 1800 (Jørgen Christensen); vielse ca. 1800–01 (Mads Madsen × Ane Cathrine Nielsdatter)"
      - "Skrøbelev: begravelser sept. 1890 (Bodil Margrethe Clausen) og 1895 (Jørgen Christensen)"
      - "Magleby: begravelse 1837 (Claus Madsen); begravelser 1872, 1873, 1876, 1879, 1880, 1894, 1896 fra dødsindekset"
    filename: "CHRISTENSEN_Joergen_bur1800_AO.jpg osv."
  - id: ao-nybol
    group: ao
    title: "Paakjær-linjen i Nybøl: kirkebog og tællinger"
    why: "Linjen hviler på en lokal slægtsdatabase uden kildehenvisninger og på DDD-tællinger."
    persons: ["pk_matthias_petersen_1765", "pk_anne_marie_clausen_1782"]
    url: "https://arkivalieronline.rigsarkivet.dk/da/"
    login: "Nej"
    fetch:
      - "Nybøl kirkebog: dåb 1.7.1868 (Marie Catharine), dåb 21.6.1871 (Asmus Sophus), vielse 6.4.1894, fødsel juni 1903 (Sofus Petersen)"
      - "FT-1803 Sønderborg amt, Nybøl sogn, Nybøl: husstand 4, 6 og 7"
      - "FT-1845 Nybøl, Dorf Nübel, husstand 6"
    filename: "PETERSEN_Marie-Catharine_bapt1868_AO.jpg, PETERSEN_Matthias_FT1803_Nyboel_AO.jpg osv."
  - id: ao-gedde-kbh
    group: ao
    title: "Gedde-linjen: danske kirkebøger"
    why: "Primærkilder til de vigtigste Gedde-led, som i dag kun hviler på trykte værker."
    persons: ["p432", "p108", "p216", "p217", "p869"]
    url: "https://arkivalieronline.rigsarkivet.dk/da/"
    login: "Nej"
    fetch:
      - "København, begravede marts 1817: generalmajor H. C. Gedde"
      - "Vordingborg Landsogn, begravede okt. 1864: Ove Frederik Christopher Gedde"
      - "Garnisons sogn, dåb marts 1815: Charlotte Frederikke Christine Møller; Herlufmagle, begravede jan. 1893: Charlotte Gedde f. Møller"
      - "Rynkeby, dåb 1720–25: Sophie Rosenkrantz"
      - "Borre (Møn) 1685–93: Gedde-dåb; Højelse, begravelse 1798: Christian Gedde"
      - "Kerteminde: vielser 1803 og 1818, begravelse 1836: Ulrich Gotschalck Gedde"
      - "Fødselsstiftelsen, hovedprotokol 1775, dåb 13./19. aug.: Caroline Frideriche Wilhelmine Gedde (står Catharina Elisabeth Qvist nævnt?)"
    filename: "GEDDE_Hans-Christopher_bur1817_AO.jpg osv."
  - id: ao-fischer
    group: ao
    title: "Fischer-efterslægten: danske kirkebøger"
    why: "Primærkilder til Caroline Geddes Fischer-efterkommere, som i dag hviler på Arends 1934."
    persons: []
    url: "https://arkivalieronline.rigsarkivet.dk/da/"
    login: "Nej"
    fetch:
      - "Vindblæs 1795–1813, billede 22: Tycho Johan Fischer, sept. 1800"
      - "Garnisons 1828–31, billede 532, og Trinitatis jan. 1831: Mathilde Rosalie Elise Fischer (dåb 22. eller 26. jan.)"
      - "Garnisons 1855–60, billede 40: Tycho Johan Fischer, død 1858"
      - "Torslev / Lendum / Hørby, kontraministerialbøger 1858 og 1861: Laura Wilhelmine og Georg Ernst Theodor Fischer"
      - "Augustenborg, kontraministerialbog løbenr. 249/136: Fischer, menig, 19.6.1849"
    filename: "FISCHER_Tycho-Johan_bur1858_Garnisons_AO.jpg osv."
  - id: ao-lis-pedersen
    group: ao
    title: "Liss Pedersens aner: kirkebøger og tællingsbilleder i Ribe og Ringkøbing amter"
    why: "Seks nye forældreled hviler på DDD-transskriptioner; dåb og vielser vil bevise dem."
    persons: ["p40", "a82", "p42", "a87", "a46", "a88"]
    url: "https://arkivalieronline.rigsarkivet.dk/da/"
    login: "Nej"
    fetch:
      - "Faaborg (Ribe amt) kirkebog: vielse 1852 Peder Jensen × Karen Johnsen (alder, fødested, far); dåb ca. 1830–31 Jens, søn af Peder Jensen og Sindet Marie Sørensdatter i Agerbæk; begravelse Karen Johnsen 1860–70"
      - "Vester Starup kirkebog: dåb ca. 1795–96 Niels, søn af Jeppe Nielsen og Karen Madsdatter på Skovende; begravelse Mette Cathrine Pedersdatter 1850–60"
      - "Assing kirkebog: dåb 29.2.1812 Jens Peder (faderens fulde navn)"
      - "Hoven kirkebog: vielser Anders Jensen × Ane Kirstine Eskesdatter (ca. 1806–08) og Christen Pallesen × Kirsten Marie Jensdatter (ca. 1810–20)"
      - "Tællingsbilleder: FT-1801 Vester Starup (Skovende hh. 2); FT-1834–1850 Faaborg (Agerbæk); FT-1860/1870 Faaborg (Vrenderup); FT-1834/1840 Assing; FT-1845/1850 Skarrild; FT-1801/1834 Hoven"
    filename: "PEDERSEN_Jens_bapt1830_Faaborg_AO.jpg, JENSEN_Peder_vielse1852_Faaborg_AO.jpg osv."
  # ---------- Digitalarkivet ----------
  - id: da-toten
    group: da
    title: "Toten: to Gedde-vielser 1740 og 1743"
    why: "Primærkilde til at Øllegaard Sophie og Anna Sophia Gedde er døtre af Frederik Wilhelm Gedde (i dag Schøller 1882 og Hanssen 1948)."
    persons: ["p867", "s_p1728_0"]
    url: "https://www.digitalarkivet.no/"
    login: "Nej"
    fetch:
      - "Toten ministerialbok 1734–1751: vielse 23./24.12.1743 Nicolai Daniel Fischer × Øllegaard Sophia Gedde"
      - "Samme bog: vielse 22.9.1740 Christian Friderich Heusner × Anna Sophia Gedde"
    filename: "FISCHER_Nicolai-Daniel_vielse1743_Toten_DA.jpg"
  - id: da-gedde
    group: da
    title: "Norske Gedde-, Wiel- og Dahl-poster"
    why: "Dåb, vielser og begravelser for den norske gren, som i dag hviler på slægtsbøger."
    persons: ["p432", "frederikke-christiane-fischer", "hans-christopher-gedde-1825", "nicolai-wilhelm-gedde"]
    url: "https://www.digitalarkivet.no/"
    login: "Nej"
    fetch:
      - "Fredrikstad 1750–1804 (kb 7448): død feb./mar. 1787 Frederikke Christiane Gedde f. Fischer; vielse 1776"
      - "Fredrikshald: dåb 1770 Ulrich Gotschalck Gedde; dåb 1855–67, ti børn af Hans Christopher Gedde × Cathrine Emilie Wiel; vielse 10.6.1851"
      - "Tønsberg: dåb 1812 og 1825 (Gedde)"
      - "Kristiania: vielse Dahl × Gedde 19.9.1844; Garnison dåb 21.5.1819 Wilhelm Julius Kleist Gedde; dåb 1885–1901 (børn af Claus Wiel Gedde)"
      - "Trondheim Domkirke: dåb 1817 Louise C. H. Gedde; Stavanger: dåb 1845–56 (Dahl-sønner); Romedal: begravelse 1906; Nicolai Wilhelm Gedde: begravelse 1833"
    filename: "GEDDE_Frederikke-Christiane_bur1787_Fredrikstad_DA.jpg osv. (eller et /view/-link pr. post i en .txt-fil)"
  # ---------- Nasjonalbiblioteket ----------
  - id: nb-schubart
    group: nb
    title: "Schubart- og Kaas-anerne over Johan Valentin Schubart"
    why: "Vi har kun tekstuddrag. Siden afgør, i hvilken rækkefølge leddene Frands Kaas → Herman Kaas → Maren Kaas × Jonas Valentin Schubart → … → Johan Valentin (1699–1770) står."
    persons: ["p870"]
    url: "https://www.nb.no/items/URN:NBN:no-nb_digibok_2014110608080?searchText=Schubart"
    login: "Nej (kan kræve norsk IP)"
    fetch:
      - "Opslag nr. 1436–1440 og 1450–1452 (\"Schubart\") med sidetal"
    filename: "SCHUBART_Johan-Valentin_ahner1940_NB.png"
  # ---------- Trykte værker ----------
  - id: tryk-pht
    group: tryk
    title: "Personalhistorisk Tidsskrift: Gedde-noter"
    why: "Trykte kilder til Gedde-linjen, som vi kun kender fra registre."
    persons: ["p432", "p1728"]
    url: "https://www.genealogi.dk/"
    login: "Ja, medlemslogin hos Samfundet for dansk genealogi og Personalhistorie (eller bibliotek)"
    fetch:
      - "PHT 1882: et komplet eksemplar af udfoldningstavlen over Gjedde \"Til Side 170\" (Google-scanningen skærer den over)"
      - "PHT 1885, 1899, 1917, 1926 og 1936: Gedde-noterne (siderne findes via PHT-registret)"
    filename: "GEDDE_stamtavle_PHT1882_s170.pdf osv."
  - id: tryk-arends-flood
    group: tryk
    title: "Arends, Gejstligheden bd. I–II og Flood 1944"
    why: "Fischer-præsterne og den norske Gedde-slægt."
    persons: []
    url: "https://bibliotek.dk/"
    login: "Bibliotekslån eller fjernlån"
    fetch:
      - "Arends, Gejstligheden i Slesvig og Holsten, bd. I–II: Fischer-opslagene"
      - "Ingeborg Flood (1944) om slægten Gedde: hele afsnittet"
      - "Topsøe-Jensen & Marquard, Officerer i den dansk-norske Søetat: opslaget Fischer, Jacob Peter Mynster (1840–97)"
    filename: "FISCHER_praester_Arends-bd1_sNN.pdf, GEDDE_slaegt_Flood1944.pdf"
  # ---------- Rigsarkivet ----------
  - id: ra-gedde
    group: ra
    title: "Rigsarkivet: originaler bag Gedde-linjen"
    why: "Kun originalerne kan afgøre tvivlen om anklageskriftet 1808 og den ældste Gedde-generation."
    persons: ["p432", "p1728"]
    url: "https://www.sa.dk/"
    login: "Ja (MitID ved bestilling)"
    fetch:
      - "Overkrigskommissionens dom over Gedde 1808 (originalen; den trykte tekst er læst)"
      - "Bertouch-brevet 1782, Generalia in folio, pk. 180–199"
      - "Stambog 1693 (FamilySearch film 416356, billede 24; FamilySearch kræver gratis login)"
      - "Livgarden til Hest, mønsterruller 1685–97"
      - "Store Heddinge birk, tingbøger 1726–48"
    filename: "GEDDE_Hans-Christopher_dom1808_RA.pdf osv."
done:
  - "Ovenstad/Hanssen, Militærbiografier bd. 1 s. 335 (Gedde): fundet frit på nb.no 11.12.2026"
  - "Slægten Wiel (1905) og Kraks Vejviser 1880: hentet af download-jobbet"
---

Siden viser de kilder, som forskningen ikke selv kan hente, fordi de kræver en browser, et login eller en læsesal. Læg filen i Ingest_me, så bliver den læst, transskriberet og vist her på siden som belæg.
