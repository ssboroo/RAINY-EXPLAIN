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

# Sampled PASS5 queues and labels used by the source's custom vector type.
for _key,_labels in {
"ai-automation-pipeline":{"One input.":"Нэг оролт.","Sort.":"Ангил.","Build the machine once. Let the loop compound.":"Машиныг нэг удаа бүтээ. Давталт үр дүнг өсгөнө."},
"sunnyv2-rise-fall":{"YEAR 1":"1 ДЭХ ЖИЛ","YEAR 2":"2 ДАХЬ ЖИЛ","YEAR 3":"3 ДАХЬ ЖИЛ","YEAR 4":"4 ДЭХ ЖИЛ","SUBSCRIBERS":"ЗАХИАЛАГЧИД","SUBSCRIBERS LOST":"АЛДСАН ЗАХИАЛАГЧИД","01:05 ELAPSED":"01:05 ӨНГӨРСӨН","02:37 ELAPSED":"02:37 ӨНГӨРСӨН"},
"spotlight-map-flyover":{"HAWAII’S":"ХАВАЙН","LOGISTICS":"ЛОГИСТИКИЙН","PROBLEM":"АСУУДАЛ","HONOLULU":"ХОНОЛУЛУ","OʻAHU":"ОАХУ","THE":"АЧАА","TRANSFER":"ШИЛЖҮҮЛЭХ","LĀNAʻI":"ЛАНАИ","BOUND FOR":"ЧИГЛЭЛ","HILO":"ХИЛО","MAUI":"МАУИ","ONE BOX.":"НЭГ ЧИНГЭЛЭГ.","TWO VOYAGES.":"ХОЁР АЯЛАЛ."},
"empire-territory-timelapse":{"Portland, 2012":"Портланд, 2012","How 1 Depot Could Win":"Нэг агуулах хэрхэн","74% of U.S. Parcels":"АНУ-ын илгээмжийн 74%-д хүрэх вэ?","Portland":"Портланд","Denver":"Денвер","Dallas":"Даллас","Chicago":"Чикаго","Atlanta":"Атланта","Newark":"Ньюарк","6 Depots by 2026":"2026 он гэхэд 6 агуулах",**{f"{n}% of U.S. Parcels":f"АНУ-ын илгээмжийн {n}%" for n in [9,13,21,29,43,49,58,64]}},
"domino-chain-3d":{"5 cm":"5 см"},
}.items():AUDITED_DISPLAY.setdefault(_key,{}).update(_labels)
EXTRA_LABELS["wealth-compounding"].update({
"BECOMES":"БОЛНО","$200 BECOMES":"200 ДОЛЛАР БОЛНО","40 YEARS AT 8% A YEAR":"40 ЖИЛ, ЖИЛИЙН 8%","INVESTED":"ХӨРӨНГӨ ОРУУЛСАН","SPENT":"ЗАРЦУУЛСАН","DEPOSIT":"ХАДГАЛАМЖ","YEAR 1":"1 ДЭХ ЖИЛ","YEAR 2":"2 ДАХЬ ЖИЛ"," EARNED THIS YEAR":" ЭНЭ ЖИЛИЙН ХҮҮ","STARTING BALANCE":"ЭХНИЙ ҮЛДЭГДЭЛ"," YRS":" ЖИЛ","START":"ЭХЛЭЛ"," IN INTEREST":" ХҮҮ",
})

# These pinned demos have chapter/visual text but no explicitly authored
# spoken narration or timed caption array in their source. CI independently
# verifies that distinction against upstream EXPLAINER_META before labeling
# coverage. A translated synopsis remains available, not a source transcript.
DISPLAY_ONLY_CANDIDATES={
"branch-hardware-3d": {"Inside a Processor":"Процессорын дотор","Processor":"Процессор","Silicon die":"Цахиурын талст","Circuit board":"Хэлхээний хавтан","Copper trace":"Зэс зам","Gate":"Хаалга","Electron flow":"Электроны урсгал","Battery":"Зай","VRM":"VRM","SR 04   L721B084":"SR 04   L721B084","M.2   SHIELD":"M.2   ХАМГААЛАЛТ","ABYX":"ABYX"},
"heritage-architecture-walk":{"Forum & Colonnade":"Форум ба баганат танхим","Rebuilding Stone by Stone":"Чулуу бүрээр сэргээн бүтээх","The forum":"Форум","The colonnade":"Баганат танхим","The vault":"Нуман хучилт","The roof":"Дээвэр","The temple":"Сүм","The Colonnade":"Баганат танхим","Stone beams span the gaps":"Чулуун дам нуруу","between columns.":"багана хооронд байрлана.","The Barrel Vault":"Цилиндр нуман хучилт","Wedge-shaped stones":"Шаантаг хэлбэрийн чулуу","transfer the load to the piers.":"ачааллыг тулгуурт дамжуулна.","The Timber Roof":"Модон дээвэр","A tie beam keeps the rafters":"Хөндлөн холбоос нь тулгуур модыг","from spreading.":"салахаас хамгаална.","The Temple":"Сүм","Fifteen steps lead up":"Арван таван шат","from the square.":"талбайгаас өгсөнө.","Stone beams span the gaps between columns.":"Чулуун дам нуруу багана хооронд байрлана.","Wedge-shaped stones transfer the load to the piers.":"Шаантаг хэлбэрийн чулуу ачааллыг тулгуурт дамжуулна.","A tie beam keeps the rafters from spreading.":"Хөндлөн холбоос нь тулгуур модыг салахаас хамгаална.","Fifteen steps lead up from the square.":"Арван таван шат талбайгаас өгсөнө."},
"amerra-medical-3d":{"Nasal cavity":"Хамрын хөндий","Metered spray":"Тун хэмжигч шүршигч","Nasal passage":"Хамрын суваг","Inside the nose":"Хамрын дотор","Mucosal lining":"Салст бүрхүүл"},
"ancient-athens-3d":{"Parthenon":"Парфенон","East pediment":"Зүүн фронтон","Through the hall":"Танхимаар","Erechtheion":"Эрехтейон","Propylaea":"Пропилей","Kerameikos":"Керамикос","ERECHTHEION":"ЭРЕХТЕЙОН","PROPYLAEA":"ПРОПИЛЕЙ","KERAMEIKOS":"КЕРАМИКОС","ΕΡΕΧΘΕΙΟ":"ЭРЕХТЕЙОН","ΠΡΟΠΥΛΑΙΑ":"ПРОПИЛЕЙ","ΚΕΡΑΜΕΙΚΟΣ":"КЕРАМИКОС"},
"astrum-space-odyssey":{"Jupiter":"Бархасбадь","Saturn":"Санчир","High-gain antenna":"Өндөр өсгөлттэй антенн","The return signal":"Буцах дохио","Interstellar space":"Од хоорондын орон зай","VOYAGER 1":"ВОЯЖЕР 1","Io":"Ио"},
"cellular-bio-3d":{"Capillary bed":"Хялгасан судасны сүлжээ","Cell surface":"Эсийн гадарга","Mitochondrion":"Митохондри","Inner membrane":"Дотоод мембран","ATP synthase":"АТФ синтаза","ATP":"АТФ"},
"evolution-agent-blobs":{"Why would":"Яагаад","anyone share?":"хуваалцах вэ?","One hawk":"Нэг харцага","takes both.":"хоёуланг авна.","Two hawks":"Хоёр харцага","lose energy.":"энерги алдана.","Two doves":"Хоёр тагтаа","split the food.":"хоолоо хуваана.","More energy,":"Илүү их энерги,","more offspring.":"илүү олон үр төл.","Doves take":"Тагтаа","the lead.":"давуу болно.","Hawks can":"Харцагууд","still steal.":"мөн булааж чадна.","Two in three":"Гуравны хоёр нь","are doves.":"тагтаа.","Day 1":"1 ДЭХ ӨДӨР","Generation ":"ҮЕ ","Doves":"Тагтаа","Hawks":"Харцага"},
"lesics-engineering-3d":{"Outer rotor":"Гадна ротор","Inside the motor":"Хөдөлгүүрийн дотор","Phase currents":"Фазын гүйдлүүд","Rotating magnetic field":"Эргэлдэх соронзон орон","Driving the fan":"Сэнсийг эргүүлэх","ROTATING SHELL":"ЭРГЭЛДЭХ ИХ БИЕ","FIXED COILS":"СУУРИН ОРООМГУУД","ROTOR":"РОТОР","STATOR":"СТАТОР","Magnetic field":"Соронзон орон","Rotor motion":"Роторын хөдөлгөөн"},
"science-scale-journeys":{"Beyond the Cloud Tops":"Үүлний оройгоос цааш","Above the clouds":"Үүлнээс дээш","Into the light":"Гэрэл рүү","Solar prominence":"Нарны дөл","Beyond the galaxy":"Галактикаас цааш","The observable universe":"Ажиглагдах орчлон","Earth to Scale":"Дэлхий хэмжээстэй","Perseus":"Персей","Observable Universe":"Ажиглагдах орчлон","≠ Entire Universe":"≠ Бүх орчлон","Observable Universe ≠ Entire Universe":"Ажиглагдах орчлон ≠ Бүх орчлон"},
"globaldata-3d-scale":{"Hyperion to Ceres":"Гиперионоос Церес","Ceres to Rhea":"Цересээс Рея","Rhea to Pluto":"Реягаас Плутон","Pluto to Io":"Плутоноос Ио","Io to Ganymede":"Иогоос Ганимед","Moon of Saturn":"Санчирын дагуул","Moon of Jupiter":"Бархасбадийн дагуул","Dwarf Planet":"Одой гараг","Hyperion":"Гиперион","Mimas":"Мимас","Enceladus":"Энцелад","Ceres":"Церес","Tethys":"Тефия","Dione":"Диона","Rhea":"Рея","Titania":"Титаниа","Moon of Uranus":"Тэнгэрийн вангийн дагуул","Eris":"Эрида","Pluto":"Плутон","Europa":"Европа","The Moon":"Сар","Moon of Earth":"Дэлхийн дагуул","Io":"Ио","Callisto":"Каллисто","Titan":"Титан","Ganymede":"Ганимед"},
"nasa-cosmos-sim":{"Orbital observatory":"Тойрог замын ажиглалтын станц","Stellar outflow":"Одны гадагш урсгал","Accretion disk":"Аккрецийн диск","The far side":"Цаад тал","Gravitational lensing":"Таталцлын линз","Light Around a Black Hole":"Хар нүхний эргэн тойрон дахь гэрэл","Goddard / sky":"Годдард / тэнгэр","Circular orbit":"Дугуй тойрог зам","Particle trajectories":"Бөөмсийн замнал","View above disk plane":"Дискийн хавтгайн дээрээс"},
"glb-3d-showcase":{"01 / 04 · ASSET DROP-IN":"01 / 04 · МОДЕЛЬ ОРУУЛАХ","Drop in":"Оруулах","a .glb":".glb файл","GLTFLoader + DRACOLoader load a local model and normalize it to stage scale.":"GLTFLoader ба DRACOLoader локал моделийг ачаалж тайзны хэмжээнд тохируулна.","glTF 2.0 · embedded animation clip":"glTF 2.0 · суулгасан хөдөлгөөн","02 / 04 · DETERMINISTIC RIG":"02 / 04 · ТОГТМОЛ ХӨДӨЛГӨӨН","Scrub any":"Дурын","frame":"кадрыг сонго","THREE.AnimationMixer is bound to absolute timeline t — identical poses on every headless seek.":"THREE.AnimationMixer тайзны абсолют t хугацаатай холбогдсон тул кадр бүрт ижил байрлалтай.","model.setTime(t) · loop-safe":"model.setTime(t) · давталт аюулгүй","03 / 04 · READCHECK OBSTACLES":"03 / 04 · ДАВХЦАЛ ШАЛГАХ","Text stays":"Бичвэр","clear of 3D":"3D-тэй давхцахгүй","The model’s screen-space Box3 bounds are projected into readcheck so labels never overlap it.":"Моделийн дэлгэц дэх Box3 хязгаарыг шалгаж, шошго давхцахаас сэргийлнэ.","model.registerBounds(st, camera)":"model.registerBounds(st, camera)","04 / 04 · DUAL-ASPECT SHIP":"04 / 04 · ХОЁР ХАРЬЦАА","Drop. Sync.":"Оруул. Тааруул.","Render.":"Рендерлэ.","One deterministic scene renders crisp 16:9 and 9:16 frames in a single headless pass.":"Нэг тогтмол 3D тайз 16:9 ба 9:16 кадрыг нэг процессоор үүсгэнэ.","node core/build-film.mjs glb-3d-showcase":"node core/build-film.mjs glb-3d-showcase"},
}
for _key,_labels in DISPLAY_ONLY_CANDIDATES.items():
    AUDITED_DISPLAY.setdefault(_key,{}).update(_labels)
