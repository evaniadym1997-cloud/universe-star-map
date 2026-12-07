# -*- coding: utf-8 -*-
"""构建 v2 数据：国家标签 / 年份 / 英文双语内容 / 新增日本欧洲对象"""
import json, re
from pathlib import Path

ROOT = Path(__file__).parent
objs = json.load(open(ROOT / 'parsed_v1.json', encoding='utf-8'))

# ---------- 国家归属 ----------
COUNTRY = {}
for i in 'mercury venus earth mars jupiter saturn uranus neptune pluto ceres eris moon io europa ganymede titan enceladus phobos'.split():
    COUNTRY[i] = 'nature'
for i in 'dfh1 beidou fengyun tiangong1 css change5 tianwen1 fast lamost'.split():
    COUNTRY[i] = 'cn'
for i in 'sputnik glonass salyut1 mir'.split():
    COUNTRY[i] = 'ru'
for i in 'gps starlink skylab voyager1 voyager2 pioneer10 curiosity perseverance newhorizons juno parker apollo11 kepler roman'.split():
    COUNTRY[i] = 'us'
for i in 'galileo rosetta gaia euclid'.split():
    COUNTRY[i] = 'eu'
for i in 'hayabusa akatsuki hayabusa2 slim'.split():
    COUNTRY[i] = 'jp'
for i in 'iss cassini hubble jwst alma eht'.split():
    COUNTRY[i] = 'intl'

