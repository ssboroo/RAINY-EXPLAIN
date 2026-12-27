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