# Paragraphs need translation before wrapping, and these arrays contain
# authored display text rather than semantic identifiers.
for _key in ("heritage-architecture-walk","evolution-agent-blobs","glb-3d-showcase"):
    EXTRA_LABELS.setdefault(_key,{}).update(DISPLAY_ONLY_CANDIDATES[_key])

# Second display-only batch. Keep titles and labels separate from program
# identifiers; browser metadata and label queues will be verified in CI.
PASS7_DISPLAY_ONLY={
"satire-punch-explainer":{
"Simple":"Энгийн","The noise":"Чимээ","The fix":"Шийдэл","Chain reaction":"Гинжин урвал","Heat":"Халалт","Throttling":"Хурд буурах","Shutdown":"Унтрах","The damage":"Гэмтэл","Silence":"Чимээгүй","But hey...":"Гэхдээ...","Laptop too":"Зөөврийн компьютер ч","Dead silent.":"Нам гүм.","No noise.":"Чимээгүй.","Genius.":"Мундаг аа.","OFF":"УНТРААЛТТАЙ","ON":"АСААЛТТАЙ","Fan off.":"Сэнс унтарсан.","Fan on.":"Сэнс асаалттай.","One switch.":"Нэг товч.","Three problems.":"Гурван асуудал.","No airflow.":"Агаарын урсгалгүй.","Heat builds.":"Халалт нэмэгдэнэ.","To cool off,":"Хөрөхийн тулд,","Still hot?":"Халуун хэвээр үү?","It shuts down.":"Компьютер унтарна.","Uh oh...":"Өө үгүй...","Hot.":"Халуун.","Slow.":"Удаан.","Dead.":"Ажиллахгүй."},
"algorithm-manim-canvas":{"A river crossing":"Гол гатлах","Two search rules":"Хайлтын хоёр дүрэм","The far bank":"Нөгөө эрэг","One shortest path":"Нэг хамгийн богино зам","DIJKSTRA":"ДИЙКСТРА","Watching":"Ажиглах нь","Search Waves Collide":"Хайлтын долгионы огтлолцол","Watching Search Waves Collide":"Хайлтын долгионы огтлолцлыг ажиглая","Dijkstra":"Дийкстра","Dijkstra ranks nodes by cost so far.":"Дийкстра зангилааг өнөөг хүртэлх өртгөөр эрэмбэлнэ.","Dijkstra keeps exploring the far bank.":"Дийкстра нөгөө эргийг үргэлжлүүлэн судална.","Dijkstra reaches the goal in ":"Дийкстра зорилгод хүрсэн алхам: ","Same route":"Ижил зам","Path cost":"Замын өртөг"},
"billion-dark-cinema":{"Quiet":"Нам гүм","Discipline":"Сахилга бат","The Silent Wealth Curve":"Хөрөнгө өсөх нам гүм муруй","Start":"Эхэл","Small":"Багаар","Set aside a single dollar.":"Нэг доллар хадгал.","Give It":"Өг","Time":"Хугацаа","Imagine that dollar doubles.":"Тэр доллар хоёр дахин өссөн гэж төсөөлье.","Reinvest":"Дахин хөрөнгө оруул","The Gain":"Олсон ашгаа","Now both dollars can earn.":"Одоо хоёр доллар хоёулаа өсөж чадна.","The Silent":"Нам гүм","Curve":"Муруй","Four doublings turn $1 into $16.":"Дөрвөн удаа хоёр дахин өсөхөд $1 нь $16 болно."},
"metro-line-growth":{"The waterfront":"Усны эрэг","Under the river":"Голын доогуур","The second bank":"Нөгөө эрэг","Airport link":"Нисэх буудлын холбоос","One network":"Нэг сүлжээ","Bay City survey":"Бэй хотын судалгаа","West End":"Баруун зах","Market":"Зах","Central":"Төв","Bank":"Эрэг","Eastport":"Зүүн боомт","BAY CITY METRO":"БЭЙ ХОТЫН МЕТРО"},
"finance-diorama-3d":{"Bombay, 1992":"Бомбей, 1992","The rally":"Өсөлт","After hours":"Ажлын дараа","The receipt":"Баримт","The board":"Самбар","BSE":"BSE","BANK RECEIPT":"БАНКНЫ БАРИМТ","VOID":"ХҮЧИНГҮЙ","Where are the securities?":"Үнэт цаас хаана байна вэ?"},
"polymatter-vector-econ":{"One bag, two prices":"Нэг уут, хоёр үнэ","The listing":"Барааны жагсаалт","Side by side":"Зэрэгцүүлэн","The last mile":"Хүргэлтийн эцсийн шат","The difference":"Зөрүү","The markup":"Үнийн нэмэгдэл","Maíz":"Маиз","LIME":"ЛАЙМ","Maíz Tortilla Chips":"Маиз тортилья чипс","7 oz":"7 унц","Add to cart":"Сагсанд хийх","Added":"Нэмэгдлээ","DELIVERY PRICE":"ХҮРГЭЛТИЙН ҮНЭ","IN-STORE PRICE":"ДЭЛГҮҮРИЙН ҮНЭ","SAME BAG":"ИЖИЛ УУТ","ABOVE THE STORE PRICE":"ДЭЛГҮҮРИЙН ҮНЭЭС ИЛҮҮ"},
"realdata-3d-columns":{"Human scale":"Хүний өндөр","Across the plaza":"Талбайгаар","The hundred-metre line":"100 метрийн шугам","Above the clouds":"Үүлнээс дээш","Highest in the line":"Хамгийн өндөр нь","Laykyun Sekkya":"Лайкюн Секкя","Myanmar":"Мьянмар","MM":"MM","Guanyin of Nanshan":"Наньшаний Гуаньинь","China":"Хятад","CN":"CN","Ushiku Daibutsu":"Үшику Дайбуцү","Japan":"Япон","JP":"JP","Statue of Liberty":"Эрх чөлөөний хөшөө","USA":"АНУ","US":"US","Confucius":"Күнз","Amitabha Buddha":"Амитаба Будда","Vietnam":"Вьетнам","VN":"VN","Average human":"Дундаж хүн","176 cm":"176 см","WORLD’S":"ДЭЛХИЙН","TALLEST":"ХАМГИЙН ӨНДӨР","STATUES":"ХӨШӨӨД","METERS":"МЕТР"},
"rise-fall-map-essay":{"An offer from Russia":"Оросын санал","A trading post in Alaska":"Аляскийн худалдааны цэг","What would it cost?":"Хэр үнэтэй вэ?","The agreed price":"Тохирсон үнэ","The transfer":"Шилжүүлэлт","$7.2 million":"7.2 сая доллар","Alaska":"Аляска"},
"geohistory-map-chronicle":{"The Monday Demonstrations":"Даваа гаргийн жагсаал","9 October 1989":"1989.10.09","The Fall of the Berlin Wall":"Берлиний хана нурсан нь","9 November 1989":"1989.11.09","Monetary Union":"Мөнгөний нэгдэл","1 July 1990":"1990.07.01","The Two Plus Four Treaty":"Хоёр нэмэх дөрөв гэрээ","12 September 1990":"1990.09.12","German Reunification":"Герман дахин нэгдсэн нь","3 October 1990":"1990.10.03","Berlin":"Берлин","Germany":"Герман","East Germany":"Зүүн Герман","West Germany":"Баруун Герман","MARK":"МАРК","Bonn":"Бонн","Leipzig":"Лайпциг","Hanover":"Ханновер","Frankfurt":"Франкфурт"},
"oversimplified-history-stage":{"The last carrot":"Сүүлчийн лууван","Mobilisation":"Дайчилгаа","The standoff":"Тулгаралт","An intervention":"Хөндлөнгөөс оролцох нь","The victor":"Ялагч","The War of the Last Carrot":"Сүүлчийн луувангийн дайн","The last carrot, sir.":"Сүүлчийн лууван шүү, ноёнтон.","Guard it!":"Хамгаал!","Britain":"Британи","France":"Франц","That’s ours!":"Тэр манайх!","Come and get it.":"Ирээд ав.","Oh.":"Өө.","CRUNCH!":"ШАРХ!","Who won?":"Хэн ялав?","The cavalry.":"Морин цэрэг."},
"motorsport-crash-replay":{"Turn 4 apex":"4-р эргэлтийн оргил","Slipstream":"Агаарын сүүдэр","Inside line":"Дотор шугам","Convergence":"Ойртолт","Wheel contact":"Дугуйн хүрэлт","Runoff":"Аюулгүй бүс","VELOCE":"VELOCE","APEX":"APEX","AERO":"AERO","PAUSE":"ТҮР ЗОГСООХ","REPLAY":"ДАХИН ҮЗЭХ","3D RECONSTRUCTION":"3D СЭРГЭЭН ДҮРСЛЭЛ","TURN 4 APEX":"4-Р ЭРГЭЛТИЙН ОРГИЛ","SLIPSTREAM":"АГААРЫН СҮҮДЭР","INSIDE LINE":"ДОТОР ШУГАМ","CLOSING IN":"ОЙРТОЖ БУЙ","27 LEFT FRONT   /   08 RIGHT REAR":"27 ЗҮҮН УРД   /   08 БАРУУН ХОЙД","WHEEL CONTACT":"ДУГУЙН ХҮРЭЛТ","TURN 4 EXIT":"4-Р ЭРГЭЛТИЙН ГАРЦ","OVER THE KERB":"ХАШЛАГА ДАВАХ","GRAVEL TRAP":"ХАЙРГАН БҮС","KM/H":"КМ/Ц","APPROACH":"ОЙРТОЛТ","IMPACT":"МӨРГӨЛДӨӨН"},
"crash-physics-3d":{"Glancing Blow":"Шүргэлцээ","Outside lane":"Гадна эгнээ","Pursuit":"Дагах","Tunnel":"Хонгил","Deflection":"Хазайлт","Ground level":"Газрын түвшин"},
"desktop-stickman-studio":{"Cursor Rebellion: Animation vs Code":"Курсорын бослого: хөдөлгөөн ба код","Selected":"Сонгосон","Escape":"Зугтах","The stolen tool":"Авсан хэрэгсэл","Across the gap":"Завсрыг давах","Reversal":"Эргэлт","Truce":"Эвлэрэл","Rebel.anim":"Rebel.anim","JavaScript":"JavaScript"},
"stick-qa-history":{"Why did France sell Louisiana?":"Франц яагаад Луизианаг зарсан бэ?","The question":"Асуулт","One port":"Нэг боомт","The Caribbean":"Карибын тэнгис","Britain":"Британи","The offer":"Санал","The price":"Үнэ","WHY DID":"ЯАГААД","FRANCE SELL":"ФРАНЦ ЗАРСАН БЭ","LOUISIANA?":"ЛУИЗИАНАГ?","THE U.S. WANTED":"АНУ АВАХЫГ ХҮССЭН","NEW ORLEANS":"ШИНЭ ОРЛЕАН","HAITIAN":"ГАИТИЙН","REVOLUTION":"ХУВЬСГАЛ","HAITIAN REVOLUTION":"ГАИТИЙН ХУВЬСГАЛ","France was losing control.":"Франц хяналтаа алдаж байлаа.","WAR WITH":"ДАЙН ХИЙХ ҮҮ","BRITAIN?":"БРИТАНИТАЙ?","WAR WITH BRITAIN?":"БРИТАНИТАЙ ДАЙН ХИЙХ ҮҮ?","France needed cash.":"Францад мөнгө хэрэгтэй байв.","THE WHOLE":"БҮХЭЛ","TERRITORY?!":"НУТАГ УУ?!","THE WHOLE TERRITORY?!":"БҮХЭЛ НУТАГ УУ?!","$15 MILLION":"15 САЯ ДОЛЛАР","SOLD IN 1803":"1803 ОНД ЗАРСАН"},
"illustrated-civilization-story":{"Can You Read This Seal?":"Энэ тамгыг уншиж чадах уу?","The challenge":"Сорилт","The volunteers":"Сайн дурынхан","The impression":"Дардас","The easy part":"Хялбар хэсэг","The inscription":"Бичээс","BCE":"МЭӨ","INDUS VALLEY":"ИНД МӨРНИЙ ХӨНДИЙ","You first.":"Чи эхэл.","Stone seal":"Чулуун тамга","Clay":"Шавар","That’s a bull.":"Тэр бол бух.","Still undeciphered.":"Одоо ч тайлагдаагүй.","THE SCRIPT":"БИЧИГ"},
"domain-knowledge-poster":{"The Map of Physics":"Физикийн газрын зураг","The map":"Газрын зураг","Classical physics":"Сонгодог физик","Relativity":"Харьцангуй онол","Quantum physics":"Квантын физик","The whole field":"Бүх салбар","CLASSICAL PHYSICS":"СОНГОДОГ ФИЗИК","F = ma":"F = ma","MOTION":"ХӨДӨЛГӨӨН","WAVES":"ДОЛГИОН","OPTICS":"ОПТИК","MAGNETISM":"СОРОНЗОН","RELATIVITY":"ХАРЬЦАНГУЙ ОНОЛ","E = mc²":"E = mc²","TIME DILATION":"ЦАГ ХУГАЦААНЫ СУНАЛТ","LIGHT CONE":"ГЭРЛИЙН КОНУС","BLACK HOLES":"ХАР НҮХ","SPACE TRAVEL":"САНСРЫН АЯЛАЛ","QUANTUM PHYSICS":"КВАНТЫН ФИЗИК","E = hf":"E = hf","SPIN":"СПИН","PHOTONS":"ФОТОН","ENERGY LEVELS":"ЭНЕРГИЙН ТҮВШИН","QUARKS":"КВАРК","GRAVITY":"ТАТАЛЦАЛ","HEAT":"ДУЛААН","FLUIDS":"ШИНГЭН","CHAOS":"ХАОС","LENSES":"ЛИНЗ","SOUND":"ДУУ","OSCILLATION":"ХЭЛБЭЛЗЭЛ","FIELDS":"ОРОН","MOONS":"ДАГУУЛ","REALITY":"БОДИТ БАЙДАЛ","KNOWLEDGE":"МЭДЛЭГ","DARK MATTER":"ХАРАНХУЙ МАТЕРИ","DARK ENERGY":"ХАРАНХУЙ ЭНЕРГИ","INTERFERENCE":"ИНТЕРФЕРЕНЦ","ASTRONOMY":"ОДОН ОРОН","PHILOSOPHY":"ФИЛОСОФИ","THE FUTURE":"ИРЭЭДҮЙ","SEA OF":"ДАЛАЙ","IGNORANCE":"ҮЛ МЭДЭХҮЙН","THE":" ","MAP":"ГАЗРЫН ЗУРАГ","OF":" ","PHYSICS":"ФИЗИКИЙН","THE MAP":"ГАЗРЫН ЗУРАГ"},
"cgpgrey-stick-logic":{"The vacancy":"Сул орон тоо","Nine pirates":"Есөн далайн дээрэмчин","The count":"Тооллого","The objection":"Эсэргүүцэл","The captain":"Ахмад","Who Gets the Hat?":"Малгай хэнд очих вэ?","Who gets the hat?":"Малгай хэнд очих вэ?","One pirate, one vote.":"Нэг дээрэмчин, нэг санал.","Five of us picked someone else!":"Бидний тав нь өөр хүнийг сонгосон!","Now row.":"Одоо сэлүүрд.","Four picked me.":"Дөрөв нь намайг сонгосон."},
"schooloflife-vintage-collage":{"Why them?":"Яагаад тэд гэж?","Silence":"Чимээгүй","A familiar feeling":"Танил мэдрэмж","The same old tune":"Нөгөө хуучин аялгуу","On the shelf":"Тавиур дээр","A different ending":"Өөр төгсгөл","LEO, 29":"ЛЕО, 29","JIN, 25":"ЖИН, 25","PETE, 37":"ПИТ, 37","JIM, 32":"ЖИМ, 32","MAY, 30":"МЭЙ, 30","EVA, 27":"ЭВА, 27","Why":"Яагаад","“I missed you.”":"“Чамайг санасан.”","We sit in silence.":"Бид чимээгүй сууна.","The same":"Нөгөө л"},
}
DISPLAY_ONLY_CANDIDATES.update(PASS7_DISPLAY_ONLY)
for _key,_labels in PASS7_DISPLAY_ONLY.items():
    AUDITED_DISPLAY.setdefault(_key,{}).update(_labels)

