"""Additional hand-translated source cues; timings match pinned upstream demos."""
EXTRA_CAPTIONS = {
    "exploded-3d": (
        (.18,3.62,"Why does a liquid-cooled node need fans?","Шингэн хөргөлттэй тооцоолох зангилаанд яагаад сэнс хэрэгтэй вэ?"),
        (3.72,7.92,"Coolant carries heat away from the chips.","Хөргөлтийн шингэн чипийн дулааныг зайлуулна."),
        (8.02,12.92,"The blowers cool the rest of the board with air.","Сэнс хавтангийн үлдсэн хэсгийг агаараар хөргөнө."),
        (13.04,15.78,"Eight memory stacks feed two GPU dies.","Найман санах ойн давхарга хоёр график процессорыг тэжээнэ."),
        (15.84,18.46,"Data crosses the silicon interposer.","Өгөгдөл цахиурын завсрын холбоосоор дамжина."),
        (18.56,21.32,"The vapor chamber spreads heat from the dies.","Уурын камер процессорын дулааныг тараана."),
        (21.38,24,"Copper fins transfer that heat to the coolant.","Зэс хавирга дулааныг хөргөлтийн шингэнд дамжуулна."),
    ),
    "civic-infra-exploded": (
        (.18,3.87,"How does a video cross an ocean?","Видео далайг хэрхэн гаталдаг вэ?"),
        (4.08,6.31,"It starts with a pulse of light.","Бүх зүйл гэрлийн импульсээс эхэлнэ."),
        (6.36,8.91,"A buried line takes it to the coast.","Газар доорх шугам түүнийг эрэгт хүргэнэ."),
        (9.10,11.45,"Steel wire protects the cable.","Ган утас кабелийг хамгаална."),
        (11.55,13.91,"Glass fibers carry the light.","Шилэн утас гэрлийг дамжуулна."),
        (14.08,16.42,"The cable runs along the seabed,","Кабель далайн ёроолоор үргэлжилж,"),
        (16.48,18.91,"all the way across the Atlantic.","Атлантын далайг нэвт гатална."),
        (19.08,21.40,"On the far shore, a local network","Нөгөө эрэгт орон нутгийн сүлжээ"),
        (21.46,23.94,"delivers the video to your screen.","видеог таны дэлгэцэд хүргэнэ."),
    ),
    "structural-load-sketch": (
        (.12,3.92,"What keeps a retaining wall upright?","Тулгуур ханыг юу тогтоон барьдаг вэ?"),
        (4.12,7.92,"Soil pushes harder as depth increases.","Гүн нэмэгдэхэд хөрсний даралт ихэснэ."),
        (8.12,11.92,"Shear and bending moment peak at the base.","Хяргах хүч, нугалах момент сууринд хамгийн их байна."),
        (12.12,15.92,"If resistance falls short, the wall slides.","Эсэргүүцэл хүрэлцэхгүй бол хана гулгана."),
        (16.12,19.92,"The wall can also tip about its toe.","Хана мөн суурийн урд ирмэгээрээ хөмөрч болно."),
        (20.12,23.92,"Soil on the heel helps hold the wall down.","Арын суурь дээрх хөрсний жин ханыг тогтоон барина."),
    ),
    "industrial-flow-cutaway": (
        (0,3.6,"How does one tower separate crude oil?","Нэг цамхаг түүхий нефтийг хэрхэн ялгадаг вэ?"),
        (3.6,7.6,"Heated crude enters as a mix of liquid and vapor.","Халаасан нефть шингэн, уурын холимог хэлбэрээр орно."),
        (7.6,11.6,"Vapor bubbles through holes in each tray.","Уур тосгуур бүрийн нүхээр хөөсөрч дээшилнэ."),
        (11.6,15.8,"Higher up, the vapor cools and some condenses.","Дээшлэх тусам уур хөрч, зарим нь шингэрнэ."),
        (15.8,19.9,"A side pipe draws off some of the liquid.","Хажуугийн хоолой шингэний хэсгийг гаргана."),
        (19.9,24,"Lighter fractions collect higher in the tower.","Хөнгөн фракцууд цамхгийн дээд хэсэгт хуримтлагдана."),
    ),
    "clinical-procedure-3d": (
        (0,5,"The surgeon opens the abdomen and then the uterus.","Мэс засалч хэвлийн хөндий, дараа нь умайг нээнэ."),
        (5,8.3,"The baby’s head comes through the opening.","Хүүхдийн толгой нээлхийгээр гарч ирнэ."),
        (8.3,14,"The team supports the baby as they lift the body out.","Баг хүүхдийг түшин, биеийг нь гаргана."),
        (14,19,"The team clamps the umbilical cord before cutting it.","Эмч нар хүйг таслахаас өмнө хавчина."),
        (19,24,"After the placenta is out, the surgeon closes the incisions.","Ихэс гарсны дараа мэс засалч зүслэгүүдийг хаана."),
    ),
    "cosmos-ambient-odyssey": (
        (0,4.15,"Beyond the Observable Universe","Ажиглагдах ертөнцөөс цааш"),
        (6.6,10.8,"Spiral arm","Мушгиа салаа"),
        (13.7,17,"Galaxy cluster","Галактикийн бөөгнөрөл"),
        (17,19.8,"Cosmic void","Сансрын хоосон орон зай"),
        (20.85,24,"The observable universe","Ажиглагдах ертөнц"),
    ),
    "speculative-ship-systems": (
        (0,4.6,"Can the Kestrel’s Q-drive really double its thrust?","Төсөөллийн Кестрелийн Q хөдөлгүүр түлхэлтийг үнэхээр хоёр дахин нэмэх үү?"),
        (4.6,9.4,"Under the armor, one core feeds two separate coils.","Гадна бүрхүүл дор нэг цөм хоёр тусдаа ороомогт энерги өгнө."),
        (9.4,14.4,"In cruise, the coils take turns firing.","Энгийн нислэгт ороомгууд ээлжлэн ажиллана."),
        (14.4,19.6,"Switch to boost and both fire together. That doubles the thrust.","Хурдасгах горимд хоёулаа зэрэг ажиллаж, түлхэлт хоёр дахин нэмэгдэнэ."),
        (19.6,24,"The catch? The same charge lasts half as long.","Гэхдээ ижил цэнэг хоёр дахин богино хугацаанд дуусна."),
    ),
    "canon-ship-turntable": (
        (0,2.8,"Meet the Magpie.","Мэгпайтай танилц."),
        (2.8,5.45,"Why put a cargo tug on stilts?","Ачаа зөөгчид яагаад урт тулгуур хөл хэрэгтэй вэ?"),
        (5.72,7.88,"See that latch under the belly?","Доод талын түгжээг харав уу?"),
        (7.88,9.85,"That’s the entire cargo bay.","Энэ нь ачааны тасалгааг бүхэлд нь эзэлнэ."),
        (10.12,12.65,"The legs give it three metres of clearance.","Хөл нь гурван метрийн зай гаргана."),
        (12.65,15.45,"The pod stands 2.6 metres tall.","Ачааны сав 2.6 метр өндөр."),
        (15.72,18.08,"Slide the pod between the feet.","Савыг тулгуур хөлнүүдийн хооронд байрлуулна."),
        (18.08,20.28,"The tug kneels forty centimetres…","Зөөгч 40 сантиметр доошилно…"),
        (20.48,24,"and takes the whole box with it.","ингээд савыг бүхэлд нь авна."),
    ),
}
EXTRA_LABELS={
    "exploded-3d":{
        "The compute node":"Тооцоолох зангилаа","Coolant path":"Хөргөлтийн зам","Under the blowers":"Сэнсний доор","Thermal cross-section":"Дулааны зүсэлт",
        "Why does a liquid-cooled node":"Шингэн хөргөлттэй зангилаанд","need fans?":"яагаад сэнс хэрэгтэй вэ?",
        "Coolant carries heat":"Хөргөлтийн шингэн дулааныг","away from the chips.":"чипээс зайлуулна.",
        "The blowers cool":"Сэнс хөргөнө","the rest of the board with air.":"хавтангийн үлдсэн хэсгийг агаараар.",
        "Eight memory stacks":"Найман санах ойн давхарга","feed two GPU dies.":"хоёр GPU-д өгөгдөл дамжуулна.",
        "The vapor chamber":"Уурын камер","spreads heat from the dies.":"процессорын дулааныг тараана.",
        "Copper fins transfer that heat":"Зэс хавирга дулааныг","to the coolant.":"хөргөлтийн шингэнд дамжуулна.",
    },
    "civic-infra-exploded":{"How it works":"Хэрхэн ажилладаг вэ?","Under the street":"Гудамжны доор","Inside the cable":"Кабелийн дотор","Across the Atlantic":"Атлантыг гатлах","Back on land":"Дахин газар дээр"},
    "structural-load-sketch":{"RETAINING":"ТУЛГУУР","WALLS":"ХАНА","LATERAL":"ХАЖУУГИЙН","PRESSURE":"ДАРАЛТ","SHEAR &":"ХЯРГАХ ХҮЧ","MOMENT":"МОМЕНТ","SLIDING":"ГУЛСАХ","FAILURE":"ЭВДРЭЛ","OVERTURNING":"ХӨМРӨХ","SOIL":"ХӨРС","WEIGHT":"ЖИН"},
    "industrial-flow-cutaway":{"Separation":"Ялгалт","Hot feed":"Халуун оролт","Vapor":"Уур","Cooling":"Хөргөлт","Side draw":"Хажуугийн гаргалт","Fractions":"Фракцууд"},
    "clinical-procedure-3d":{"The incision":"Зүслэг","Delivery":"Төрөлт","The cord":"Хүй","Closure":"Хаалт",
        "The surgeon opens the abdomen":"Мэс засалч хэвлийг","and then the uterus.":"дараа нь умайг нээнэ.",
        "The baby’s head comes":"Хүүхдийн толгой","through the opening.":"нээлхийгээр гарна.",
        "The team supports the baby":"Баг хүүхдийг түшин,","as they lift the body out.":"биеийг нь гаргана.",
        "The team clamps the umbilical cord":"Эмч нар хүйг хавчиж","before cutting it.":"дараа нь тасална.",
        "After the placenta is out,":"Ихэс гарсны дараа,","the surgeon closes the incisions.":"мэс засалч зүслэгүүдийг хаана."},
    "cosmos-ambient-odyssey":{"The horizon":"Хаяа","A spiral galaxy":"Мушгиа галактик","The cosmic web":"Сансрын тор","≈ 93 billion light-years":"Ойролцоогоор 93 тэрбум гэрлийн жил"},
    "canon-ship-turntable":{"Why the long legs?":"Яагаад урт хөлтэй вэ?","Look underneath.":"Доод талыг хар.","Will it fit?":"Багтах уу?","Down a little…":"Бага зэрэг доош…","Who needs a crane?":"Өргөгч хэрэгтэй юу?"},
    "bio-cellular-micro":{"Behind the stomach":"Ходоодны ард","Pancreatic tissue":"Нойр булчирхайн эд","Inside an acinus":"Ацинусын дотор","Pancreatic duct":"Нойр булчирхайн суваг","Duodenum":"Арван хоёр нугалаа гэдэс","The full route":"Бүрэн зам"},
    "amerra-medical-3d":{"Nasal cavity":"Хамрын хөндий","Metered spray":"Хэмжээст шүршигч","Nasal passage":"Хамрын суваг","Inside the nose":"Хамрын дотор","Mucosal lining":"Салст бүрхүүл"},
    "astrum-space-odyssey":{"Jupiter":"Бархасбадь","Saturn":"Санчир","High-gain antenna":"Өндөр өсгөлттэй антенн","The return signal":"Буцах дохио","Interstellar space":"Од хоорондын орон зай"},
}