# ---------- 英文内容（id -> (dEn, [fEn...], funEn)） ----------
EN = {
'mercury':("The planet closest to the Sun circles it in just 88 days. With almost no atmosphere, it swings from 430°C in daylight to -180°C at night.",
 ["The smallest planet in the Solar System, about 4,879 km across","Its surface is densely cratered, much like the Moon","MESSENGER remains the only spacecraft ever to orbit it"],
 "A single solar day on Mercury lasts 176 Earth days — twice as long as its year."),
'venus':("Earth's 'sister planet' is similar in size, yet a runaway greenhouse effect makes it the hottest world in the Solar System, around 465°C.",
 ["Thick sulfuric-acid clouds trap heat in a tight blanket","Surface pressure is 92 times that of Earth at sea level","Magellan mapped its entire surface with radar"],
 "On Venus the Sun rises in the west — the planet spins in the opposite direction to Earth."),
'earth':("The only world known to harbour life. Liquid water, a magnetic field and a protective atmosphere together guard this blue planet.",
 ["About 71% of the surface is covered by liquid water","Its magnetic field deflects lethal solar wind","From space it is the only planet that looks blue"],
 "Earth is the densest planet in the Solar System — a fistful of Earth material outweighs the same volume of the Sun."),
'mars':("The red planet takes its colour from iron-oxide dust. It hosts the tallest volcano in the Solar System and ancient riverbeds that hint at water.",
 ["Olympus Mons rises about 22 km, nearly 2.5 times Everest","A Martian day lasts 24 h 37 min, strikingly close to ours","Several probes are hunting for signs of ancient life"],
 "A Martian dust storm can last for months; a global one in 2018 ended the Opportunity rover's mission."),
'jupiter':("The giant of the Solar System, with more mass than all other planets combined. It is a gas giant with no solid surface.",
 ["The Great Red Spot is a storm raging for at least 350 years","It has more than 95 known moons","Galileo discovered its four largest moons in 1610"],
 "Jupiter's storm winds can reach 600 km/h — fiercer than the strongest hurricane on Earth."),
'saturn':("Famous for its magnificent rings, this gas giant is less dense than water — the only planet that could 'float'.",
 ["The rings are countless pieces of ice and rock","Titan, its largest moon, has a thick atmosphere","Cassini orbited it for 13 years"],
 "With an ocean large enough, Saturn would float like a boat."),
'uranus':("An ice giant that rolls around the Sun on its side, its axis tilted about 98°.",
 ["Discovered by William Herschel in 1781","Methane in its atmosphere gives it a cyan hue","Only one spacecraft has ever visited"],
 "Each pole of Uranus enjoys 42 years of continuous sunlight, then 42 years of darkness."),
'neptune':("The farthest planet, deep blue, with the fiercest winds in the Solar System — over 2,000 km/h.",
 ["About 4.5 billion km from the Sun","Predicted by mathematics before it was seen through a telescope","Voyager 2 is the only probe to have flown by"],
 "Neptune was 'calculated' into existence — astronomers worked out where it must be before anyone saw it."),
'pluto':("Once the ninth planet, now a dwarf planet. Its heart-shaped Sputnik Planitia makes it the most romantic destination in the far reaches.",
 ["One orbit around the Sun takes 248 years","New Horizons flew past in 2015 at just 12,500 km","Its plains are made of nitrogen and methane ice"],
 "Pluto has not completed a single orbit since its discovery in 1930."),
'ceres':("The largest object in the asteroid belt and a dwarf planet, where Dawn found deposits of salt.",
 ["About 940 km across, holding roughly a third of the belt's mass","Discovered by Piazzi in 1801","Its surface has mysterious bright spots and a pyramid-shaped mountain"],
 "Salts found on Ceres hint that a briny liquid ocean once lay beneath the crust."),
'eris':("A dwarf planet heavier than Pluto, whose discovery sparked the debate over what counts as a planet.",
 ["About 1.27 times the mass of Pluto","A highly tilted, distant orbit","It has a small moon named Dysnomia"],
 "The discovery of Eris led astronomers to redefine 'planet' in 2006."),
'moon':("Earth's only natural satellite and the first alien world humans actually set foot on.",
 ["Tidally locked — the same face always points at Earth","Apollo 11 landed the first humans in 1969","Chang'e-5 brought back 1,731 g of lunar soil in 2020"],
 "The Moon is drifting away from Earth at about 3.8 cm a year — slowly, but never stopping."),
'io':("The most volcanically active body in the Solar System, with hundreds of eruptions painting its surface in sulphur colours.",
 ["Roughly 400 active volcanoes confirmed","Eruptions constantly resurface the moon","Discovered by Galileo in 1610"],
 "Io's heat comes from tidal friction — Jupiter's gravity kneads it again and again."),
'europa':("Beneath its icy shell may lie a global ocean holding twice the water of Earth's — a prime target in the search for extraterrestrial life.",
 ["A surface cracked with water ice","Magnetic data support a salty ocean below","Europa Clipper is on its way"],
 "If life exists in Europa's ocean, it would be Earth's second ocean world."),
'ganymede':("The largest moon in the Solar System — bigger than Mercury — and the only moon with its own magnetic field.",
 ["About 5,268 km across, larger than Mercury","Has a layered interior and its own magnetosphere","Its surface bears ancient grooves and ice plains"],
 "If Ganymede orbited the Sun on its own, it would qualify as a planet."),
'titan':("Saturn's largest moon has a thick atmosphere and lakes and rivers of liquid methane — the only place besides Earth with stable surface liquid.",
 ["A nitrogen atmosphere denser than Earth's","Huygens landed successfully in 2005","Methane rain, channels, seas and lakes"],
 "On Titan you could go boating — if your boat floated in liquid methane."),
'enceladus':("A small icy moon whose south pole sprays water vapour into space, revealing a global ocean below.",
 ["Cassini flew straight through its plumes and sampled them","Organic molecules and hydrogen were detected","The subsurface ocean may be habitable"],
 "Cassini literally tasted another world's ocean as it flew through Enceladus's geysers."),
'phobos':("The larger of Mars's two moons, potato-shaped, spiralling inward and destined one day to break apart into a ring.",
 ["Orbits Mars every 7.6 hours","Approaching Mars by about 1.8 m per century","Bears the huge Stickney crater"],
 "In tens of millions of years Phobos may be torn apart by tidal forces, giving Mars a ring."),
'sputnik':("The first artificial satellite in history. Its beep-beep signal officially opened the Space Age.",
 ["58 cm across and 83.6 kg","Circled Earth every 96 minutes","Heard by amateur radio operators worldwide"],
 "It burned up in the atmosphere only three months after launch, yet changed history forever."),
'dfh1':("China's first artificial satellite, making China the fifth nation to launch one independently.",
 ["Weighed 173 kg — more than the first satellites of the other four nations combined","Broadcast the tune 'The East Is Red'","Designed for 20 days, it worked for 28"],
 "Its rocket was nicknamed the 'big red date'; the satellite is still up there, quietly orbiting."),
'beidou':("China's home-grown global navigation system, one of the four great constellations alongside GPS, Galileo and GLONASS.",
 ["A network of 55 satellites","Global networking completed in 2020","Provides positioning, navigation and timing"],
 "BeiDou's unique short-message service works like a text from space where no signal reaches."),
'gps':("The first practical satellite navigation system, now woven into everyday travel for billions.",
 ["At least 24 satellites in medium Earth orbit","Metre-level accuracy for civilian users","Originally built for military purposes"],
 "Without the nanosecond-precise atomic clocks aboard GPS, your phone's map would drift ten kilometres a day."),
'galileo':("The European Union's global navigation system, designed for high precision and full civilian control.",
 ["A constellation of 30 satellites","Accuracy from metres down to sub-metres","Global coverage"],
 "Galileo is independent of American GPS — Europe did not want to rely on anyone else for navigation."),
'glonass':("Russia's global navigation system, especially reliable at high latitudes.",
 ["A 24-satellite constellation","Works with GPS for faster fixes","Fully restored after a difficult period"],
 "At high latitudes GLONASS is easier to 'hear' than GPS, thanks to its steeper orbital inclination."),
'fengyun':("China's second-generation geostationary weather satellite, watching cloud maps and lightning around the clock.",
 ["Parked about 36,000 km above the equator","Carries advanced imagers and a lightning mapper","Produces a full cloud image every minute"],
 "Many of the live Earth cloud maps on your phone come from the Fengyun series."),
'starlink':("The largest satellite internet constellation ever built, aiming to bring broadband to every corner of the globe.",
 ["Thousands of satellites launched","Orbits at roughly 550 km","Serves remote and underserved regions"],
 "So many Starlink satellites fly overhead that they look like a moving string of lights."),
'salyut1':("The world's first space station — humanity's first attempt at living in orbit for an extended stay.",
 ["About 15.8 m long and 18.5 tonnes","Operated in orbit for 175 days","Three cosmonauts stayed 23 days"],
 "The crew died during re-entry when their capsule lost pressure — a sombre lesson in space exploration."),
'skylab':("America's first space station, converted from the third stage of a Saturn V rocket.",
 ["Three crews stayed a total of 171 days","Conducted extensive solar and Earth observation","Re-entered the atmosphere in 1979"],
 "Skylab even had a shower and a refrigerator — life in space could feel surprisingly domestic."),
'mir':("The first modular space station, in orbit for 15 years and a symbol of post-Cold War cooperation.",
 ["Assembled from modules added over time","Hosted cosmonauts from 12 countries","Designed for 5 years, it ran for 15"],
 "Mir survived fires and collisions again and again — an indestructible old town in orbit."),
'iss':("The largest human-made structure in orbit and the longest continuously inhabited space station.",
 ["About 420 tonnes, roughly the size of a football field","Circles Earth every 90 minutes at ~400 km","Continuously crewed for over 25 years"],
 "Astronauts aboard the ISS see 16 sunrises every day — sixteen days in one."),
'tiangong1':("China's first target vehicle, built to test rendezvous and docking — the key skills for a space station.",
 ["Launched in 2011","Docked repeatedly with Shenzhou spacecraft","Re-entered the atmosphere in 2018"],
 "Rendezvous and docking is like threading a needle in space — two craft shaking hands at high speed."),
'css':("China's own space station: Tianhe, Wentian and Mengtian modules in a T-shape, permanently crewed.",
 ["About 90 tonnes, designed for over 10 years","Three modules in a T configuration","Fully deployed and running many experiments"],
 "The Chinese space station opens its experiments to partners — a true international laboratory in orbit."),
'voyager1':("The farthest human-made object, now in interstellar space, carrying a golden record of Earth's sounds.",
 ["Entered interstellar space in 2012","Golden record greets listeners in 55 languages","Its signal takes over 20 hours to reach Earth"],
 "The golden record will drift through the cosmos for billions of years — a letter from Earth to the stars."),
'voyager2':("The only probe to visit Uranus and Neptune up close, completing the grand tour of the outer planets.",
 ["Visited Jupiter, Saturn, Uranus and Neptune","Launched in 1977, before Voyager 1","Still in contact with Earth today"],
 "Launched first but travelling a longer gravity-assist path, Voyager 2 still trails its twin."),
'pioneer10':("The first probe to cross the asteroid belt and fly past Jupiter, paving the way for outer-planet exploration.",
 ["Flew past Jupiter in 1973","Carried a plaque depicting humans","Lost contact with Earth in 2003"],
 "Its gold plaque showed a man, a woman and Earth's location — a business card for aliens."),
'curiosity':("A car-sized nuclear-powered rover that landed in Gale Crater in 2012 using a sky crane.",
 ["Found evidence of ancient lakes and organic molecules","Designed for 687 days, still working","Analyses rock from a distance with a laser"],
 "Engineers called its landing the 'seven minutes of terror' — from entry to touchdown."),
'perseverance':("Seeking ancient life in Jezero Crater, it seals rock cores for a future return to Earth.",
 ["Landed on Mars in 2021","Carried the Ingenuity helicopter","Has sealed multiple rock samples"],
 "Ingenuity made the first powered flight on another planet — a 39-second hop in thin Martian air."),
'cassini':("Orbited Saturn for 13 years, discovered six new moons and delivered Huygens to Titan.",
 ["Entered Saturn orbit in 2004","Found water vapour from Enceladus's ocean","Deliberately plunged into Saturn in 2017"],
 "In its final moments Cassini kept sending data — a deliberate, dramatic curtain call."),
'newhorizons':("Racing towards the edge of the Solar System at over 16 km/s, it made the first close study of Pluto in 2015.",
 ["Flew past Pluto in 2015","Visited Kuiper Belt object Arrokoth in 2019","Was about 5 billion km from Earth at flyby"],
 "Its heart-shaped image of Pluto turned the distant dwarf planet into an instant favourite."),
'change5':("China's first lunar sample-return mission, bringing 1,731 g of lunar soil safely home.",
 ["Completed 'orbit, land and return'","Found a new lunar mineral in the soil","Its return capsule skipped through the atmosphere"],
 "Chang'e-5's soil revealed the Moon is younger than scientists had imagined."),
'tianwen1':("China's first Mars mission achieved orbit, landing and roving in a single flight, with Zhurong exploring the surface.",
 ["Landed in Utopia Planitia in 2021","Orbit, landing and roving in one mission","Zhurong drove over 1,900 metres"],
 "From launch to landing took just 202 days — one mission did what others split into several."),
'juno':("Orbiting Jupiter's poles, it crossed intense radiation belts to probe the planet's interior and magnetic field.",
 ["Entered Jovian orbit in 2016","Found giant cyclones at both poles","Suggested Jupiter's core may be 'fuzzy'"],
 "Juno's electronics sit inside a thick titanium vault to survive Jupiter's lethal radiation."),
'parker':("The first spacecraft designed to 'touch the Sun', flying into the corona and facing 1,400°C heat.",
 ["Launched in 2018 with repeated solar flybys","A carbon-composite shield protects the instruments","First spacecraft to fly through the corona"],
 "It is the fastest human-made object ever — close to 700,000 km/h."),
'apollo11':("The first crewed Moon landing. Armstrong left 'one small step for man, one giant leap for mankind'.",
 ["Landed on 20 July 1969","Brought back 21.5 kg of lunar samples","Watched by roughly 600 million people"],
 "Its onboard computer had less memory than a single photo today — yet it took humans to the Moon."),
'hubble':("Observing the cosmos from above the atmosphere for over 30 years, it rewrote our understanding of the age and expansion of the universe.",
 ["A 2.4-metre primary mirror","The Hubble Deep Field revealed thousands of galaxies","Shuttle missions repeatedly extended its life"],
 "Hubble's Pillars of Creation became one of the most famous astronomical images ever made."),
'jwst':("The most powerful space telescope ever built, using infrared eyes to look back at the birth of the universe.",
 ["A 6.5-metre mirror in 18 segments","Sits at L2, 1.5 million km from Earth","Has already found bright galaxies from the early universe"],
 "Its sunshield is the size of a tennis court, keeping the mirror at -230°C."),
'kepler':("Built to hunt exoplanets, it counted thousands of new worlds in the Milky Way using the transit method.",
 ["Confirmed over 2,600 exoplanets","Showed that planets are common in the galaxy","Retired in 2018 when fuel ran out"],
 "Kepler watched for a tiny dip in a star's brightness — the shadow of a planet passing by."),
'fast':("The world's largest single-dish radio telescope, nestled in a karst depression in Guizhou, listening to faint cosmic signals.",
 ["A 500-metre dish, the area of 30 football fields","Has found hundreds of new pulsars","Detects extremely weak radio waves"],
 "FAST's dish is made of 4,450 panels that deform in real time — an eye that can blink."),
'alma':("A radio telescope array on the high Atacama Plateau in Chile, tuned to the birth of stars and planets.",
 ["66 antennas working as one","Sited at about 5,000 m altitude","Imaged planet-forming discs and stellar nurseries"],
 "ALMA sits in one of the driest places on Earth — dry air lets millimetre waves through clearly."),
'eht':("A virtual Earth-sized telescope linking radio observatories worldwide, which captured the first image of a black hole.",
 ["Released the first black-hole image, M87*, in 2019","Released Sgr A*, the Milky Way's centre, in 2022","Petabytes of data were shipped on hard drives"],
 "The EHT is not one telescope — it is a planet-sized network stitched together."),
'lamost':("A wide-field multi-object spectroscopic telescope that observes thousands of celestial targets at once.",
 ["Observes up to 4,000 objects simultaneously","Has released over ten million spectra","Located at Xinglong, Hebei"],
 "One LAMOST does the spectral survey work that would take a whole fleet of telescopes."),
# ---- 新增欧洲 ----
'rosetta':("ESA's comet mission that chased a comet for a decade and deployed the first lander onto its nucleus.",
 ["Launched in 2004 and reached comet 67P in 2014","Philae became the first lander on a comet","Revealed water and organic molecules on the comet"],
 "Rosetta spent ten years catching a comet that was itself racing around the Sun."),
'gaia':("ESA's astrometry mission that charted the positions and motions of over a billion stars before its science payload was switched off in March 2025.",
 ["Launched in 2013 and operated at L2 for twelve years","Measured star positions with micro-arcsecond precision","Delivered the most detailed map of our galaxy ever made"],
 "Gaia built a 3D map of a billion stars — a full census of the Milky Way."),
'roman':("NASA's flagship infrared survey telescope, launched on a Falcon Heavy in 2026 to chart the accelerating universe from the Sun-Earth L2 point.",
 ["2.4-metre mirror donated by the U.S. National Reconnaissance Office","300.8-megapixel Wide-Field Instrument covering 0.28 square degrees","CGI coronagraph reaches contrasts of 10^-8 to 10^-10"],
 "Roman's mirror was originally built to spy on Earth from orbit — now it is looking the other way, all the way back to the first galaxies."),
'euclid':("ESA's dark-universe surveyor, which is building a three-dimensional map of the cosmos out to 10 billion years of its history.",
 ["Launched on a Falcon 9 in July 2023 and halo-orbiting L2 since August","1.2-metre Korsch telescope with a 600-megapixel visible imager","Will survey 15,000 square degrees — about a third of the whole sky"],
 "Euclid and Roman attack the same question from opposite ends: Euclid measures cosmic expansion with enormous precision, Roman sweeps vast swaths of sky at enormous speed."),
# ---- 新增日本 ----
'hayabusa':("JAXA's pioneering mission that brought the first asteroid samples back to Earth from Itokawa.",
 ["Launched in 2003 and returned in 2010","First sample return from an asteroid","Survived engine trouble and a lost communications link"],
 "Hayabusa's sample capsule landed in the Australian outback after a seven-year, 5-billion-km round trip."),
'akatsuki':("Japan's Venus Climate Orbiter, which entered Venus's atmosphere after a five-year wait following an initial failure.",
 ["Launched in 2010, orbit achieved in 2015","Studies the planet's thick cloud deck","Tracks lightning and atmospheric waves"],
 "Akatsuki missed its first orbital insertion, then waited five years for a second chance — and made it."),
'hayabusa2':("JAXA's follow-up mission that returned samples from the asteroid Ryugu and released a small lander on its surface.",
 ["Launched in 2014 and returned samples in 2020","Deployed the MINERVA-II rovers and MASCOT lander","Found water and organic matter in Ryugu's soil"],
 "Hayabusa2 fired an impactor into Ryugu to expose fresh material, then scooped it up."),
'slim':("Japan's Smart Lander for Investigating Moon achieved a precise soft landing in 2024, making Japan the fifth nation to do so.",
 ["Landed near the Shioli crater in January 2024","Demonstrated pinpoint landing within 100 metres","Deployed a small hopping rover on the lunar surface"],
 "SLIM landed on the Moon's side rather than its flat top — a technology demo that stuck the landing."),
}