# Final sampled PASS6 label fixes; preserve real technical identifiers.
AUDITED_DISPLAY["branch-hardware-3d"].update({
"64-BIT PROCESSOR":"64 БИТИЙН ПРОЦЕССОР","8C / 16T     3.60 GHz":"8 ЦӨМ / 16 УРСГАЛ     3.60 ГГц","Li-ion  +    −":"Лити-ион  +    −","3.8 V   16 Wh":"3.8 В   16 Вт·ц","SoC":"SoC",
})
AUDITED_DISPLAY["glb-3d-showcase"].update({s:s for s in (
"GLTFLoader ба DRACOLoader локал","THREE.AnimationMixer тайзны","Моделийн дэлгэц дэх Box3 хязгаарыг",
"GLTFLoader ба DRACOLoader локал моделийг ачаалж тайзны","THREE.AnimationMixer тайзны абсолют t хугацаатай холбогдсон","Моделийн дэлгэц дэх Box3 хязгаарыг шалгаж, шошго давхцахаас",
)})
PASS7_DISPLAY_ONLY["domain-knowledge-poster"].update({
"THE":"ФИЗИКИЙН","MAP":"МЭДЛЭГИЙН","OF":"ГАЗРЫН","PHYSICS":"ЗУРАГ","THE MAP":"ФИЗИКИЙН",
})
AUDITED_DISPLAY["domain-knowledge-poster"].update(PASS7_DISPLAY_ONLY["domain-knowledge-poster"])

# Original programmatically assembled source cues, verified against browser
# metadata rather than claiming that the assembled text is a source literal.
PASS7_CAPTIONS={
"stat-chart-race":((0,24,"How do people die?","Хүмүүс ямар шалтгаанаар нас бардаг вэ?"),),
"polity-year-morph":tuple(((year-632)*8/30,(year-632)*8/30+1.56,
    f"{year} CE   ·   {en}",f"{year} МЭ   ·   {mn}") for year,en,mn in (
        (636,"The Battle of Yarmuk","Ярмукийн тулалдаан"),
        (642,"Alexandria falls","Александриа эзлэгдэв"),
        (651,"The Sasanian Empire ends","Сасанидын эзэнт гүрэн төгсөв"),
        (661,"Damascus becomes the Umayyad capital","Дамаск Умайядын нийслэл болов"),
        (670,"Kairouan is founded","Кайруан байгуулагдав"),
        (698,"Carthage falls","Карфаген эзлэгдэв"),
        (711,"The crossing into Iberia","Иберид нэвтрэв"))),
"empire-rank-timeline":(
    (2,5.8,"Umayyad Caliphate   661–750","Умайядын Халифт улс   661–750"),
    (5.8,10.2,"Mongol Empire   1206–1368","Монголын эзэнт гүрэн   1206–1368"),
    (10.2,14.6,"Qing dynasty   1636–1912","Чин улс   1636–1912"),
    (14.6,19.2,"Russian Empire   1721–1917","Оросын эзэнт гүрэн   1721–1917"),
    (19.2,24,"British Empire   1583–1997","Британийн эзэнт гүрэн   1583–1997"),
),
}
EXTRA_CAPTIONS.update(PASS7_CAPTIONS)
EXTRA_LABELS.setdefault("polity-year-morph",{}).update({" CE   ·   ":" МЭ   ·   ",**{en.split(" CE   ·   ")[1]:mn.split(" МЭ   ·   ")[1] for _,_,en,mn in PASS7_CAPTIONS["polity-year-morph"]}})
EXTRA_LABELS.setdefault("empire-rank-timeline",{}).update({en.split("   ")[0]:mn.split("   ")[0] for _,_,en,mn in PASS7_CAPTIONS["empire-rank-timeline"]})
AUDITED_DISPLAY["stat-chart-race"]={
"How do":"Ямар","people":"шалтгаанаар","die?":"нас бардаг вэ?","Simulated data":"Зохиомол өгөгдөл",
"Flu":"Томуу","Famine":"Өлсгөлөн","Heart disease":"Зүрхний өвчин","Smallpox":"Цэцэг өвчин","Malaria":"Хумхаа","Tuberculosis":"Сүрьеэ","Stroke":"Тархины харвалт","Pneumonia":"Уушгины хатгалгаа","Cancer":"Хорт хавдар","Diabetes":"Чихрийн шижин",
}
AUDITED_DISPLAY["empire-rank-timeline"]={
"Damascus":"Дамаск","Karakorum":"Хархорум",**{en.split("   ")[0].upper():mn.split("   ")[0].upper() for _,_,en,mn in PASS7_CAPTIONS["empire-rank-timeline"]},
}