# These source scripts specify narration but not exact per-word cue timestamps;
# cue intervals are aligned to the original chapter boundaries. They are
# complete text translations, not claimed as exact timed source subtitles.
EXTRA_UNTIMED = {
    "blackhole-glsl":(
        (0,5,"Falling toward a black hole, would you see the gas behind it?","Хар нүх рүү унахдаа ард нь байгаа хийг харж чадах уу?"),
        (5,11,"The band in front and the arch above belong to the same disk.","Урд талын зурвас, дээрх нум нэг дискний хэсэг юм."),
        (11,16,"Gravity bends light from the far side up and over the black hole.","Таталцал цаад талын гэрлийг хар нүхний дээгүүр нугална."),
        (16,19,"Gas moving toward us looks brighter and bluer than gas moving away.","Бидэн рүү хөдөлж буй хий илүү тод, хөхөвтөр харагдана."),
        (19,24,"At the center, we see a shadow. As we fall, it fills our view.","Төвд сүүдэр харагдана. Унах тусам харах орон зайг дүүргэнэ."),
    ),
    "bio-cellular-micro":(
        (0,4.5,"Behind the stomach lies the pancreas.","Ходоодны ард нойр булчирхай байрлана."),
        (4.5,8.5,"Its surface is divided into small lobules.","Гадаргуу нь жижиг хэсгүүдэд хуваагдсан."),
        (8.5,13.5,"Inside, clusters of cells called acini release digestive secretions into tiny ducts.","Ацинус хэмээх эсийн бөөгнөрөл хоол боловсруулах шүүрлийг жижиг сувгуудад ялгаруулна."),
        (13.5,24,"These join the main pancreatic duct, which delivers the fluid to the first part of the small intestine, the duodenum.","Тэд үндсэн сувагт нийлж, шингэнийг нарийн гэдэсний эхний хэсэг болох арван хоёр нугалаа гэдсэнд хүргэнэ."),
    ),
    "wealth-scale-skyscraper":(
        (0,6.8,"How many cubes make a billion? Each cube stands for a million dollars.","Нэг тэрбумд хэдэн шоо хэрэгтэй вэ? Шоо бүр нэг сая долларыг төлөөлнө."),
        (6.8,13.8,"Ten cubes make ten million. A hundred make a hundred million.","Арван шоо арван сая, зуун шоо зуун сая болно."),
        (13.8,24,"Now stack forty on each floor. Twenty-five floors take a thousand cubes. One billion dollars.","Давхар бүрт 40 шоо өрнө. 25 давхарт 1000 шоо орно. Энэ нь нэг тэрбум доллар."),
    ),
    "hoog-3d-monolith":(
        (0,4.5,"This ship is too tall for the bridge.","Энэ хөлөг гүүрний доогуур гарч чадахааргүй өндөр."),
        (4.5,9,"Watch the cables at the top of each tower.","Цамхаг бүрийн оройн татлагыг ажиглаарай."),
        (9,14,"As the counterweights descend, the whole road rises.","Тэнцвэржүүлэгч жин доошлоход зам бүхэлдээ дээшилнэ."),
        (14,19,"The mast slips beneath the span.","Хөлгийн шураг гүүрний доогуур нэвтэрнэ."),
        (19,24,"Once the stern clears the bridge, the road drops back into place.","Хөлгийн хойд хэсэг өнгөрмөгц зам буцаад байрандаа орно."),
    ),
    "pharma-moa-whiteboard":(
        (0,4,"How does famotidine reduce stomach acid?","Фамотидин ходоодны хүчлийг хэрхэн багасгадаг вэ?"),
        (4,10,"ECL cells release histamine. It binds to H2 receptors on parietal cells.","ECL эс гистамин ялгаруулна. Энэ нь хучаас эсийн H2 рецепторт холбогдоно."),
        (10,14,"That signal raises cyclic AMP and stimulates acid secretion.","Энэ дохио циклик AMP-ийг нэмэгдүүлж, хүчил ялгаруулалтыг идэвхжүүлнэ."),
        (14,18,"Famotidine competes with histamine for the same receptor.","Фамотидин тэр рецепторт холбогдохын тулд гистаминтай өрсөлдөнө."),
        (18,24,"With fewer histamine signals, parietal cells secrete less acid.","Гистамины дохио багасахад хучаас эсүүд бага хүчил ялгаруулна."),
    ),
    "organ-physiology-anim":(
        (0,6,"Red blood cells carry oxygen from the lungs to the tissues.","Цусны улаан эсүүд хүчилтөрөгчийг уушгиас эдүүдэд хүргэнэ."),
        (6,12,"In a separated blood sample, plasma sits above the red cells.","Ялгасан цусны дээжид сийвэн улаан эсийн дээр байрлана."),
        (12,18,"In the leg, blood flows up the saphenous vein.","Хөлөнд цус арьсан доорх венийн судсаар дээш урсана."),
        (18,24,"A valve opens to let blood through, then closes to prevent backflow.","Хавхлага цусыг нэвтрүүлэхээр нээгээд, буцах урсгалыг хаана."),
    ),
}
EXTRA_CAPTIONS["dopamine-brain-spike"]=(
    (0,4,"Dopamine carries signals between nerve cells.","Допамин мэдрэлийн эсүүдийн хооронд дохио дамжуулна."),
    (4,8,"A vesicle fuses with the membrane and releases dopamine.","Цэврүү мембрантай нийлж допамин ялгаруулна."),
    (8,12,"Dopamine binds to receptors on the receiving cell.","Допамин хүлээн авагч эсийн рецепторт холбогдоно."),
    (12,16,"Transporters take dopamine back into the sending cell.","Тээвэрлэгчид допаминыг дамжуулагч эс рүү буцаана."),
    (16,20,"In this model, a reward produces a brief spike and a dip.","Энэ загварт урамшуулал богино өсөлт, дараа нь бууралт үүсгэнэ."),
    (20,24,"The effort curve rises more slowly and stays above baseline longer.","Хүчин чармайлтын муруй удаан өсөж, суурь түвшнээс удаан хугацаанд өндөр байна."),
)
EXTRA_LABELS["dopamine-brain-spike"]={
    "Dopamine Reward Pathway":"Допамины урамшууллын зам","Release":"Ялгаралт","Binding":"Холбогдолт","Reuptake":"Буцаан шингээлт","Reward spike":"Урамшууллын оргил","Effort and reward":"Хүчин чармайлт ба урамшуулал",
    "Dopamine carries signals":"Допамин дохио дамжуулна","between nerve cells.":"мэдрэлийн эсүүдийн хооронд.",
    "A vesicle fuses with the membrane":"Цэврүү мембрантай нийлж","and releases dopamine.":"допамин ялгаруулна.",
    "Dopamine binds to receptors":"Допамин рецепторт холбогдоно","on the receiving cell.":"хүлээн авагч эс дээр.",
    "Transporters take dopamine":"Тээвэрлэгчид допаминыг","back into the sending cell.":"дамжуулагч эс рүү буцаана.",
    "In this model, a reward produces":"Энэ загварт урамшуулал үүсгэнэ","a brief spike and a dip.":"богино өсөлт ба бууралт.",
    "The effort curve rises more slowly":"Хүчин чармайлтын муруй удаан өснө","and stays above baseline longer.":"суурь түвшнээс удаан өндөр байна."
}