NEW = [
 dict(id="rosetta",n="罗塞塔号",en="Rosetta",cat="probe",by="欧洲空间局 ESA",yr="2004",star=1,
      d="欧洲空间局的彗星探测任务，追逐一颗彗星十年，并把人类首个着陆器送上彗核。",
      f=["2004 年发射，2014 年抵达 67P 彗星","菲莱成为首个登陆彗星的着陆器","发现彗星上的水与有机分子"],
      fun="罗塞塔花了十年追赶一颗同样在高速绕太阳飞行的彗星。"),
 dict(id="gaia",n="盖亚望远镜",en="Gaia",cat="scope",by="欧洲空间局 ESA",yr="2013",star=1,
      d="欧洲空间局的天体测量卫星，测定十亿多颗恒星的位置与运动，绘制银河系地图。它在日地 L2 点工作了十二年，2025 年 3 月 27 日关闭科学载荷退役。",
      f=["2013 年发射，2025 年 3 月关闭载荷退役","以微角秒精度测量恒星","已发布迄今最精细的银河系地图"],
      fun="盖亚给十亿颗恒星建立了三维地图——相当于给银河系做了一次人口普查。"),
 dict(id="roman",n="罗曼空间望远镜",en="Nancy Grace Roman Space Telescope",cat="scope",by="美国 NASA 戈达德航天飞行中心",yr="2026",star=1,
      d="NASA 的旗舰红外巡天望远镜，2026 年 8 月 30 日由猎鹰重型火箭发射升空，同年 12 月抵达日地 L2 点并进入晕轨道。它用一面与哈勃同口径的 2.4 米主镜，搭配 3.008 亿像素的广域相机，单次视场是哈勃的 100 倍，巡天速度最高可达哈勃的 1000 倍。",
      f=["主镜口径 2.4 米，与哈勃相同，重量却不足哈勃的四分之一","广域相机 WFI 3.008 亿像素、18 颗探测器，单次视场 0.28 平方度","日冕仪 CGI 对比度达 10⁻⁸ 至 10⁻¹⁰，可直接成像系外行星","波段 0.48–2.30 微米，覆盖可见光到近红外","2026 年 12 月进入 L2 晕轨道，2027 年 1 月正式开始科学运行"],
      fun="罗曼的主镜来自美国国家侦察局的一批闲置侦察卫星镜面——原本用来盯着地球，如今它把镜头转向了宇宙诞生的地方。"),
 dict(id="euclid",n="欧几里得空间望远镜",en="Euclid",cat="scope",by="欧洲空间局 ESA",yr="2023",star=1,
      d="欧洲空间局的暗宇宙探测器，2023 年 7 月 1 日由猎鹰 9 号发射升空，一个月后抵达日地 L2 点并进入晕轨道。它用 1.2 米口径的 Korsch 望远镜与 6 亿像素的可见光相机，测绘 1.5 万平方度天区（约占全天三分之一），建成宇宙的三维地图，用以追踪暗能量如何推动宇宙加速膨胀。",
      f=["2023 年 7 月 1 日发射，8 月抵达 L2 点","1.2 米 Korsch 望远镜 + 6 亿像素可见光相机","规划巡天 1.5 万平方度，约占全天三分之一","在轨质量 2 吨，任务寿命至少 6 年"],
      fun="罗曼与欧几里得是一对搭档：一个以大视场快速扫描全天空，一个以极高灵敏度精修同一片宇宙——共同测量那个正在加速膨胀的宇宙。"),
 dict(id="hayabusa",n="隼鸟号",en="Hayabusa",cat="probe",by="日本 JAXA",yr="2003",star=1,
      d="日本宇宙航空研究开发机构的开创性任务，首次把小行星样本带回地球。",
      f=["2003 年发射，2010 年返回","人类首次从小行星取回样本","历经引擎故障与通信中断仍完成使命"],
      fun="隼鸟号的样本舱在澳大利亚内陆着陆，走完了七年、约 50 亿公里的往返旅程。"),
 dict(id="akatsuki",n="拂晓号",en="Akatsuki",cat="probe",by="日本 JAXA",yr="2010",star=0,
      d="日本的金星气候轨道器，在首次入轨失败五年后成功进入金星大气层。",
      f=["2010 年发射，2015 年入轨成功","研究金星厚厚的云层","观测闪电与大气波动"],
      fun="拂晓号第一次入轨失败后等了五年才等到第二次机会——它抓住了。"),
 dict(id="hayabusa2",n="隼鸟2号",en="Hayabusa2",cat="probe",by="日本 JAXA",yr="2014",star=1,
      d="隼鸟号的后续任务，从龙宫小行星带回样本，并在其表面释放小型着陆器。",
      f=["2014 年发射，2020 年带回样本","释放 MINERVA-II 巡视器与 MASCOT 着陆器","在龙宫土壤中发现水与有机物"],
      fun="隼鸟2号向龙宫发射撞击器炸出新鲜物质，再把它们采集回来。"),
 dict(id="slim",n="SLIM 登月器",en="SLIM",cat="probe",by="日本 JAXA",yr="2024",star=1,
      d="日本的精确软着陆验证器，2024 年成功登月，使日本成为第五个实现月球软着陆的国家。",
      f=["2024 年 1 月着陆于希奥利陨石坑附近","实现百米级精确着陆","释放了一台小型跳跃式巡视器"],
      fun="SLIM 降落在月球的斜坡上而非平坦处——一次硬核的精准落点验证。"),
]

# ---------- 注入字段 ----------
all_objs = objs + NEW
for o in all_objs:
    o['country'] = COUNTRY.get(o['id'], 'intl')
    nums = re.findall(r'\b(?:19|20)\d{2}\b', o['yr'])
    o['year'] = int(nums[0]) if nums else 0
    dEn, fEn, funEn = EN[o['id']]
    o['dEn'], o['fEn'], o['funEn'] = dEn, fEn, funEn

# 时间轴：自然天体 year=0（单列"远古/自然"），人造物按年份
assert len(all_objs) == 59, len(all_objs)
assert all(o['id'] in EN for o in all_objs), [o['id'] for o in all_objs if o['id'] not in EN]
json.dump(all_objs, open(ROOT/'data_v2.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
print('objects', len(all_objs))
print('countries', dict(Counter(o['country'] for o in all_objs)))
print('cats', dict(Counter(o['cat'] for o in all_objs)))
print('years', min(o['year'] for o in all_objs if o['year']), '-', max(o['year'] for o in all_objs))