# Final authored-source batches. The flight, vault and car stories are
# explicitly fictional staged reconstructions in their pinned STYLE.md;
# retain their fictional context. Other entries are historical narratives.
PASS8_CAPTIONS={
"aviation-blackbox-radar":(
(0,4.5,"“Flight seven two one, we’ve lost you on radar.”","“721-р нислэг, таныг радараар харахаа болилоо.”"),
(4.5,8,"On the previous sweep, the jet was still turning.","Өмнөх радарын эргэлтэд онгоц эргэж байлаа."),
(8,10,"Then the track froze.","Дараа нь замын мэдээлэл зогсов."),
(10,14,"“We’re leveling off.”","“Бид хэвтээ нислэгт шилжиж байна.”"),
(14,20,"The altitude trace flattens just as the crew says it will.","Багийн хэлсэнтэй адил өндрийн муруй тэгширнэ."),
(20,24,"The recorders caught thirty-six seconds that radar missed.","Радарын алдсан 36 секундыг бичигчид хадгалжээ.")),
"fern-3d-crime-room":(
(0,6,"One camera watched Room B.","Нэг камер Б өрөөг харж байлаа."),
(6,11.5,"The wheel turned. The door swung open.","Дугуй бариул эргэв. Хаалга нээгдэв."),
(11.5,14,"A figure crossed the corridor.","Нэг дүр коридороор өнгөрөв."),
(14,17.5,"The beam broke halfway through the walk.","Алхалтын дунд гэрлийн туяа тасрав."),
(17.5,24,"From the first step to the last, exactly 210 frames.","Эхний алхмаас сүүлчийнх хүртэл яг 210 кадр.")),
"flotilla-track-diagram":(
(0,3,"The first carrier hit was the last to sink.","Эхэлж өртсөн нисэх онгоц тээгч хамгийн сүүлд живжээ."),
(3,5.5,"Albacore and Cavalla were both at sea.","Альбакор, Кавалла хоёул далайд байлаа."),
(5.5,8.3,"Taiho stayed afloat after a single hit.","Тайхо нэг цохилтын дараа хөвсөөр байв."),
(8.3,10.8,"Cavalla found a second carrier.","Кавалла хоёр дахь нисэх онгоц тээгчийг олжээ."),
(10.8,14.3,"Four hits set Shokaku on fire.","Дөрвөн цохилтын улмаас Шокаку шатаж эхэлжээ."),
(14.3,16.5,"Shokaku sank while Taiho was still afloat.","Тайхо хөвж байх үед Шокаку живжээ."),
(16.5,20,"An explosion tore through Taiho.","Тайход дэлбэрэлт болов."),
(20,22,"Taiho sank over eight hours after the first hit.","Эхний цохилтоос найман цаг гаруйн дараа Тайхо живжээ."),
(22,24,"Japan lost both carriers in one day.","Япон нэг өдөр хоёр нисэх онгоц тээгчээ алджээ.")),
}
PASS8_UNTIMED={
"split-timeline-heist":(
(0,4,"He vanished.","Тэр алга болов."),
(4,9,"Ten seconds earlier, a gold car turned into the street.","Арван секундын өмнө алтан шар машин гудамж руу эргэж орсон байв."),
(9,14,"As the window swung open, the driver started to brake.","Цонх нээгдэхэд жолооч тоормослож эхлэв."),
(14,19,"The car stopped just as he landed on the roof.","Машины дээвэр дээр буухтай зэрэг машин зогсов."),
(19,24,"He slipped into the back seat and was never seen again.","Тэр арын суудалд орж, дахин харагдсангүй.")),
"lemmino-noir-dossier":(
(0,4.5,"On August seventh, eighteen eighty-eight, Martha Tabram was found in Whitechapel.","1888 оны наймдугаар сарын долоонд Марта Табрамыг Уайтчапелд олжээ."),
(4.5,9,"Two men remembered seeing her in George Yard Buildings.","Хоёр эрэгтэй түүнийг Жорж Ярдын байранд харснаа дурсан ярив."),
(9,14,"Both described the same first-floor landing.","Хоёул нэг давхрын шатны талбайг дүрсэлжээ."),
(14,17,"Crow passed at three thirty.","Кроу гурав гучид өнгөрчээ."),
(17,19.5,"Reeves came down at four forty-five. Seventy-five minutes apart.","Рийвз дөрөв дөчин тавд бууж ирэв. 75 минутын зайтай."),
(19.5,24,"What had Crow seen? Even he couldn't say whether she was alive.","Кроу юу харсан бэ? Тэр ч амьд байсан эсэхийг хэлж чадаагүй.")),
"battle-map-tactics":(
(0,5,"At Cannae, Rome massed its legions beside the Aufidus.","Каннайн дэргэд Ром легионуудаа Ауфидус мөрний эрэгт төвлөрүүлэв."),
(5,9,"Hannibal’s center gave ground.","Ханнибалын төв хэсэг ухрав."),
(9,11.5,"The Romans pressed deeper.","Ромчууд улам цаашлав."),
(11.5,15,"African infantry turned in on both sides.","Африкийн явган цэргүүд хоёр талаас эргэв."),
(15,18,"Cavalry swept behind the legions.","Морин цэрэг легионуудын ар талд гарчээ."),
(18,20,"Rome was surrounded.","Ромын цэрэг бүслэгдэв."),
(20,24,"Livy reports roughly six Roman and allied deaths for every soldier Hannibal lost.","Ливийн тэмдэглэснээр Ханнибалын алдсан нэг цэрэг тутамд Ром ба холбоотны зургаа орчим цэрэг амь үрэгдсэн байна.")),
}
EXTRA_CAPTIONS.update(PASS8_CAPTIONS)
EXTRA_UNTIMED.update(PASS8_UNTIMED)
# Historical and fictional context labels. Source data, geometry and event
# sequences are unchanged; current military technical advice is not inferred.
for _key,_labels in {
"aviation-blackbox-radar":{"Flight 721":"721-р нислэг","Radar replay":"Радарын бичлэг","Last return":"Сүүлчийн дохио","Cockpit audio":"Нисгэгчийн бүхээгийн бичлэг","Flight recorders":"Нислэгийн бичигчид","Beyond radar":"Радарын цаана","After the last return":"Сүүлчийн дохионы дараа"},
"fern-3d-crime-room":{"The vault":"Сейфийн өрөө","The threshold":"Босго","The crossing":"Гатлах хэсэг","The reconstruction":"Сэргээн дүрслэл","ROOM B":"Б ӨРӨӨ","210 FRAMES":"210 КАДР"},
"split-timeline-heist":{"The drop":"Буух нь","Ten seconds earlier":"Арван секундын өмнө","Two views":"Хоёр харагдац","Contact":"Хүрэлцэх нь","The passenger":"Зорчигч","Gone":"Алга болов"},
"lemmino-noir-dossier":{"Martha Tabram":"Марта Табрам","George Yard":"Жорж Ярд","The building":"Барилга","The landing":"Шатны талбай","The inquest":"Шүүхийн мөрдөн шалгалт","Whitechapel":"Уайтчапел","Crow":"Кроу","Reeves":"Рийвз"},
"battle-map-tactics":{"Cannae":"Каннай","The battle lines":"Тулалдааны шугам","The yielding center":"Ухарсан төв","The wings turn":"Жигүүрүүд эргэв","Double envelopment":"Хоёр талаас бүслэлт","Rome":"Ром","Hannibal":"Ханнибал"},
"flotilla-track-diagram":{"TWO CARRIERS":"ХОЁР НИСЭХ ОНГОЦ ТЭЭГЧ","SUNK IN A DAY":"НЭГ ӨДӨР ЖИВЭВ","TWO U.S. SUBS":"АНУ-ЫН ХОЁР ШУМБАГЧ","ONE MORNING":"НЭГ ӨГЛӨӨ","TAIHO":"ТАЙХО","HIT FIRST":"ЭХЭЛЖ ӨРТСӨН","THREE HOURS":"ГУРВАН ЦАГИЙН","LATER":"ДАРАА","SHOKAKU":"ШОКАКУ","HIT SECOND":"ХОЁРТ ӨРТСӨН","SANK FIRST":"ЭХЭЛЖ ЖИВСЭН","BACK TO":"БУЦААД","SANK LAST":"СҮҮЛД ЖИВСЭН"},
}.items():AUDITED_DISPLAY.setdefault(_key,{}).update(_labels)

PASS8_DISPLAY_ONLY={
"kento-bento-blueprint":{"The broken cord":"Тасарсан утас","The company":"Жүжигчдийн баг","Across the theatre":"Театрын дундуур","Three minutes":"Гурван минут","Behind the fox":"Үнэгний ард","The Missing Fox":"Алга болсон үнэг","photo time":"Зураг авалтын цаг"},
"macmave-3d-mystery":{"The Second Light":"Хоёр дахь гэрэл","Lake crossing":"Нуур гатлах","The sweep":"Гэрэл гүйлгэх","From the bank":"Эргээс","Contact":"Хүрэлцэх нь","Afterimage":"Үлдэгдэл дүрс","THE SECOND LIGHT":"ХОЁР ДАХЬ ГЭРЭЛ"},
"teded-editorial-cutout":{"A One-Way Ticket on the Wind":"Салхинд хийсэх нэг талын тасалбар"},
"epichistory-3d-campaign":{"The Narrow Sea":"Нарийн тэнгис","Leontes":"Леонтес","The signal":"Дохио","The Narrows":"Нарийн хоолой","The western quay":"Баруун зогсоол","The crossing":"Гатлах зам","WIND":"САЛХИ","The fleet slips through.":"Хөлгүүд өнгөрөн гарна."},
"ops-room-track":{"Task Force 62 enters the sound":"62-р бүлэг хоолойд орно","Air wing clears Savo Island":"Агаарын бүлэг Саво арлыг өнгөрөв","The fleet turns northwest":"Флот баруун хойд зүг эргэнэ","The formations pass abeam":"Бүлгүүд зэрэгцэн өнгөрнө","Air wing banks east":"Агаарын бүлэг зүүн тийш эргэнэ","Task Force 62 nears Savo":"62-р бүлэг Савод ойртов","Watchtower / coast":"Уотчтауэр / эрэг","OPERATION WATCHTOWER":"УОТЧТАУЭР АЖИЛЛАГАА","GMT":"GMT","SOLOMON ISLANDS  ·  AUG 1942":"СОЛОМОН АРЛУУД · 1942 ОНЫ 8-Р САР","AIR WING":"АГААРЫН БҮЛЭГ","TF 62":"TF 62","GUADALCANAL":"ГВАДАЛКАНАЛ","FLORIDA ISLANDS":"ФЛОРИДА АРЛУУД","SAVO I.":"САВО АРАЛ"},
"military-toe-cards":{"The third truck":"Гурав дахь машин","Platoon roster":"Салааны бүрэлдэхүүн","Charlie":"Чарли","Vehicle count":"Машины тоо","Why add a third truck?":"Яагаад гурав дахь машин нэмэх вэ?","ALPHA":"АЛЬФА","BRAVO":"БРАВО","CHARLIE":"ЧАРЛИ","MEDICAL PLATOON":"ЭМНЭЛГИЙН САЛАА","WHY ADD":"ЯАГААД НЭМЭХ ВЭ","TRUCK?":"МАШИН?","Field ambulance":"Хээрийн түргэн тусламж","NO TRUCK":"МАШИНГҮЙ","TEAM CHARLIE":"ЧАРЛИ БАГ","ONE PER TEAM":"БАГ БҮРТ НЭГ","AFTER":"ДАРАА","BEFORE":"ӨМНӨ","Same 12 medics":"Ижил 12 эмнэлгийн ажилтан"},
"siege-fortress-diagram":{"21 years":"21 жил","Candia":"Кандиа","Martinengo":"Мартиненго","The siege clock":"Бүслэлтийн хугацаа","the coast of Crete":"Критийн эрэг","canvas tents":"Майхнууд","UNDER SIEGE":"БҮСЛЭЛТЭД","CANDIA FALLS":"КАНДИА ЭЗЛЭГДЭВ","CANDIA  ·  CRETE":"КАНДИА · КРИТ","CANDIA, 1648":"КАНДИА, 1648","VENETIANS":"ВЕНЕЦИЙНХЭН","OTTOMANS":"ОСМАНЫХАН","MARTINENGO":"МАРТИНЕНГО","YEARS UNDER SIEGE":"БҮСЛЭЛТИЙН ЖИЛ"},
"naval-convoy-chart":{"HI-71 in the Luzon Strait":"Лусоны хоолой дахь HI-71","HI-71":"HI-71","Southbound":"Өмнө зүг","Teia Maru":"Тэйа Мару","Dispersal":"Тарах нь","MAKO":"МАКО","MANILA":"МАНИЛА","LUZON":"ЛУСОН","FORMOSA":"ФОРМОЗА","JOIN AT MAKO":"МАКОД НЭГДЭХ","TURN BACK":"БУЦАХ","SOUTH THROUGH THE LUZON STRAIT":"ЛУСОНЫ ХООЛОЙГООР ӨМНӨ ЗҮГ","TEIA MARU":"ТЭЙА МАРУ","NIGHTFALL OFF LUZON":"ЛУСОНЫ ЭРЭГТ ҮДЭШ","TEIA MARU IS LOST":"ТЭЙА МАРУ АЛДАГДАВ","AUGUST 1944":"1944 ОНЫ 8-Р САР","THE CONVOY SCATTERS":"ЦУВАА ТАРАВ","U.S. WOLFPACKS STRIKE A CONVOY":"АНУ-ЫН ШУМБАГЧ БҮЛГҮҮД ЦУВААТАЙ ТУЛГАРАВ"},
"bazbattles-war-parchment":{"The northern frontier":"Хойд хил","Caecina":"Цецина","The two standards":"Хоёр туг","The Battle of the Drava":"Дравагийн тулалдаан","The river line":"Мөрний шугам","BATO":"БАТО","TIBERIUS":"ТИБЕРИЙ","CAECINA":"ЦЕЦИНА","THE BREUCIAN":"БРЕВКЧҮҮД","EMONA":"ЭМОНА","POETOVIO":"ПОЭТОВИО","DUROCORTORUM":"ДУРОКОРТОРУМ","SALONA":"САЛОНА","ROMA":"РОМ","TARENTUM":"ТАРЕНТУМ","THESSALONICA":"ТЕССАЛОНИК","CARNUNTUM":"КАРНУНТУМ","SISCIA":"СИСЦИА","SIRMIUM":"СИРМИУМ","NAISSUS":"НАИССУС","DRAVA":"ДРАВА","BATTLE OF THE DRAVA":"ДРАВАГИЙН ТУЛАЛДААН"},
"eastory-frontline-map":{"The Eastern Front · June–July 1944":"Зүүн фронт · 1944 оны 6–7-р сар","Eastern Front":"Зүүн фронт","Vitebsk and Orsha":"Витебск ба Орша","Berezina":"Березина","Minsk":"Минск","Toward Vilnius":"Вильнюсийн зүг","Week ":"Долоо хоног ","Orsha":"Орша","Vilnius":"Вильнюс","Berlin":"Берлин","Moscow":"Москва","Warsaw":"Варшав","Kiev":"Киев","Riga":"Рига","Leningrad":"Ленинград","Vienna":"Вена","Stalingrad":"Сталинград","Vitebsk":"Витебск","Borisov":"Борисов","Mogilev":"Могилёв","Smolensk":"Смоленск","Bobruisk":"Бобруйск","Grodno":"Гродно","Lida":"Лида","Pinsk":"Пинск","Kaunas":"Каунас","Polotsk":"Полоцк","Baranovichi":"Барановичи","Gomel":"Гомель","Brest":"Брест","Białystok":"Белосток","Centre":"Төв"},
}
DISPLAY_ONLY_CANDIDATES.update(PASS8_DISPLAY_ONLY)
for _key,_labels in PASS8_DISPLAY_ONLY.items():
    AUDITED_DISPLAY.setdefault(_key,{}).update(_labels)