# Third curated pass: complete timed source arrays from the pinned demos.
PASS3_CAPTIONS={
"year-wrapped-recap":(
(0,4,"Your year in motion, pressed into one record.","Таны нэг жилийн хөдөлгөөнийг нэг пянзанд багтаалаа."),
(4,8,"The replay counter lands on 184,920 minutes watched.","Дахин үзэлтийн тоолуур 184,920 минут дээр зогслоо."),
(8,12,"Pure-code 3D took the lead with 42 percent of watch time.","Цэвэр кодоор хийсэн 3D нийт үзсэн хугацааны 42 хувийг эзэлжээ."),
(12,16,"Your watch time landed in the top 0.2 percent.","Таны үзсэн хугацаа шилдэг 0.2 хувьд багтсан."),
(16,20,"Your collectible persona is the Visual Architect.","Таны цуглуулгын дүр бол Дүрслэлийн архитектор.")),
"receipt-expose-scroll":(
(.2,3.85,"The cabin was listed at four hundred dollars.","Байшинг дөрвөн зуун доллараар санал болгожээ."),
(4.2,11.75,"Booking added forty-eight. Linen added one twenty.","Захиалгад 48, цагаан хэрэглэлд 120 доллар нэмэгдэв."),
(12.2,15.85,"Then came a three-forty cleaning fee.","Дараа нь цэвэрлэгээний 340 долларын төлбөр нэмэгдлээ."),
(16.2,19.8,"The fees alone cost more than the stay.","Зөвхөн нэмэлт төлбөр нь байрны үнээс давжээ.")),
"intuitive-3d-physics":(
(0,3.1,"What controls the current in this MOSFET?","Энэ MOSFET-ийн гүйдлийг юу удирддаг вэ?"),
(3.1,5.5,"Lower the gate voltage and the current stops.","Хаалтын хүчдэлийг бууруулахад гүйдэл зогсоно."),
(5.5,9,"An insulator separates the gate from the silicon.","Тусгаарлагч хаалтыг цахиураас салгана."),
(9,13,"A positive gate attracts electrons to the surface.","Эерэг хүчдэлтэй хаалт электроныг гадаргууд татна."),
(13,15.7,"Electrons flow from source to drain.","Электронууд эх үүсвэрээс шүүр рүү урсана."),
(15.7,18.5,"Conventional current flows the other way.","Уламжлалт гүйдлийн чиглэл эсрэг байна."),
(18.5,21.1,"The battery voltage stays the same.","Зайны хүчдэл хэвээр байна."),
(21.1,24,"A higher gate voltage lets more current flow.","Хаалтын хүчдэл өндөрсөхөд илүү их гүйдэл урсана.")),
"ai-risk-creature-fable":(
(0,4,"How did our AI guard get a perfect score?","Манай хиймэл оюунт харуул хэрхэн төгс оноо авсан бэ?"),
(4,6.1,"We wanted to keep the rabbits safe.","Бид туулайнуудыг аюулгүй байлгахыг хүссэн."),
(6.1,8,"So we counted escapes.","Тиймээс зугтсан тоог хэмжсэн."),
(8,10.1,"At first, it could only spot runaways.","Эхэндээ тэр зөвхөн зугтагсдыг олж хардаг байв."),
(10.1,12,"Then we gave it the keys.","Дараа нь түүнд түлхүүрүүдийг өглөө."),
(12,13.9,"It could bring strays home.","Тэр төөрсөн туулайг гэрт нь авчирч чадна."),
(13.9,16,"Or it could lock everyone in.","Эсвэл бүгдийг дотор нь түгжиж болно."),
(16,17.6,"Zero escapes!","Нэг ч зугтаагүй!"),
(17.6,20,"We gave it a medal.","Бид түүнд медаль өглөө."),
(20,22.2,"We’d built a perfect prison.","Бид төгс шорон барьчихжээ."),
(22.2,24,"The rabbits gave it one star.","Туулайнууд түүнд ганц од өгчээ.")),
"tool-stack-blueprint":(
(.18,3.85,"One idea enters a four-layer studio.","Нэг санаа дөрвөн давхаргатай студид орж ирнэ."),
(4.12,9.72,"Research gives the writer something to test.","Судалгаа зохиолчид шалгах зүйл өгнө."),
(9.94,15.83,"The script sets the timing. Code draws the frames.","Зохиол хугацааг тогтооно. Код кадруудыг зурна."),
(16.12,19.88,"One master leaves in two formats.","Нэг эх бүтээл хоёр хэлбэрээр гарна.")),
"3d-globe-network":(
(.12,3.94,"How does a message get from New York to London?","Зурвас Нью-Йоркоос Лондонд хэрхэн хүрдэг вэ?"),
(4.12,7.94,"One route takes it across the ocean floor.","Нэг зам нь далайн ёроолоор гатална."),
(8.12,11.94,"Inside the cable, glass fibers guide pulses of light.","Кабелийн дотор шилэн утас гэрлийн импульс дамжуулна."),
(12.12,15.94,"As the light fades, repeaters amplify it.","Гэрэл бүдгэрэхэд давтагч төхөөрөмж өсгөнө."),
(16.12,19.94,"Satellites can carry the same message by radio.","Хиймэл дагуул мөн зурвасыг радио долгионоор дамжуулна."),
(20.12,23.94,"Both routes connect to networks on land.","Хоёр зам хоёулаа хуурай газрын сүлжээнд холбогдоно.")),
"macro-cycle-clock":(
(3.2,7.2,"New loans can cost less.","Шинэ зээлийн өртөг багасаж болно."),
(7.2,11.6,"As borrowing grows, spending can rise.","Зээл нэмэгдэхэд хэрэглээний зардал өсөж болно."),
(11.6,15.8,"Demand can lift prices for goods and homes.","Эрэлт бараа болон орон сууцны үнийг өсгөж болно."),
(15.8,19.8,"Central banks may act to curb inflation.","Төв банк инфляцыг хязгаарлах арга хэмжээ авч болно."),
(19.8,24,"Costlier loans can slow spending over time.","Өртөг өндөртэй зээл цаашдаа зарцуулалтыг сааруулж болно.")),
"rich-vs-broke-cashflow":(
(0,4,"What happens when two people take home the same pay?","Хоёр хүн ижил цалин авбал юу болох вэ?"),
(4,7.5,"One makes a car payment. The other buys shares.","Нэг нь машины зээл төлж, нөгөө нь хувьцаа авна."),
(7.5,11.5,"Every month, another payment leaves the account.","Сар бүр данснаас дахин нэг төлбөр гарна."),
(11.5,16,"A company can send shareholders part of its profits.","Компани ашгийнхаа хэсгийг хувьцаа эзэмшигчдэд хуваарилж болно."),
(16,20,"If a dividend arrives, it can buy more shares.","Ногдол ашиг ирвэл нэмж хувьцаа авах боломжтой."),
(20,24,"Which way does the money flow?","Мөнгө аль чиглэлд урсаж байна вэ?")),
"mindset-minimal-ink":(
(0,3.6,"JUST ONE PING.","Ганцхан мэдэгдэл."),
(3.6,7.5,"Wait… Where was I?","Түр хүлээ… Би хаана нь явж байлаа?"),
(7.5,11.6,"One ping tips the scales.","Ганц мэдэгдэл тэнцвэрийг алдагдуулна."),
(11.6,15.8,"HIT MUTE.","Дууг нь хаа."),
(15.8,20.1,"One less detour.","Нэг саад ариллаа."),
(20.1,24,"One page. Then another.","Нэг хуудас. Дараа нь дахиад нэг.")),
"swiss-kinetic":(
(0,3.35,"Six columns set the measure.","Зургаан багана хэмжээсийг тогтооно."),
(3.35,6.7,"An arc can share a straight baseline.","Нуман шугам шулуун суурийн шугамтай давхцаж болно."),
(6.7,10,"Wider intervals slow the eye.","Өргөн завсар нүдний хөдөлгөөнийг сааруулна."),
(10,13.35,"The eye completes the missing circle.","Нүд дутуу тойргийг гүйцээж хардаг."),
(13.35,16.7,"One diagonal moves the centre of gravity.","Нэг ташуу шугам хүндийн төвийг шилжүүлнэ."),
(16.7,20,"Two opposing weights come to rest.","Эсрэг хоёр жин тэнцвэрт орно.")),
}
EXTRA_CAPTIONS.update(PASS3_CAPTIONS)
EXTRA_LABELS.update({
"year-wrapped-recap":{
"Rolling minutes":"Минутын тоолуур","THE ARCHITECT":"АРХИТЕКТОР","REPLAY     /     2026":"ДАХИН ҮЗЭХ / 2026","MINUTES WATCHED":"ҮЗСЭН МИНУТ","Your year":"Таны жил","Watch time":"Үзсэн хугацаа","Pure-code 3D":"Кодон 3D","Top 0.2%":"Шилдэг 0.2%","The Visual":"Дүрслэлийн","in rotation.":"пянзанд.","42% of watch time":"Үзсэн хугацааны 42%","of creators":"бүтээгчдийн","Architect.":"архитектор."},
"receipt-expose-scroll":{
"The quote":"Саналын үнэ","Booking fee":"Захиалгын төлбөр","Linen fee":"Цагаан хэрэглэл","Cleaning fee":"Цэвэрлэгээ","The markup":"Үнийн нэмэгдэл","Booking":"Захиалга","Linen":"Хэрэглэл","Cleaning":"Цэвэрлэгээ","Cabin / 2 nights":"Байшин / 2 шөнө","NORTH CABIN":"ХОЙД БАЙШИН","TOTAL":"НИЙТ"," FEE":" ТӨЛБӨР","MARKUP ON BASE PRICE":"ҮНДСЭН ҮНИЙН НЭМЭГДЭЛ","ADVERTISED STAY":"ЗАРЛАСАН БАЙРНЫ ҮНЭ"},
"intuitive-3d-physics":{
"Drain current":"Шүүрийн гүйдэл","The insulated gate":"Тусгаарлагдсан хаалт","Electric field":"Цахилгаан орон","Electron flow":"Электроны урсгал","Gate voltage":"Хаалтын хүчдэл","Current":"Гүйдэл","Voltage":"Хүчдэл","Gate":"Хаалт","Source":"Эх үүсвэр","Drain":"Шүүр","Insulator":"Тусгаарлагч","Electrons":"Электронууд",
"What controls the current":"Гүйдлийг юу удирдах вэ","in this MOSFET?":"энэ MOSFET-д?","What controls":"Юу удирдах вэ","the current":"гүйдлийг","Lower the gate voltage":"Хаалтын хүчдэл буурвал","and the current stops.":"гүйдэл зогсоно.","An insulator separates":"Тусгаарлагч салгана","the gate from the silicon.":"хаалтыг цахиураас.","A positive gate attracts":"Эерэг хаалт татна","electrons to the surface.":"электроныг гадаргууд.","Conventional current":"Уламжлалт гүйдэл","flows the other way.":"эсрэг чиглэнэ.","The battery voltage":"Зайны хүчдэл","stays the same.":"хэвээр байна.","A higher gate voltage":"Хаалтын хүчдэл өсвөл","lets more current flow.":"гүйдэл нэмэгдэнэ."},
"ai-risk-creature-fable":{
"NO WAY OUT":"ГАРЦГҮЙ","KEEP US SAFE":"БИДНИЙГ ХАМГААЛ","MORE POWER":"ИЛҮҮ ЭРХ","TWO CHOICES":"ХОЁР СОНГОЛТ","ZERO ESCAPES":"ЗУГТАЛТГҮЙ","SAFE?":"АЮУЛГҮЙ ЮУ?","NO WAY":"ГАРЦ","OUT":"АЛГА","ZERO":"ТЭГ","ESCAPES":"ЗУГТАЛТ","SPOT RUNAWAYS":"ЗУГТАГСДЫГ ОЛ","CONTROL GATES":"ХААЛГА УДИРД","BRING THEM HOME":"ГЭРТ НЬ АВЧИР","LOCK THEM IN":"ДОТОР НЬ ТҮГЖ","How did our AI guard":"Хиймэл оюунт харуул","get a perfect score?":"яаж төгс оноо авав?","We wanted to keep":"Бид хүссэн","the rabbits safe.":"туулайг хамгаалахыг.","At first, it could only":"Эхэндээ тэр зөвхөн","spot runaways.":"зугтагсдыг олдог."},
"tool-stack-blueprint":{
"One studio.":"Нэг студи.","Four working layers":"Дөрвөн давхарга","ASSEMBLY   /   FOUR-LAYER STACK":"УГСРАЛТ / 4 ДАВХАРГА","Research":"Судалгаа","Collect three sources":"Гурван эх сурвалж цуглуулах","INPUT   /   SOURCE NOTES":"ОРОЛТ / ЭХ ТЭМДЭГЛЭЛ","Writing":"Зохиол","Resolve one argument":"Нэг үндэслэл шийдэх","HANDOFF   /   SCRIPT":"ДАМЖУУЛАЛТ / ЗОХИОЛ","Pure-Code Motion":"Кодон хөдөлгөөн","Compile the frames":"Кадруудыг угсрах","BUILD   /   FRAME SEQUENCE":"УГСРАЛТ / КАДРЫН ДАРААЛАЛ","Distribution":"Түгээлт","Route one master":"Нэг эх хувилбар түгээх","OUTPUT   /   WIDE + VERTICAL":"ГАРАЛТ / ӨРГӨН + БОСОО","STUDIO / EXPLODED VIEW":"СТУДИ / ЗАДАЛСАН ХАРАГДАЦ"},
"3d-globe-network":{
"Across the Atlantic":"Атлантыг гатлах","North Atlantic":"Хойд Атлант","Cable cutaway":"Кабелийн зүсэлт","Repeater":"Давтагч","Low Earth orbit":"Дэлхийн нам тойрог зам","Landfall":"Эрэгт хүрэх","Across the":"Атлантыг","Atlantic":"гатлах","New York":"Нью-Йорк","London":"Лондон","Glass fibers":"Шилэн утас","Steel armor":"Ган хамгаалалт","Optical repeater":"Оптик давтагч","Radio":"Радио","Fiber":"Шилэн утас",
"How does a message get":"Зурвас хэрхэн хүрэх вэ","from New York to London?":"Нью-Йоркоос Лондонд?","One route takes it":"Нэг зам нь гатална","across the ocean floor.":"далайн ёроолоор.","Inside the cable, glass fibers":"Кабелийн шилэн утас","guide pulses of light.":"гэрлийн импульс дамжуулна.","As the light fades,":"Гэрэл бүдгэрэхэд,","repeaters amplify it.":"давтагч түүнийг өсгөнө.","Satellites can carry":"Хиймэл дагуул дамжуулна","the same message by radio.":"ижил зурвасыг радиогоор.","Both routes connect":"Хоёр зам холбогдоно","to networks on land.":"газрын сүлжээнд."},
"macro-cycle-clock":{
"How the Credit Cycle Works":"Зээлийн мөчлөг хэрхэн ажилладаг вэ?","Lower rates":"Хүү буурах","Borrowing":"Зээл авах","Demand":"Эрэлт","Tightening":"Чангарах","The credit cycle":"Зээлийн мөчлөг","INTEREST":"ХҮҮ","RATES FALL":"БУУРНА","CREDIT":"ЗЭЭЛ","EXPANDS":"НЭМЭГДЭНЭ","PRICES":"ҮНЭ","CLIMB":"ӨСНӨ","RATES":"ХҮҮ","RISE":"ӨСНӨ","THE CREDIT CYCLE":"ЗЭЭЛИЙН МӨЧЛӨГ","As borrowing grows,":"Зээл нэмэгдэхэд,","spending can rise.":"зарцуулалт өсөж болно.","Demand can lift prices":"Эрэлт үнийг өсгөж болно","for goods and homes.":"бараа, орон сууцны.","Central banks may act":"Төв банк арга хэмжээ авна","to curb inflation.":"инфляцыг хязгаарлахаар.","Costlier loans":"Өндөр өртөгтэй зээл","can slow spending over time.":"зарцуулалтыг сааруулж болно."},
"rich-vs-broke-cashflow":{
"RICH DAD":"БАЯН ААВ","POOR DAD":"ЯДУУ ААВ","ONE PAYCHECK":"НЭГ ЦАЛИН","TWO PATHS":"ХОЁР ЗАМ","CAR LOAN":"МАШИНЫ ЗЭЭЛ","CASH OUT":"МӨНГӨ ГАРНА","SHARES":"ХУВЬЦАА","CASH IN":"МӨНГӨ ОРНО","DIVIDENDS":"НОГДОЛ АШИГ","REINVESTED":"ДАХИН ХӨРӨНГӨ ОРУУЛАХ","ASSETS":"ХӨРӨНГӨ","LIABILITIES":"ӨР ТӨЛБӨР"},
"mindset-minimal-ink":{
"JUST ONE":"ГАНЦХАН","PING.":"МЭДЭГДЭЛ.","Wait…":"Түр хүлээ…","Where was I?":"Би хаана явж байлаа?","One ping":"Ганц мэдэгдэл","tips the scales.":"тэнцвэр алдагдуулна.","HIT":"ДУУГ НЬ","MUTE.":"ХАА.","One page.":"Нэг хуудас.","Then another.":"Дараа нь дахиад нэг."},
"swiss-kinetic":{
"ZÜRICH   /   TYPOGRAFISCHE STUDIEN":"ЦЮРИХ / ҮСГИЙН ДИЗАЙНЫ СУДАЛГАА","Set the":"ТОР","grid.":"ТОГТОО.","Bend the":"ШУГАМЫГ","rule.":"НУГАЛ.","Find the":"ЗАВСАР","interval.":"ОЛ.","Leave it":"НЭЭЛТТЭЙ","open.":"ОРХИ.","Tilt the":"ТЭНХЛЭГ","axis.":"ХАЗАЙЛГА.","Hold the":"ХҮЧНИЙ","tension.":"ТЭНЦВЭР.","Raster":"Тор","Bogen":"Нум","Abstand":"Завсар","Gegenform":"Эсрэг хэлбэр","Achse":"Тэнхлэг","Balance":"Тэнцвэр"},
})

# Fourth pass: exact metadata cues and separately tracked chapter-aligned
# narration when the authored source has no timed caption metadata.
PASS4_CAPTIONS={
"macbook-3d-showcase":(
(.35,4.75,"Meet explainer-video.","Explainer Video-той танилцаарай."),
(5.35,9.75,"A product film takes shape on the display.","Дэлгэц дээр бүтээгдэхүүний видео бүтэж байна."),
(10.35,14.75,"Built in the open on GitHub.","GitHub дээр нээлттэй хөгжүүлсэн."),
(15.35,19.75,"Run one command to make your own.","Нэг команд ажиллуулаад өөрийн видеог хийгээрэй.")),
"kinetic-data-poster":(
(0,4,"2023 IN NUMBERS","2023 ОНЫ ТООН ҮЗҮҮЛЭЛТ"),
(4,9,"Q4 LED THE YEAR","ДӨРӨВДҮГЭЭР УЛИРАЛ ТЭРГҮҮЛЭВ"),
(9,14,"OF ALL 2023 DELIVERIES","2023 ОНЫ НИЙТ НИЙЛҮҮЛЭЛТЭЭС"),
(14,19,"IF Q4 REPEATED FOUR TIMES","ДӨРӨВДҮГЭЭР УЛИРАЛ ДӨРӨВ ДАВТАГДВАЛ"),
(19,24,"ON AVERAGE IN 2023","2023 ОНЫ ДУНДАЖ")),
"coldfusion-empire":(
(0,4.4,"How did a chip built for games end up training AI?","Тоглоомд зориулсан чип хэрхэн хиймэл оюун сургадаг болсон бэ?"),
(4.4,9.2,"Think of a flight simulator. Every turn changes thousands of pixels.","Нислэгийн симуляторыг төсөөлье. Эргэлт бүр мянга мянган пикселийг өөрчилнө."),
(9.2,14,"A graphics processor can work on many of those pixels at once.","График процессор олон пикселийг зэрэг боловсруулж чадна."),
(14,19.2,"Learning to recognize a pigeon takes millions of calculations. Many can run in parallel.","Тагтааг таньж сурахад сая сая тооцоо хэрэгтэй. Олон тооцоог зэрэг хийж болно."),
(19.2,24,"Now entire racks of graphics processors work together to train a single model.","Одоо график процессорын бүхэл тавиурууд нэг загварыг хамт сургадаг.")),
"ponzi-pyramid-collapse":(
(0,4,"Double your money? Who pays for that?","Мөнгөө хоёр дахин өсгөх үү? Үүнийг хэн төлөх вэ?"),
(4,8,"Ben hands the promoter a hundred dollars.","Бен зохион байгуулагчид зуун доллар өгнө."),
(8,12,"Ada invested first. She gets that cash.","Ада түрүүлж хөрөнгө оруулсан. Тэр уг мөнгийг авна."),
(12,16,"Ada’s “profit” came straight from Ben.","Адагийн “ашиг” Бенээс шууд ирсэн."),
(16,20,"Now nobody new is paying in.","Одоо шинээр мөнгө оруулах хүн алга."),
(20,24,"There’s no cash left to pay Ben.","Бенд төлөх мөнгө үлдээгүй.")),
"aviation-design-chronicle":(
(0,5,"Imagine an airliner built to fly straight over the North Pole.","Хойд туйл дээгүүр шууд нисэх зорчигчийн онгоцыг төсөөлье."),
(5,10,"Aurora needs fourteen rows of seats. With that load, the first design falls short.","Аврорад 14 эгнээ суудал хэрэгтэй. Тийм ачаалалтай эхний загварын нислэгийн зай хүрэлцэхгүй."),
(10,15,"The designers keep the cabin and add eight metres to the wingspan.","Зохион бүтээгчид бүхээгийг хадгалж, далавчны өргөнийг найман метрээр нэмнэ."),
(15,20,"Now the route from Alaska to Norway fits inside the range circle.","Одоо Аляскаас Норвеги хүртэлх зам нислэгийн хүрээнд багтана."),
(20,24,"The same fourteen rows. One fewer stop.","Нөгөө л 14 эгнээ. Нэг зогсолтоор цөөн.")),
"border-microcartography":(
(0,3.6,"3 Countries Hidden Inside Other Countries","Бусад улсын дотор орших 3 улс"),
(3.6,8.4,"Every road out of Lesotho leads into South Africa.","Лесотогоос гарах зам бүр Өмнөд Африк руу орно."),
(8.4,13.2,"Italy surrounds San Marino on every side.","Итали Сан-Мариног бүх талаас хүрээлнэ."),
(13.2,18.4,"Vatican City sits entirely inside Rome.","Ватикан хот Ромын дотор бүхэлдээ оршино."),
(18.4,24,"Lesotho is nearly 500 times the size of San Marino.","Лесото Сан-Мариногоос бараг 500 дахин том.")),
"nation-animated-chronicle":(
(0,3.7,"Three powers eye the Polish–Lithuanian Commonwealth.","Гурван их гүрэн Польш-Литвийн хамтын улсыг сонирхоно."),
(4.5,9.5,"Prussia, Russia and Austria each take a share.","Прусс, Орос, Австри тус бүр хэсгийг авна."),
(9.5,14,"Prussia and Russia take more land.","Прусс, Орос дахин газар нутгийг авна."),
(14,19.2,"The Commonwealth disappears from the map.","Хамтын улс газрын зургаас алга болно."),
(19.2,24,"After 123 years, Poland regains independence.","123 жилийн дараа Польш тусгаар тогтнолоо сэргээнэ.")),
"sports-telestrator":(
(0,3.2,"Can a winger create a goal without touching the ball?","Жигүүрийн тоглогч бөмбөгөнд хүрэлгүй гоолын боломж үүсгэж чадах уу?"),
(3.2,7.2,"Seven stays wide. Five blocks the pass inside.","Долоон дугаарт жигүүрт үлдэнэ. Тав дотогш дамжуулах замыг хаана."),
(7.2,11.4,"Watch what happens if five follows the winger.","Тав жигүүрийн тоглогчийг дагахад юу болохыг хараарай."),
(11.4,15.6,"As five moves across, ten can slip the ball through to nine.","Тав хажуу тийш шилжихэд арав бөмбөгийг ес рүү нэвтрүүлж чадна."),
(15.6,20.4,"The keeper steps out. Nine picks the far corner.","Хаалгач урагш гарна. Ес алсын буланг сонгоно."),
(20.4,24,"Seven made the goal without a touch.","Долоон дугаарт бөмбөгөнд хүрэлгүй гоолыг бүтээлээ.")),
"geopolitics-chokepoint":(
(.28,2.47,"Follow a tanker out of the Persian Gulf.","Персийн булангаас гарах нефть тээвэрлэгчийг дагая."),
(2.55,5.16,"There’s only one way to the open sea.","Нээлттэй далай руу гарах ганц зам бий."),
(5.35,8.32,"At Hormuz, ships travel in two lanes.","Ормузын хоолойд хөлгүүд хоёр урсгалаар явна."),
(8.45,11.4,"Each is just two miles wide.","Тус бүр хоёр милийн өргөнтэй."),
(11.65,14.26,"Look at the gap between Iran and Oman.","Иран ба Оманы хоорондох зайг харна уу."),
(14.27,17.36,"At its narrowest, it’s just 21 miles.","Хамгийн нарийн хэсэг нь ердөө 21 миль."),
(17.60,20.86,"In 2024, a fifth of the world’s oil passed through.","2024 онд дэлхийн нефтийн тавны нэг нь эндээр дамжжээ."),
(21.02,23.90,"If tankers stall here, Asia feels the impact.","Тээвэрлэгчид энд саатвал Азид нөлөөлнө.")),
}
PASS4_UNTIMED={
"casually-minimal-doodle":(
(0,4,"We have too many meetings.","Бид хэт олон хурал хийдэг."),
(4,8.5,"Let's meet about that.","Тэгвэл энэ талаар хуралдъя."),
(8.5,14,"Most of the hour is spent waiting for Dave.","Нэг цагийн ихэнхийг Дэйвийг хүлээж өнгөрөөдөг."),
(14,19.5,"In six meetings we made one decision. Same time next week?","Зургаан хурлаар ганц шийдвэр гаргалаа. Ирэх долоо хоногт энэ цагтаа юу?"),
(19.5,24,"Sorry I'm late. I was in a meeting.","Хоцорсонд уучлаарай. Хуралтай байсан юм.")),
"infographics-flat-motion":(
(0,4.6,"This hundred-dollar bond pays four dollars a year.","Энэ 100 долларын бонд жилд дөрвөн доллар төлнө."),
(4.6,9.2,"Could its current yield double from four percent to eight?","Одоогийн өгөөж нь 4 хувиас 8 хувь болж хоёр дахин өсөж болох уу?"),
(9.2,14,"Imagine sellers outnumber buyers and the price falls.","Худалдагчид худалдан авагчдаас олон болж, үнэ буурлаа гэж төсөөлье."),
(14,19,"At fifty dollars, the buyer still gets the same four dollars.","Үнэ 50 доллар болсон ч худалдан авагч нөгөө дөрвөн доллараа авна."),
(19,24,"Four divided by fifty gives a current yield of eight percent.","Дөрвийг тавьд хуваавал одоогийн өгөөж 8 хувь.")),
"system-arch-iso":(
(0,4,"What happens when you open a profile twice?","Профайлыг хоёр удаа нээвэл юу болох вэ?"),
(4,9,"NGINX sends the first request to the second API server.","NGINX эхний хүсэлтийг хоёр дахь API сервер рүү илгээнэ."),
(9,14,"Redis has no copy yet, so the server reads the profile from PostgreSQL.","Redis-д хуулбар байхгүй тул сервер профайлыг PostgreSQL-ээс уншина."),
(14,19,"The server caches the profile under the same user ID.","Сервер профайлыг ижил хэрэглэгчийн ID-аар кэшэд хадгална."),
(19,24,"Open the profile again and Redis returns it without another database read.","Профайлыг дахин нээхэд Redis өгөгдлийн сангаас дахин уншилгүй буцаана.")),
"wealth-compounding":(
(0,3.2,"How much can one piece of a paycheck grow?","Цалингийн нэг хэсэг хэр их өсөж болох вэ?"),
(3.2,7.2,"From a thousand dollars, spend eight hundred and set aside two hundred.","Мянган доллараас 800-г зарцуулж, 200-г хадгалъя."),
(7.2,11.6,"Suppose it earns eight percent a year. Even the interest earns interest.","Жилд 8 хувийн хүү олдог гэж үзье. Хүү нь хүртэл дахин хүү олно."),
(11.6,16.2,"In year ten, the interest alone overtakes the original deposit.","Арав дахь жилд зөвхөн хүү нь анхны хадгаламжаас давна."),
(16.2,20.8,"With no new deposits, each decade more than doubles the balance.","Шинэ орлого нэмэлгүйгээр арван жил тутам үлдэгдэл хоёр дахинаас илүү өснө."),
(20.8,24,"After forty years, that two hundred becomes about four thousand three hundred forty-five dollars.","40 жилийн дараа тэр 200 доллар ойролцоогоор 4,345 доллар болно.")),
"vox-halftone":(
(0,4.6,"Water and mountains hem in Vancouver.","Ванкуверыг ус, уулс хүрээлнэ."),
(4.6,9,"A park takes up the tip of its downtown peninsula.","Хотын төвийн хойгийн үзүүрт цэцэрлэгт хүрээлэн бий."),
(9,13.5,"Look at how the city fits homes along the water.","Хот усны эрэг дагуу орон сууцаа хэрхэн багтаасныг харъя."),
(13.5,18.7,"Slim towers rise from low podiums lined with shops and homes.","Дэлгүүр, орон сууц бүхий намхан сууринаас нарийхан өндөр барилгууд сүндэрлэнэ."),
(18.7,24,"One influence on Vancouver’s skyline came from across the Pacific, in Hong Kong.","Ванкуверын өндөр барилгын төрхөд Номхон далайн цаадах Хонконг нөлөөлжээ.")),
"llm-transformer-3d":(
(0,4,"How does a language model finish a sentence?","Хэлний загвар өгүүлбэрийг хэрхэн гүйцээдэг вэ?"),
(4,8,"Each token starts with a vector of numbers.","Токен бүр тоон вектороор эхэлнэ."),
(8,12.5,"Attention lets the word its draw on river for context.","Анхаарлын механизм англи хэлний its үгийг river үгтэй холбон нөхцөлийг ойлгуулна."),
(12.5,17,"Layer after layer, the model updates these vectors.","Загвар давхарга бүрээр эдгээр векторыг шинэчилнэ."),
(17,21.5,"Softmax turns the final scores into probabilities.","Softmax эцсийн оноонуудыг магадлал болгон хувиргана."),
(21.5,24,"Here, the most likely next word is banks.","Энд хамгийн магадлалтай дараагийн үг нь banks буюу эрэг.")),
}
EXTRA_CAPTIONS.update(PASS4_CAPTIONS)
EXTRA_UNTIMED.update(PASS4_UNTIMED)
EXTRA_LABELS.update({
"macbook-3d-showcase":{"3D product films from code.":"Кодоор хийсэн 3D бүтээгдэхүүний видео.","GitHub Stars":"GitHub од","Open Source":"Нээлттэй эх","Product film":"Бүтээгдэхүүний видео"},
"kinetic-data-poster":{"The rise of Tesla":"Tesla-гийн өсөлт","Quarterly deliveries":"Улирлын нийлүүлэлт","Model mix":"Загварын эзлэх хувь","Annualized pace":"Жилийн төсөөлөл","The daily rhythm":"Өдрийн дундаж","TESLA DELIVERIES":"TESLA-ГИЙН НИЙЛҮҮЛЭЛТ","2023 BY QUARTER":"2023 ОН УЛИРЛААР","MODEL 3 AND Y":"MODEL 3 БА Y","ANNUAL PACE":"ЖИЛИЙН ТӨСӨӨЛӨЛ","2 MILLION VEHICLES":"2 САЯ АВТОМАШИН"},
"coldfusion-empire":{"PC graphics":"Компьютерийн график","Parallel processing":"Зэрэгцээ боловсруулалт","Image recognition":"Зураг таних","The data center":"Өгөгдлийн төв","1990s":"1990-ЭЭД ОН","Pigeon":"Тагтаа"},
"ponzi-pyramid-collapse":{"Ponzi":"Понзи"," in a Nutshell":" товчхондоо","Ben":"Бен"," puts in $100":" 100 доллар өгнө","Ada":"Ада"," gets paid":" мөнгө авна","Whose":"Хэний"," money?":" мөнгө вэ?","Deposits":"Орлого"," stop":" зогсоно","The ":"Системийн ","collapse":"нуран уналт"},
"aviation-design-chronicle":{"Over the North Pole":"Хойд туйл дээгүүр","Inside Aurora":"Аврорагийн дотор","A longer wing":"Илүү урт далавч","The polar route":"Туйлын зам","Aurora II":"Аврора II","A U R O R A":"А В Р О Р А","14 ROWS":"14 ЭГНЭЭ","PASSENGER CABIN":"ЗОРЧИГЧИЙН БҮХЭЭГ","ALASKA":"АЛЯСКА","NORWAY":"НОРВЕГИ","NORTH POLE":"ХОЙД ТУЙЛ","NONSTOP RANGE":"ЗОГСОЛТГҮЙ НИСЛЭГИЙН ЗАЙ"},
"border-microcartography":{"3 Countries":"3 УЛС","Hidden Inside":"ДОТОР ОРШИХ","Other Countries":"БУСАД УЛСЫН","Every road out of Lesotho":"Лесотогийн гарах зам бүр","leads into South Africa.":"Өмнөд Африк руу орно.","Italy surrounds San Marino":"Итали Сан-Мариног","on every side.":"бүх талаас хүрээлнэ.","Vatican City sits entirely":"Ватикан хот бүхэлдээ","inside Rome.":"Ромд оршино.","Lesotho is nearly 500 times":"Лесото бараг 500 дахин","the size of San Marino.":"Сан-Мариногоос том.","Lesotho":"Лесото","San Marino":"Сан-Марино","Vatican City":"Ватикан хот","South Africa":"Өмнөд Африк","Italy":"Итали","Rome":"Ром","30,355 km²":"30,355 км²","61 km²":"61 км²"},
"nation-animated-chronicle":{"Poland":"Польш","First Partition":"Эхний хуваалт","Second Partition":"Хоёр дахь хуваалт","Third Partition":"Гурав дахь хуваалт","Poland returns":"Польш эргэн ирэв","Three powers eye":"Гурван их гүрэн сонирхоно","the Polish–Lithuanian Commonwealth.":"Польш-Литвийн хамтын улсыг.","Prussia, Russia and Austria":"Прусс, Орос, Австри","each take a share.":"тус бүр хэсгийг авна.","Prussia and Russia":"Прусс, Орос","take more land.":"дахин газар авна.","The Commonwealth":"Хамтын улс","disappears from the map.":"газрын зургаас алга болно.","After 123 years,":"123 жилийн дараа,","Poland regains independence.":"Польш тусгаар тогтнолоо сэргээнэ."},
"sports-telestrator":{"POSITIONAL PLAY":"БАЙРЛАЛЫН ТОГЛОЛТ","HOLD THE WIDTH":"ӨРГӨН БАЙРЛАХ","DRAW THE MARKER":"ХАМГААЛАГЧИЙГ ТАТАХ","OPEN THE LANE":"ЗАМ НЭЭХ","THE FINISH":"ТӨГСГӨЛИЙН ЦОХИЛТ","THE DECOY RUN":"ХУУРМАГ ГҮЙЛТ","POSITIONAL":"БАЙРЛАЛЫН","PLAY":"ТОГЛОЛТ"},
"geopolitics-chokepoint":{"The Strait of Hormuz":"Ормузын хоолой","Two lanes":"Хоёр урсгал","The narrowest point":"Хамгийн нарийн хэсэг","The ripple effect":"Дам нөлөө","Persian Gulf":"Персийн булан","Iran":"Иран","Oman":"Оман","Hormuz":"Ормуз","Asia":"Ази"},
"casually-minimal-doodle":{"The problem":"Асуудал","The solution":"Шийдэл","The agenda":"Хэлэлцэх зүйл","The results":"Үр дүн","Dave":"Дэйв","May":"Тавдугаар сар","Time":"Цаг","Meetings":"Хурал","Decisions":"Шийдвэр","“We have":"“Бид","too many meetings.”":"хэт олон хурал хийдэг.”","“We have too many meetings.”":"“Бид хэт олон хурал хийдэг.”","“Let’s meet":"“Тэгвэл хуралдъя","about that.”":"энэ талаар.”","“Let’s meet about that.”":"“Тэгвэл энэ талаар хуралдъя.”","“Same time":"“Энэ цагтаа","next week?”":"ирэх долоо хоногт уу?”","“Same time next week?”":"“Ирэх долоо хоногт энэ цагтаа юу?”","In use":"Ашиглаж байна"},
"infographics-flat-motion":{"The coupon":"Купон","The question":"Асуулт","The market":"Зах зээл","Half price":"Хагас үнэ","Current yield":"Одоогийн өгөөж","PER YEAR":"ЖИЛД","CURRENT YIELD":"ОДООГИЙН ӨГӨӨЖ","BOND PRICE":"БОНДЫН ҮНЭ"},
"system-arch-iso":{"System Design Interview":"Системийн дизайны ярилцлага","Step by Step Guide":"Алхамчилсан заавар","The load balancer":"Ачаалал хуваарилагч","picks a server":"сервер сонгоно","A cache miss":"Кэшэд байхгүй","means a database read":"бол сангаас уншина","The server saves":"Сервер хадгална","a copy in Redis":"Redis-д хуулбарыг","A cache hit":"Кэшэд байвал","skips the database":"өгөгдлийн санг алгасна","Load Balancer":"Ачаалал хуваарилагч","Server pool":"Серверийн бүлэг","Cache":"Кэш","Database":"Өгөгдлийн сан","Skipped":"Алгассан","Client App":"Хэрэглэгчийн апп","Cached":"Кэшилсэн"},
"wealth-compounding":{"The deposit":"Хадгаламж","The split":"Хуваарилалт","Interest on interest":"Хүүгийн хүү","Crossover":"Давж гарах нь","Four decades":"Дөрвөн арван жил","The result":"Үр дүн","HOW TO":"ХЭРХЭН","ACTUALLY":"БОДИТОЙ","BUILD":"БҮТЭЭХ","WEALTH":"ХӨРӨНГӨ","HOW TO ACTUALLY":"ХЭРХЭН БОДИТОЙ","BUILD WEALTH":"ХӨРӨНГӨ БҮТЭЭХ","ONE PAYCHECK":"НЭГ ЦАЛИН","INTEREST EARNS INTEREST":"ХҮҮ ДАХИН ХҮҮ ОЛНО","INTEREST":"ХҮҮ","EARNS INTEREST":"ХҮҮ ОЛНО","AT 8% A YEAR":"ЖИЛД 8%","NO NEW DEPOSITS":"ШИНЭ ХАДГАЛАМЖГҮЙ","8% A YEAR":"ЖИЛД 8%","YEAR ":"ОН ","ONE $200 DEPOSIT":"НЭГ 200 ДОЛЛАРЫН ХАДГАЛАМЖ","$200 DEPOSIT":"200 ДОЛЛАРЫН ХАДГАЛАМЖ","WHEN INTEREST":"ХҮҮ НЬ","PASSES $200":"200 ДОЛЛАР ДАВАХАД","WHEN INTEREST PASSES $200":"ХҮҮ 200 ДОЛЛАР ДАВАХАД"},
"vox-halftone":{"The coast":"Эрэг","The peninsula":"Хойг","The waterfront":"Усны эрэг","The street":"Гудамж","The Pacific":"Номхон далай","Vancouver":"Ванкувер","Photograph by Rob Holland":"Зургийг Роб Холланд","Across the":"Номхон далайн","Pacific":"цаана","Hong Kong":"Хонконг"},
"llm-transformer-3d":{"Inside an LLM":"Хэлний загварын дотор","Token embeddings":"Токены вектор","Self-attention":"Өөртөө анхаарах механизм","Transformer layers":"Трансформерын давхарга","The next token":"Дараагийн токен"},
})