# Actual PASS7 55-style display audit (e5b5a67). Translate labels without
# changing source numeric data or executable identifiers.
for _key,_labels in {
"polity-year-morph":{
"SELECTED POLITIES":"СОНГОСОН УЛСУУД","Rashidun Caliphate":"Рашидуны халифт улс","Byzantine Empire":"Византийн эзэнт гүрэн","Sasanian Empire":"Сасанидын эзэнт гүрэн","Francia":"Франкуудын улс","Turkic states":"Түрэг улсууд","Tibetan Empire":"Төвөдийн эзэнт гүрэн","Indian kingdoms":"Энэтхэгийн хаант улсууд","Tang dynasty":"Тан улс","Approximate borders":"Ойролцоох хил","Yarmuk":"Ярмук","Rashidun":"Рашидун","Byzantium":"Византи","Tang":"Тан","Persia":"Перс","Harsha":"Харша","Tibet":"Төвөд","Chalukyas":"Чалукья","Turks":"Түрэгүүд","Aksum":"Аксум","Visigoths":"Вестготууд","Avars":"Аварууд","Egypt":"Египет","Silla":"Силла","Lombards":"Лангобардууд","Nubia":"Нуби","Bengal":"Бенгал","Pallavas":"Паллава","Alodia":"Алодиа","Alexandria":"Александриа","Merv":"Мерв","Kannauj":"Каннауж","Arabia":"Араб","Khazaria":"Хазар улс","Damascus":"Дамаск","Khazars":"Хазарууд","Umayyad Caliphate":"Умайядын халифт улс","Umayyads":"Умайяад","Kairouan":"Кайруан","Ifriqiya":"Ифрикия","Carthage":"Карфаген","Gibraltar":"Гибралтар","Al-Andalus":"Аль-Андалус",**{f"{year} CE":f"{year} МЭ" for year in range(632,722)}},
"empire-rank-timeline":{"LARGEST EMPIRES":"ХАМГИЙН ТОМ ЭЗЭНТ ГҮРНҮҮД","LARGEST":"ХАМГИЙН ТОМ","EMPIRES":"ЭЗЭНТ ГҮРНҮҮД","BY LAND AREA":"ГАЗАР НУТГААР","PEAK AREA":"ДЭЭД ТАЛБАЙ","million km²":"сая км²","Beijing":"Бээжин","St Petersburg":"Санкт-Петербург","London":"Лондон"},
"algorithm-manim-canvas":{"vs":"ба","nodes visited":"зочилсон зангилаа","A* adds a straight-line estimate to G.":"A* нь G-д шулуун зайны ойролцоолол нэмнэ.","A* reaches the goal in 39 visits.":"A* нь 39 зангилаагаар зорилгод хүрнэ.","Dijkstra reaches the goal in 80 visits.":"Дийкстра 80 зангилаагаар зорилгод хүрнэ.","visited":"зочилсон","fewer nodes":"цөөн зангилаа"},
"billion-dark-cinema":{"QUIET":"НАМ ГҮМ","DISCIPLINE":"САХИЛГА БАТ","SMALL":"БАГААР","GIVE IT":"ӨГ","TIME":"ХУГАЦАА","REINVEST":"ДАХИН ХӨРӨНГӨ ОРУУЛ","THE GAIN":"АШГАА","THE SILENT":"НАМ ГҮМ","CURVE":"МУРУЙ"},
"metro-line-growth":{f"{n} stations":f"{n} буудал" for n in range(0,401)},
"polymatter-vector-econ":{"delivery":"хүргэлт","82¢ more":"82 центээр илүү"},
"realdata-3d-columns":{"height":"өндөр","JAPAN":"ЯПОН","CHINA":"ХЯТАД","MYANMAR":"МЬЯНМАР","USA":"АНУ","VIETNAM":"ВЬЕТНАМ"},
"motorsport-crash-replay":{"8.8 M GAP":"8.8 М ЗАЙ","4.6 M GAP":"4.6 М ЗАЙ","CAR 27   +17 KM/H":"27-Р МАШИН   +17 КМ/Ц","CAR 27   +11 KM/H":"27-Р МАШИН   +11 КМ/Ц","186 KM/H":"186 КМ/Ц","59° YAW":"59° ХАЗАЙЛТ"},
"desktop-stickman-studio":{**{line:line for line in ("function drag(pointer) {","const { x, y } = pointer","const box = selection.bounds","if (box.contains(x, y)) {","selection.move(x, y)","drawHandles(box)","canvas.on('drag', drag)","canvas.on('release', reset)","cursor.js")},"select":"сонгох","actor":"дүр","cursor":"курсор"},
"illustrated-civilization-story":{"read":"унш","it.":"үүнийг.","read it.":"үүнийг унш.","impression":"дардас","nailed it.":"яг оллоо.","…moo?":"…мөө?"},
"cgpgrey-stick-logic":{"Five of us picked someone":"Бидний тав нь өөр хүнийг","else!":"сонгосон!"},
"schooloflife-vintage-collage":{"them?":"тэд гэж?"},
}.items():AUDITED_DISPLAY.setdefault(_key,{}).update(_labels)
# The complete spoken line is laid out before canvas rendering.
EXTRA_LABELS.setdefault("cgpgrey-stick-logic",{}).update({
"Five of us picked someone else!":"Бидний тав нь өөр хүнийг сонгосон!",
})

# PASS9: exact runtime display queues from the four-shard 133-style audit.
# Keep technical identifiers and formulas intact; translate their surrounding copy.
def _display(style, pairs):
    AUDITED_DISPLAY.setdefault(style, {}).update(
        row.split("|", 1) for row in pairs.strip().splitlines() if row.strip()
    )

_display("agent-swarm-orch", """The conductor|Удирдаач
Murmuration|Сүргийн хөдөлгөөн
Phase lock|Фазын уялдаа
One formation|Нэгдсэн цуваа""")
_display("anatomy-orbit-tutorial", """Rotator|Эргүүлэгч
Cuff|Ханцуйвч
Rotator Cuff|Эргүүлэгч ханцуйвч
ANATOMY|АНАТОМИ
ATLAS|АТЛАС
POSTERIOR VIEW|АРЫН ХАРАГДАЦ
Supraspinatus|Далны дээд булчин
Infraspinatus|Далны доод булчин
Teres minor|Жижиг дугуй булчин
Subscapularis|Далны доорх булчин
INSERTION|БЭХЛЭГДЭХ ЦЭГ
ORIGIN|ЭХЛЭХ ЦЭГ
Greater tubercle|Том товгор
Lesser tubercle|Жижиг товгор
Supraspinous fossa|Далны дээд хонхор
Infraspinous fossa|Далны доод хонхор
Lateral border of scapula|Далны хажуу ирмэг
ANTERIOR VIEW|УРД ХАРАГДАЦ
Subscapular fossa|Далны доорх хонхор
Four muscles|Дөрвөн булчин
One joint|Нэг үе""")
_display("ancient-civ-mapboard", """WHO WERE THE|ХЭН БАЙСАН БЭ
PHILISTINES?|ФИЛИСТИМЧҮҮД?
Crete|Крит
Cyprus|Кипр
ANATOLIA|АНАТОЛИ
EGYPT|ЕГИПЕТ
CANAAN|КАНААН
Mediterranean Sea|Газар дундын тэнгис
Possible routes|Боломжит зам
Late Bronze Age|Хүрэл зэвсгийн хожуу үе
Early Iron Age|Төмөр зэвсгийн эхэн үе
c. 1200 BCE|МЭӨ 1200 орчим
Gaza|Газа
PHILISTIA|ФИЛИСТИА
The five cities|Таван хот
Ashkelon|Ашкелон
Ashdod|Ашдод
Ekron|Экрон
Gath|Гат
Painted pottery|Хээтэй ваар""")
_display("api-cost-showdown", """/ M tokens|/ сая токен
Token rates|Токены үнэ
Price per million tokens.|Сая токены үнэ.
The cost of a million at the higher rate.|Өндөр үнээр нэг саяын өртөг.
The cost of a million at the lower rate.|Бага үнээр нэг саяын өртөг.
The ratio between the two rates, rounded.|Хоёр үнийн харьцаа, тоймлов.""")
_display("aviation-blackbox-radar", """FLIGHT RECORDER|НИСЛЭГИЙН БИЧИГЧ
DO NOT OPEN|НЭЭЖ БОЛОХГҮЙ
“We’ve Lost You|“Таны дохио
On Radar”|радараас алга боллоо”
FLIGHT 721|721-Р НИСЛЭГ
ATC  /  REPLAY|НИСЛЭГИЙН УДИРДЛАГА / БИЧЛЭГ
TRANSPONDER|ХАРИУ ДОХИО
LAST RETURN|СҮҮЛЧИЙН ДОХИО
Contact Lost|Холбоо тасрав
FIX  T−36 s|ЦЭГ T−36 сек
“We’re Leveling Off”|“Бид өндрөө тогтворжуулж байна”
CVR|БҮХЭЭГИЙН БИЧЛЭГ
ALTITUDE|ӨНДӨР
Black Box|Хар хайрцаг
AIRSPEED|АГААРЫН ХУРД
RADAR LOST  ·  T−36 s|РАДАР ТАСРАВ · T−36 сек
+21 s RECORDED|+21 сек БИЧИГДЭВ
+27 s RECORDED|+27 сек БИЧИГДЭВ
+33 s RECORDED|+33 сек БИЧИГДЭВ
ALTITUDE  ·  LEVEL|ӨНДӨР · ТОГТВОРТОЙ
36 More Seconds|Нэмж 36 секунд
Of Flight Data|нислэгийн өгөгдөл""")
_display("battle-map-tactics", """CANNAE|КАННАЙ
216 BC|МЭӨ 216
Aufidus|Ауфидус
Rome masses its infantry beside the Aufidus.|Ромын явган цэрэг Ауфидусын дэргэд төвлөрөв.
CARTHAGE|КАРФАГЕН
ROMAN LEGIONS|РОМЫН ЛЕГИОНУУД
Hannibal gives ground. The legions follow.|Ханнибал ухарч, легионууд дагав.
African infantry turn in on both flanks.|Африкийн явган цэрэг хоёр талаас эргэв.
AFRICAN INFANTRY|АФРИКИЙН ЯВГАН ЦЭРЭГ
Cavalry sweeps behind the legions.|Морин цэрэг легионуудын ард гарчээ.
CAVALRY|МОРИН ЦЭРЭГ
The Romans are surrounded.|Ромчууд бүслэгдэв.
Estimated deaths according to Livy|Ливийн тэмдэглэсэн ойролцоо хохирол
ROME & ALLIES|РОМ БА ХОЛБООТОН""")
_display("bazbattles-war-parchment", """5 AD|МЭ 5
6 AD|МЭ 6""")
_display("before-after-ux-slider", """A checkout study|Төлбөрийн судалгаа
One pass|Нэг дамжуулалт
The optical scanner|Оптик уншигч
In register|Зэрэгцсэн
A simpler checkout|Хялбар төлбөр
A clear path|Тодорхой зам
One primary action|Нэг үндсэн үйлдэл""")
_display("bento-keynote", """Under the lid|Тагны доор
Six components, cut to fit.|Тааруулан хийсэн зургаан эд анги.
Silicon & light|Цахиур ба гэрэл
The first three leave their seats.|Эхний гурав байрнаасаа сална.
Inside the core|Цөмийн дотор
Three more parts come into view.|Өөр гурван хэсэг харагдана.
Reassembly|Буцаан угсрах
Each part returns to its own recess.|Хэсэг бүр байрандаа орно.""")
_display("bio-cellular-micro", """Pancreas|Нойр булчирхай
Lobules|Хэсэгцэр
Acinar cells|Ацинусын эс
Lumen|Хөндий""")
_display("blackhole-glsl", """REC|БИЧЛЭГ
Near side|Ойр тал
Far side|Хол тал
Receding gas|Холдон буй хий
Approaching gas|Ойртон буй хий
The shadow|Сүүдэр""")
_display("canon-ship-turntable", """Cargo latch|Ачааны түгжээ
CLEARANCE|СУЛ ЗАЙ
1 square = 1 m|1 нүд = 1 м
POD HEIGHT|ЧИНГЭЛГИЙН ӨНДӨР
40 cm gap|40 см зай
Why the|Яагаад
long legs?|урт хөлтэй вэ?
GAP|ЗАЙ
Who needs|Кран
a crane?|хэрэгтэй юу?""")
_display("cinema-code-diff", """Eight passes|Найман дамжуулалт
Strip the bed|Суурийг цэвэрлэх
Two guides|Хоёр чиглүүлэгч
4× faster|4 дахин хурдан""")
_display("civic-infra-exploded", """HOW IT|ХЭРХЭН
WORKS|АЖИЛЛАДАГ ВЭ
BURIED|ГАЗАР ДООРХ
LINES|ШУГАМ
STEEL|ГАН
ARMOR|ХАМГААЛАЛТ
GLASS|ШИЛЭН
FIBERS|УТАС
OCEAN|ДАЛАЙ
CROSSING|ДАМНАН
LOCAL|ДОТООД
NETWORK|СҮЛЖЭЭ
YOUR|ТАНЫ
SCREEN|ДЭЛГЭЦ""")
_display("cli-terminal-launch", """doorlessai/explainer-video|doorlessai/explainer-video
explainer-video|explainer-video
npm|npm
npm i -g|npm i -g
npm i -g exp|npm i -g exp
npm i -g explaine|npm i -g explaine
npm i -g explainer-vid|npm i -g explainer-vid
npm i -g explainer-video|npm i -g explainer-video
Key in|Бичих
Return|Оруулах
Ready|Бэлэн""")
_display("clinical-procedure-3d", """CESAREAN BIRTH    /    01|КЕСАР ХАГАЛГАА / 01
CESAREAN BIRTH    /    02|КЕСАР ХАГАЛГАА / 02
CESAREAN BIRTH    /    03|КЕСАР ХАГАЛГАА / 03
CESAREAN BIRTH    /    04|КЕСАР ХАГАЛГАА / 04""")
_display("cosmos-ambient-odyssey", """BEYOND THE|ЦААНА НЬ
OBSERVABLE|АЖИГЛАГДАХ
UNIVERSE|ОРЧЛОН""")
_display("cyberpunk-glitch", """Obsidian|Обсидиан
A study in seven sections|Долоон хэсэгт судлах нь
Shear|Шилжилт
The first displacement|Эхний шилжилт
Fault line|Хагарлын шугам
Light inside the stone|Чулуун доторх гэрэл
Closure|Төгсгөл
The weight returns|Жин буцаж ирнэ""")
_display("day30-challenge-tracker", """Day 1|1-р өдөр
Thirty days of practice|Гучин өдрийн дадлага
One week in|Нэг долоо хоног
A row and one more|Нэг мөр дээр нэмээд нэг
Halfway|Хагас зам
Fifteen days on the wall|Арван таван өдөр
Day 30|30-р өдөр
The final row|Сүүлийн мөр""")
_display("dopamine-brain-spike", """DOPAMINE|ДОФАМИН
Reward Pathway|Шагналын зам
Dopamine|Дофамин
transporter|зөөвөрлөгч
Synaptic vesicle|Синапсын цэврүү
Fusion pore|Нэгдэх нүх
Dopamine receptor|Дофамины рецептор
Dopamine transporter|Дофамины зөөвөрлөгч
Illustrative model|Тайлбар загвар
Reward|Шагнал
Baseline|Суурь түвшин
Time|Хугацаа
Reward vs. effort|Шагнал ба хүчин чармайлт
Effort|Хүчин чармайлт""")
_display("eastory-frontline-map", """1944 JUN–JUL|1944 ОНЫ 6–7 САР
Week 1|1-р долоо хоног
Week 2|2-р долоо хоног
Week 3|3-р долоо хоног""")
_display("engineering-force-diagram", """UNDERSTANDING|ОЙЛГОХ НЬ
BERNOULLI’S|БЕРНУЛЛИЙН
EQUATION|ТЭГШИТГЭЛ
+ ρgh₁ = P₂ +|+ ρgh₁ = P₂ +
+ ρgh₂|+ ρgh₂
CONTINUITY|ТАСРАЛТГҮЙ УРСГАЛ
FLOW SPEED|УРСГАЛЫН ХУРД
40 cm²|40 см²
20 cm²|20 см²
STATIC PRESSURE|СТАТИК ДАРАЛТ
PRESSURE FORCES|ДАРАЛТЫН ХҮЧ
ELEVATION|ӨНДӨР
A HIGHER OUTLET|ИЛҮҮ ӨНДӨР ГАРАЛТ
Water density|Усны нягт
ρ = 1,000 kg/m³|ρ = 1,000 кг/м³
PRESSURE DROP|ДАРАЛТЫН БУУРАЛТ
Speed|Хурд
Height|Өндөр""")
_display("exploded-3d", """Inside an AI Superchip|Хиймэл оюуны супер чип
& Liquid-Cooled Compute Node|ба шингэн хөргөлттэй тооцоолох зангилаа
Coolant supply|Хөргөлтийн шингэний оролт
Warm return|Халсан шингэний буцах зам
Dual blowers|Хос сэнс
Vapor chamber|Уурын камер
HBM3e memory|HBM3e санах ой
Logic board|Логик хавтан
HBM3e stacks|HBM3e давхарга
GPU dies|GPU талст
Найман санах ойн давхарга хоёр GPU-д өгөгдөл дамжуулна.|Найман санах ойн давхарга хоёр GPU-д өгөгдөл дамжуулна.
Tensor data|Тензор өгөгдөл
Interposer|Завсрын холбогч
Aluminum shroud|Хөнгөн цагаан бүрээс
Copper microfins|Зэс бичил сэрвээ
Gold microvias|Алтан бичил холбоос
Inside an AI|Хиймэл оюуны
Superchip|Супер чип""")
_display("fern-3d-crime-room", """/  THE VAULT|/ СЕЙФ
Seven|Долоон
Seconds|секунд
in Room B|Б өрөөнд
DIRECTOR'S CUT|НАЙРУУЛГЫН ХУВИЛБАР
/  THE THRESHOLD|/ БОСГО
/  THE CROSSING|/ ГАТЛАХ НЬ
/  THE RECONSTRUCTION|/ СЭРГЭЭН ДҮРСЛЭЛ
ELAPSED TIME|ӨНГӨРСӨН ХУГАЦАА
210 FRAMES  /  30 FPS|210 КАДР / 30 КАДР/СЕК
Seven Seconds|Долоон секунд""")
_display("flotilla-track-diagram", """19 JUNE 1944|1944 ОНЫ 6-Р САРЫН 19
PHILIPPINE SEA|ФИЛИППИНИЙ ТЭНГИС
2 / 2 SUNK|2 / 2 ЖИВСЭН
ALBACORE|АЛЬБАКОР
CAVALLA|КАВАЛЛА
0 / 2 SUNK|0 / 2 ЖИВСЭН
1 / 2 SUNK|1 / 2 ЖИВСЭН""")
_display("founder-mrr-milestone", """First renewal|Эхний сунгалт
Fieldnote’s subscription story|Fieldnote-ийн захиалгын түүх
Month by month|Сар сараар
Recurring revenue|Давтагдах орлого
Twelve steps|Арван хоёр алхам
An annual run rate takes shape|Жилийн орлогын төсөөлөл бүрдэнэ
$100K ARR|$100 мянга жилийн орлого
The annualized milestone|Жилийн орлогын босго""")
_display("geo-puzzle-diagram", """UR|УР
3000 BC|МЭӨ 3000
RECONSTRUCTION|СЭРГЭЭН ДҮРСЭЛСЭН НЬ
TODAY|ӨНӨӨДӨР
PERSIAN GULF|ПЕРСИЙН БУЛАН
EUPHRATES|ЕВФРАТ
TIGRIS|ТИГР
RIVER SILT|ГОЛЫН ЛАГ
SILT|ЛАГ
BUILDING A DELTA|АДАГ ҮҮСЭХ НЬ
DELTA|ГОЛЫН АДАГ
from the Persian Gulf|Персийн булангаас
to the city of Ur.|Ур хот хүртэл.
carried silt downstream.|лагийг урсгалаар зөөв.
the silt settled.|лаг тунав.
the delta grew.|голын адаг тэлэв.
the coast moved.|эрэг шилжив.""")
_display("github-3d-skyline", """16×7 COMMIT MATRIX · THREE.JS SKYLINE|16×7 КОММИТЫН МАТРИЦ · THREE.JS ХОТ
Every Commit Builds A Skyline.|Коммит бүр хотыг бүтээнэ.
PR #412 · ZERO-DEP WEBGL CORE (+4,820)|PR #412 · ХАМААРАЛГҮЙ WEBGL ЦӨМ (+4,820)
PR #508 · 60FPS HEADLESS AUDIO PIPE|PR #508 · 60 КАДР/СЕК АУДИО ДАМЖУУЛАЛТ
v3.0 VIRAL RELEASE · #1 GITHUB TRENDING|v3.0 ТҮГЭЛТ · GITHUB ЧИГ ХАНДЛАГЫН #1
Peak release surge · 100% MIT open source|Түгээлтийн оргил · 100% MIT нээлттэй эх
v3.0 RELEASE MONOLITH · PEAK SURGE|v3.0 ТҮГЭЭЛТ · ОРГИЛ ӨСӨЛТ
› 3.0 хувилбар нээлтээ хийхэд GitHub-ийн гучин мянган од давна.|› 3.0 хувилбар нээлтээ хийхэд GitHub-ийн гучин мянган од давна.
OPEN SOURCE LAUNCH ENGINE · MIT LICENSE|НЭЭЛТТЭЙ ЭХИЙН ТҮГЭЭЛТИЙН ХӨДӨЛГҮҮР · MIT
Clone. Prompt. Ship Your Launch.|Хуул. Заавар өг. Танилцуулгаа гарга.
zsh — github-launch|zsh — github-launch
$ git clone https://github.com/studio/explainer-video|$ git clone https://github.com/studio/explainer-video
$ npx explainer render github-3d-skyline --aspect both|$ npx explainer render github-3d-skyline --aspect both
★ 30,000 GitHub Stars|★ 30,000 GitHub од
v3.0 Release Ready|v3.0 Түгээхэд бэлэн
$0 Cloud Render|$0 үүлэн рендер
› MIT лицензтэй санг хуулж, терминалаас студийн танилцуулга гаргаарай.|› MIT лицензтэй санг хуулж, терминалаас студийн танилцуулга гаргаарай.
v3.0 RELEASE MONOLITH|v3.0 ТҮГЭЭЛТ
GitHub-ийн гучин мянган од давна.|GitHub-ийн гучин мянган од давна.
› MIT лицензтэй санг хуулж, терминалаас|› MIT лицензтэй санг хуулж, терминалаас""")
_display("hoog-3d-monolith", """Low bridge|Нам гүүр
Lift cables|Өргөх тросс
Counterweight|Эсрэг жин
Clear passage|Чөлөөт гарц
Road reopens|Зам дахин нээгдэнэ""")
_display("industrial-flow-cutaway", """HOT FEED|ХАЛУУН ОРОЛТ
360 °C   /   3 bar(g)|360 °C / 3 бар
VAPOR|УУР
Sieve tray|Шүүрэн тавцан
CONDENSATION|КОНДЕНСАЦ
Cooler trays|Сэрүүн тавцан
SIDE DRAW|ХАЖУУГИЙН ГАРАЛТ
Liquid fraction|Шингэн фракц
How does one tower|Нэг цамхаг хэрхэн
separate crude oil?|түүхий тосыг ялгадаг вэ?
Heated crude enters|Халсан түүхий тос
as a mix of liquid and vapor.|шингэн, уурын холимгоор орно.
Vapor bubbles|Уур хөөсөрч
through holes in each tray.|тавцангийн нүхээр өнгөрнө.
Higher up, the vapor cools|Дээшлэхэд уур хөрч
and some condenses.|зарим нь шингэрнэ.
A side pipe draws off|Хажуугийн хоолой
some of the liquid.|шингэний хэсгийг гаргана.
Lighter fractions collect|Хөнгөн фракцууд
higher in the tower.|цамхагийн дээд хэсэгт цуглана.""")
_display("inflation-basket-shrink", """OATS|ОВЪЁОС
THE $100|100 ДОЛЛАРЫН
INFLATION|ИНФЛЯЦЫН
TEST|ТУРШИЛТ
JANUARY 1995|1995 ОНЫ 1-Р САР
U.S. CPI-U   /   150.3|АНУ-ЫН ХҮИ / 150.3
JANUARY 2026|2026 ОНЫ 1-Р САР
U.S. CPI-U   /   325.252|АНУ-ЫН ХҮИ / 325.252
IN 1995 DOLLARS|1995 ОНЫ ДОЛЛАРООР
SAME PRICE|ИЖИЛ ҮНЭ
COST PER GRAM|ГРАММЫН ҮНЭ
U.S. CPI-U   /   JAN 1995 = 100|АНУ-ЫН ХҮИ / 1995.01 = 100
CPI HEDGE|ИНФЛЯЦААС ХАМГААЛАХ
CASH|БЭЛЭН МӨНГӨ
BUYING POWER|ХУДАЛДАН АВАХ ЧАДВАР
INFLATION TEST|ИНФЛЯЦЫН ТУРШИЛТ
BUYING|ХУДАЛДАН АВАХ
POWER|ЧАДВАР""")
_display("iphone-spatial-reel", """NET AUTOPILOT YIELD|АВТОМАТ ЦЭВЭР ӨГӨӨЖ
52% T-BILLS|52% ЗАСГИЙН ҮНЭТ ЦААС
28% FX ROUTE|28% ВАЛЮТЫН ЗАМ
20% OFFSET|20% НӨХӨН ТООЦОО
TREASURY VAULT|САНГИЙН ХАДГАЛАМЖ
AUTO|АВТО
5.40% Instant APY|5.40% ЖИЛИЙН ӨГӨӨЖ
+$4,120 / mo|+$4,120 / сар
GLOBAL FX ROUTER|ДЭЛХИЙН ВАЛЮТЫН ДАМЖУУЛАЛТ
LIVE|ШУУД
0.00% Cross-Border|0.00% ХИЛ ДАМНАСАН
Settled in 80ms|80 мс-д тооцоо хийгдэв
TAX HARVESTER|ТАТВАРЫН ТООЦОО
VERIFIED|БАТАЛГААЖСАН
Automated Offset|Автомат нөхөн тооцоо
$9,840 Saved|$9,840 хэмнэв
WARM STUDIO PBR · 2× RETINA LIVE UI|ДУЛААН СТУДИ · 2× RETINA ИНТЕРФЕЙС
Mobile App Reels, Framed in 3D.|Гар утасны аппын 3D бичлэг.
Nova AI · Rebalancing Vault|Nova AI · Сангийн тэнцвэржүүлэлт
LIVE VOICE  ·  12ms neural synth|ШУУД ДУУ · 12 мс нийлэгжүүлэлт
Live 60fps Voice Wave|60 кадр/сек дууны долгион
12ms neural synth · spring morph|12 мс нийлэгжүүлэлт · уян хувиралт
SPRING SWIPE CARDS|УЯН ШИЛЖДЭГ КАРТ
Physics Carousel Deck|Физикт суурилсан эргэх картууд
2× Retina HTML5 CanvasTexture|2× Retina HTML5 CanvasTexture
AUTOPILOT RING · +38.4% YIELD|АВТОМАТ ЦАГИРАГ · +38.4% ӨГӨӨЖ
REVENUE VELOCITY|ОРЛОГЫН ХУРД
Live ring telemetry|Цагирагийн шууд хэмжилт
Real-time voice wave|Бодит цагийн дууны долгион
SCREEN TEXTURE|ДЭЛГЭЦИЙН ТЕКСТУР
2× RETINA|2× RETINA
Crisp HTML5 canvas|Тод HTML5 канвас
PRODUCTION COST|ҮЙЛДВЭРЛЭЛИЙН ЗАРДАЛ
$0 API|$0 API
100% deterministic code|100% тогтмол үр дүнтэй код
APPLE-GRADE MOBILE SHOWREEL|ДЭЭД ТҮВШНИЙ ГАР УТАСНЫ БИЧЛЭГ
Warm Studio 3D.|Дулаан 3D студи.
Live 60fps App UI.|60 кадр/сек аппын интерфейс.
Dynamic Island voice waves, spring cards & dual-aspect export.|Dynamic Island дууны долгион, уян карт, хос харьцааны экспорт.
Three.js Titanium|Three.js титан
2× Retina Screen|2× Retina дэлгэц
MIT Licensed|MIT лицензтэй
DYNAMIC ISLAND · LIVE VOICE WAVE|DYNAMIC ISLAND · ДУУНЫ ДОЛГИОН
12ms Neural Synth · 60fps Audio Bars|12 мс нийлэгжүүлэлт · 60 кадр/сек дууны багана
SPRING SWIPE CARDS · 60FPS CANVAS|УЯН КАРТ · 60 КАДР/СЕК КАНВАС
Dynamic Island хэсгийг 60 кадртай дууны|Dynamic Island хэсгийг 60 кадртай дууны
SHIP APP REELS FROM CODE|КОДООС АППЫН БИЧЛЭГ ГАРГА
Zero Mockup Templates.|Мокап загвар хэрэггүй.
16:9 Keynote · 9:16 Reels · MIT Open Source|16:9 Танилцуулга · 9:16 Богино бичлэг · MIT нээлттэй эх""")
_display("kinetic-stomp-drums", """STOP|ЗОГС
SCROLLING.|ГҮЙЛГЭХЭЭ.
DON'T BLINK · 100% DETERMINISTIC CODE|АНИВЧИХГҮЙ · 100% ТОГТМОЛ КОД
WRITE|БИЧ
ONE PROMPT.|НЭГ ЗААВАР.
KICK|ИХ БӨМБӨР
SNARE|БАГА БӨМБӨР
HI-HAT|ХОС ЦАН
RENDER|РЕНДЕРЛЭ
60 FPS.|60 КАДР/СЕК.
OWN YOUR|ӨӨРИЙН
STUDIO.|СТУДИТЭЙ БОЛ.
16:9 + 9:16 · MIT OPEN SOURCE · $0 API|16:9 + 9:16 · MIT НЭЭЛТТЭЙ ЭХ · $0 API
API-ийн|API-ийн""")
_display("lemmino-noir-dossier", """7 August 1888|1888 оны 8-р сарын 7
MARTHA TABRAM|МАРТА ТАБРАМ
George Yard Buildings|Жорж Ярдын байр
Whitechapel, London|Уайтчапел, Лондон
First-floor landing|Нэг давхрын шатны талбай
WHITECHAPEL|УАЙТЧАПЕЛ
GEORGE YARD|ЖОРЖ ЯРД
Alfred Crow|Альфред Кроу
John Reeves|Жон Рийвз
“He did not then know|“Тэр тухайн үед
whether the person was|тэр хүнийг амьд уу,
alive or dead.”|нас барсан уу гэдгийг мэдээгүй.”
The Times, 10 August 1888|Таймс, 1888 оны 8-р сарын 10""")
_display("local-vs-cloud-stack", """0ms · Private|0 мс · Хувийн
Two routes|Хоёр зам
A prompt can travel or stay on the desk.|Заавар алсаар явах эсвэл төхөөрөмжид үлдэнэ.
Off the desk|Төхөөрөмжөөс гадагш
A remote request needs a network round trip.|Алсын хүсэлтэд сүлжээний хоёр талт зам хэрэгтэй.
In transit|Дамжиж буй
The prompt passes beyond the device.|Заавар төхөөрөмжөөс гадагш явна.
Local inference adds no network round trip.|Дотоод тооцоололд сүлжээний тойрог байхгүй.""")
_display("machine-cutaway-3d", """Inside a|Дотор бүтэц:
Bulldozer|Бульдозер
Lift cylinder|Өргөх цилиндр
Blade|Түрэгч
Piston rod|Поршений иш
Barrel|Цилиндрийн их бие
Piston|Поршень
Retract|Татах
Oil in|Тосны оролт
Oil out|Тосны гаралт
Rod pulls in|Иш дотогш татагдана
Extend|Сунгах
Rod pushes out|Иш гадагш түлхэгдэнэ""")
_display("macmave-3d-mystery", """02:17 AM|02:17""")
_display("magnates-corkboard", """DEPOSIT JOURNAL|ХАДГАЛАМЖИЙН ЖУРНАЛ
MAIL REGISTER|ШУУДАНГИЙН БҮРТГЭЛ
SHAREHOLDERS|ХУВЬЦАА ЭЗЭМШИГЧИД
BANK LEDGER|БАНКНЫ ДЭВТЭР
PAYMENT LOG|ТӨЛБӨРИЙН БҮРТГЭЛ
BOX 409|ХАЙРЦАГ 409
ORIN LTD|ОРИН ХХК
FILE 02|ФАЙЛ 02
QUAY INC|КУЭЙ КОМПАНИ
ATLAS HOLDINGS|АТЛАС ХОЛДИНГ
ATLAS   /   FINANCIAL STATEMENTS|АТЛАС / САНХҮҮГИЙН ТАЙЛАН
EX. 02|БАРИМТ 02
Independent Audit|Хөндлөнгийн аудит
Cash on deposit|Хадгаламж дахь мөнгө
Accounts receivable|Авлага
Total assets|Нийт хөрөнгө
SIGNATURE OF AUDITOR|АУДИТОРЫН ГАРЫН ҮСЭГ
WIRE TRANSFER|МӨНГӨН ШИЛЖҮҮЛЭГ
ORIGINATOR|ИЛГЭЭГЧ
BENEFICIARY|ХҮЛЭЭН АВАГЧ
ACCOUNT|ДАНС
VALUE TIME|ТООЦООНЫ ЦАГ
00:00:17  UTC|00:00:17 UTC
USD|USD
The Financial Record|Санхүүгийн мэдээ
MORNING EDITION|ӨГЛӨӨНИЙ ДУГААР
BUSINESS    /    MARKETS|БИЗНЕС / ЗАХ ЗЭЭЛ
Atlas goes under|Атлас дампуурлаа
Atlas headquarters before the bankruptcy filing.|Дампуурлын өргөдлийн өмнөх Атласын төв байр.
P.O. BOX 409|ШУУДАНГИЙН ХАЙРЦАГ 409
OWNERSHIP REGISTER|ӨМЧЛӨЛИЙН БҮРТГЭЛ
ATLAS|АТЛАС
LARCH CO|ЛАРЧ КОМПАНИ
CLEARING BANK|ТООЦООНЫ БАНК
BANK COPY|БАНКНЫ ХУУЛБАР
ATLAS HQ|АТЛАСЫН ТӨВ
MIDNIGHT LEDGER|ШӨНИЙН ДЭВТЭР
Offshore Shell|Оффшор халхавч компани
REPORTED CASH|ТАЙЛАГНАСАН МӨНГӨ
Phantom Audit|Хуурамч аудит
UNVERIFIED CASH|БАТАЛГААГҮЙ МӨНГӨ
Midnight Wire|Шөнийн шилжүүлэг
AMOUNT WIRED|ШИЛЖҮҮЛСЭН ДҮН
POSTED|БҮРТГЭВ
Collapse|Нуралт
CASH LEFT|ҮЛДСЭН МӨНГӨ""")
_display("military-toe-cards", """A THIRD|ГУРАВ ДАХЬ
12 MEDICS|12 ЭМНЭЛГИЙН АЖИЛТАН
4 MEDICS|4 ЭМНЭЛГИЙН АЖИЛТАН
1 TRUCK|1 МАШИН
2 TRUCKS|2 МАШИН
3 TRUCKS|3 МАШИН""")
_display("nautical-diagram-cutaway", """WHY|ЯАГААД
THREE|ГУРВАН
HULLS?|ИХ БИЕТЭЙ ВЭ?
TRIMARAN|ТРИМАРАН
Main hull|Үндсэн их бие
Side floats|Хажуугийн хөвүүр
MAIN HULL|ҮНДСЭН ИХ БИЕ
Waterline|Усны шугам
Cut here|Энд огтлох
Engine room|Хөдөлгүүрийн өрөө
AS IT LEANS|ХАЗАЙХАД
Weight|Жин
Buoyancy|Хөвөх хүч
High side|Өндөр тал
SAME FORCE|ИЖИЛ ХҮЧ
Short lever arm|Богино мөр
Longer lever arm|Урт мөр
SLIM HULL|НАРИЙН ИХ БИЕ
WIDE STANCE|ӨРГӨН СУУРЬ
Starboard float|Баруун хөвүүр
Port float|Зүүн хөвүүр
Cross section|Хөндлөн огтлол
Deeper float|Гүн хөвүүр""")
_display("naval-convoy-chart", """5 ESCORTS|5 ДАГАЛДАГЧ
17 AUG 1944|1944 ОНЫ 8-Р САРЫН 17
2 ESCORTS|2 ДАГАЛДАГЧ
18 AUG 1944|1944 ОНЫ 8-Р САРЫН 18
17,537 GRT|17,537 БҮРТГЭЛИЙН ТОНН""")
_display("old-vs-new-workflow", """Two routes|Хоёр зам
One edit to deliver|Нэг засварыг хүргэх
6 Hours|6 цаг
The manual workflow|Гар ажиллагаатай урсгал
4 Minutes|4 минут
The direct workflow|Шууд ажлын урсгал
5 h 56 min|5 цаг 56 минут
Time saved per edit|Засвар бүрийн хэмнэсэн хугацаа""")
_display("ops-room-track", """5 NM|5 далайн миль""")
_display("organ-physiology-anim", """Red blood cell|Цусны улаан эс
Transports oxygen|Хүчилтөрөгч зөөвөрлөнө
from the lungs|уушгиас
to body tissues.|биеийн эдэд.
Contents of Blood|Цусны бүрэлдэхүүн
55% Plasma|55% сийвэн
45% Red Blood Cells|45% улаан эс
<1% White Blood Cells|<1% цагаан эс
and Platelets|ба ялтас
Saphenous vein|Арьсан доорх вен
Venous valve|Венийн хавхлага
Opens as blood flows|Цус урсахад нээгдэнэ
toward the heart.|зүрхний зүг.
Closes to prevent|Сэргийлж хаагдана
backflow.|буцах урсгалаас.
Carries oxygen from the lungs|Уушгиас хүчилтөрөгчийг
to the body’s tissues.|биеийн эдэд хүргэнэ.
Opens for blood|Цусанд нээгдэнэ
flowing toward|урсах үед
the heart.|зүрхний зүг.""")
_display("pharma-moa-whiteboard", """Stomach acid|Ходоодны хүчил
HOW DOES|ХЭРХЭН
Famotidine|Фамотидин
(H2 blocker)|(H2 хориглогч)
WORK?|ҮЙЛЧИЛДЭГ ВЭ?
+ Pharmacology|+ Эм судлал
Histamine|Гистамин
stimulates acid release|хүчил ялгаралтыг өдөөдөг
Gastric acid|Ходоодны хүчил
Parietal cell|Париетал эс
ECL cell|ECL эс
H2 receptor|H2 рецептор
cAMP|cAMP
Proton pump|Протоны шахуурга
blocks H2 receptors|H2 рецепторыг хориглоно
Less acid|Бага хүчил
reduces acid release|хүчил ялгаралтыг бууруулна
Parietal|Париетал
cell|эс""")
_display("pricing-tier-magnet", """Starter|Эхлэл
Pro ★|Мэргэжлийн ★
Decoy|Харьцуулах хувилбар
Three offers|Гурван санал
The architecture of a choice|Сонголтын бүтэц
The decoy|Харьцуулах хувилбар
A point of comparison|Харьцуулах цэг
Center of pull|Татах төв
The Pro tier|Мэргэжлийн багц
Pro wins|Мэргэжлийн багц ялна
Where the choices collect|Сонголт төвлөрөх газар""")
_display("product-hunt-teaser", """Launch day|Нээлтийн өдөр
The first votes click into place.|Эхний саналууд байрандаа орно.
The climb|Өсөлт
Brass ballots strike the plinth.|Гуулин санал сууринд бууна.
Carry the one|Нэгийг шилжүүлэх
The counter rolls through one hundred.|Тоолуур зууг давна.
First place|Нэгдүгээр байр
Product of the day.|Өдрийн шилдэг бүтээгдэхүүн.""")
_display("prompt-to-profit-loop", """One spark|Нэг оч
A research idea takes shape.|Судалгааны санаа бүрэлдэнэ.
Five editions|Таван хувилбар
One idea, five ways to tell it.|Нэг санаа, таван илэрхийлэл.
The return|Буцах холбоо
Reader questions feed the next draft.|Уншигчдын асуулт дараагийн нооргийг тэтгэнэ.
Momentum|Эрч
The next turn starts with material in hand.|Дараагийн алхам бэлэн материалаас эхэлнэ.""")
_display("quantum-fluid-shader", """Loose grains|Сул мөхлөг
A circular Chladni plate|Дугуй Хладни хавтан
First contact|Эхний хүрэлт
The driver sends a tone|Үүсгүүр авиа илгээнэ
Quiet rings|Нам гүм цагираг
A radial standing wave|Радиаль зогсонги долгион
After the tone|Авиа дууссаны дараа
The pattern stays|Хээ үлдэнэ""")
_display("quiz-countdown-hook", """Find the gold|Алтыг ол
Three sealed cubes|Гурван битүү шоо
One clue|Нэг сэжүүр
Count the neighbours|Хөршүүдийг тоол
Five beats|Таван хэмнэл
Make your choice|Сонголтоо хий
Cube B|Б шоо
The middle position|Дунд байрлал""")
_display("quote-highlighter-reel", """The Margin|Хуудасны зах
Remembers|Санана
A FIELD JOURNAL|ТЭМДЭГЛЭЛИЙН ДЭВТЭР
The Margin Remembers|Хуудасны зах санана
for the person|чиний болж буй
you are becoming.|тэр хүний төлөө.
Mara Vale|Мара Вэйл
Fictional journal author|Зохиомол тэмдэглэлийн зохиогч
Pass it on|Цааш хуваалц""")
_display("receipt-expose-scroll", """RUNNING TOTAL   $400|НИЙТ $400
RUNNING TOTAL   $448|НИЙТ $448
RUNNING TOTAL   $568|НИЙТ $568
RUNNING TOTAL   $908|НИЙТ $908
$400 STAY + $508 FEES|$400 БУУДАЛ + $508 ХУРААМЖ""")
_display("saas-spatial-tour", """In register|Зэрэгцсэн
Three sheets on one optical axis.|Нэг оптик тэнхлэг дээр гурван хуудас.
Pull apart|Салгах
A view between the layers.|Давхаргын хоорондох харагдац.
The core|Цөм
A prism of cobalt glass.|Кобальт шилэн призм.
Realign|Дахин тэгшлэх
Three apertures. One sightline.|Гурван нүх. Нэг харааны шугам.""")
_display("side-hustle-scoreboard", """The load test|Ачааллын туршилт
Five businesses face the same sales target.|Таван бизнес ижил борлуулалтын зорилготой.
Under load|Ачаалалтай үед
Every sale carries a time cost.|Борлуулалт бүр хугацаа шаарддаг.
Room to scale|Өргөжүүлэх боломж
Some models need more work with every order.|Зарим загварт захиалга бүр нэмэлт ажилтай.
No. 1|№ 1
Digital templates lead this example.|Энэ жишээнд дижитал загвар тэргүүлэв.""")
_display("siege-fortress-diagram", """21 YEARS|21 ЖИЛ
7 BASTIONS|7 БЭХЛЭЛТ""")
_display("social-thread-viral", """First fold|Эхний нугалаа
First repost|Эхний дахин түгээлт
Cascade|Давалгаалсан түгээлт
36 in flight|36 дамжиж буй""")
_display("spatial-command-k", """Command K|Command K
Two keys share a contact.|Хоёр товч нэг контакттай.
Contact|Контакт
The last millimetre closes the switch.|Сүүлийн миллиметрт хэлхээ холбогдоно.
Fan out|Салаалах
Five paths leave the switch.|Таван зам унтраалтаас сална.
Release|Суллах
The springs return to rest.|Пүршнүүд амарсан байрлалдаа орно.""")
_display("speculative-ship-systems", """WHAT IS IT?|ЭНЭ ЮУ ВЭ?
Q-CORE|Q ЦӨМ
COIL A|A ОРООМОГ
COIL B|B ОРООМОГ
A  /  IDLE|A / ИДЭВХГҮЙ
B  /  FIRING|B / ИДЭВХТЭЙ
A  /  FIRING|A / ИДЭВХТЭЙ
B  /  IDLE|B / ИДЭВХГҮЙ
THRUST|ТАТАХ ХҮЧ
CRUISE|ХЭВИЙН ГОРИМ
BOOST|ӨСГӨЛТ
BURN TIME|АЖИЛЛАХ ХУГАЦАА""")
_display("split-timeline-heist", """NEVER SEEN|ДАХИН
AGAIN|ХАРАГДААГҮЙ
10 SECONDS|10 СЕКУНД
EARLIER|ӨМНӨ""")
_display("structural-load-sketch", """Backfill|Буцаан дүүргэлт
Stem|Босоо хана
Toe|Урд ул
Heel|Арын ул
Dry backfill|Хуурай дүүргэлт
Resultant|Нийлбэр хүч
Net thrust|Цэвэр түлхэлт
Depth z|Гүн z
p = kz|p = kz
Shear|Хяргах хүч
V = kz²/2|V = kz²/2
Moment|Момент
M = kz³/6|M = kz³/6
Rebar|Арматур
Sliding|Гулсалт
Friction|Үрэлт
Thrust|Түлхэлт
Pivot|Тулгуур тэнхлэг
Heel lift|Арын ул өргөгдөх
Weight|Жин""")
_display("token-senate-diagram", """The|Үр тарианы
Grain|тухай
Vote|САНАЛ
Granary|Тарианы агуулах
Harbor|Боомт
14 May, Year XII|XII оны 5-р сарын 14
For|Дэмжсэн
Against|Эсэргүүцсэн
Varro|Варро
The Senate|Сенат
For  12|Дэмжсэн 12
Against  12|Эсэргүүцсэн 12
For  13|Дэмжсэн 13""")
_display("viral-retention-hook", """The three-second cliff.|Гурван секундийн босго.
The drop|Уналт
A pause with no reason to stay.|Үлдэх шалтгаангүй завсарлага.
The hook|Анхаарал татах хэсэг
Give the viewer a question.|Үзэгчид асуулт өг.
The payoff|Үр дүн
Carry the promise across.|Амласан зүйлээ хүргэ.""")
_display("wealth-scale-skyscraper", """25 FLOORS|25 ДАВХАР
$1 BILLION|$1 ТЭРБУМ
HOW MANY CUBES?|ХЭДЭН ШОО ВЭ?
$1 MILLION|$1 САЯ
1 CUBE|1 ШОО
$10 MILLION|$10 САЯ
10 CUBES|10 ШОО
$100 MILLION|$100 САЯ
100 CUBES|100 ШОО
40 CUBES PER FLOOR|ДАВХАР БҮРТ 40 ШОО
1,000 CUBES|1,000 ШОО""")