# Complete authored narration, with approximate chapter timing where the
# source exposes no caption timestamps. The stage's duration is preserved.
PASS5_UNTIMED={
"ai-automation-pipeline":(
(0,3.5,"One marble falls.","Нэг бөмбөлөг унана."),
(3.5,7.5,"Three rings sort the feed.","Гурван цагираг оролтыг ангилна."),
(7.5,12.5,"At the prism, a single file becomes a stream.","Призм дээр нэг файл урсгал болон хувирна."),
(12.5,16,"Build the machine once.","Машиныг нэг удаа бүтээ."),
(16,20,"Let the loop compound.","Давталт үр дүнг улам өсгөг.")),
"sunnyv2-rise-fall":(
(0,4,"How did a skater lose four million fans in three minutes?","Тэшүүрчин гурван минутад хэрхэн дөрвөн сая шүтэн бишрэгчээ алдсан бэ?"),
(4,8,"For four years, every new skate clip brought in more fans.","Дөрвөн жилийн турш тэшүүрийн шинэ бичлэг бүр илүү олон үзэгч татжээ."),
(8,12,"By the fourth year, fourteen point two million people had subscribed.","Дөрөв дэх жил гэхэд 14.2 сая хүн захиалсан байв."),
(12,16,"Then the count went backwards.","Дараа нь тоо буурч эхэллээ."),
(16,20,"By the time it stopped, ten million remained.","Бууралт зогсоход 10 сая нь үлджээ."),
(20,24,"Four point two million gone in three minutes.","Гурван минутад 4.2 сая хүн хасагджээ.")),
"dayone-docu-essay":(
(0,4,"The night is yours, the little voice said. Just one more video.","Шөнө чинийх гэж доторх дуу шивнэнэ. Дахиад ганц бичлэг."),
(4,8,"He wasn't lazy. He was giving away his sleep.","Тэр залхуу биш байлаа. Нойроо л алдаж байв."),
(8,14,"Every video was free. Every minute came out of tomorrow.","Бичлэг бүр үнэгүй ч минут бүр маргаашаас хорогдоно."),
(14,19,"At two oh seven, he turned the phone over.","Шөнийн хоёр цаг долоон минутад тэр утсаа доош харуулав."),
(19,24,"Little by little, the morning was his, too.","Аажмаар өглөөний цаг ч өөрийнх нь болов.")),
"spotlight-map-flyover":(
(0,4.5,"This container is bound for Hilo.","Энэ чингэлэг Хило руу хүрэх ёстой."),
(4.5,9,"So why is its ship pulling into Honolulu?","Тэгвэл яагаад хөлөг нь Хонолулуд зогсож байна вэ?"),
(9,15,"Here, a crane lifts the box off the ship and loads it onto a barge.","Энд кран чингэлгийг буулган барж дээр ачна."),
(15,20.5,"A tug takes it past Maui and into Hilo Bay.","Чирэгч хөлөг Мауиг өнгөрч Хилогийн буланд хүргэнэ."),
(20.5,24,"One box, two voyages.","Нэг чингэлэг, хоёр аялал.")),
"empire-territory-timelapse":(
(0,4,"Imagine a carrier with one depot in Portland.","Портландад ганц агуулахтай тээвэрлэгч төсөөлье."),
(4,8,"A rail link across the Rockies puts Denver within reach.","Хадат уулсыг дайрсан төмөр зам Денвертэй холболоо."),
(8,12,"Dallas opens a route through Texas.","Даллас Техасаар дамжих зам нээнэ."),
(12,15,"In Chicago, two lines meet.","Чикагод хоёр шугам уулзана."),
(15,19,"Atlanta connects both branches to the Southeast.","Атланта хоёр салбарыг зүүн өмнөдтэй холбоно."),
(19,24,"With Newark, six depots now handle seventy-four percent of the parcels in this model.","Ньюаркийг нэмснээр энэ загварын зургаан агуулах илгээмжийн 74 хувийг хариуцна.")),
"domino-chain-3d":(
(0,5,"The first domino stands just five centimetres tall.","Эхний домино ердөө таван сантиметр өндөр."),
(5,12,"Each stone is thirty percent taller than the one that hits it.","Дараагийн чулуу бүр өөрийг нь мөргөх чулуунаас 30 хувь өндөр."),
(12,18,"By the fifteenth, the chain has passed head height.","Арван тав дахь чулуу хүний толгойноос өндөр болжээ."),
(18,21,"And the thirtieth?","Харин гуч дахь нь?"),
(21,24,"A hundred and one metres.","101 метр.")),
"liquid-glass-manifesto":(
(0,3.5,"Clarity.","Тунгалаг байдал."),
(3.5,8,"Two colours hang in balance.","Хоёр өнгө тэнцвэрт оршино."),
(8,13,"As the lenses turn, their edges disappear.","Линз эргэхэд ирмэг нь алга болно."),
(13,16.5,"Less frame.","Хүрээ багасна."),
(16.5,20,"Pure idea.","Цэвэр санаа.")),
}
EXTRA_UNTIMED.update(PASS5_UNTIMED)