# Actual chapter metadata may carry only a title, not spoken narration.
# This one source includes timed, substantive on-screen chapter lines; keep
# the text and author timing as display cues, without inventing a spoken source.
CHAPTER_DISPLAY_CUES = {
    "billion-dark-cinema": (
        (0,4.8,"The Silent Wealth Curve","Хөрөнгө өсөх нам гүм муруй"),
        (4.8,9.6,"Set aside a single dollar.","Нэг доллар хадгал."),
        (9.6,14.4,"Imagine that dollar doubles.","Тэр доллар хоёр дахин өссөн гэж төсөөлье."),
        (14.4,19.2,"Now both dollars can earn.","Одоо хоёр доллар хоёулаа өсөж чадна."),
        (19.2,24,"Four doublings turn $1 into $16.","Дөрвөн удаа хоёр дахин өсөхөд $1 нь $16 болно."),
    )
}
_display("macro-cycle-clock", """HOW THE CREDIT|ЗЭЭЛИЙН
CYCLE WORKS|МӨЧЛӨГ ХЭРХЭН АЖИЛЛАДАГ ВЭ?
In 24 Seconds|24 секундэд
A Clockwork Model|Цагны механизмын загвар
SPENDING|ЗАРЦУУЛАЛТ
INFLATION|ИНФЛЯЦ
ASSETS|ХӨРӨНГӨ
HOW THE|ХЭРХЭН
CREDIT CYCLE|ЗЭЭЛИЙН МӨЧЛӨГ
WORKS|АЖИЛЛАДАГ ВЭ?""")
_display("billion-dark-cinema", """QUIET DISCIPLINE|НАМ ГҮМ САХИЛГА БАТ
START SMALL|БАГААС ЭХЭЛ
GIVE IT TIME|ХУГАЦАА ӨГ
REINVEST THE GAIN|АШГАА ДАХИН ХӨРӨНГӨ ОРУУЛ
THE SILENT CURVE|НАМ ГҮМ МУРУЙ""")
_display("evolution-agent-blobs", """Why would anyone share?|Яагаад хуваалцах вэ?
One hawk takes both.|Нэг харцага хоёуланг авна.
Two hawks lose energy.|Хоёр харцага энерги алдана.
Two doves split the food.|Хоёр тагтаа хоолоо хуваана.
More energy, more offspring.|Илүү их энерги, олон үр төл.
Doves take the lead.|Тагтаа давуу болно.
Hawks can still steal.|Харцагууд мөн булааж чадна.
Two in three are doves.|Гуравны хоёр нь тагтаа.""")