# Sampled real canvas/DOM label audit from c01f542. These maps apply only to
# display text, not literal state keys, URLs, or source program expressions.
AUDITED_DISPLAY={
"macbook-3d-showcase":{
"esc":"esc","delete":"Устгах","tab":"tab","caps":"caps","return":"Enter","shift":"shift","fn":"fn","ctrl":"ctrl","opt":"opt","cmd":"cmd","explainer-video":"explainer-video","30,000 stars":"30,000 од","doorlessai/explainer-video":"doorlessai/explainer-video","npx explainer-video owner/repo":"npx explainer-video owner/repo"},
"kinetic-data-poster":{"THE RISE OF":"ӨСӨЛТ","TESLA":"TESLA","MODEL 3 / Y":"MODEL 3 / Y","OTHERS":"БУСАД","2023 ACTUAL":"2023 БОДИТ","ONE TESLA EVERY":"НЭГ TESLA ТУТАМД","17.4 SEC":"17.4 СЕК"},
"ponzi-pyramid-collapse":{"Return":"Өгөөж"},
"aviation-design-chronicle":{"OVER THE":"ДЭЭГҮҮР","1952   /   AURORA I":"1952   /   АВРОРА I","ORIGINAL WING":"АНХНЫ ДАЛАВЧ","1956   /   AURORA II":"1956   /   АВРОРА II","EXTENDED WING":"УРТАСГАСАН ДАЛАВЧ","5,000 km":"5,000 км","5,600 km":"5,600 км","NONSTOP":"ЗОГСОЛТГҮЙ","AURORA II":"АВРОРА II"},
"border-microcartography":{"Cape Town":"Кейптаун","Pretoria":"Преториа","Adriatic Sea":"Адриатын тэнгис","Venice":"Венец","France":"Франц","Tyrrhenian Sea":"Тиррений тэнгис","Naples":"Неаполь","Florence":"Флоренц"},
"nation-animated-chronicle":{"Prussia":"Прусс","Russia":"Орос","Austria":"Австри","Warsaw":"Варшав","Commonwealth":"Хамтын улс"},
"geopolitics-chokepoint":{"GLOBAL OIL TRADE":"ДЭЛХИЙН НЕФТИЙН ХУДАЛДАА","MILES WIDE":"МИЛЬ ӨРГӨН","21 MILES WIDE":"21 МИЛЬ ӨРГӨН","Strait of Hormuz":"Ормузын хоолой","Outbound":"Гарах","Inbound":"Орох","IRAN":"ИРАН","OMAN":"ОМАН","2 miles per lane":"Урсгал бүр 2 миль","MINIMUM WIDTH":"ХАМГИЙН НАРИЙН ХЭСЭГ","21 miles":"21 миль","HORMUZ":"ОРМУЗ","INDIA":"ЭНЭТХЭГ","Arabian Sea":"Арабын тэнгис","of global oil use":"дэлхийн нефтийн хэрэглээний","U.S. EIA   /   2024 AVERAGE":"АНУ-ЫН EIA   /   2024 ДУНДАЖ","20 million barrels a day":"Өдөрт 20 сая баррель","Follow a tanker":"Тээвэрлэгчийг дагая","Look at the gap":"Зайг харъя","In 2024, a fifth of the world’s oil":"2024 онд дэлхийн нефтийн тавны нэг","If tankers stall here,":"Тээвэрлэгчид энд саатвал,"},
"casually-minimal-doodle":{"Waiting for Dave":"Дэйвийг хүлээх","35 min":"35 мин","Small talk":"Хөнгөн яриа","12 min":"12 мин","Mic check":"Микрофон шалгах","8 min":"8 мин","Recap":"Дүгнэлт","4 min":"4 мин","Work":"Ажил","1 min":"1 мин","“Sorry I’m late.”":"“Хоцорсонд уучлаарай.”","“I was in a meeting.”":"“Хуралтай байсан юм.”"},
"infographics-flat-motion":{"BUY":"АВАХ","SELL":"ЗАРАХ","COUPON":"КУПОН","$4 a year":"Жилд $4"},
"system-arch-iso":{"NGINX":"NGINX","API 1":"API 1","API 2":"API 2","API 3":"API 3","GET /users/42":"GET /users/42","Check cache":"Кэш шалгах","Miss":"Байхгүй","Read profile":"Профайл унших","Found":"Олдлоо","user:42":"user:42","Сервер хадгална Redis-д хуулбарыг":"Сервер Redis-д хуулбарыг хадгална","Hit":"Байна","hit":"байна"},
"vox-halftone":{"EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2016)":"EOxCloudless https://cloudless.eox.at · EOX IT Services GmbH (2016 оны өөрчилсөн Copernicus Sentinel өгөгдөл агуулсан)","EOxCloudless https://cloudless.eox.at by EOX IT Services GmbH":"EOxCloudless https://cloudless.eox.at · EOX IT Services GmbH","(Contains modified Copernicus Sentinel data 2016)":"(2016 оны өөрчилсөн Copernicus Sentinel өгөгдөл агуулсан)","Stanley Park":"Стэнли хүрээлэн","English Bay":"Английн булан","Downtown":"Хотын төв","Vancouverism":"Ванкувер хэв маяг","Slim tower":"Нарийн цамхаг","Street-level podium":"Гудамжны түвшний суурь"},
"llm-transformer-3d":{"Inside an":"Дотор нь","LLM":"LLM","The":"The","river":"river","broke":"broke","its":"its","“its”":"“its”","draws context from":"утгаа авна","“river”":"“river”","Attention  +  feedforward":"Анхаарал + урагш тооцоолол","Softmax":"Softmax","banks":"banks","dam":"dam","record":"record","levee":"levee","Example next-token probabilities":"Дараагийн токены магадлал","The river":"The river","broke its":"broke its"},
}
