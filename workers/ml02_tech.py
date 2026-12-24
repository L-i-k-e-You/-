"""Fixed ML02 V2 mapping, V3 original probe and V3 CPU pack; no server or generic CLI."""
import ctypes, hashlib, json, msvcrt, os, re, shutil, stat, subprocess, sys, threading, time, zipfile
from ctypes import wintypes as W
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/"reports/ML02/D2/公开元数据.json"
M=ROOT/"models/merge-base/Qwen4-35B-A3B-NVFP4"
OUT=ROOT/"models/quantized/ML02-V3-N0-20261223"
PKG=OUT/"N0.basalt"
SCOPE="ML02:V3:RadixArk:N0:cpu"
BIND="934bed6b1e7816d303869e82d67fb3f969aba80d2edfabc43633763a7509ffe0"
def known_folder(csidl):
    # ML01 intentionally launches the supervised child without USERPROFILE, PATH or credentials.
    # Resolve the current user’s real Windows folder using the process token, not a guessed home.
    out=ctypes.create_unicode_buffer(32768)
    if ctypes.WinDLL(str(Path(os.environ["SystemRoot"])/"System32/shell32.dll")).SHGetFolderPathW(None,csidl,None,0,out)!=0:
        raise RuntimeError("Windows known folder unavailable")
    return Path(out.value)
LOCAL=known_folder(0x1c)/"VictoriaML02"
PIN=LOCAL/"ML02-pinned-v11"
SOURCE=PIN/"basalt-src-b64b811f"
ZIP=PIN/"basalt-b64b811f750f4ad9aba65f0fd48725cdb9dc789b.zip"
PY=LOCAL/"venv/Scripts/python.exe"
REPORT=ROOT/"reports/ML02/D3"
O_ONCE="018fd483de95cfce45908942738baefef597450b0902af74ce8261f64212c5f6"
HC_POLICY="efa047785c374c1fd6de5bf7c4e350144084d36ce25a524b04f649ac10eefb65"
ONE_POLICY="81d314ec135c802749d193ad8964b52df383c2664b7687c7aec1adac0a532aa4"
QUIET_POLICY="7c87ab31732136bc6652cb4e5387ff2d28a9d00e3d0238490fcc452db997505d"
TRAIN_POLICY="c6ed8502921a130eb9860c919c633a8b808c513928564177e1911bbcfdb862d3"
TRAIN_RELEASE="5d66080a77c75687ece1a2277126bd507ca4f836c8496eec8e8a31e873f61df3"
TRAIN_BATCH="9ebca8f353745a94a583c9813f907f1cdf8fa3274a97d946cbb458b69941eb41"
TRAIN_COMPILER="f43fdb94767d46c775abe8bb58ba95ea96a5f5bab3fab71ce34e673b45971006"
V5_DEFER="75804e3199401b3da6120dd7a981f938f819e070965677dbee40227aea5b599d"
TRAIN_CP="18d04a2e6e4b8c7f88a10908149636779cc65589a4b8242eb4bff71f1570e239"
TRAIN_EDGE="d883a7f162e60bcdbb571bbf3001d8e0a6959cb3cc2fc32ef5596a618b7fb37a"
G_POLICY="ca927168d4fe141e8a58a44a35ef663fd844935794e48d8700a445bfd842018f"
G_WARM="a40e48235dab242aad8773e8108dab61739928e5901d02e5438fe2b78c4029ad"
G_GRAPH="5dea48aa770ccd8286f12fabc5333fdc1bff6faaedac3b7600eaed42a7ded368"
G_EAGER="0a44ae4e17dc7cfcb52e574400e904058e94a029b2cd914f2efd57899a24478c"
G_PANEL="a1285ca0e251d4e9ab73abc0fa0ea15df01816f3314b19880351103fe39a83ba"
G_CPU="023432e91f5268ae3a3d34589283ff6b235a9c28b9d3bea52eac8bc4ca3b0ec0"
G_CPU_PANEL="b9496a58b1ebc5ce22bb1720574e5d84dea2cca67c1e02b7258ddeebdc8d494c"
G_CPU_192="34067c876364fa45e3c7550eeed9121894257c16d368b79a60677d54e5ff0ce6"
G_PROB="21f343d855e1bbd72f3267c1a96094731eb28d47211bdd30df2e63a62438d8ac"
SECOND="a6497b51662ec09f0dd2ce25385064b636dc8cefeafc2ecb136f979e4505ca57"
PRE_EVAL="82857c0c3343fd5cba5a2d6876a3476c45637a5e840033a8b4f78e1ffafd6afb"
TRAIN_READ="33a081c334491f49dca5ba06bc59f4176fcec243e5024f24a618b81fcd0d82ad"
SUPER_BASE="103465d5e06412177b3543e348863ec790588bed3292062f237ccea5e66da296"
BRIEF="044a7cbd24becf866f6f1d4ed3f3504059699f7a3de28206c00908642f0ac883"
TASK_PANEL="3101e8a6ab92cb0ca9a85ea876fa48fc06d0391a61f00ef43124c42db059210f"
MAP_PANEL="7da6f1dff5cd02e881e6095b7b19505f69c954d353deb54ebb1ad4cc2ddcd7cf"
UNIT_PANEL="cb49ba778375601239f94a9355a68a08bbad07f13a6b5ef1cdf87d7aca222183"
EXPLORATORY="71a47fc0ad8234c61af24c4931f4cc5e78e6220eeca5c5227139b01ae92e97e4"
REFORM_RESUME="046f93e3d49ae20f74f9dd7ce976197863d307a7feff26bb0e72046125db5642"
REFORM_PANEL="4abc3c8690c2409b853209ce7c2907775d91f35cc4201707efe2cfd6c91f3d83"
ALIGN_RULE="8b960027f19c11f8f54a1f39e8d884a1b3eb4970fa24912c3b88e4b062f0b7a5"
ALIGNED_LOW="38d199f97f1186c3f40c71faef1a9eff18ec282af53ac6c5bcc4d39944e6edf5"
ALIGNED_CPU_LOW="1f35523d66e5b8e4ed86f5a2126819b90b4d7c90eb9ed7c869520e5013f0cccd"
MICRO="4ca84ad736f5c83c5dc5f061138ff0d2845f63b0937e425fad7a4fa66a45055c"
MICRO_BARE="dd391bb53067e5bd8c74c854fdeb63554eb53e5e1ed6de9b5192931ef9b25cac"
BOOK_SPEC="c242617d274f1780695fa64d39eb194a43e92e5d2fa28286644ef2f47b3f2072"
BOOK_SEEN="eae4b7779b3d497953b9767fd94aaad069253664ee8136090445ea63d4f9ea18"
BOOK_SEEN_FILE="同四册原练习格式_G0与G1一次教师强制及自然回答.json"
BOOK_G1="6913d71f1c74351a2bd29945ebcc32a7d2132caf67f7e4df839130574cc5c8c3"
BOOK_G1_FILE="一次16步适配器四册闭卷诊断绑定.json"
BOOK_TRAIN="db3293a9c4e77eb9509fc6f78f2b37ecaac488d2a8b62640b9e886493b736e9b"
BOOK_TRAIN_FILE="一次16步等权试训与公开对照预登记.json"
BOOK_SECOND="3489266efbead22e2aadc473928fb5e2b18c667a7fb3b3561e05e55ae7fa034b"
BOOK_SECOND_FILE="原64条第二轮原生续训_一次冻结.json"
BOOK_SECOND_EVAL="d566e0a8dd3e4a2bc4169ec30e4d6c5d69220e1688adb5897d883e40740a8f62"
BOOK_SECOND_EVAL_FILE="第二轮前冻结G1G2已见闭卷与竞争来源.json"
BOOK_COMPARE="77130b224ac329d431a5ee1ead96e4853bb26f992c3ce44d19fffc8f3f8d6e55"
BOOK_COMPARE_FILE="G2实存后原冻结双臂一次对照绑定.json"
BOOK_COMPARE_LIMIT=22215
GDN_PROBE="d3f11037edefbbb5dde021276b96ea67c74886cdb1ebb601db72e82be0b37f5f"
GDN_PROBE_FILE="130位原生落位_一次GDN只证装配冻结.json"
GDN_MAP_FILE="官方130位候选_新增90位头坐标静态证据.json"
GDN_PROBE_LIMIT=21920
GDN_TRAIN="1c78da350112faad365915e570203ea3561090d6e62a9cfbd42acc8dfb7e6e0f"
GDN_TRAIN_FILE="130位同64首轮等权试训_一次冻结.json"
GDN_TRAIN_LIMIT=22639
GDN_LR_TRAIN="22b0334b2fec5fcb60ed64c31fb5315280e729430d767098088a6f5a52ee2b82"
GDN_LR_TRAIN_FILE="130位同64学习率四倍_一次单变量冻结.json"
GDN_LR_TRAIN_LIMIT=23673
GDN_COURSE="63e7332cb51ab086fa6d5935af8cc00adba258fd90380783023bd5ba772763fc"
GDN_COURSE_FILE="130位先来源自然对照_16步一次冻结.json"
GDN_COURSE_LIMIT=25094
GDN_FIT="b870979e0c55f5850066a56c90f358e856871a9c768010c41ebbf616ff2550a9"
GDN_FIT_FILE="130位首组四册刻意拟合_16步一次冻结.json"
GDN_FIT_LIMIT=26931
GDN_FIT_EVAL="ca818415ca7de15092e4d2dc852aca952eb3461a5a37422751a6688fdd8dc316"
GDN_FIT_EVAL_FILE="130位四册刻意拟合原四条CPU首答_一次冻结.json"
GDN_FIT_EVAL_LIMIT=27206
GDN_FIT_NATIVE="1af383e7b33477682f8ede58e8fec8a4b1faf65598f56043b537fa61af7c409b"
GDN_FIT_NATIVE_FILE="130位刻意拟合原四条保存后原生逐词诊断_一次冻结.json"
GDN_FIT_NATIVE_LIMIT=27911
GDN_FIT_CPU="d0e3783bf9ad2197b4a99f69488ab51f7d130f242c3d9800d068cddaaa4ff3d9"
GDN_FIT_CPU_FILE="130位刻意拟合原四条保存后CPU逐词诊断_一次冻结.json"
GDN_FIT_CPU_LIMIT=27754
GDN_FIT_FOCUS="c725acca694c7e26f6e0fa5d8eef7dc5a769cd791d92938a09bd7fc8d1f79f2c"
GDN_FIT_FOCUS_FILE="130位首组四册判别位置加权刻意拟合_单次冻结.json"
GDN_FIT_FOCUS_LIMIT=28430
GDN_FIT_FOCUS_EVAL="cbda460fb1ee22cb262359caa141263ac660bf257a7e2ba181a4a0e891e5e4ee"
GDN_FIT_FOCUS_EVAL_FILE="130位判别位置加权首四条CPU同口径原答_一次冻结.json"
GDN_FIT_FOCUS_EVAL_LIMIT=28691
GDN_FIT_FOCUS_EVAL2="b298f0c92d9210669639cf042e263a667ad24d6adfcc97170dcfb0542a9333ad"
GDN_FIT_FOCUS_EVAL2_FILE="130位判别位置加权首四条CPU独立再验_保留原拒绝_一次冻结.json"
GDN_FIT_FOCUS_EVAL2_LIMIT=28750
GDN_FIT_FOCUS_EVAL3="6029008a03c1568bd89d35e4d59b49033238a9e868e5b2e5516087a7edcc1a88"
GDN_FIT_FOCUS_EVAL3_FILE="130位判别加权CPU独立一次_保留断连账本_冻结.json"
GDN_FIT_FOCUS_EVAL3_LIMIT=29177
GDN_FIT_MEMFT="a3ca08d91ab7886263af6dc0b8145f325fa6ab14b7bf46a41d53316a118fda2c"
GDN_FIT_MEMFT_FILE="130位首四条MemFT_OT动态阈值单变量_一次冻结.json"
GDN_FIT_MEMFT_LIMIT=29876
GDN_FIT_MEMFT_EVAL="c22145a6ec95425f0b6ab94af70ee5b919559f4c04445d2425d6a7bf494bd91e"
GDN_FIT_MEMFT_EVAL_FILE="130位MemFT_OT同原四条CPU自由答_一次冻结.json"
GDN_FIT_MEMFT_EVAL_LIMIT=30186
GDN_FIT_PUBLIC="767dfba59143a22bfd32bdadc0a31ad113f3c97d2a15f5487743086d81808eed"
GDN_FIT_PUBLIC_FILE="两种损失原公开新问三臂小对照_一次冻结.json"
GDN_FIT_PUBLIC_LIMIT=30282
GDN_COURSE_MEMFT="f5b46e10fe57fd9b5fbec5d0c7a4dfcc6cfb1d13733c9129c18f8ce9adf8875c"
GDN_COURSE_MEMFT_FILE="130位完整原64课程MemFT_OT两轮_一次冻结.json"
GDN_COURSE_MEMFT_LIMIT=31019
GDN_COURSE_MEMFT_EVAL="999a19d5fc8fb3c36286740f597d1acd4d6df99123e5a09b1cbf23bbdf979919"
GDN_COURSE_MEMFT_EVAL_FILE="完整课程等权与MemFT两检查点原公开八问_一次冻结.json"
GDN_COURSE_MEMFT_EVAL_LIMIT=31684
GDN_COURSE_MEMFT_EVAL2="9a72df2337c70ce3e81d715164f1188ae6d56ef0d9592d7540f5c23106b6070b"
GDN_COURSE_MEMFT_EVAL2_FILE="完整课程四臂原八问_保留检查点拒绝独立一次冻结.json"
GDN_COURSE_MEMFT_EVAL2_LIMIT=31718
GDN_EXPLICIT_COURSE="eaa47ac07268f86ad830dbb4497a2cc69e17494eb7471728c46488b7b4565e69"
GDN_EXPLICIT_COURSE_FILE="130位原64输入显式事实SFT两轮_一次冻结.json"
GDN_EXPLICIT_COURSE_LIMIT=32582
GDN_BID="6a2d4e4e9ee0ca13390a43c89ce9f764bcdaafbc0456b2e84e0589436668c80c"
GDN_BID_LIMIT=34130
GDN_BID_RECEIPT="bee312db73dae0bc217b656b136dd56bfcd7707877c49f5e6f367667dc83309a"
GDN_BID_ADAPTER="2bb9c324a3a4ed31d1d6f2140490dd5b80041b7b8204aa14ed75502041357704"
GDN_BID_EVAL="dbdadd1180fbfbf6dff67f17987d0c8f799710cd7efc5f54e2512520236ec5a9"
GDN_BID_EVAL_FILE="独立15题两臂_单次评估绑定.json"
GDN_BID_EVAL_LIMIT=34490
SHARED14="21b07d67f45f5bcaa48388b8b948c0b5e4b893c1b0ab2ba0481710a2372672e6"
SHARED14_FILE="共享专家L14三位置_一次装配预检冻结.json"
SHARED14_LIMIT=34749
SHARED139="9b40b5c7d3c692ec02907bbc4fa3af99bb3e17993db34a6125ed45d9ff550c10"
SHARED139_FILE="共享专家139位同双向课程16步_单次冻结.json"
SHARED139_LIMIT=35455
SHARED139_RECEIPT="dfff3279ce53d2fed1a29a2a2a91437aaf0290506230ec0a1b9c1ee23b016c99"
SHARED139_ADAPTER="58a4a5601b9f074392f0b22ba77c72f242cec6b2938d75f404699157f06c9903"
SHARED139_EVAL="0f69973d31d480bfa74ae4c68a7082f45a292734916c370651c2dfa258faf10c"
SHARED139_EVAL_FILE="独立15题139位唯一新臂_单次评估绑定.json"
SHARED139_EVAL_LIMIT=35855
SEEN139_DIAG="4eedb4ee6b95798d91f08897bdf6aff393f09468eed5954315498a78129d2ce0"
SEEN139_DIAG_FILE="三臂教材四首自然叙述_因果诊断单次绑定.json"
SEEN139_DIAG_LIMIT=35968
CONTRAST_DIR=ROOT/"reports/ML02/D4/练习簿来源_新合成知识公开候选/139位双事件对照复习密集课程"
SINGLE_FACT_DIR=ROOT/"reports/ML02/D4/练习簿来源_新合成知识公开候选/139位单事实闭卷最小诊断课程"
SINGLE_FACT_DATA="a6f471d013727172c8a8ac82b2d10963ab404f4c43d667f12fe7078a654cc061"
SINGLE_FACT_STATIC="4162c906635c5c121352618132c7b17439159e08d58cf4bcc12cfa254fba5126"
SINGLE_FACT_FACTS="a305e599fc7b3366f81daa30e843ccd4b3312b7916ce215f0ee6b2de027c82db"
SINGLE_FACT_G0="36ec039c6c761590a2e5b34a93ba6418be92e0edae32e891fe17ab005b6a5cc2"
SINGLE_FACT_TRAIN="477d310784c6dfb9b751527717224f066481ae3eae8e73355e1e662c8f94821b"
SINGLE_FACT_G1="ab4bd01e44160bfb7bde07e55f4b44119cf26cf3ea6c3c1299afc77712a00ce0"
SINGLE_FACT_FIXED80="cf1205d1eb0746ef82eba659171f240f4a96e6d0a9c1f7dc828cfab6dc44131b"
SINGLE_FACT_NEW_G0="d6800a505292d6d306c4716c7c664ac684ded0ab17af8657c6516205e418dfbd"
SINGLE_FACT_G80="b27839776a325f42a6f493173070cc3d71006bcac2b5bc7cb4577a0aea76ea66"
SINGLE_FACT_BASE_PROOF="d32a9b6215825f94988e92e3963337aeca85e9a5bc1cba0298e8436f81cdf3ef"
SINGLE_FACT_RESUME_PINS={"bookfactepoch2":"8b2abaff1436eec3447cf97a66c87ae2dff3db2320f0603e105635a8ac02f46a",
                        "bookfactepoch3":"4b4a41eb542082e520785892b1a44d959c34c4078d225fdbe9a18677c12fc347",
                        "bookfactepoch4":"cabcf3c4821f61d6ccff13a751937ea8075053a9d00db7794488947d9e893034",
                        "bookfactepoch5":"202b84d59399548f0de481cc46cd1993e64f79ce7214c230f8aa7b751b08d7c7","bookfactbalance96":"1efbfc47c5084165836453843036aabc1300421de048cb8c1f211595a9bdfd5e","bookfactbalance96rest":"1df6ac935b3511870c2578915c52f98c42fbaa738e90851ebb57865764458690"}
SINGLE_FACT_RESUME_EXPECTED={"bookfactepoch2":(16,32,"bookfact139train"),"bookfactepoch3":(32,48,"bookfactepoch2"),"bookfactepoch4":(48,64,"bookfactepoch3"),"bookfactepoch5":(64,80,"bookfactepoch4"),"bookfactbalance96":(80,96,"bookfactepoch5"),"bookfactbalance96rest":(84,96,"bookfactbalance96")}
SINGLE_FACT_RESUME_ROLES=tuple(SINGLE_FACT_RESUME_EXPECTED)
SINGLE_FACT_CAUSAL_PINS={"bookfactg80causal":"55c01c2205539d6c0f217be7c0df13aabc2036266217754fb699ea437ad23201","bookfactg80native":"98bca21122f54d5f43ea1d0eb2c0c5d89668f9364b52c51c5b68694924995e99","bookfactbalanceg96causal":"d27f85fb90760644b53e16cd53de9b8346e9a7bf14141f8738657a633355e035","bookfactg80pairgrad":"cc0f8d5de493b48f0656215c4e58cb67721cd8c134826417583ed57c8aab244a","bookfactg80pairgraph":"29e875edb72e10a57e8c3d38b20b9f36d3d50bafc4cee37cbbd3262646015cb9"}
SINGLE_FACT_CAUSAL_ROLES=tuple(SINGLE_FACT_CAUSAL_PINS)
SINGLE_FACT_BALANCE_PLAN="f76d9e7eb3add2199e27950d2a073c59db6392730195000228f71ec395e225e6"
SINGLE_FACT_BALANCE_EVAL_PINS={"bookfactbalanceg80":"daa90b331139d7fb60f7fc9e32b5cc4b9950c0f8b1edfe47608875251cac2cca","bookfactbalanceg96":"2eecb8f70d698677a3aa2ed9d426a25da996d925d349032fdd52e542453e4a5a"}
SINGLE_FACT_BALANCE_EVAL_ROLES=tuple(SINGLE_FACT_BALANCE_EVAL_PINS)
SINGLE_FACT_FOLLOWUP_ROLES=("bookfactnewg0",*SINGLE_FACT_RESUME_ROLES,"bookfactg80",*SINGLE_FACT_CAUSAL_ROLES,*SINGLE_FACT_BALANCE_EVAL_ROLES)
SINGLE_FACT_ROLES=("bookfactg0","bookfact139train","bookfactg1",*SINGLE_FACT_FOLLOWUP_ROLES)
SINGLE_FACT_WRITE=dict(bookfactg0=16_000_000,bookfact139train=800_000_000,bookfactg1=100_000_000,bookfactnewg0=16_000_000,bookfactg80=100_000_000,bookfactg80causal=16_000_000,bookfactbalanceg96causal=16_000_000,bookfactg80native=16_000_000,bookfactg80pairgrad=16_000_000,bookfactg80pairgraph=16_000_000,bookfactbalanceg80=16_000_000,bookfactbalanceg96=100_000_000,**{r:800_000_000 for r in SINGLE_FACT_RESUME_ROLES})
SINGLE_FACT_D_FLOOR=95_000_000_000
SINGLE_FACT_NEXT_D_FLOOR=92_000_000_000
CONTRAST_PREP="23b40d6698f642cbf3ad110dc20d179fa500ed424d21ae4078061aa1e45bf3bf"
CONTRAST_PREP_FILE="最多六轮连续恢复_仅准备冻结.json"
CONTRAST_G0="2da2f30256e914aaf504ad1e32c03207d7eac774b96902c03949cb8c420a560a"
CONTRAST_G0_FILE="G0开发八题基线_单次冻结.json"
CONTRAST_G0_LIMIT=36141
CONTRAST_EVAL="21c3d04573e111bd635ecdc4e649640f1c6eb2e3df0089c7e366476710c050d9"
CONTRAST_EVAL_FILE="首16开发八题唯一新臂_单次冻结.json"
CONTRAST_EVAL_LIMIT=37313
CONTRAST_EVAL2="1813854a3ccdb06116fa3b902bf71425af90e9addd61a16dd5d1ef50698db9b4"
CONTRAST_EVAL2_FILE="第二轮32开发八题唯一新臂_单次冻结.json"
CONTRAST_EVAL2_LIMIT=38444
CONTRAST_SECOND_PROOF="7518981dbe365895cbc49f8c0ff3c0ee4a3c10da4dc73aa36ed1639b11e32b34"
CONTRAST_SECOND_PROOF_FILE="第二轮32步原工件独立只读验收_保留SAVE_FAILED.json"
CONTRAST_FIRST_PRIOR="c8a8c3516d2eec45002642fe513746ecd9579dd6d92337076db20d5fa7d73ae2"
CONTRAST_FIRST_PRIOR_FILE="首轮16步独立执行_基线待后置绑定.json"
CONTRAST_FIRST="c1bbdde9ff08ffb279a7b8692444d3b06326f0c300340e5cd571e4a5639d3ed7"
CONTRAST_FIRST_FILE="首轮16步独立执行_原G0基线实收重绑.json"
CONTRAST_FIRST_LIMIT=36855
CONTRAST_SECOND="ef27849ebabfb84d47b523838a0c9a1b29d5ea16aa77002b8ea3342021618073"
CONTRAST_SECOND_FILE="第二轮16至32原生续训_单次冻结.json"
CONTRAST_SECOND_LIMIT=37998
CONTRAST_EVAL2_PROOF="c8d6133940de2675e4c3583a09d7ba36fa76b98acb6e7155cc0d1bf5d177bcef"
CONTRAST_EVAL2_PROOF_FILE="第二轮32开发八题实际原答独立回读_保留UNAVAILABLE.json"
CONTRAST_THIRD="76fb363bcbb591257781442b4a3ce72fc3f8c233fce5bd2db18aa78c08f93010"
CONTRAST_THIRD_FILE="第三轮32至48原生续训_单次冻结.json"
CONTRAST_THIRD_LIMIT=39131
CONTRAST_MID="c13d6620418216b5e60bdcb86b0e539a1f7c6830836f2faded7432fcfac6f6a8"
CONTRAST_MID_FILE="第三轮36至48原生退出后续训_单次冻结.json"
CONTRAST_MID_LIMIT=39960
CONTRAST_LAST="e4913431409ea8fe3e95a5680cefee056d7aa0c384ae529d99e9c2cde0086acf"
CONTRAST_LAST_FILE="第三轮44至48最终16条原生续训_单次冻结.json"
CONTRAST_LAST_LIMIT=40954
CONTRAST_EVAL48="2249115a7db4fcf34b22f8053c9784b13f998549ee9208d63af2601b9bd4a822"
CONTRAST_EVAL48_FILE="第三轮48开发八题唯一新臂_单次冻结.json"
CONTRAST_EVAL48_LIMIT=41243
CONTRAST_FOURTH="85b869d55516078da1ce0f62bdcb91d2806d906b87722dfa04ecef5299c94e35"
CONTRAST_FOURTH_FILE="第四轮48至64原生续训_单次冻结.json"
CONTRAST_FOURTH_LIMIT=41976
CONTRAST_EVAL64="4c5986c1064b71152b05423bd7589960502cc11258180525f39ccba8cfbb9190"
CONTRAST_EVAL64_FILE="第四轮64开发八题唯一新臂_单次冻结.json"
CONTRAST_EVAL64_LIMIT=42429
CONTRAST_FIFTH="8e4a8cd2dbb86e34b43734fe2dd5224be6f400168f2c583839f688bb5366338c"
CONTRAST_FIFTH_FILE="第五轮64至80原生续训_单次冻结.json"
CONTRAST_FIFTH_LIMIT=43127
CONTRAST_EVAL80="952be1751cd07d9597704117bb773441ce8327c85e6a4c210b7b5a7bf43fa6e4"
CONTRAST_EVAL80_FILE="第五轮80开发八题唯一新臂_单次冻结.json"
CONTRAST_EVAL80_LIMIT=43530
CONTRAST_EVAL96="88b293736963fb220ac6ef27132d9ca51edacd1a64e58117d473a939484a1200"
CONTRAST_EVAL96_FILE="第六最终轮96开发八题唯一新臂_单次冻结.json"
CONTRAST_EVAL96_LIMIT=44782
CONTRAST_PAIR="7a17af0989c78353dd324654da19bd4e1162acbdd6d51d687caf8bdf322e689d"
CONTRAST_PAIR_FILE="最终80与96同四教材条件三候选因果诊断_单次冻结.json"
CONTRAST_PAIR_LIMIT=44893
CONTRAST_PAIR_TAIL="5abaf0d2f37fe70789ac1e844e8610bbe0d5a7ef84171ca54369c0cc9794f170"
CONTRAST_PAIR_TAIL_FILE="最终80与96仅未尝试三完整组因果_单次冻结.json"
CONTRAST_PAIR_TAIL_LIMIT=44959
CONTRAST_PAIR_PARTIAL="be2a082361bd0dd20c3f0be5e38ddfe997875a0c17c5673c9a468346c24740da"
CONTRAST_PAIR_PARTIAL_FILE="最终80与96因果诊断_前三路径实收第四已尝试_原失败冻结.json"
CONTRAST_EVAL96_RESULT="895c20078ce63eacbe9827b54053f7bd5ee9267d26cad166f255b230918fae4f"
CONTRAST_EVAL96_RESULT_FILE="第六最终96开发八题七臂同口径_失败与原终态冻结.json"
CONTRAST_EVAL80_TAIL="549509b60b0b1b68d0c34d3fdef5df93f606f025ce8478008692a799080a9006"
CONTRAST_EVAL80_TAIL_FILE="第五轮80仅D06至08未尝试尾项_单次补证冻结.json"
CONTRAST_EVAL80_TAIL_LIMIT=43646
CONTRAST_SIXTH="60e56ac51253f984322596cc088b4a3c8b370b5e9278d6175ac84425b20c365b"
CONTRAST_SIXTH_FILE="第六轮80至96原生续训_最终轮单次冻结.json"
CONTRAST_SIXTH_LIMIT=44319
CONTRAST_COMPETITION="9c19d6bdbee223b5f29f9f20c0a3dee2a2b9f4e9b9a4d227b51054ad585e5ffe"
CONTRAST_COMPETITION_FILE="80母本至88同课程显式竞争_最小完整两块单次冻结.json"
CONTRAST_COMPETITION_LIMIT=45715
CONTRAST_SEMANTIC="841d87a15945632b52cff14d738fe49c43f8e995f9cd25e445e8aafc29b40437"
CONTRAST_SEMANTIC_FILE="80母本至88同课程逐语义字段竞争_两块单次冻结.json"
CONTRAST_SEMANTIC_LIMIT=46670
CONTRAST_SEMANTIC_EVAL="d0faf4104331f158272b3425ff3844bc0b186d83d09e15e61e2c6e9bce9bcfe2"
CONTRAST_SEMANTIC_EVAL_FILE="80母本逐语义字段竞争88开发八题唯一新臂_单次冻结.json"
CONTRAST_SEMANTIC_EVAL_LIMIT=46910
CONTRAST_TEACHER="58f881a2d165ef5d6d34a65812185723155204f20db9e7b994ae644272937eac"
CONTRAST_TEACHER_FILE="开卷教师G0同教材四问资格_单次冻结.json"
CONTRAST_TEACHER_LIMIT=47021
CONTRAST_TEACHER2="3fd5a5c9ef86b99bfc760cba9974aea946d3e0476dd96ef4f84ccd613870b27a"
CONTRAST_TEACHER2_FILE="开卷教师G0同教材全新四问192资格_单次冻结.json"
CONTRAST_TEACHER2_LIMIT=47082
CONTRAST_CROSS_DIR=CONTRAST_DIR.parent/"139位独立事实交叉及未知限定课程-r1"
CONTRAST_CROSS="be0727694dd3e8c49288614b462c0525a91f19da43504ebe575d5fc0b108c5a4"
CONTRAST_CROSS_FILE="G80原生恢复新课程一轮16步_单次冻结.json"
CONTRAST_CROSS_LIMIT=47812
CONTRAST_CROSS_EVAL="808205c10e8cf3f77d568a596853e7bb2954a632211923670085f7ba91d886f9"
CONTRAST_CROSS_EVAL_FILE="新课96原开发八题唯一新臂_单次冻结.json"
CONTRAST_CROSS_EVAL_LIMIT=48250
CONTRAST_CROSS_TAIL="c749017d28dd606e83ca220fb99768122e27d452100d5946ede8641998233ca1"
CONTRAST_CROSS_TAIL_FILE="新课96仅D02至08未尝试尾证_单次冻结.json"
CONTRAST_CROSS_TAIL_LIMIT=48310
CONTRAST_CROSS_FAILURE="a1678fbd7a916b7dc713da1f01ddcb9b3a299280459081adccffb91cac87b816"
CONTRAST_CROSS_FAILURE_FILE="新课96原开发八题实际中止_质量未证冻结.json"
CONTRAST_G80_NATIVE="3aadbb3251994a7475896c53db5195d19b582246e29fa7bd63ced24c8a69f099"
CONTRAST_G80_NATIVE_FILE="G80原生与旧CPU同四教材12路径14前向_单次冻结.json"
CONTRAST_G80_NATIVE_LIMIT=49007
CONTRAST_G80_ROUTE="3c10f4317e724703a9caf01c7e714c7646565aff298100278334ffc6ec3c116a"
CONTRAST_G80_ROUTE_FILE="G80反转格式四原教材首词预填_单次冻结.json"
CONTRAST_G80_ROUTE_LIMIT=48901
CONTRAST_GROUPMIX="1bde1ace3cf46f44e595dded48ddf176734242148621b9c1de74f770e8766579"
CONTRAST_GROUPMIX_FILE="G96仅90GDN回退G80_原八题单次隔离冻结.json"
CONTRAST_GROUPMIX_LIMIT=48946
CONTRAST_G80_NATIVE_RESULT="2765cb9912a211b24749222fedf86963530efb134e60194027831cb7d495e7fa"
CONTRAST_G80_NATIVE_RESULT_FILE="G80原生同旧CPU实际14前向_跨后端因果对照结论.json"
CONTRAST_G80_ROUTE_STATIC="e11307511608de5a2d48a8fb5eb6da7204c782e8807d7e74ec2548399fcb1620"
CONTRAST_G80_ROUTE_STATIC_FILE="G80已教同模板首决策边界_静态接续建议.json"
CONTRAST_TEACHER2_FAILURE="c4c43eef014fba5d33c7b37d54a647ed89f616fa3ed93dab534b65ec907a313b"
CONTRAST_TEACHER2_FAILURE_FILE="开卷教师G0全新四问192实际失败_资格未证冻结.json"
CONTRAST_TEACHER_FAILURE="f8fe548c89562a40c8a363352a65d46fe61cf1408bd67f9e96c1e4e67bd938a8"
CONTRAST_TEACHER_FAILURE_FILE="开卷教师G0四问实际中止_资格未证冻结.json"
CONTRAST_SEMANTIC_FAILURE="f6cd33d26b0a3fad8af7b85a94f88f592aec514463cc32e189fb4a755e7228ce"
CONTRAST_SEMANTIC_FAILURE_FILE="80母本逐语义字段竞争88八题实际失败_不晋级冻结.json"
CONTRAST_COMP_FAILURE="6b2fb25337098f280194c9343fd21e59a4116f9793d72c856cbfc90127e7c72a"
CONTRAST_COMP_FAILURE_FILE="80母本显式竞争88八题实际失败_不晋级冻结.json"
CONTRAST_COMP_EVAL="912796db839e832fff948ae6c7295f57010928115a1b5b9eb29d44911cd16133"
CONTRAST_COMP_EVAL_FILE="80母本显式竞争88开发八题唯一新臂_单次冻结.json"
CONTRAST_COMP_EVAL_LIMIT=45956
CONTRAST_PAIR_RESULT="cf7c4823617e2b550510f7804c7622e229479b089d92bc2cb7fd51e006d51e20"
CONTRAST_PAIR_RESULT_FILE="最终80与96原三完整组因果诊断_实际结论与旧失败保留.json"
CONTRAST_EVAL80_RESULT="e0c313455bc54282ee080df011a5de3becd70d0b288faaa02194f3ba29b6aad1"
CONTRAST_EVAL80_RESULT_FILE="第五轮80开发八题六臂分项_七答八尝试失败保留.json"
CONTRAST_EVAL64_RESULT="2dfa14d673f62fa72b8cbcbf4d466699e8a975ffc49559be0a6bbf8058f123aa"
CONTRAST_EVAL64_RESULT_FILE="第四轮64开发八题五臂同口径实际分项_失败冻结.json"
CONTRAST_EVAL48_RESULT="e9437ec7fe501523e68945276d58bfca78d9c0e1385109e0e301ae6fd0f8b155"
CONTRAST_EVAL48_RESULT_FILE="第三轮48开发八题四臂同口径实际分项_失败冻结.json"
GDN_BID_FILE="16步双向事件课程_单次执行绑定.json"
GDN_EXPLICIT_EVAL="a82a44c4e97bf65a7909e777d0619143c2b521b494869c158aa0553ff5546f6c"
GDN_EXPLICIT_EVAL_FILE="显式事实课程等权16与新16和32_原公开未发八问冻结.json"
GDN_EXPLICIT_EVAL_LIMIT=33269
GDN_FIT_STATIC="5ea8fcd28c24fe766c47bebb8d2ef6135bb352b0fbd9ed266d165028d673c9aa"
GDN_COURSE_EVAL="23872eee38f05c850c3d67d8ec3bf5c19248763c324a422b377d4fe1ad5415e7"
GDN_COURSE_EVAL_FILE="130位新课程原工件四册加前两公开配对_一次冻结.json"
GDN_COURSE_EVAL_LIMIT=25379
GDN_NATIVE_PROB="110c08d7cee3aace20b0ac8cb6dcfaaa57dceaab52f96b45a6cded92a12d5836"
GDN_NATIVE_PROB_FILE="130位原始课程LR4原生训练图与CPU因果对照_一次冻结.json"
GDN_NATIVE_PROB_LIMIT=26110
GDN_NATIVE_PROB2="027591c6917997dfe8d5ecd5fe376853422a1f7dcca330a3900920d15eac72a8"
GDN_NATIVE_PROB2_FILE="130位原始课程LR4原生训练图_作用域修复独立一次冻结.json"
GDN_NATIVE_PROB2_LIMIT=26469
GDN_COURSE_PROOF="53417b0a1a5e06711608fed1321b143bf1fbd695e251fc9c7a06b78c1399849e"
GDN_CLOSED="db5cec9423a4100f3abff5d63e9330c41e037fe00778294b421e708c6bf826ac"
GDN_CLOSED_FILE="130位实存后同四册一次闭卷绑定.json"
GDN_CLOSED_LIMIT=22968
GDN_LR_CLOSED="5bcceb6df493ded481bfd498ada88260c3f164a7a8730d78056e4cccc224434d"
GDN_LR_CLOSED_FILE="130位四倍学习率实存后同四册一次闭卷绑定.json"
GDN_LR_CLOSED_LIMIT=23999
GDN_LR_SEEN="dd5e1f2f37d057d01c9ddd4348994007edb4ca1480f0999003affbb10b8a9203"
GDN_LR_SEEN_FILE="130位四倍学习率同载已见来源竞争_一次冻结.json"
GDN_LR_SEEN_LIMIT=24047
GDN_LR_SEEN2="3adfd6702fae3cc12c8f2d03b117f2b06347f7535e40a390063a482712f66737"
GDN_LR_SEEN2_FILE="130位四倍学习率同载已见来源竞争_断连后独立一次冻结.json"
GDN_LR_SEEN2_LIMIT=24295
BOOK_DIR=ROOT/"reports/ML02/D4/练习簿来源_新合成知识公开候选"
GDN_CLOSED_PACK_SHA="68bc2cf04ca54f2ed8979df73439293078d3224f96f4a1c36fe6b1f646fdc2a1"
GDN_CLOSED_PACK=BOOK_DIR/"G130已核F32直挂工件/matched16-f32.gguf"
GDN_COURSE_DIR=BOOK_DIR/"130位先来源自然对照_新合成课程"
GDN_EXPLICIT_COURSE_DIR=BOOK_DIR/"130位册源显式事实_同原64输入课程"
GDN_BID_DIR=BOOK_DIR/"130位双向事件知识_独立课程"
GDN_COURSE_PACK=GDN_COURSE_DIR/"原工件已核F32直挂工件/matched16-f32.gguf"
GDN_COURSE_PACK_SHA="2297c58020435a35c3d9dad3236fb19606b32e4fe2f0f3dc6c1efb0444982fe2"
GDN_FIT_PACK=GDN_COURSE_DIR/"首组四册刻意拟合_已核F32直挂/matched16-f32.gguf"
GDN_FIT_PACK_SHA="a9155a25e7f4383b1399ba5afb678baf767fdf51c7ec2d9e29b6f881384481ba"
GDN_LR_CLOSED_PACK=BOOK_DIR/"G130四倍学习率已核F32直挂工件/matched16-f32.gguf"
GDN_LR_CLOSED_PACK_SHA="b6b5a6a93dc5325be142a1b7552f3770f8ba870afe3d019e1140dd1c79e45252"
MICRO_SPECS={"v5microfocus":("2bcc014a35ede14b6142d1605cae6ff215fe9ca02eaf61f752c779128e7ceb24","同四格裸码首分歧加权_一次诊断冻结.json",18693),"v5micro":(MICRO,"同样本四格刻意过拟合_单次技术诊断冻结.json",15468),"v5microbare":(MICRO_BARE,"同四格仅改裸码监督_最终单次诊断冻结.json",16275)}
AA_SHA="00984f6614bb7d74a1be24dd6bb6291cbad00767ee6abb98d7c5573a815fd2da"
REL_SHA="34a29679e65b055f30035309801dd2e2e4c6a20f78308bc16e9687869761e13c"
REL_FILE="同四格去代号_两事实两臂_CPU关系诊断事前冻结.json"
AA_FILE="非语义零适配原生重复性_事前冻结.json"
AA_ROLES=("gzerorep","gzeroreopen","gzeroattested")
STAGES={
    "gzerorep":("ML02:V5:native-zero-repeat:"+AA_SHA[:12],ROOT/"reports/ML02/D4/零增量非语义同进程重复","v5microbare"),
    "bookcompare2":("ML02:V5:synthetic-book-origin:epoch1-vs-2:"+BOOK_COMPARE[:12],BOOK_DIR/"G1G2_同载已见闭卷竞争来源","booktrain2"),
    "booktrain2":("ML02:V5:synthetic-book-origin:epoch2:"+BOOK_SECOND[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-32","bookseen"),
    "booktrain":("ML02:V5:synthetic-book-origin:16:"+BOOK_TRAIN[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-16","bookg0"),
    "bookseen":("ML02:V5:four-known-source-rows:"+BOOK_SEEN[:12],BOOK_DIR/"已见原练习四册_G0G1_CPU","bookg1"),
    "bookg1":("ML02:V5:synthetic-book-origin:closed-G1:"+BOOK_G1[:12],BOOK_DIR/"G1四册_一次CPU闭卷","booktrain"),
    "bookg0":("ML02:V5:synthetic-book-origin:closed-G0:"+BOOK_SPEC[:12],BOOK_DIR/"G0六答_一次CPU预核","grelationv2"),
    "grelationv2":("ML02:V5:atomic-current-slot:direct-relation-cpu:"+REL_SHA[:12],ROOT/"reports/ML02/D4/同事实只问关系_原槽原子交接_CPU","v5microbare"),
    "grelation":("ML02:V5:direct-relation-cpu:"+REL_SHA[:12],ROOT/"reports/ML02/D4/同事实只问关系_公开两臂CPU","v5microbare"),
    "gzeroattested":("ML02:V5:current-idle-zero-reopen:"+AA_SHA[:12],ROOT/"reports/ML02/D4/零增量非语义当前清场单次重开","gzerorep"),
    "gzeroreopen":("ML02:V5:native-zero-reopen:"+AA_SHA[:12],ROOT/"reports/ML02/D4/零增量非语义独立重开","gzerorep"),
    "v5microfocus":("ML02:V5:bare-first-weighted:2bcc014a35ed",ROOT/"models/checkpoints/ML02-D4-known-four-weighted-8","v5microbare"),
    "v5microbare":("ML02:V5:same-four-bare-only:"+MICRO_BARE[:12],ROOT/"models/checkpoints/ML02-D4-known-four-bare-8","v5micro"),
    "v5micro":("ML02:V5:four-cell-known-pair:"+MICRO[:12],ROOT/"models/checkpoints/ML02-D4-known-four-8","galigned"),
    "v5aligned":("ML02:V5:aligned-unit-16:"+ALIGN_RULE[:12],ROOT/"models/checkpoints/ML02-D4-aligned-task-16","greform"),
    "galigned":("ML02:V5:aligned-unit-first:"+ALIGN_RULE[:12],ROOT/"reports/ML02/D4/任务说明对齐三臂首答对照","v5aligned"),
    "greform":("ML02:V5:matched-compute-eval:"+REFORM_PANEL[:12],ROOT/"reports/ML02/D4/等算力关系加代号三臂公开首答","v5reformresume"),
    "v5reformresume":("ML02:V5:matched-resume12:"+REFORM_RESUME[:12],ROOT/"models/checkpoints/ML02-D4-relationship-plus-code-resume12","gunit"),
    "v5reform":("ML02:V5:matched-supervision-only:"+EXPLORATORY[:12],ROOT/"models/checkpoints/ML02-D4-relationship-plus-code-16","gunit"),
    "gunit":("ML02:V5:one-comparison-one-mark:"+UNIT_PANEL[:12],ROOT/"reports/ML02/D4/独立规约单登记公开双臂","gmap"),
    "gmap":("ML02:V5:codebook-public-diagnosis:"+MAP_PANEL[:12],ROOT/"reports/ML02/D4/公开登记代号与顺序分项真实双臂","gtask"),
    "gtask":("ML02:V5:explicit-deliverable-diagnosis:"+TASK_PANEL[:12],ROOT/"reports/ML02/D4/明确登记目标公开诊断真实双臂","gbrief"),
    "gbrief":("ML02:V5:public-1sentence-diagnosis:"+BRIEF[:12],ROOT/"reports/ML02/D4/单句公开诊断真实双臂","gsuperbase"),
    "gsuperbase":("ML02:V5:public-headroom-before-supervision:"+SUPER_BASE[:12],ROOT/"reports/ML02/D4/原探索区监督改动前可判性核验","gtrainprob"),
    "gtrainprob":("ML02:V5:native-trained-causal:"+TRAIN_READ[:12],ROOT/"reports/ML02/D4/第32步原生训练图零生成实核","gsecond"),
    "v5second":("ML02:V5:owner-second-epoch:"+SECOND[:12],ROOT/"models/checkpoints/ML02-D4-V5-second-epoch","gprob"),
    "gsecond":("ML02:V5:public-paired-32:"+PRE_EVAL[:12],ROOT/"reports/ML02/D4/第32步与初始第16步冻结公开对照","v5second"),
    "gprob":("ML02:V5:official-CPU:causal-logprob:"+G_PROB[:12],ROOT/"reports/ML02/D4/GGUF原始条件概率非留出诊断","gdev192"),
    "gdev192":("ML02:V5:official-CPU:public-first-192:"+G_CPU_192[:12],ROOT/"reports/ML02/D4/GGUF原厂公开192配对诊断","gdevcpu"),
    "gdevcpu":("ML02:V5:official-CPU:public-stops-and-panel:"+G_CPU_PANEL[:12],ROOT/"reports/ML02/D4/GGUF原厂公开终止与波动","g1eager"),
    "g0cpu":("ML02:V5:G0:official-CPU-reference:"+G_CPU[:12],ROOT/"reports/ML02/D4/GGUF原厂首次CPU实核","g1eager"),
    "g0panel":("ML02:V5:G0:fixed-dev-panel:"+G_PANEL[:12],ROOT/"reports/ML02/D4/G0固定开发对照","g1eager"),
    "g0eager":("ML02:V5:G0:vendor-eager-verified:"+G_GRAPH[:12],ROOT/"reports/ML02/D4/G0原厂计算图实核校准","v5"),
    "g1eager":("ML02:V5:G1:vendor-eager-verified:"+G_GRAPH[:12],ROOT/"reports/ML02/D4/G1原厂计算图实核校准","g0eager"),
    "g0warm":("ML02:V5:G0:native-priming:"+G_WARM[:12],ROOT/"reports/ML02/D4/G0原生预热非留出实推","v5"),
    "g1warm":("ML02:V5:G1:native-priming:"+G_WARM[:12],ROOT/"reports/ML02/D4/G1原生预热非留出实推","g0warm"),
    "g0dev":("ML02:V5:G0:public-calibration:"+G_POLICY[:12],ROOT/"reports/ML02/D4/G0公开非留出实推","v5"),
    "g1dev":("ML02:V5:G1:public-calibration:"+G_POLICY[:12],ROOT/"reports/ML02/D4/G1公开非留出实推","g0dev"),
    "v4":("ML02:V4:synthetic:steps1-4-native-save:"+TRAIN_CP[:12],ROOT/"models/checkpoints/ML02-D4-V4-native-save-20261223","hc1r"),
    "v5":("ML02:V5:synthetic:resume5-16-native-deferred:"+V5_DEFER[:12],ROOT/"models/checkpoints/ML02-D4-V5-deferred-restore-20261223","v4"),
    "env":("ML02:V2:startup:cpuonly",REPORT/"V2-CPU-checkpoint-20261223",None),
    "v2":("ML02:V2:QSA:active:r2",REPORT/"V2-active-r2-20261223","env"),
    "v2p":("ML02:V2:QSA:source-plan:282b1070",REPORT/"V2-active-packed-plan-20261223","env"),
    "v2s":("ML02:V2:QSA:spill:0786f9ed",REPORT/"V2-active-ssd-20261223","env"),
    "v2w":("ML02:V2:QSA:rss:672f106a",REPORT/"V2-active-workingset-20261223","env"),
    "v2a":("ML02:V2:QSA:lora:2d51d895",REPORT/"V2-active-exact-lora-20261223","env"),
    "booknativeprob2":("ML02:V5:synthetic-130-book-origin:lr4:native-probability-independent:"+GDN_NATIVE_PROB2[:12],BOOK_DIR/"130位LR4原生图零启用零_作用域修复独立一次","bookcourseeval"),
    "bookcontrastg80native":("ML02:V5:synthetic-139-contrast-review:G80-native-same-CPU-causal:"+CONTRAST_G80_NATIVE[:12],CONTRAST_DIR/"G80原生同旧CPU四教材实际因果诊断","bookcontrastpairtail"),
    "bookcontrastg80route":("ML02:V5:synthetic-139-contrast-review:G80-reversed-template-first-token-four-prefill:"+CONTRAST_G80_ROUTE[:12],CONTRAST_DIR/"G80原生教材反转格式四首词实际预填","bookcontrastg80native"),
    "bookcontrastgroupmix":("ML02:V5:synthetic-139-contrast-review:G96-GDN90-rollback-G80-one-mixed-development:"+CONTRAST_GROUPMIX[:12],CONTRAST_DIR/"G96仅90GDN回退G80隔离适配器八题原始首答","bookcontrastg80route"),
    "booknativeprob":("ML02:V5:synthetic-130-book-origin:lr4:native-probability:"+GDN_NATIVE_PROB[:12],BOOK_DIR/"130位LR4原生图零启用零_一次对照","bookcourseeval"),
    "bookcourseeval":("ML02:V5:synthetic-130-course:four-closed-and-two-public:"+GDN_COURSE_EVAL[:12],GDN_COURSE_DIR/"四册与前两公开配对_一次CPU","booklrseen2"),
    "booklrseen2":("ML02:V5:synthetic-130-book-origin:lr4:known-competition-independent:"+GDN_LR_SEEN2[:12],BOOK_DIR/"G130四倍学习率同载已见来源竞争_断连后独立一次","bookg130lr"),
    "booklrseen":("ML02:V5:synthetic-130-book-origin:lr4:known-competition:"+GDN_LR_SEEN[:12],BOOK_DIR/"G130四倍学习率同载已见来源竞争","bookg130lr"),
    "bookg130lr":("ML02:V5:synthetic-130-book-origin:lr4:closed:"+GDN_LR_CLOSED[:12],BOOK_DIR/"G130四倍学习率四册_一次CPU闭卷","booktrain130lr"),
    "bookg130":("ML02:V5:synthetic-130-book-origin:closed:"+GDN_CLOSED[:12],BOOK_DIR/"G130四册_一次CPU闭卷","booktrain130"),
    "bookfitcpuprob":("ML02:V5:synthetic-130-book-origin:first-four-fit-CPU-tokens:"+GDN_FIT_CPU[:12],GDN_COURSE_DIR/"刻意拟合原四条CPU逐词_一次对照","bookfitnative"),
    "bookfitnative":("ML02:V5:synthetic-130-book-origin:first-four-fit-native-tokens:"+GDN_FIT_NATIVE[:12],GDN_COURSE_DIR/"刻意拟合原四条原生逐词_一次对照","bookfiteval"),
    "bookfiteval":("ML02:V5:synthetic-130-book-origin:first-four-fit-answers:"+GDN_FIT_EVAL[:12],GDN_COURSE_DIR/"首组四册刻意拟合_原四条CPU答复","bookfit"),
    "bookfitfocuseval3":("ML02:V5:synthetic-130-book-origin:first-four-fit-discrimination-weight-answers-after-interruption:"+GDN_FIT_FOCUS_EVAL3[:12],GDN_COURSE_DIR/"判别位置加权刻意拟合_同原四条CPU答复_保留断连独立一次","bookfitfocus"),
    "bookfitfocuseval2":("ML02:V5:synthetic-130-book-origin:first-four-fit-discrimination-weight-answers-independent:"+GDN_FIT_FOCUS_EVAL2[:12],GDN_COURSE_DIR/"判别位置加权刻意拟合_同原四条CPU答复_保留失败独立一次","bookfitfocus"),
    "bookfitfocuseval":("ML02:V5:synthetic-130-book-origin:first-four-fit-discrimination-weight-answers:"+GDN_FIT_FOCUS_EVAL[:12],GDN_COURSE_DIR/"判别位置加权刻意拟合_同原四条CPU答复","bookfitfocus"),
    "bookfitpublic":("ML02:V5:synthetic-130-book-origin:first-four-fit-public-generalization:"+GDN_FIT_PUBLIC[:12],GDN_COURSE_DIR/"两种损失_原公开新问三臂小对照","bookfitmemfteval"),
    "bookcoursememft":("ML02:V5:synthetic-130-book-origin:full-course-MemFT-OT-two-epochs:"+GDN_COURSE_MEMFT[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-130-full-course-memft-ot-32","bookfitpublic"),
    "bookcontrast139continue":("ML02:V5:synthetic-139-contrast-review:second-epoch:"+CONTRAST_SECOND[:12],ROOT/"models/checkpoints/ML02-D4-contrast-review-139-epoch2","bookcontrast139eval"),
    "bookcontrast139third":("ML02:V5:synthetic-139-contrast-review:third-epoch:"+CONTRAST_THIRD[:12],ROOT/"models/checkpoints/ML02-D4-contrast-review-139-epoch3","bookcontrast139eval"),
    "bookcontrast139mid":("ML02:V5:synthetic-139-contrast-review:third-resume36:"+CONTRAST_MID[:12],ROOT/"models/checkpoints/ML02-D4-contrast-review-139-epoch3-resume36","bookcontrast139third"),
    "bookcontrast139last":("ML02:V5:synthetic-139-contrast-review:third-resume44:"+CONTRAST_LAST[:12],ROOT/"models/checkpoints/ML02-D4-contrast-review-139-epoch3-resume44","bookcontrast139mid"),
    "bookcontrast139fourth":("ML02:V5:synthetic-139-contrast-review:fourth-epoch:"+CONTRAST_FOURTH[:12],ROOT/"models/checkpoints/ML02-D4-contrast-review-139-epoch4","bookcontrast48eval"),
    "bookcontrast139fifth":("ML02:V5:synthetic-139-contrast-review:fifth-epoch:"+CONTRAST_FIFTH[:12],ROOT/"models/checkpoints/ML02-D4-contrast-review-139-epoch5","bookcontrast64eval"),
    "bookcontrast139sixth":("ML02:V5:synthetic-139-contrast-review:sixth-final-epoch:"+CONTRAST_SIXTH[:12],ROOT/"models/checkpoints/ML02-D4-contrast-review-139-epoch6","bookcontrast80tail"),
    "bookcontrast139competition":("ML02:V5:synthetic-139-contrast-review:80-88-explicit-competition:"+CONTRAST_COMPETITION[:12],ROOT/"models/checkpoints/ML02-D4-contrast-139-80-88-explicit-competition","bookcontrastpairtail"),
    "bookcontrast139semantic":("ML02:V5:synthetic-139-contrast-review:80-88-semantic-fields:"+CONTRAST_SEMANTIC[:12],ROOT/"models/checkpoints/ML02-D4-contrast-139-80-88-semantic-fields","bookcontrastcomp88eval"),
    "bookcontrast139cross":("ML02:V5:synthetic-139-contrast-review:G80-independent-cross-course-r1:"+CONTRAST_CROSS[:12],ROOT/"models/checkpoints/ML02-D4-contrast-139-G80-cross-course-r1","bookcontrast139fifth"),
    "bookfactg0":("ML02:V5:synthetic-single-fact:G0:"+SINGLE_FACT_G0[:12],SINGLE_FACT_DIR/"G0独立原始首答","bookcontrastgroupmix"),
    "bookfact139train":("ML02:V5:synthetic-single-fact:139-first-epoch:"+SINGLE_FACT_TRAIN[:12],ROOT/"models/checkpoints/ML02-D4-single-fact-139-epoch1","bookfactg0"),
    "bookfactg1":("ML02:V5:synthetic-single-fact:G16:"+SINGLE_FACT_G1[:12],SINGLE_FACT_DIR/"G16独立原始首答","bookfact139train"),
    "bookfactnewg0":("ML02:V5:synthetic-single-fact-fixed80:new-G0:"+SINGLE_FACT_NEW_G0[:12],SINGLE_FACT_DIR/"固定80新G0独立原始首答","bookfactg1"),
    "bookfactepoch2":("ML02:V5:synthetic-single-fact-fixed80:resume16-32:"+SINGLE_FACT_RESUME_PINS["bookfactepoch2"][:12],ROOT/"models/checkpoints/ML02-D4-single-fact-139-epoch2","bookfactnewg0"),
    "bookfactepoch3":("ML02:V5:synthetic-single-fact-fixed80:resume32-48:"+SINGLE_FACT_RESUME_PINS["bookfactepoch3"][:12],ROOT/"models/checkpoints/ML02-D4-single-fact-139-epoch3","bookfactepoch2"),
    "bookfactepoch4":("ML02:V5:synthetic-single-fact-fixed80:resume48-64:"+SINGLE_FACT_RESUME_PINS["bookfactepoch4"][:12],ROOT/"models/checkpoints/ML02-D4-single-fact-139-epoch4","bookfactepoch3"),
    "bookfactepoch5":("ML02:V5:synthetic-single-fact-fixed80:resume64-80:"+SINGLE_FACT_RESUME_PINS["bookfactepoch5"][:12],ROOT/"models/checkpoints/ML02-D4-single-fact-139-epoch5","bookfactepoch4"),
    "bookfactg80":("ML02:V5:synthetic-single-fact-fixed80:final-G80:"+SINGLE_FACT_G80[:12],SINGLE_FACT_DIR/"固定80新G80独立原始首答","bookfactepoch5"),
    "bookfactg80causal":("ML02:V5:synthetic-single-fact-fixed80:seen-causal-CPU:"+SINGLE_FACT_CAUSAL_PINS["bookfactg80causal"][:12],SINGLE_FACT_DIR/"固定80原教材近名CPU因果对照","bookfactg80"),
    "bookfactg80native":("ML02:V5:synthetic-single-fact-fixed80:same-seen-causal-native:"+SINGLE_FACT_CAUSAL_PINS["bookfactg80native"][:12],SINGLE_FACT_DIR/"固定80原教材近名原生因果对照","bookfactg80causal"),
    "bookfactg80pairgrad":("ML02:V5:synthetic-single-fact:G80-paired-native-serial-gradient-no-update:"+SINGLE_FACT_CAUSAL_PINS["bookfactg80pairgrad"][:12],SINGLE_FACT_DIR/"固定80一组原生串行梯度兼容诊断","bookfactg80causal"),
    "bookfactg80pairgraph":("ML02:V5:synthetic-single-fact:G80-paired-native-same-graph-no-update:"+SINGLE_FACT_CAUSAL_PINS["bookfactg80pairgraph"][:12],SINGLE_FACT_DIR/"固定80一组相同原生图串行梯度诊断","bookfactg80causal"),
    "bookfactbalanceg80":("ML02:V5:synthetic-single-fact-balanced:G80-new-independent:"+SINGLE_FACT_BALANCE_EVAL_PINS["bookfactbalanceg80"][:12],SINGLE_FACT_DIR/"配平纠正新独立G80原始首答","bookfactg80"),
    "bookfactbalance96":("ML02:V5:synthetic-single-fact-balanced:resume80-96:"+SINGLE_FACT_RESUME_PINS["bookfactbalance96"][:12],ROOT/"models/checkpoints/ML02-D4-single-fact-139-balanced-epoch6","bookfactbalanceg80"),
    "bookfactbalance96rest":("ML02:V5:synthetic-single-fact-balanced:resume84-96:"+SINGLE_FACT_RESUME_PINS["bookfactbalance96rest"][:12],ROOT/"models/checkpoints/ML02-D4-single-fact-139-balanced-epoch6-rest","bookfactbalance96"),
    "bookfactbalanceg96":("ML02:V5:synthetic-single-fact-balanced:G96-new-independent:"+SINGLE_FACT_BALANCE_EVAL_PINS["bookfactbalanceg96"][:12],SINGLE_FACT_DIR/"配平纠正新独立G96原始首答","bookfactbalance96rest"),
    "bookfactbalanceg96causal":("ML02:V5:synthetic-single-fact-balanced:G96-same-public-causal:"+SINGLE_FACT_CAUSAL_PINS["bookfactbalanceg96causal"][:12],SINGLE_FACT_DIR/"配平G96原教材近名CPU因果对照","bookfactbalanceg96"),
    "bookcontrast139train":("ML02:V5:synthetic-139-contrast-review:first-epoch:"+CONTRAST_FIRST[:12],ROOT/"models/checkpoints/ML02-D4-contrast-review-139-epoch1","bookcontrastg0"),
    "bookcontrast32eval":("ML02:V5:synthetic-139-contrast-review:epoch2-development:"+CONTRAST_EVAL2[:12],CONTRAST_DIR/"第二轮32开发八题原始首答","bookcontrast139eval"),
    "bookcontrast48eval":("ML02:V5:synthetic-139-contrast-review:epoch3-development:"+CONTRAST_EVAL48[:12],CONTRAST_DIR/"第三轮48开发八题原始首答","bookcontrast139last"),
    "bookcontrast64eval":("ML02:V5:synthetic-139-contrast-review:epoch4-development:"+CONTRAST_EVAL64[:12],CONTRAST_DIR/"第四轮64开发八题原始首答","bookcontrast139fourth"),
    "bookcontrast80eval":("ML02:V5:synthetic-139-contrast-review:epoch5-development:"+CONTRAST_EVAL80[:12],CONTRAST_DIR/"第五轮80开发八题原始首答","bookcontrast139fifth"),
    "bookcontrast96eval":("ML02:V5:synthetic-139-contrast-review:epoch6-development:"+CONTRAST_EVAL96[:12],CONTRAST_DIR/"第六最终轮96开发八题原始首答","bookcontrast139sixth"),
    "bookcontrastcrosseval":("ML02:V5:synthetic-139-contrast-review:G80-cross-r1-96-development:"+CONTRAST_CROSS_EVAL[:12],CONTRAST_CROSS_DIR/"新课96原开发八题原始首答","bookcontrast139cross"),
    "bookcontrastcrosstail":("ML02:V5:synthetic-139-contrast-review:G80-cross-r1-96-never-attempted-tail:"+CONTRAST_CROSS_TAIL[:12],CONTRAST_CROSS_DIR/"新课96仅D02至08未尝试尾证原始首答","bookcontrast139cross"),
    "bookcontrastcomp88eval":("ML02:V5:synthetic-139-contrast-review:80-88-competition-development:"+CONTRAST_COMP_EVAL[:12],CONTRAST_DIR/"80母本显式竞争88开发八题原始首答","bookcontrast139competition"),
    "bookcontrastsemantic88eval":("ML02:V5:synthetic-139-contrast-review:80-88-semantic-development:"+CONTRAST_SEMANTIC_EVAL[:12],CONTRAST_DIR/"80母本逐语义字段竞争88开发八题原始首答","bookcontrast139semantic"),
    "bookcontrastpairprob":("ML02:V5:synthetic-139-contrast-review:80-96-seen-paired-causal:"+CONTRAST_PAIR[:12],CONTRAST_DIR/"最终80与96同教材四题因果原始计分","bookcontrast139sixth"),
    "bookcontrastpairtail":("ML02:V5:synthetic-139-contrast-review:80-96-never-attempted-three-causal:"+CONTRAST_PAIR_TAIL[:12],CONTRAST_DIR/"最终80与96剩余三完整组因果原始计分","bookcontrast139sixth"),
    "bookcontrast80tail":("ML02:V5:synthetic-139-contrast-review:epoch5-unattempted-tail:"+CONTRAST_EVAL80_TAIL[:12],CONTRAST_DIR/"第五轮80未尝试D06至08原始首答", "bookcontrast139fifth"),
    "bookcontrast139eval":("ML02:V5:synthetic-139-contrast-review:epoch1-development:"+CONTRAST_EVAL[:12],CONTRAST_DIR/"首16开发八题原始首答","bookcontrast139train"),
    "bookcontrastg0":("ML02:V5:synthetic-139-contrast-review:g0-development:"+CONTRAST_G0[:12],CONTRAST_DIR/"G0开发八题原始首答","bookseen139diag"),
    "bookcontrastteacher":("ML02:V5:synthetic-139-contrast-review:open-book-G0-qualification:"+CONTRAST_TEACHER[:12],CONTRAST_DIR/"开卷教师G0同教材四问资格原始首答","bookcontrast139semantic"),
    "bookcontrastteacher2":("ML02:V5:synthetic-139-contrast-review:open-book-G0-new-four-192:"+CONTRAST_TEACHER2[:12],CONTRAST_DIR/"开卷教师G0同教材全新四问192资格原始首答","bookcontrast139semantic"),
    "bookseen139diag":("ML02:V5:synthetic-139-book-origin:seen-three-arm-causal:"+SEEN139_DIAG[:12],GDN_BID_DIR/"三臂教材四首自然叙述_因果诊断","bookcoursebid139"),
    "bookcoursebid139eval":("ML02:V5:synthetic-139-book-origin:independent-event-course-only-new-arm:"+SHARED139_EVAL[:12],GDN_BID_DIR/"独立15题139位单臂_原始首答","bookcoursebid139"),
    "bookcoursebideval":("ML02:V5:synthetic-130-book-origin:independent-event-course-exploration:"+GDN_BID_EVAL[:12],GDN_BID_DIR/"独立15题两臂_原始首答","bookcoursebidirectional"),
    "bookcoursebid139":("ML02:V5:synthetic-139-book-origin:bidirectional-shared-expert-one-epoch:"+SHARED139[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-139-bidirectional-events-16","v2shared14"),
    "bookcoursebidirectional":("ML02:V5:synthetic-130-book-origin:bidirectional-event-knowledge-one-epoch:"+GDN_BID[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-130-bidirectional-events-16","bookcourseexpliciteval"),
    "bookcourseexplicit":("ML02:V5:synthetic-130-book-origin:full-course-explicit-fact-SFT-two-epochs:"+GDN_EXPLICIT_COURSE[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-130-explicit-fact-SFT-32","bookcoursememfteval2"),
    "bookcourseexpliciteval":("ML02:V5:synthetic-130-book-origin:explicit-fact-SFT-public-four-arms:"+GDN_EXPLICIT_EVAL[:12],GDN_COURSE_DIR/"显式事实SFT_等权16与新16和32_公开未发八问","bookcourseexplicit"),
    "bookcoursememfteval":("ML02:V5:synthetic-130-book-origin:full-course-MemFT-OT-public-four-arms:"+GDN_COURSE_MEMFT_EVAL[:12],GDN_COURSE_DIR/"完整课程_等权16与MemFT16和32_公开八问","bookcoursememft"),
    "bookcoursememfteval2":("ML02:V5:synthetic-130-book-origin:full-course-MemFT-OT-public-four-arms-after-checkpoint-refusal:"+GDN_COURSE_MEMFT_EVAL2[:12],GDN_COURSE_DIR/"完整课程_等权16与MemFT16和32_公开八问_保留失败独立一次","bookcoursememft"),
    "bookfitmemfteval":("ML02:V5:synthetic-130-book-origin:first-four-fit-MemFT-OT-answers:"+GDN_FIT_MEMFT_EVAL[:12],GDN_COURSE_DIR/"MemFT_OT刻意拟合_原四条CPU自由答","bookfitmemft"),
    "bookfitmemft":("ML02:V5:synthetic-130-book-origin:first-four-fit-MemFT-OT:"+GDN_FIT_MEMFT[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-130-first-four-fit-memft-ot-16","bookfitfocuseval3"),
    "bookfitfocus":("ML02:V5:synthetic-130-book-origin:first-four-fit-discrimination-weight:"+GDN_FIT_FOCUS[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-130-first-four-fit-weighted-16","bookfitcpuprob"),
    "bookfit":("ML02:V5:synthetic-130-book-origin:first-four-intentional-fit:"+GDN_FIT[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-130-first-four-fit-16","booknativeprob2"),
    "booktraincourse":("ML02:V5:synthetic-130-book-origin:16:source-first-course:"+GDN_COURSE[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-130-source-first-16","booklrseen2"),
    "booktrain130lr":("ML02:V5:synthetic-130-book-origin:16:lr4:"+GDN_LR_TRAIN[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-130-16-lr4","bookg130"),
    "booktrain130":("ML02:V5:synthetic-130-book-origin:16:"+GDN_TRAIN[:12],ROOT/"models/checkpoints/ML02-D4-source-notebooks-130-16","v2probe130"),
    "v2shared14":("ML02:V2:synthetic-three-shared-expert-projections:"+SHARED14[:12],ROOT/"reports/ML02/D4/L14共享专家三位置真实装配", "v2probe130"),
    "v2probe130":("ML02:V2:synthetic-130-projections:"+GDN_PROBE[:12],ROOT/"reports/ML02/D4/130位真实落位与保存_仅合成", "bookcompare2"),
    "v2g":("ML02:V2:QSA:native:96e2acce",REPORT/"V2-active-native-adapters-20261223","env"),
    "o":("ML02:V3:original:one-chat",REPORT/"O-original-20261223","v2g"),
    "os":("ML02:V3:original:stdio:"+O_ONCE[:12],REPORT/"O-native-stdio-20261223T152314","v2g"),
    "n0":(SCOPE,OUT,"v2g"),
    "hc":("ML02:V3:same-Radix:hc-fp8:"+HC_POLICY[:12],ROOT/"models/quantized/ML02-V3-N0-RadixHC-20261223","n0"),
    "oh":("ML02:V3:O:HC-pair:"+HC_POLICY[:12],REPORT/"O-same-RadixHC-pair","hc"),
    "hr":("ML02:V3:N0:HC-pair:"+HC_POLICY[:12],REPORT/"N0-same-RadixHC-pair","oh"),
    "hc1":("ML02:V3:vendor:one-copy:"+ONE_POLICY[:12],REPORT/"N0-RadixHC-one-copy-CPU","hc"),
    "hc1r":("ML02:V3:native:one-copy-quiet:"+QUIET_POLICY[:12],REPORT/"N0-RadixHC-one-copy-quiet-pair","hc1"),
    "n0r":("ML02:V3:N0:stdio:cba77972",REPORT/"N0-native-stdio-20261223","n0"),
}
K=ctypes.WinDLL("kernel32",use_last_error=True)
def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def regular(p,base):
    q=p.absolute();r=base.absolute()
    if not q.is_relative_to(r):raise ValueError("path")
    for v in [q,*[a for a in q.parents if a==r or a.is_relative_to(r)]]:
        st=v.lstat()
        if st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT or (v.is_file() and st.st_nlink!=1):raise ValueError("nonregular")
    return q
def in_job(dispatch):
    if not re.fullmatch("[a-f0-9]{32}",dispatch):return False
    K.OpenJobObjectW.argtypes=[W.DWORD,W.BOOL,W.LPCWSTR];K.OpenJobObjectW.restype=W.HANDLE
    K.IsProcessInJob.argtypes=[W.HANDLE,W.HANDLE,ctypes.POINTER(W.BOOL)]
    K.GetCurrentProcess.restype=W.HANDLE;K.CloseHandle.argtypes=[W.HANDLE]
    h=K.OpenJobObjectW(4,False,"Global\\Victorique-ML01-"+dispatch)
    if not h:return False
    try:
        b=W.BOOL();return bool(K.IsProcessInJob(K.GetCurrentProcess(),h,ctypes.byref(b)) and b.value)
    finally:K.CloseHandle(h)
def locked(path):
    # The checkpoint cannot be modified, renamed or replaced while the converter owns this handle.
    K.CreateFileW.argtypes=[W.LPCWSTR,W.DWORD,W.DWORD,ctypes.c_void_p,W.DWORD,W.DWORD,W.HANDLE];K.CreateFileW.restype=W.HANDLE
    h=K.CreateFileW(str(path),0x80000000,1,None,3,0x80,None)
    if h in (None,ctypes.c_void_p(-1).value):raise OSError("source lock")
    return os.fdopen(msvcrt.open_osfhandle(h,os.O_RDONLY|os.O_BINARY),'rb')
def locked_sources(stack):
    if sha(regular(META,ROOT))!="d98cf833e6f1df0dc5c404398b474c0e7daf63def04eff10b0906bb4d460be33":raise ValueError("source manifest pin")
    source=next(x for x in json.loads(META.read_bytes())["repos"] if x["repo"]=="RadixArk/Qwen4-35B-A3B-NVFP4")
    if source["revision"]!="b5e5f103d0413640b83981af5b9cb932fd0e6d53":raise ValueError("revision")
    expected=source["files"]
    if len(expected)!=36 or {p.name for p in M.glob("*.safetensors")}!={n for n in expected if n.endswith(".safetensors")} or (M/"tensors").exists():raise ValueError("checkpoint set")
    for name,entry in expected.items():
        f=stack.enter_context(locked(regular(M/name,ROOT)));n=entry["bytes"]
        if os.fstat(f.fileno()).st_size!=n:raise ValueError("input size")
        if entry.get("sha256"):assert hashlib.file_digest(f,"sha256").hexdigest()==entry["sha256"]
        else:assert hashlib.sha1(b"blob "+str(n).encode()+b"\0"+f.read()).hexdigest()==entry["blob"]
def tool_check():
    if sha(regular(ZIP,LOCAL))!='357c5c45242fe7a768b4b08a19e3f5b887ec166781f782fbec09083210c15930':raise ValueError("tool archive")
    with zipfile.ZipFile(ZIP) as z:
        pref=z.namelist()[0].split("/")[0]+"/"
        src={v.relative_to(SOURCE).as_posix():v for parent in ("tools","serve") for v in (SOURCE/parent).rglob("*.py")}
        for n,v in src.items():
            if z.read(pref+n)!=regular(v,SOURCE).read_bytes():raise ValueError("converter bytes")
        need={"tools/convert/convert.py","tools/convert/convert_sources.py","tools/model_file.py"}
        closure={n for n in z.namelist() if n.startswith(pref+"tools/convert/") and n.endswith(".py") and "/tests/" not in n and not Path(n).name.startswith("test_")}
        if not closure.issubset({pref+n for n in src}) or not need.issubset(src):raise ValueError("missing tool")
        # The original converter also reads these non-Python files before it publishes an MTP/Qwen pack.
        for name in ("data/draft-vocab/qwen4-mtp.txt","tools/convert/qwen-community-license-1.0.txt","tools/convert/qwen4-apache-2.0.txt"):
            if regular(SOURCE/name,SOURCE).read_bytes()!=z.read(pref+name):raise ValueError("converter companion bytes")
def one_copy_path(dispatch):
    if not re.fullmatch("[a-f0-9]{32}",dispatch):raise ValueError("unbound temporary pack")
    return regular(LOCAL/("scratch-"+dispatch),LOCAL)/"N0-one-copy.basalt"

def build(identity,role="n0"):
    import contextlib
    if sys.flags.optimize or not in_job(identity[2]) or sys.version_info[:2]!=(3,12) or Path(sys.executable).resolve()!=PY.resolve():raise RuntimeError("bound runtime")
    scope,out,_=STAGES[role];pack=out/"N0.basalt"
    regular(out,ROOT)
    if role=="hc1":
        pack=one_copy_path(identity[2])
        if os.environ.get("CUDA_VISIBLE_DEVICES")!="-1" or Path(os.environ["TMP"])!=pack.parent:raise ValueError("temporary CPU scope")
    if pack.exists() or (out/"build-receipt.json").exists():raise ValueError("already exists")
    tool_check()
    with contextlib.ExitStack() as stack:
        if role!="hc1":locked_sources(stack)  # one-copy reads authenticated completed package, not checkpoint weights
        cv=SOURCE/"tools/convert/convert.py"
        # -I isolates external Python paths. The two fixed, verified Basalt paths are needed by the vendor converter.
        launch="import sys,runpy;from pathlib import Path;p=Path(sys.argv.pop(1));sys.path.insert(0,str(p.parent));sys.argv[0]=str(p);runpy.run_path(str(p),run_name='__main__')"
        args=[str(PY),"-I","-B","-c",launch,str(cv),"--checkpoint",str(M),"--out",str(pack),"--name","ML02","--dense-i8","only","--dense-i8-scale","fp32","--ple-q","iq4_nl","--workers","1"]
        if role=="hc":
            policy=REPORT/"V3同源超连接单变量绑定.json"
            if sha(regular(policy,ROOT))!=HC_POLICY:raise ValueError("new arm identity")
            source=stack.enter_context(locked(regular(PKG,ROOT)))
            if hashlib.file_digest(source,"sha256").hexdigest()!=json.loads(policy.read_bytes())["oldN0"]:raise ValueError("original zero-adapter pack")
            args=[str(PY),"-I","-B","-c",launch,str(cv),"--splice",str(PKG),"--checkpoint",str(M),"--hc-fp8","--out",str(pack),"--workers","1"]
        if role=="hc1":
            binding=regular(REPORT/"V3原厂单副本与临时预算绑定.json",ROOT)
            if sha(binding)!=ONE_POLICY:raise ValueError("canonical pack policy")
            intent=json.loads(binding.read_bytes());base=regular(STAGES["hc"][1]/"N0.basalt",ROOT)
            donor=stack.enter_context(locked(base))
            if hashlib.file_digest(donor,"sha256").hexdigest()!=intent["radixOnlyIntermediateSHA256"] or sha(regular(SOURCE/"tools/convert/convert_splice.py",SOURCE))!=intent["sourceConverterSHA256"]:raise ValueError("source/builder identity")
            args=[str(PY),"-I","-B","-c",launch,str(cv),"--one-copy","--splice",str(base),"--out",str(pack)]
        with (out/"converter-output.txt").open("xb") as log:
            rc=subprocess.run(args,cwd=str(SOURCE),stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW).returncode
        if rc:raise RuntimeError("converter failed")
        regular(pack,LOCAL if role=="hc1" else ROOT);sys.path.insert(0,str(SOURCE/"tools"))
        from model_file import ModelFile
        mf=ModelFile(str(pack),one_file=True); required={"meta","dense_i8","experts","gguf","dense"}
        if not required.issubset(mf.sections):raise ValueError("missing sections")
        meta=json.loads(mf.read("meta")); mi=meta.get("dense_i8",{})
        # This receipt is for a real built file, NOT proof of engine-layer consumption.
        if not mi:raise ValueError("missing dense_i8 metadata")
        rec=dict(identity=identity,scope=scope,inputs=BIND,packBytes=pack.stat().st_size,packSHA256=sha(pack),
                 sectionCount=len(mf.sections),requiredSectionsVerified=all(mf.verify(k) for k in required),
                 modelLoaded=False,actualPromptCalls=0,exclusiveInputsLocked=True)
        if role=="hc":
            old=ModelFile(str(PKG),one_file=True);h=meta.get("hc_fp8");without={k:v for k,v in meta.items() if k!="hc_fp8"}
            if not(h and len(h["tensors"])==168 and set(mf.names())==set(old.names())|{"hc_fp8"} and without==json.loads(old.read("meta")) 
                   and all(mf.sections[n][1:]==old.sections[n][1:] for n in old.names() if n!="meta")
                   and mf.verify("hc_fp8") and mf.sections["hc_fp8"][2].hex()==json.loads(policy.read_bytes())["expectedNewSectionSHA256"]):raise ValueError("not single-section transformation")
            rec.update(onlyAddedOwnHcFp8=True,originalSource=PKG.name,unchangedSections=len(old.names())-1,all40TargetsAndScalesUnchanged=True)
        if role=="hc1":
            hf=meta.get("hc_fp8",{}); names=set(hf.get("tensors",{})); denseidx={l.split()[0] for l in mf.read("dense.index").decode().splitlines() if l and not l.startswith("#")}
            mtpidx={"mtp."+l.split()[0] for l in mf.read("mtp/dense.index").decode().splitlines() if l and not l.startswith("#")}
            if not(len(names)==168 and not names&denseidx and not names&set(mi["tensors"]) and not names&set(meta["tensors"]) and not names&mtpidx and "hc8" not in mf.sections and "head_i8" not in meta and mf.verify("hc_fp8") and mf.sections["hc_fp8"][2].hex()=="639c085146b2359bd314c704b1c23ce64f2e46fa3cd8485486e7da67a33de858"):raise ValueError("cross-pool duplication or changed FP8")
            old=ModelFile(str(base),one_file=True);om=json.loads(old.read("meta"));a=om["tensors"]["output.weight"];b=meta["tensors"]["output.weight"]
            if {k:v for k,v in a.items() if k!="offset"}!={k:v for k,v in b.items() if k!="offset"}:raise ValueError("changed head descriptor")
            off0=old.section("gguf")[0]+a["offset"];off1=mf.section("gguf")[0]+b["offset"]
            with pack.open("rb") as packed:
                donor.seek(off0);packed.seek(off1)
                for pos in range(0,a["bytes"],2**20):
                    n=min(2**20,a["bytes"]-pos);q=donor.read(n);r=packed.read(n)
                    if len(q)!=n or q!=r:raise ValueError("changed head payload")
            witness=zero_adapter_rows(pack,meta,mf,out)
            if json.loads((out/"N0-no-adapter-int8.json").read_bytes())!=json.loads(regular(REPORT/"N0-static-readback-20261223/N0-no-adapter-int8.json",ROOT).read_bytes()):raise ValueError("nonzero changed QSA")
            rec.update(onlyVendorOneCopy=True,radixOnlyInput=intent["radixOnlyIntermediateSHA256"],all40TargetsAndScalesUnchanged=True,headPayloadUnchanged=True,physicalHcOverlaps=0,actualHcTensors=len(names),numericWitness=witness,temporaryPack=str(pack),outputIsNotFinal=True)
        if not rec["requiredSectionsVerified"]:raise ValueError("section checksum")
        (out/"build-receipt.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
def limit_own_resident_pages(maximum):
    # Tighten only this dedicated Python process, before importing torch or reading weights.
    # The Job's commit ceiling and external system-RAM/GPU checks remain independent.
    if maximum not in (12*2**30,14*2**30):raise ValueError("unexpected working-set ceiling")
    word=ctypes.c_size_t
    K.GetCurrentProcess.restype=W.HANDLE
    K.GetProcessWorkingSetSizeEx.argtypes=[W.HANDLE,ctypes.POINTER(word),ctypes.POINTER(word),ctypes.POINTER(W.DWORD)]
    K.SetProcessWorkingSetSizeEx.argtypes=[W.HANDLE,word,word,W.DWORD]
    own=K.GetCurrentProcess()
    def current():
        low,high,flags=word(),word(),W.DWORD()
        if not K.GetProcessWorkingSetSizeEx(own,ctypes.byref(low),ctypes.byref(high),ctypes.byref(flags)):raise ctypes.WinError(ctypes.get_last_error())
        return low.value,high.value,flags.value
    low,_,flags=current()
    if not K.SetProcessWorkingSetSizeEx(own,low,maximum,(flags&~8)|4):raise ctypes.WinError(ctypes.get_last_error())
    _,high,flags=current()
    if high!=maximum or not flags&4:raise RuntimeError("working-set readback")
    return high

def shared14_spec():
    f=regular(ROOT/"reports/ML02/D4"/SHARED14_FILE,ROOT);q=json.loads(f.read_bytes())
    expected={f"model.language_model.layers.14.mlp.shared_expert.{a}_proj.weight":f"blk.14.ffn_{a}_shexp.weight"for a in ("gate","up","down")}
    if sha(f)!=SHARED14 or q["originalProbe"]!=GDN_PROBE or q["originalProbeReceipt"]!=sha(regular(STAGES["v2probe130"][1]/"build-receipt.json",ROOT)) or q["sourceTable"]!=sha(regular(ROOT/"reports/ML02/D4"/GDN_MAP_FILE,ROOT)) or q["planner"]!=json.loads(regular(ROOT/"reports/ML02/D4"/GDN_PROBE_FILE,ROOT).read_bytes())["planner"] or {r["target"]:r["source"]for r in q["rows"]}!=expected or len(q["rows"])!=3 or any(r["hfShape"]!=([2048,512]if ".down_proj."in r["target"]else [512,2048]) or r["ggufShape"]!=list(reversed(r["hfShape"])) or r["ggufType"]!="Q8_0" or r["hfDtype"]!="BF16" or r["how"]!="id" or r["ggufSpan"]!=1114112 or r["hfSpan"]!=2097152 for r in q["rows"]) or [q[k]for k in ("targetCount","adapterCount","params","rank","alpha","optimizerSteps","prompts","fullForward","operationCount","syntheticOnly","hostPoolGiB","maximumSeconds","maxProbeActiveSeconds","admissionSeconds","cleanupSeconds","formal")]!=[3,6,122880,16,16,0,0,0,1,True,2,SHARED14_LIMIT,1200,1800,600,False]:raise ValueError("shared three exact positions")
    return q

def shared139_spec():
    f=regular(GDN_BID_DIR/SHARED139_FILE,ROOT);q=json.loads(f.read_bytes());old,_,_=bidirectional_course()
    resolved={f"model.language_model.layers.{l}.mlp.shared_expert.{p}_proj.weight":f"blk.{l}.ffn_{p}_shexp.weight"for l in (14,38,39)for p in ("down","gate","up")}
    fixed=("trainingSHA","nativeOrder","dataIndexOrder","rowTargetLengths","accumulationDenominators","rank","alpha","seed","learningRate","accum","optimizer","originalBookSpec","sourceTable","directClosedProbe","probeSpec","probeReceipt","oldG1Receipt","steps","plainCompletionOnly","zeroDelta")
    if sha(f)!=SHARED139 or q["originalCourseSpec"]!=GDN_BID or q["original130Receipt"]!=GDN_BID_RECEIPT or q["original130Adapter"]!=GDN_BID_ADAPTER or q["shared14Spec"]!=SHARED14 or sha(regular(STAGES["bookcoursebidirectional"][1]/"build-receipt.json",ROOT))!=GDN_BID_RECEIPT or sha(regular(STAGES["v2shared14"][1]/"build-receipt.json",ROOT))!=q["shared14Receipt"] or any(q[k]!=old[k]for k in fixed) or len(q["rows"])!=9 or {r["target"]:r["source"]for r in q["rows"]}!=resolved or [q[k]for k in ("targetCount","addedCount","adapterMatrices","numParams","uniqueRows","plannedConsumptions","plannedEpochs","maximumSeconds","formal","prompts","blind","noCPT","zeroDelta")]!=[139,9,278,14622720,64,64,1,SHARED139_LIMIT,False,0,0,True,True] or any(r["how"]!="id" or r["ggufType"]!="Q8_0" or r["hfDtype"]!="BF16" or r["hfShape"]!=([2048,512]if ".down_proj."in r["target"]else [512,2048]) or r["ggufShape"]!=list(reversed(r["hfShape"])) for r in q["rows"]) or q["planner"]["reserve"]!=2164707495+5898240+16777216 or q["planner"]["layers"]!=34:raise ValueError("exact nine direct shared targets and same course")
    return q

def active_mapping(identity,out,exact_lora=False,checkpointed=False,training_role=None,probe130=False,probeShared=False):
    # Official locked GGUFs. All 40 probes remain synthetic, resident only in this short-lived process.
    import contextlib,torch
    from unsloth import FastLanguageModel
    from peft.tuners.lora import LoraLayer
    expanded139=training_role in ("bookcoursebid139",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph")
    expanded130=probe130 or training_role in ("booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative")
    if sha(regular(META,ROOT))!="d98cf833e6f1df0dc5c404398b474c0e7daf63def04eff10b0906bb4d460be33":raise ValueError("metadata binding")
    if not torch.cuda.is_available():raise RuntimeError("cuda unavailable")
    total=torch.cuda.get_device_properties(0).total_memory
    if total<10*2**30:raise RuntimeError("device capacity")
    torch.cuda.set_per_process_memory_fraction(min(1.0,8.5*2**30/total),0)
    if training_role or probe130 or probeShared:
        from triton import knobs
        from unsloth_zoo.gguf_kernels import ops
        scratch=regular(LOCAL/("scratch-"+identity[2]),LOCAL)
        if Path.cwd()!=scratch or os.environ.get("TRITON_CACHE_DIR")!="triton" or Path(knobs.cache.dir).resolve()!=scratch/"triton":raise ValueError("unbound Triton cache")
        sample=torch.tensor([0,60]+[i%256 for i in range(-16,16)],device="cuda",dtype=torch.uint8).view(1,34)
        actual=ops._dequant_traced(sample,8,(1,32),torch.bfloat16)
        if not torch.equal(actual.cpu(),torch.arange(-16,16,dtype=torch.bfloat16).view(1,32)):raise ValueError("native GGUF JIT mismatch before weight load")
        del sample,actual
        print("ML02 native cache and compiled Q8 synthetic block verified before weight load: 32/32",flush=True)
    gs=ROOT/"models/training-base/Qwen4-35B-A3B-UD-Q4_K_XL"
    shard="Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf"
    meta=json.loads(regular(META,ROOT).read_bytes())
    src=next(r for r in meta["repos"] if r["repo"]=="unsloth/Qwen4-35B-A3B-GGUF")
    if src["revision"]!="3260a77d6f04ad2a5b227b1915b6a1d148140fad":raise ValueError("wrong source release")
    with contextlib.ExitStack() as stack:
        exact=[gs/shard,gs/shard.replace("00001-of","00002-of")];ggstreams={}
        for v in exact:
            matches=[r for n,r in src["files"].items() if n.split("/")[-1]==v.name]
            if len(matches)!=1:raise ValueError("gguf pin")
            stream=stack.enter_context(locked(regular(v,ROOT))); ent=matches[0];ggstreams[v.name]=stream
            if os.fstat(stream.fileno()).st_size!=ent["bytes"] or hashlib.file_digest(stream,"sha256").hexdigest()!=ent["sha256"]:raise ValueError("gguf bytes")
        from transformers import AutoConfig
        from unsloth.models.gguf_packed import gguf_packed_config_scope,gguf_packed_block_swap_plan_kwargs
        from unsloth_zoo.device_map_planner import plan_block_swap
        control=REPORT/"V2单变量加载补验绑定.json"
        assert sha(regular(control,ROOT))=="282b1070750522325057b23520a27660235748351ae04603e1bdd48c1befe57e"
        expected=json.loads(control.read_bytes())["CPUOnlyCorrections"]
        expansion=None;gdnrows={};count=40;paramcount=3440640;reserve=expected["reserveBytes"]
        if expanded130:
            spec=regular(ROOT/"reports/ML02/D4"/GDN_PROBE_FILE,ROOT);maps=regular(ROOT/"reports/ML02/D4"/GDN_MAP_FILE,ROOT)
            if sha(spec)!=GDN_PROBE:raise ValueError("130 probe identity")
            expansion=json.loads(spec.read_bytes());raw=maps.read_bytes();table=json.loads(raw)
            if hashlib.sha256(raw).hexdigest()!=expansion["table"] or len(table["rows"])!=90 or expansion["targetCount"]!=130 or (expansion["params"],expansion["adapterCount"])!=(14254080,260):raise ValueError("130 fixed whitelist")
            for n,h in table["summary"]["loaderSourceSHA"].items():
                if sha(regular(Path(sys.prefix)/"Lib/site-packages"/n,LOCAL))!=h:raise ValueError("native GGUF source changed")
            gdnrows={r["target"]:r for r in table["rows"]};count=130;paramcount=14254080;reserve=expansion["planner"]["reserve"]
            if len(gdnrows)!=90 or reserve!=expected["reserveBytes"]+173015040 or expansion["planner"]["layers"]!=34:raise ValueError("130 independent CPU planner")
        sharedrows={}
        if probeShared:
            sq=shared14_spec();sharedrows={r["target"]:r for r in sq["rows"]};count=3;paramcount=122880;reserve=sq["planner"]["reserve"]
            for n,h in sq["loaderSourceSHA"].items():
                if sha(regular(Path(sys.prefix)/"Lib/site-packages"/n,LOCAL))!=h:raise ValueError("shared native loader pin")
            if len(sharedrows)!=3 or reserve!=2164707495 or sq["planner"]["layers"]!=34:raise ValueError("shared reuses more conservative 130 reserve")
        if expanded139:
            sq=shared139_spec();sharedrows={r["target"]:r for r in sq["rows"]};count=139;paramcount=14622720;reserve=sq["planner"]["reserve"]
            if set(sharedrows)&set(gdnrows) or len(sharedrows)!=9:raise ValueError("shared location intersection")
            for n,h in sq["loaderSourceSHA"].items():
                if sha(regular(Path(sys.prefix)/"Lib/site-packages"/n,LOCAL))!=h:raise ValueError("139 native loader pin")
        @gguf_packed_config_scope
        def sizing(model_name,gguf_file,**kw):
            cfg=AutoConfig.from_pretrained(model_name,local_files_only=True,trust_remote_code=False)
            cfg=getattr(cfg,"text_config",cfg)
            opts=gguf_packed_block_swap_plan_kwargs(model_name,gguf_file,cfg,torch.bfloat16,dict(local_files_only=True))
            return plan_block_swap(model_name,max_memory={0:expected["torchBudgetBytes"]},seq_len=512,batch_size=1,lora_rank=16,
                                   reserve_bytes=reserve,offload_embedding=False,**opts)
        if os.environ.get("ACCELERATE_INIT_INCLUDE_BUFFERS")!="1":raise ValueError("meta planner mode")
        plan=sizing(model_name=str(gs),gguf_file=shard,gguf_packed=True,local_files_only=True)
        if plan.layers!=(sq["planner"]["layers"] if probeShared or expanded139 else expansion["planner"]["layers"] if expanded130 else expected["nativePlannedLayersWithOriginalFP32AdamWReserve"]) or plan.total_layers!=40 or plan.swapped_bytes!=expected["plannedHostBytes"]:
            raise ValueError("offload plan changed before model load")
        print("ML02 native planner: validated 34 of 40 host layers; explicitly forbids all-GPU fallback",flush=True)
        model,_=FastLanguageModel.from_pretrained(model_name=str(gs),gguf_file=shard,gguf_packed=True,
              offload_layers=plan.layers,max_seq_length=512,dtype=torch.bfloat16,load_in_4bit=False,load_in_8bit=False,
              local_files_only=True,trust_remote_code=False)
        modules=dict(model.named_modules()); config_name=model.config.model_type
        if config_name not in ("qwen4_exp_text","qwen4_exp","qwen4_moe_text","qwen4_moe"):raise ValueError("architecture")
        # Only the documented root of the actual transformer class; never select by nearest values.
        source_map=regular(ROOT/"reports/ML02/D2/续研20261223/静态核验.json",ROOT)
        canonical=json.loads(source_map.read_bytes())["mappings"]
        if expanded130:
            if sha(source_map)!=expansion["old40"] or len(canonical)!=40 or set(gdnrows)&{r["target"] for r in canonical}:raise ValueError("original QSA unchanged")
            canonical=canonical+list(gdnrows.values())
        if probeShared:canonical=list(sharedrows.values())
        if expanded139:canonical=canonical+list(sharedrows.values())
        mapping={}
        for row in canonical:
            rel=row["target"].split("layers.",1)[1].removesuffix(".weight")
            names=[n+"layers."+rel for n in ("model.","model.language_model.") if n+"layers."+rel in modules]
            if len(names)!=1:raise ValueError("module root")
            exactname=names[0]; m=modules[exactname]
            if [m.out_features,m.in_features]!=row["hfShape"]:raise ValueError("module axes")
            mapping[exactname]=row["target"]
        if len(mapping)!=count:raise ValueError("exact target count")
        if training_role in ("g0dev","g0warm","g0eager","g0panel"):return inference_session(model,{},mapping,out,training_role,[r["sha256"] for k,r in sorted(src["files"].items()) if k.split("/")[-1] in {v.name for v in exact}])
        opts=dict(target_modules=list(mapping))
        if exact_lora:
            # get_peft_regex treats list entries as leaves under scoping. PEFT accepts a full-name
            # regex; escape every actual name, and require its entire selected set before injection.
            selector=r"^(?:"+"|".join(re.escape(n) for n in mapping)+r")$"
            if {n for n in modules if re.fullmatch(selector,n)}!=set(mapping):raise ValueError("exact QSA membership")
            opts=dict(target_modules=selector,target_parameters=[],finetune_mlp_modules=False,finetune_vision_layers=False)
        model=FastLanguageModel.get_peft_model(model,r=16,lora_alpha=16,lora_dropout=0,
                 bias="none",use_gradient_checkpointing=checkpointed,random_state=42,use_rslora=False,**opts)
        named=dict(model.named_parameters())
        train={n:p for n,p in named.items() if p.requires_grad}
        expected={"base_model.model."+n+".lora_"+side+".default.weight" for n in mapping for side in ("A","B")}
        if set(train)!=expected or sum(p.numel() for p in train.values())!=paramcount:raise ValueError("only intended A/B")
        if expanded130 or probeShared:
            if len({id(p) for p in train.values()})!=2*count:raise ValueError("independent factors")
            for p in train.values():
                if p.dtype!=torch.float32:p.data=p.detach().to(dtype=torch.float32)
            if any(p.dtype!=torch.float32 for p in train.values()):raise ValueError("FP32 probe factors")
        if training_role in ("g1dev","g1warm","g1eager"):return inference_session(model,train,mapping,out,training_role,[r["sha256"] for k,r in sorted(src["files"].items()) if k.split("/")[-1] in {v.name for v in exact}])
        if training_role in ("gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative") or training_role in AA_ROLES:return training_forward_audit(model,train,mapping,out,aa=training_role in AA_ROLES,audit130=training_role if training_role in ("booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative") else False)
        if training_role and not expanded139:return synthetic_training(model,train,out,training_role)
        mods=dict(model.named_modules());checks=[];physical=[]
        checked_mapping=[(n,h)for n,h in mapping.items()if not expanded139 or h in sharedrows and ".layers.14."not in h]
        for idx,(n,hf_name) in enumerate(checked_mapping):
            layer=mods["base_model.model."+n]
            if not isinstance(layer,LoraLayer):raise ValueError("PEFT module")
            A=layer.lora_A["default"].weight;B=layer.lora_B["default"].weight;in_dim=A.shape[1];out_dim=B.shape[0]
            input_col=(idx*31+13)%in_dim
            targets=([255,256,511,512,out_dim-257,out_dim-256] if n.endswith("q_proj") else [0,out_dim//2,out_dim-1])
            gdn=gdnrows.get(hf_name)
            if gdn:
                if n.endswith("in_proj_qkv"):targets=[4095,4096,4224,6144,8191]
                elif n.endswith("in_proj_z"):targets=[0,127,128,2048,4095]
                else:input_col=128
            x=torch.zeros((1,1,in_dim),dtype=A.dtype,device=A.device);x[0,0,input_col]=1
            if checkpointed:
                from unsloth_zoo.block_swap import swapped_weights_resident
                lease=swapped_weights_resident(layer)
            else:lease=contextlib.nullcontext()
            if expanded139:initialA=A.detach().clone();initialB=B.detach().clone()
            if not (probe130 or probeShared or expanded139):
                with torch.no_grad(),lease:
                    layer.eval();A.zero_();B.zero_();base=layer(x).float().cpu()
                    A[0,input_col]=1; expected_y=torch.zeros(out_dim)
                    for j,i in enumerate(targets):B[i,0]=1 if j%2==0 else -1;expected_y[i]=float(B[i,0])
                    got=(layer(x).float().cpu()-base).reshape(-1)
                    # Frozen BF16 absolute tolerance for an addition to a real frozen base output; sign/row checks exact.
                    nonzero=torch.nonzero(got.abs()>.5,as_tuple=False).reshape(-1).tolist()
                    err=(got-expected_y).abs().max().item()
                    if sorted(nonzero)!=sorted(targets) or err>.015625:raise ValueError("known delta landing")
                    checks.append(dict(actual=n,independent=hf_name,inputColumn=input_col,rows=targets,maxBF16Error=err))
                    A.zero_();B.zero_()
            else:
                # Same original per-projection residency and delta check. No full model
                # forward, no optimizer, no training examples.
                with lease:
                    layer.eval()
                    base_layer=layer.get_base_layer()
                    if gdn:
                        packed=base_layer.weight_packed
                        width=in_dim//32*34
                        if packed.dtype!=torch.uint8 or tuple(packed.shape)!=(out_dim,width) or int(base_layer.ggml_type)!=8:raise ValueError("real Q8 packed axes")
                        perm=[((j%16)*2+j//16)*128+k for j in range(32) for k in range(128)]
                        # read only two 34-byte correct blocks and their deliberately
                        # wrong coordinate alternatives from the already locked source.
                        reader=ggstreams[gdn["ggufShard"]];offset=gdn["ggufOffset"];nontrivial=0
                        def block(row,col):
                            reader.seek(offset+row*width+col*34);raw=reader.read(34)
                            if len(raw)!=34:raise ValueError("short source block")
                            return raw
                        if gdn["how"] in ("vrows","zrows"):
                            if base_layer.input_permutation is not None:raise ValueError("unexpected column transform")
                            first=4096 if gdn["how"]=="vrows" else 0
                            positions=[(first+128,0),(first+2048,1)]
                            for row,col in positions:
                                raw_row=first+perm.index(row-first)
                                correct=block(raw_row,col);wrong=block(row,col)
                                actual=bytes(packed[row,col*34:(col+1)*34].detach().cpu().numpy())
                                if actual!=correct:raise ValueError("packed grouped row mismatch")
                                nontrivial+=correct!=wrong
                        else:
                            if base_layer.input_permutation is None or base_layer.input_permutation.detach().cpu().tolist()!=perm or base_layer.input_inverse.detach().cpu().tolist()!=sorted(range(4096),key=perm.__getitem__):raise ValueError("actual OUT permutation")
                            for row,col in [(13,4),(701,64)]:
                                correct=block(row,col);wrong=block(row,perm[col*32]//32)
                                actual=bytes(packed[row,col*34:(col+1)*34].detach().cpu().numpy())
                                if actual!=correct:raise ValueError("packed OUT raw column mismatch")
                                nontrivial+=correct!=wrong
                        if not nontrivial:raise ValueError("physical coordinates not distinguishable")
                        physical.append(dict(target=hf_name,correctBlocks=2,distinguishingBlocks=nontrivial,how=gdn["how"]))
                    if probeShared or expanded139:
                        row=sharedrows[hf_name];packed=base_layer.weight_packed;width=in_dim//32*34
                        if packed.dtype!=torch.uint8 or tuple(packed.shape)!=(out_dim,width) or int(base_layer.ggml_type)!=8 or base_layer.input_permutation is not None:raise ValueError("shared exact packed ID axes")
                        reader=ggstreams[row["ggufShard"]];offset=row["ggufOffset"]
                        def rawblock(r,c):
                            reader.seek(offset+r*width+c*34);v=reader.read(34)
                            if len(v)!=34:raise ValueError("short Q8 source")
                            return v
                        diff=0
                        for r,c in ((13,1),(197,3)):
                            good=rawblock(r,c);wrong=rawblock(r+1,c);actual=bytes(packed[r,c*34:(c+1)*34].detach().cpu().numpy())
                            if good!=actual:raise ValueError("shared actual ID physical coordinate")
                            diff+=good!=wrong
                        if diff!=2:raise ValueError("shared wrong row not distinguishable")
                        physical.append(dict(target=hf_name,correctBlocks=2,distinguishingBlocks=diff,how="id"))
                    with torch.no_grad():
                        A.zero_();B.zero_();base=layer(x).float().cpu()
                        A[0,input_col]=1;expected_y=torch.zeros(out_dim)
                        for j,i in enumerate(targets):B[i,0]=1 if j%2==0 else -1;expected_y[i]=float(B[i,0])
                    with torch.enable_grad():
                        y=layer(x).float().reshape(-1);got=y.detach().cpu()-base.reshape(-1)
                        wanted_sign=expected_y[targets].to(y.device)
                        gA,gB=torch.autograd.grad((y[targets]*wanted_sign).sum(),(A,B),allow_unused=False)
                    nonzero=torch.nonzero(got.abs()>.5,as_tuple=False).reshape(-1).tolist();err=(got-expected_y).abs().max().item()
                    if sorted(nonzero)!=sorted(targets) or err>.015625:raise ValueError("130 known delta landing")
                    a_expected=torch.zeros_like(A);a_expected[0,input_col]=len(targets)
                    b_expected=torch.zeros_like(B);b_expected[targets,0]=wanted_sign.to(B.dtype)
                    gea=float((gA-a_expected).abs().max().item());geb=float((gB-b_expected).abs().max().item())
                    if gea>.015625 or geb>.015625 or not torch.isfinite(gA).all().item() or not torch.isfinite(gB).all().item() or torch.count_nonzero(gA).item()!=1 or torch.count_nonzero(gB).item()!=len(targets):raise ValueError("independent analytic adapter gradient")
                    if any(p.grad is not None or p.requires_grad for p in base_layer.parameters()):raise ValueError("base gradient or trainable")
                    checks.append(dict(actual=n,independent=hf_name,inputColumn=input_col,rows=targets,maxBF16Error=err,maxGradientErrorA=gea,maxGradientErrorB=geb))
                    del y,gA,gB,a_expected,b_expected,base,got
                if expanded139:
                    with torch.no_grad():A.copy_(initialA);B.copy_(initialB)
                    if not torch.equal(A,initialA) or not torch.equal(B,initialB) or torch.count_nonzero(B).item():raise ValueError("shared placement reset to true zero start")
                    del initialA,initialB
                if len(checks)%10==0:print("ML02 synthetic 130-placement probes:",len(checks),flush=True)
        if expanded139:
            if len(checks)!=6 or len(physical)!=6 or any(p.grad is not None for p in model.parameters()) or any(torch.count_nonzero(p).item() for n,p in train.items()if ".lora_B."in n):raise ValueError("new six placements must finish with zero adapter")
            datum=synthetic_training(model,train,out,training_role)
            datum.update(sharedPlacementChecks=checks,sharedPhysicalChecks=physical,sharedL14Prior=sq["shared14Receipt"],sharedPlacementReset=True,sharedPlannerReserve=reserve,sharedPlannerLayers=plan.layers)
            return datum
        if probe130 or probeShared:
            from unsloth_zoo.block_swap import deferred_swapped_state_dict
            from safetensors import safe_open
            folder=out/"synthetic-placement-adapter"
            if folder.exists() or len(checks)!=count or len(physical)!=(3 if probeShared else 90) or any(p.grad is not None for p in model.parameters()):raise ValueError("incomplete proof or pre-existing output")
            with deferred_swapped_state_dict():model.save_pretrained(str(folder),safe_serialization=True,save_embedding_layers=False)
            saved=regular(folder/"adapter_model.safetensors",ROOT);cfg=regular(folder/"adapter_config.json",ROOT);opts=json.loads(cfg.read_bytes())
            if opts["r"]!=16 or opts["lora_alpha"]!=16 or opts.get("use_rslora") or opts.get("use_dora") or opts["bias"]!="none" or opts.get("modules_to_save"):raise ValueError("actual serialized configuration")
            tensors={n.replace(".default.weight",".weight"):p for n,p in train.items()}
            with safe_open(str(saved),framework="pt",device="cpu") as st:
                if set(st.keys())!=set(tensors) or any(st.get_tensor(n).dtype!=torch.float32 or not torch.equal(st.get_tensor(n),p.detach().cpu()) for n,p in tensors.items()):raise ValueError("actual 260 factor save/readback")
            if probeShared:
                # The same direct rank-16 convention as the existing forty QSA factors; never GDN P/fusion.
                import gguf,numpy as np
                portable=out/"synthetic-shared14-f32.gguf";writer=gguf.GGUFWriter(portable,"qwen4exp")
                writer.add_type(gguf.GGUFType.ADAPTER);writer.add_string(gguf.Keys.Adapter.TYPE,"lora");writer.add_float32(gguf.Keys.Adapter.LORA_ALPHA,16.)
                factors={}
                with safe_open(str(saved),framework="np")as st:
                    for name,hf_name in mapping.items():
                        row=sharedrows[hf_name]
                        for side in ("A","B"):
                            k="base_model.model."+name+".lora_"+side+".weight";v=st.get_tensor(k)
                            if v.dtype!=np.float32 or not np.isfinite(v).all() or list(v.shape)!=([16,row["hfShape"][1]]if side=="A"else[row["hfShape"][0],16]):raise ValueError("shared HF factor axes")
                            key=row["source"]+".lora_"+side.lower();factors[key]=v;writer.add_tensor(key,v)
                writer.write_header_to_file();writer.write_kv_data_to_file();writer.write_tensors_to_file();writer.close()
                rd=gguf.GGUFReader(portable);tens={t.name:t for t in rd.tensors}
                if len(tens)!=6 or set(tens)!=set(factors) or any(tens[k].tensor_type!=gguf.GGMLQuantizationType.F32 or list(tens[k].shape)!=list(reversed(v.shape)) or not np.array_equal(tens[k].data,v)for k,v in factors.items()):raise ValueError("shared portable exact direct factors")
                errs=[]
                for row,check in zip(sharedrows.values(),checks):
                    if check["independent"]!=row["target"]:raise ValueError("shared order")
                    key=row["source"];aa,bb=factors[key+".lora_a"],factors[key+".lora_b"];col=check["inputColumn"];x0=np.zeros(aa.shape[1],np.float64);x0[col]=1
                    want=bb.astype(np.float64)@aa[:,col].astype(np.float64);got=tens[key+".lora_b"].data.astype(np.float64)@(tens[key+".lora_a"].data.astype(np.float64)@x0);wrong=bb.astype(np.float64)@aa[:,(col+1)%aa.shape[1]].astype(np.float64)
                    if not np.array_equal(want,got) or np.array_equal(want,wrong) or not np.count_nonzero(want):raise ValueError("shared identity axis and negative")
                    errs.append(float(np.max(np.abs(want-got))))
                return dict(resolved=3,trainableAB=6,params=paramcount,knownDeltaVerified=True,checks=checks,physical=physical,physicalCount=len(physical),gradientCount=len(checks),adapterReadback=6,syntheticAdapterSHA256=sha(saved),syntheticAdapterConfigSHA256=sha(cfg),probeSpec=SHARED14,plannerReserve=reserve,plannerLayers=plan.layers,baseFrozen=True,independentFactors=True,syntheticProbeOnly=True,noTraining=True,optimizerSteps=0,promptCalls=0,fullModelForward=0,sourceHistoryProven=False,sharedIdentityPortableSHA256=sha(portable),sharedNativeFactors=6,sharedIdentityNumeric=errs,sharedRouterAndNonTargetsFrozen=True,peakTorchAllocatedBytes=torch.cuda.max_memory_allocated(),peakTorchReservedBytes=torch.cuda.max_memory_reserved())
            return dict(resolved=130,trainableAB=260,params=paramcount,knownDeltaVerified=True,checks=checks,physical=physical,physicalCount=len(physical),gradientCount=len(checks),adapterReadback=260,syntheticAdapterSHA256=sha(saved),syntheticAdapterConfigSHA256=sha(cfg),probeSpec=GDN_PROBE,plannerReserve=reserve,plannerLayers=plan.layers,baseFrozen=True,independentFactors=True,syntheticProbeOnly=True,noTraining=True,optimizerSteps=0,promptCalls=0,fullModelForward=0,sourceHistoryProven=False,peakTorchAllocatedBytes=torch.cuda.max_memory_allocated(),peakTorchReservedBytes=torch.cuda.max_memory_reserved())
        return dict(resolved=len(mapping),trainableAB=len(train),params=sum(p.numel() for p in train.values()),
            knownDeltaVerified=len(checks)==40,checks=checks,loadedClass=type(model).__name__,noTraining=True,optimizerSteps=0,
            peakTorchAllocatedBytes=torch.cuda.max_memory_allocated(),peakTorchReservedBytes=torch.cuda.max_memory_reserved(),
            sourceHistoryProven=False)
def one_answer(model,tok,enc,codec,messages,arm,base_id,adapter_id,partial=None):
    """Only messages reach the model, same native prefix as real training; no history/score cache."""
    import torch
    from transformers import GenerationConfig,StoppingCriteria,StoppingCriteriaList
    if not isinstance(messages,list) or not 1<=len(messages)<=64 or any(not isinstance(m,dict) or set(m)!={"role","content"} or m["role"] not in {"system","user","assistant"} or not isinstance(m["content"],str) for m in messages):raise ValueError("messages only")
    ids=codec["inference_ids"](tok,enc,messages,max_length=448)
    hashed=hashlib.sha256(json.dumps(ids,separators=(",",":")).encode()).hexdigest()
    torch.manual_seed(42);torch.cuda.manual_seed_all(42)
    x=torch.tensor([ids],device="cuda",dtype=torch.long);mask=torch.ones_like(x);torch.cuda.synchronize()
    start=time.perf_counter();first=None;token_stream=[]
    class Stream:
        prompt=True
        def put(self,v):
            nonlocal first
            token=v.detach().flatten().cpu().tolist()
            if self.prompt:
                if token!=ids:raise ValueError("native prompt identity")
                self.prompt=False;return
            if first is None:first=time.perf_counter()
            token_stream.extend(token)
        def end(self):pass
    class Deadline(StoppingCriteria):
        def __call__(self,input_ids,scores,**kwargs):
            return torch.full((input_ids.shape[0],),time.perf_counter()-start>=60,dtype=torch.bool,device=input_ids.device)
    opts=GenerationConfig(do_sample=False,num_beams=1,num_return_sequences=1,max_new_tokens=64,eos_token_id=[248046,248044],pad_token_id=248044,bos_token_id=248044,use_cache=True)
    # If a single native forward wedges, do not silently consume another turn or hang past the exit margin.
    def expire():
        try:
            if partial is not None:
                # This output belongs to public calibration only. Never decode a partial into a successful answer.
                ids_so_far=list(token_stream)
                payload=dict(arm=arm,model_id=base_id,adapter_sha256=adapter_id,input_token_sha256=hashed,raw_tokens=ids_so_far,first_token_s=None if first is None else first-start,elapsed_s=time.perf_counter()-start,incomplete=True,finish_reason="timeout",error="hard_deadline",stop_id=None)
                with partial.open("x",encoding="utf8") as f:json.dump(payload,f,ensure_ascii=False);f.flush();os.fsync(f.fileno())
        finally:os._exit(73)
    timer=threading.Timer(60,expire);timer.daemon=True;timer.start()
    try:
        with torch.inference_mode():
            output=model.generate(input_ids=x,attention_mask=mask,generation_config=opts,streamer=Stream(),stopping_criteria=StoppingCriteriaList([Deadline()]))
        torch.cuda.synchronize();wall=time.perf_counter()-start
    finally:timer.cancel()
    generated=output[0,len(ids):].detach().cpu().tolist()
    if output[0,:len(ids)].tolist()!=ids or generated!=token_stream or not 1<=len(generated)<=64:raise ValueError("raw output accounting")
    stop=generated[-1] if generated[-1] in (248046,248044) else None
    if any(t in (248046,248044) for t in generated[:-1]):raise ValueError("token after native terminal")
    reason="timeout" if wall>=60 else ("stop" if stop is not None else "length")
    visible=tok.decode(generated[:-1] if stop is not None else generated,skip_special_tokens=False,clean_up_tokenization_spaces=False)
    return dict(type="result",arm=arm,model_id=base_id,adapter_sha256=adapter_id,input_token_sha256=hashed,
                raw_tokens=generated,visible_text=visible,finish_reason=reason,stop_id=stop,elapsed_s=wall,
                first_token_s=None if first is None else first-start,peak_cuda_bytes=torch.cuda.max_memory_allocated(),
                error=None if reason!="timeout" else "timeout",incomplete=reason!="stop")

def vendor_eager_graphs(path):
    import ast
    tree=ast.parse(path.read_bytes())
    calls={n.name for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and any(isinstance(d,ast.Call) and isinstance(d.func,ast.Name) and d.func.id=="torch_compile_with_fallback" for d in n.decorator_list)}
    declared={n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}
    if not {"Qwen4ExpTextTopKRouter_forward","Qwen4ExpTextRMSNorm_forward"}.issubset(declared) or calls!={"normal_cross_entropy_loss"}:raise ValueError("inference graph decorator still present or wrong architecture")
    return len(calls)

def inference_session(model,train,mapping,out,role,gguf_source,wire=None):
    import runpy,torch
    from unsloth import FastLanguageModel
    from safetensors import safe_open
    from unsloth_zoo.block_swap import deferred_swapped_state_dict
    eager=role in ("g0eager","g1eager","g0panel");warmed=eager or role in ("g0warm","g1warm")
    policy=regular(ROOT/"reports/ML02/D4"/("G0真实原生计算图读回补验绑定.json" if eager else "G0冷编译失败与原生算子预热绑定.json" if warmed else "G0-G1非留出与盲侧接口绑定.json"),ROOT)
    if sha(policy)!=(G_GRAPH if eager else G_WARM if warmed else G_POLICY):raise ValueError("G inference policy")
    recipe=json.loads(policy.read_bytes());arm="G0" if role in ("g0dev","g0warm","g0eager","g0panel","g0blind") else "G1";adapter_id=None
    if arm=="G1":
        receipt=regular(STAGES["v5"][1]/"build-receipt.json",ROOT)
        if sha(receipt)!=recipe["v5"]:raise ValueError("checkpoint receipt")
        cp=regular(STAGES["v5"][1]/"checkpoint-16",ROOT)
        r=json.loads(receipt.read_bytes())
        if any(sha(regular(cp/n,ROOT))!=v for n,v in r["checkpointSHA256"].items()) or r["effectiveSteps"]!=16:raise ValueError("checkpoint-16 identity")
        adapter_path=regular(cp/"adapter_model.safetensors",ROOT);adapter_id=sha(adapter_path)
        if adapter_id!=recipe["adapter"] or len(train)!=80:raise ValueError("adapter file")
        for p in train.values():
            if p.dtype!=torch.float32:p.data=p.detach().to(dtype=torch.float32)
        with deferred_swapped_state_dict():model.load_adapter(str(cp),adapter_name="default",is_trainable=False)
        actual=dict(model.named_parameters())
        with safe_open(str(adapter_path),framework="pt",device="cpu") as sf:
            keys={n.replace(".default.weight",".weight"):n for n in train}
            if set(sf.keys())!=set(keys) or not all(actual[n] is train[n] and torch.equal(actual[n].detach().cpu(),sf.get_tensor(k)) for k,n in keys.items()):raise ValueError("active adapter values")
        if list(model.active_adapters)!=["default"]:raise ValueError("active adapter identity")
    elif train or any("lora_" in n for n,_ in model.named_parameters()):raise ValueError("unadapted reference")
    model.eval()
    codec=runpy.run_path(str(regular(ROOT/"workers/ml02_text.py",ROOT)));tok,enc=codec["native"]()
    # Normalise only the asset identity, not output text. Both arms pin the exact same GGUF pair.
    base_id=hashlib.sha256(json.dumps(gguf_source,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    wraps=None
    if eager:
        import torch._dynamo.config as dc
        if os.environ.get("UNSLOTH_COMPILE_DISABLE")!="1" or dc.disable:raise ValueError("not vendor-only eager mode")
        native_cache=Path(os.environ["UNSLOTH_COMPILE_LOCATION"])/"unsloth_compiled_module_qwen4_exp.py"
        wraps=vendor_eager_graphs(regular(native_cache,Path.cwd()))
        print("ML02 native eager compiler acknowledged; Qwen fullgraph wrappers=",wraps,flush=True)
    def compute(msg):return one_answer(model,tok,enc,codec,msg,arm,base_id,adapter_id,(out/"development-incomplete.json") if eager else None)
    warmSeconds=None
    if warmed:
        # Two native forwards with constant, ordinary ID 0. Never decode/sample/store logits or pass the temporary KV into a request.
        plan=codec["inference_ids"](tok,enc,recipe["nonHoldoutExample"],448);n=len(plan)
        if not 1<n<=448:raise ValueError("prewarm shape")
        timer=threading.Timer(180,lambda:os._exit(74));timer.daemon=True;timer.start();start=time.perf_counter()
        try:
            with torch.inference_mode():
                x=torch.zeros((1,n),dtype=torch.long,device="cuda");mask=torch.ones_like(x)
                pre=model(input_ids=x,attention_mask=mask,use_cache=True,return_dict=True,logits_to_keep=1)
                if pre.past_key_values is None:raise ValueError("native prefill did not produce KV")
                torch.cuda.synchronize();print("ML02 neutral prefill completed",flush=True)
                dec=model(input_ids=x[:,:1],attention_mask=torch.ones((1,n+1),dtype=torch.long,device="cuda"),past_key_values=pre.past_key_values,use_cache=True,return_dict=True,logits_to_keep=1)
                torch.cuda.synchronize();del dec,pre,x,mask
            warmSeconds=time.perf_counter()-start
            if warmSeconds>=180:raise TimeoutError("neutral operator priming")
            print("ML02 neutral decode completed; discarded prefill/decode KV",flush=True)
        finally:timer.cancel()
    if not (role.endswith("dev") or warmed):raise ValueError("blind runner not bound in calibration build")
    if role=="g0panel":
        cfg=regular(ROOT/"reports/ML02/D4/G0开发对照预固定绑定.json",ROOT)
        if sha(cfg)!=G_PANEL:raise ValueError("public development policy identity")
        spec=json.loads(cfg.read_bytes());p=regular(ROOT/"reports/ML02/D2/续研20261223/技术预验证/development.json",ROOT)
        if sha(p)!=spec["development"] or base_id!=spec["base"] or train:raise ValueError("not frozen reference")
        rows=json.loads(p.read_bytes());families=list(dict.fromkeys(r["family"] for r in rows if type(r.get("condition")) is int))[:4]
        chosen=[i for i,r in enumerate(rows) if r.get("family") in families and type(r.get("condition")) is int]
        if len(chosen)!=8 or hashlib.sha256(json.dumps(chosen,separators=(",",":")).encode()).hexdigest()!=spec["selection"]:raise ValueError("selection drift")
        file=out/"development-panel.jsonl";eos=0
        with file.open("x",encoding="utf8") as f:
            for repeat in range(2):
                for k,i in enumerate(chosen):
                    print("ML02 development item starting",repeat,k,flush=True)
                    result=compute(rows[i]["messages"]);result.update(cycle=repeat,ordinal=k)
                    f.write(json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno())
                    print("ML02 development item returned",repeat,k,flush=True)
                    eos+=int(result["finish_reason"]=="stop")
        return dict(arm=arm,actualModelId=base_id,actualAdapterTensors=0,optimizerSteps=0,requests=16,blindCalls=0,savedPanelSHA256=sha(file),selection=spec["selection"],nativeStops=eos,formalTraining=False)
    result=compute(recipe["nonHoldoutExample"])
    (out/"development-first-answer.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return dict(arm=arm,actualAdapterTensors=len(train),actualModelId=base_id,actualAdapterSHA256=adapter_id,requests=1,
                blindCalls=0,nativeVendorEager=eager,remainingGeneratedCompileWrappers=wraps,neutralForwardCalls=2 if warmed else 0,neutralSeconds=warmSeconds,role="public_calibration",optimizerSteps=0,savedRawResultSha256=sha(out/"development-first-answer.json"),
                rawGeneratedTokens=len(result["raw_tokens"]),stoppedNatively=result["finish_reason"]=="stop",
                stopId=result["stop_id"],seconds=result["elapsed_s"],firstTokenSeconds=result["first_token_s"],
                incomplete=result["incomplete"],formalTraining=False,knownHistoryOfBase=False)

def pack_second_checkpoint(out,source_role="v5second",*,course_step=None):
    import json,gguf,numpy as np
    from safetensors import safe_open
    if (source_role in ("bookcoursememft","bookcourseexplicit") and course_step not in (16,32)) or (source_role not in ("bookcoursememft","bookcourseexplicit") and course_step is not None):raise ValueError("exact two course checkpoints")
    step=course_step if source_role in ("bookcoursememft","bookcourseexplicit") else 96 if source_role in ("bookfactbalance96","bookfactbalance96rest") else 80 if source_role in SINGLE_FACT_RESUME_ROLES else {"v5second":32,"v5reformresume":16,"v5aligned":16,"v5microbare":8,"booktrain":16,"booktrain2":32,"booktrain130":16,"booktrain130lr":16,"booktraincourse":16,"bookfit":16,"bookfitfocus":16,"bookfitmemft":16,"bookcoursebidirectional":16,"bookcoursebid139":16,"bookfact139train":16,"bookcontrast139train":16,"bookcontrast139continue":32,"bookcontrast139last":48,"bookcontrast139fourth":64,"bookcontrast139fifth":80,"bookcontrast139sixth":96,"bookcontrast139cross":96,"bookcontrast139competition":88,"bookcontrast139semantic":88}[source_role];d=regular(STAGES[source_role][1]/("checkpoint-"+str(step)),ROOT);r=json.loads(regular(d.parent/"build-receipt.json",ROOT).read_bytes())
    p=regular(d/"adapter_model.safetensors",ROOT)
    if source_role=="v5second":
        if (r["previousStep"],r["effectiveSteps"],r["restoredOptimizerAndSchedulerAt"])!=(16,32,16):raise ValueError("second epoch identity")
    elif source_role=="v5microbare":
        q=regular(ROOT/"reports/ML02/D4"/REL_FILE,ROOT)
        if sha(q)!=REL_SHA:raise ValueError("relation protocol")
        spec=json.loads(q.read_bytes())
        if sha(d.parent/"build-receipt.json")!=spec["adapterReceipt"] or sha(p)!=spec["adapter"] or r["specSHA256"]!=MICRO_BARE or r["effectiveSteps"]!=8:raise ValueError("8-step adapter identity")
    elif source_role=="booktrain":
        q=regular(BOOK_DIR/BOOK_G1_FILE,ROOT)
        if sha(q)!=BOOK_G1:raise ValueError("G1 protocol")
        spec=json.loads(q.read_bytes())
        if sha(d.parent/"build-receipt.json")!=spec["trainingReceipt"] or sha(p)!=spec["adapter"] or not r.get("plainCompletionOnly") or r["bookTrainingSpec"]!=BOOK_TRAIN or r["effectiveSteps"]!=16 or r["previousStep"]!=0:raise ValueError("closed book G1 identity")
    elif source_role=="booktrain2":
        q=regular(BOOK_DIR/BOOK_COMPARE_FILE,ROOT)
        if sha(q)!=BOOK_COMPARE:raise ValueError("G2 binding")
        v=json.loads(q.read_bytes())
        if sha(d.parent/"build-receipt.json")!=v["G2receipt"] or sha(p)!=v["adapterG2"] or r["bookSecondSpec"]!=BOOK_SECOND or (r["previousStep"],r["effectiveSteps"],r["restoredOptimizerAndSchedulerAt"])!=(16,32,16) or not r["nativeRNGReadback"] or not r["bookEpoch2OrderVerified"]:raise ValueError("G2 native continuation")
    elif source_role in ("bookcontrast139competition","bookcontrast139semantic"):
        semantic=source_role=="bookcontrast139semantic";training_spec=CONTRAST_SEMANTIC if semantic else CONTRAST_COMPETITION;spec=shared139_spec();q,_,_=contrast_comp_eval_identity(semantic);hashes=r["checkpointSHA256"]
        if sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"] or r["shared139Spec"]!=SHARED139 or r["contrastSecondSpec"]!=CONTRAST_SECOND or r["book130Spec"]!=training_spec or r["contrastCompetitionSpec"]!=training_spec or r["referenceSixthSpec"]!=CONTRAST_SIXTH or not r["minimumCoverageReached"] or not r["explicitCompetitionOnly"] or r["contrastFifthSpec"]!=CONTRAST_FIFTH or r["bookTrainingSpec"]!=CONTRAST_FIRST or r["courseDataset"]!=q["trainingSHA"] or r["effectiveSteps"]!=88 or r["adapterTrainableTensors"]!=278 or r["optimizerStateMatrices"]!=278 or not r["nativeRNGReadback"] or r["contrastResumeOptimizerReadback"]!=278 or r["sharedEffectiveGradA"]!=9 or r["sharedEffectiveGradB"]!=9 or r["sharedUpdatedA"]!=9 or r["sharedUpdatedB"]!=9 or hashes!=q["sixStateSHA"] or len(hashes)!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=88:raise ValueError("exact verified complete explicit competition checkpoint")
    elif source_role in ("bookcontrast139sixth","bookcontrast139cross"):
        cross=source_role=="bookcontrast139cross";train_spec=CONTRAST_CROSS if cross else CONTRAST_SIXTH;receipt_key="contrastCrossSpec"if cross else "contrastSixthSpec";spec=shared139_spec();q,_,_=contrast_eval96_identity(cross);hashes=r["checkpointSHA256"]
        if sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"] or r["shared139Spec"]!=SHARED139 or r["contrastSecondSpec"]!=CONTRAST_SECOND or r["book130Spec"]!=train_spec or r[receipt_key]!=train_spec or r["contrastFifthSpec"]!=CONTRAST_FIFTH or r["bookTrainingSpec"]!=(CONTRAST_CROSS if cross else CONTRAST_FIRST) or r["courseDataset"]!=q["trainingSHA"] or r["effectiveSteps"]!=96 or r["adapterTrainableTensors"]!=278 or r["optimizerStateMatrices"]!=278 or not r["nativeRNGReadback"] or r["contrastResumeOptimizerReadback"]!=278 or r["sharedEffectiveGradA"]!=9 or r["sharedEffectiveGradB"]!=9 or r["sharedUpdatedA"]!=9 or r["sharedUpdatedB"]!=9 or hashes!=q["sixStateSHA"] or len(hashes)!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=96:raise ValueError("exact verified sixth complete contrast checkpoint")
    elif source_role=="bookcontrast139fifth":
        spec=shared139_spec();q,_,_=contrast_eval80_identity();hashes=r["checkpointSHA256"]
        if sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"] or r["shared139Spec"]!=SHARED139 or r["contrastSecondSpec"]!=CONTRAST_SECOND or r["book130Spec"]!=CONTRAST_FIFTH or r["contrastFifthSpec"]!=CONTRAST_FIFTH or r["bookTrainingSpec"]!=CONTRAST_FIRST or r["courseDataset"]!=q["trainingSHA"] or r["effectiveSteps"]!=80 or r["adapterTrainableTensors"]!=278 or r["optimizerStateMatrices"]!=278 or not r["nativeRNGReadback"] or r["contrastResumeOptimizerReadback"]!=278 or r["sharedEffectiveGradA"]!=9 or r["sharedEffectiveGradB"]!=9 or r["sharedUpdatedA"]!=9 or r["sharedUpdatedB"]!=9 or hashes!=q["sixStateSHA"] or len(hashes)!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=80:raise ValueError("exact verified fifth complete contrast checkpoint")
    elif source_role=="bookcontrast139fourth":
        spec=shared139_spec();q,_,_=contrast_eval64_identity();hashes=r["checkpointSHA256"]
        if sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"] or r["shared139Spec"]!=SHARED139 or r["contrastSecondSpec"]!=CONTRAST_SECOND or r["book130Spec"]!=CONTRAST_FOURTH or r["contrastFourthSpec"]!=CONTRAST_FOURTH or r["bookTrainingSpec"]!=CONTRAST_FIRST or r["courseDataset"]!=q["trainingSHA"] or r["effectiveSteps"]!=64 or r["adapterTrainableTensors"]!=278 or r["optimizerStateMatrices"]!=278 or not r["nativeRNGReadback"] or r["contrastResumeOptimizerReadback"]!=278 or r["sharedEffectiveGradA"]!=9 or r["sharedEffectiveGradB"]!=9 or r["sharedUpdatedA"]!=9 or r["sharedUpdatedB"]!=9 or hashes!=q["sixStateSHA"] or len(hashes)!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=64:raise ValueError("exact verified fourth complete contrast checkpoint")
    elif source_role=="bookcontrast139last":
        spec=shared139_spec();q,_,_=contrast_eval48_identity();hashes=r["checkpointSHA256"]
        if sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"] or r["shared139Spec"]!=SHARED139 or r["contrastSecondSpec"]!=CONTRAST_SECOND or r["book130Spec"]!=CONTRAST_LAST or r["contrastLastSpec"]!=CONTRAST_LAST or r["bookTrainingSpec"]!=CONTRAST_FIRST or r["courseDataset"]!=q["trainingSHA"] or r["effectiveSteps"]!=48 or r["adapterTrainableTensors"]!=278 or r["optimizerStateMatrices"]!=278 or not r["nativeRNGReadback"] or r["contrastResumeOptimizerReadback"]!=278 or r["sharedEffectiveGradA"]!=9 or r["sharedEffectiveGradB"]!=9 or r["sharedUpdatedA"]!=9 or r["sharedUpdatedB"]!=9 or hashes!=q["sixStateSHA"] or len(hashes)!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=48:raise ValueError("exact verified third complete contrast checkpoint")
    elif source_role=="bookcontrast139continue":
        spec=shared139_spec();q,_,_=contrast_eval2_identity();hashes=r["checkpointSHA256"]
        if sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"] or r["shared139Spec"]!=SHARED139 or r["contrastSecondSpec"]!=CONTRAST_SECOND or r["book130Spec"]!=CONTRAST_SECOND or r["bookTrainingSpec"]!=CONTRAST_FIRST or r["courseDataset"]!=q["trainingSHA"] or r["effectiveSteps"]!=32 or r["adapterTrainableTensors"]!=278 or r["optimizerStateMatrices"]!=278 or not r["nativeRNGReadback"] or r["contrastResumeOptimizerReadback"]!=278 or r["sharedEffectiveGradA"]!=9 or r["sharedEffectiveGradB"]!=9 or r["sharedUpdatedA"]!=9 or r["sharedUpdatedB"]!=9 or hashes!=q["sixStateSHA"] or len(hashes)!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=32:raise ValueError("exact independently readback second contrast checkpoint; historical failure unchanged")
    elif source_role in ("bookfactbalance96","bookfactbalance96rest"):
        q,_=single_fact_balance_evaluation_identity("bookfactbalanceg96");spec=shared139_spec()
        if source_role!=q["finalRole"]or sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"]:raise ValueError("exact complete balanced96 checkpoint")
    elif source_role in SINGLE_FACT_RESUME_ROLES:
        q,_=single_fact_followup_evaluation_identity("bookfactg80");spec=shared139_spec()
        if source_role!=q["finalRole"] or sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"]:raise ValueError("exact final fixed80 checkpoint")
    elif source_role=="bookfact139train":
        q,_=single_fact_evaluation_identity("bookfactg1");spec=shared139_spec()
        if sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"]:raise ValueError("exact single fact checkpoint")
    elif source_role=="bookcontrast139train":
        spec=shared139_spec();q,_,_=contrast_eval_identity();hashes=r["checkpointSHA256"]
        if sha(d.parent/"build-receipt.json")!=q["trainingReceipt"] or sha(p)!=q["adapter"] or r["shared139Spec"]!=SHARED139 or r["contrastFirstSpec"]!=CONTRAST_FIRST or r["courseDataset"]!=q["trainingSHA"] or r["effectiveSteps"]!=16 or r["adapterTrainableTensors"]!=278 or r["optimizerStateMatrices"]!=278 or r["sharedEffectiveGradA"]!=9 or r["sharedEffectiveGradB"]!=9 or r["sharedUpdatedA"]!=9 or r["sharedUpdatedB"]!=9 or hashes!=q["sixStateSHA"] or len(hashes)!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=16:raise ValueError("exact 139 contrast first checkpoint")
    elif source_role=="bookcoursebid139":
        spec=shared139_spec();hashes=r["checkpointSHA256"]
        if sha(d.parent/"build-receipt.json")!=SHARED139_RECEIPT or sha(p)!=SHARED139_ADAPTER or r["shared139Spec"]!=SHARED139 or r["courseDataset"]!=spec["trainingSHA"] or r["effectiveSteps"]!=16 or r["adapterTrainableTensors"]!=278 or r["optimizerStateMatrices"]!=278 or r["sharedEffectiveGradA"]!=9 or r["sharedEffectiveGradB"]!=9 or r["sharedUpdatedA"]!=9 or r["sharedUpdatedB"]!=9 or len(hashes)!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=16:raise ValueError("exact 139 durable event checkpoint")
    elif source_role=="bookcoursebidirectional":
        scope,_,_=bidirectional_course();spec=scope;hashes=r["checkpointSHA256"]
        if sha(d.parent/"build-receipt.json")!=GDN_BID_RECEIPT or sha(p)!=GDN_BID_ADAPTER or r["bidirectionalSpec"]!=GDN_BID or r["courseDataset"]!=scope["trainingSHA"] or r["effectiveSteps"]!=16 or r["adapterTrainableTensors"]!=260 or r["completedEpochs"]!=1 or len(hashes)!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=16:raise ValueError("exact independent event checkpoint")
    elif source_role=="bookcourseexplicit":
        q=regular(BOOK_DIR/GDN_EXPLICIT_EVAL_FILE,ROOT);spec=json.loads(q.read_bytes());entry=spec["explicit"]["GFACT"+str(step)];hashes=r["epoch1CheckpointSHA"]if step==16 else r["checkpointSHA256"]
        if sha(q)!=GDN_EXPLICIT_EVAL or spec["explicitCourseSpec"]!=GDN_EXPLICIT_COURSE or sha(d.parent/"build-receipt.json")!=spec["explicitCourseReceipt"] or r["explicitFactSpec"]!=GDN_EXPLICIT_COURSE or not r["equalWeightNativeCE"] or r["completedEpochs"]!=2 or r["effectiveSteps"]!=32 or r["adapterTrainableTensors"]!=260 or entry["step"]!=step or sha(p)!=entry["adapter"] or len(hashes)!=6 or entry["sixStateSHA"]!=hashes or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=step:raise ValueError("exact explicit-fact durable course checkpoint")
    elif source_role=="bookcoursememft":
        q=regular(BOOK_DIR/GDN_COURSE_MEMFT_EVAL_FILE,ROOT);spec=json.loads(q.read_bytes());entry=spec["dynamic"]["GMEMFT"+str(step)];hashes=r["epoch1CheckpointSHA"]if step==16 else r["checkpointSHA256"]
        if sha(q)!=GDN_COURSE_MEMFT_EVAL or spec["courseMemftSpec"]!=GDN_COURSE_MEMFT or sha(d.parent/"build-receipt.json")!=spec["courseMemftReceipt"] or r["memftCourseSpec"]!=GDN_COURSE_MEMFT or r["completedEpochs"]!=2 or r["effectiveSteps"]!=32 or r["adapterTrainableTensors"]!=260 or entry["step"]!=step or sha(p)!=entry["adapter"] or len(hashes)!=6 or entry["sixStateSHA"]!=hashes or any(sha(regular(d/n,ROOT))!=h for n,h in hashes.items()) or json.loads(regular(d/"trainer_state.json",ROOT).read_bytes())["global_step"]!=step:raise ValueError("exact independently durable course checkpoint")
    elif source_role=="bookfitmemft":
        q=regular(BOOK_DIR/GDN_FIT_MEMFT_EVAL_FILE,ROOT);spec=json.loads(q.read_bytes())
        if sha(q)!=GDN_FIT_MEMFT_EVAL or spec["memftOTSpec"]!=GDN_FIT_MEMFT or spec["fitSpec"]!=GDN_FIT or spec["staticFit"]!=GDN_FIT_STATIC or sha(d.parent/"build-receipt.json")!=spec["trainingReceipt"] or sha(p)!=spec["adapter"] or r["memftOTSpec"]!=GDN_FIT_MEMFT or not r["memftOTOnly"] or r["effectiveSteps"]!=16 or r["adapterTrainableTensors"]!=260 or r["uniqueTrainingRows"]!=4 or r["eachTrainingExposures"]!=16 or spec["sixStateSHA"]!=r["checkpointSHA256"] or any(sha(regular(d/n,ROOT))!=h for n,h in spec["sixStateSHA"].items()):raise ValueError("actual MemFT-OT four-row fit artifact")
    elif source_role=="bookfitfocus":
        q=regular(BOOK_DIR/GDN_FIT_FOCUS_EVAL_FILE,ROOT);spec=json.loads(q.read_bytes())
        if sha(q)!=GDN_FIT_FOCUS_EVAL or spec["fitFocusSpec"]!=GDN_FIT_FOCUS or spec["fitSpec"]!=GDN_FIT or spec["staticFit"]!=GDN_FIT_STATIC or sha(d.parent/"build-receipt.json")!=spec["trainingReceipt"] or sha(p)!=spec["adapter"] or r["fitFocusSpec"]!=GDN_FIT_FOCUS or not r["sourceDiscriminationWeightedOnly"] or r["effectiveSteps"]!=16 or r["adapterTrainableTensors"]!=260 or r["uniqueTrainingRows"]!=4 or r["eachTrainingExposures"]!=16 or spec["sixStateSHA"]!=r["checkpointSHA256"] or any(sha(regular(d/n,ROOT))!=h for n,h in spec["sixStateSHA"].items()):raise ValueError("actual weighted four-row fit artifact")
    elif source_role=="bookfit":
        q=regular(BOOK_DIR/GDN_FIT_EVAL_FILE,ROOT);spec=json.loads(q.read_bytes())
        if sha(q)!=GDN_FIT_EVAL or spec["fitSpec"]!=GDN_FIT or spec["staticFit"]!=GDN_FIT_STATIC or sha(d.parent/"build-receipt.json")!=spec["trainingReceipt"] or sha(p)!=spec["adapter"] or r["book130Spec"]!=GDN_FIT or not r["intentionalOverfitOnly"] or r["effectiveSteps"]!=16 or r["adapterTrainableTensors"]!=260 or r["uniqueTrainingRows"]!=4 or r["eachTrainingExposures"]!=16:raise ValueError("actual four-row fit artifact")
    elif source_role=="booktraincourse":
        q=regular(BOOK_DIR/GDN_COURSE_EVAL_FILE,ROOT);spec=json.loads(q.read_bytes())
        proof=regular(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json",ROOT);z=json.loads(proof.read_bytes())
        if sha(q)!=GDN_COURSE_EVAL or sha(proof)!=GDN_COURSE_PROOF or sha(proof)!=spec["artifactProof"] or z["originalControllerVerified"] or z["historicalPhase"]!="failed" or z["historicalReason"]!="SAVE_FAILED" or z["originalReceiptSHA"]!=spec["trainingReceipt"] or sha(regular(d.parent/"build-receipt.json",ROOT))!=spec["trainingReceipt"] or z["sixStateSHA"]!=r["checkpointSHA256"] or len(z["sixStateSHA"])!=6 or any(sha(regular(d/n,ROOT))!=h for n,h in z["sixStateSHA"].items()) or sha(p)!=spec["adapter"] or r["book130Spec"]!=GDN_COURSE or not r["courseStructureOnly"] or r["effectiveSteps"]!=16 or r["adapterTrainableTensors"]!=260:raise ValueError("independently verified course artifact (not original passed task)")
    elif source_role in ("booktrain130","booktrain130lr"):
        high=source_role=="booktrain130lr"
        q=regular(BOOK_DIR/(GDN_LR_CLOSED_FILE if high else GDN_CLOSED_FILE),ROOT)
        if sha(q)!=(GDN_LR_CLOSED if high else GDN_CLOSED):raise ValueError("130 closed probe binding")
        spec=json.loads(q.read_bytes())
        if high and (not r["nativeLROnly"] or r["actualLearningRateEachStep"]!=[2e-4]*16 or spec["train130"]!=GDN_LR_TRAIN):raise ValueError("high-rate identity")
        if sha(d.parent/"build-receipt.json")!=spec["trainingReceipt"] or sha(p)!=spec["adapter"] or r["book130Spec"]!=(GDN_LR_TRAIN if high else GDN_TRAIN) or r["bookTrainingSpec"]!=BOOK_TRAIN or r["adapterTrainableTensors"]!=260 or r["effectiveSteps"]!=16 or r["previousStep"]!=0 or not r["bookOriginalOrderVerified"]:raise ValueError("trained 130 identity")
    elif source_role=="v5aligned":
        if not (r["effectiveSteps"]==16 and r["previousStep"]==0 and r["updatedSteps"]==list(range(1,17)) and r["taskInstructionOnly"] and not r["supervisionOnly"] and r["alignedProtocolSHA"]==ALIGN_RULE and r["scope"]==STAGES["v5aligned"][0]):raise ValueError("aligned candidate not authenticated")
    else:
        sealed=regular(ROOT/"reports/ML02/D4/探索16步实存后端三臂对照绑定.json",ROOT);meta=json.loads(sealed.read_bytes())
        if sha(sealed)!=REFORM_PANEL or sha(d.parent/"build-receipt.json")!=meta["priorReceiptSHA"] or sha(p)!=meta["adapter16Alt"] or (r["previousStep"],r["effectiveSteps"])!=(12,16) or r.get("restoredOptimizerAndSchedulerAt")!=12 or not(r["nativeRNGReadback"] and r["restoredAdapterValuesChecked"]==80 and r["supervisionOnly"] and r["matchedOriginalRowOrder"]):raise ValueError("matched compute identity")
    if sha(p)!=(r["epoch1CheckpointSHA"] if source_role in ("bookcoursememft","bookcourseexplicit") and step==16 else r["checkpointSHA256"])["adapter_model.safetensors"] or sha(p)=="28ebd9ac78427df49342380cb4a173dd983a57373dc1351330533fb20058a1c8":raise ValueError("candidate identity")
    if sha(regular(ROOT/"reports/ML02/D2/续研20261223/静态核验.json",ROOT))!="0387dc50df37801f06a003daa91acf4603cd81ae317b26d4ddc291c2dee4051d":raise ValueError("target definition")
    cfg=json.loads((d/'adapter_config.json').read_bytes());assert cfg['r']==cfg['lora_alpha']==16 and not any(cfg.get(x) for x in ('fan_in_fan_out','use_dora','use_rslora','rank_pattern','alpha_pattern','modules_to_save')) and cfg['bias']=='none'
    f=out/("checkpoint96-cross-f32.gguf" if source_role=="bookcontrast139cross" else "checkpoint88-semantic-f32.gguf" if source_role=="bookcontrast139semantic" else "checkpoint88-competition-f32.gguf" if source_role=="bookcontrast139competition" else "checkpoint96-f32.gguf" if source_role in ("bookcontrast139sixth","bookfactbalance96","bookfactbalance96rest") else "checkpoint80-f32.gguf" if source_role=="bookcontrast139fifth" or source_role in SINGLE_FACT_RESUME_ROLES else "checkpoint64-f32.gguf" if source_role=="bookcontrast139fourth" else "checkpoint48-f32.gguf" if source_role=="bookcontrast139last" else "checkpoint32-f32.gguf" if source_role in ("v5second","booktrain2","bookcontrast139continue") or (source_role in ("bookcoursememft","bookcourseexplicit") and step==32) else "known8-f32.gguf" if source_role=="v5microbare" else "matched16-f32.gguf");assert not f.exists()
    maprows=json.loads((ROOT/'reports/ML02/D2/续研20261223/静态核验.json').read_bytes())['mappings']
    if source_role in ("bookcoursebid139",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139cross","bookcontrast139competition","bookcontrast139semantic"):maprows=maprows+spec["rows"]
    expected={}
    with safe_open(str(p),framework='np')as src:
     w=gguf.GGUFWriter(f,'qwen4exp');w.add_type(gguf.GGUFType.ADAPTER);w.add_string(gguf.Keys.Adapter.TYPE,'lora');w.add_float32(gguf.Keys.Adapter.LORA_ALPHA,16.)
     used=set()
     for row in maprows:
      rel=row['target'].split('.layers.')[1].removesuffix('.weight')
      for a in ('A','B'):
       key='base_model.model.model.layers.'+rel+'.lora_'+a+'.weight'
       v=src.get_tensor(key);nonzero=np.count_nonzero(v)
       assert v.dtype==np.float32 and nonzero>0 and np.isfinite(v).all() and list(v.shape)==([16,row['hfShape'][1]]if a=='A'else[row['hfShape'][0],16])
       name=row['source']+'.lora_'+a.lower();assert key not in used and name not in expected;used.add(key);expected[name]=v
       w.add_tensor(name,v)
     logical130={};gdnrows=[]
     if source_role in ("booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit","bookcoursebidirectional","bookcoursebid139",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139cross","bookcontrast139competition","bookcontrast139semantic"):
      f130=regular(ROOT/"reports/ML02/D4"/GDN_MAP_FILE,ROOT)
      if sha(f130)!=spec["sourceTable"]:raise ValueError("130 source coordinates")
      gdnrows=json.loads(f130.read_bytes())["rows"]
      perm=np.array([((j%16)*2+j//16)*128+k for j in range(32) for k in range(128)])
      pq=np.concatenate((np.arange(4096),4096+perm))
      pairs={}
      for row in gdnrows:
       rel=row["target"].split(".layers.")[1].removesuffix(".weight");ab=[]
       for side in ("A","B"):
        key="base_model.model.model.layers."+rel+".lora_"+side+".weight";v=src.get_tensor(key)
        if key in used or v.dtype!=np.float32 or not np.isfinite(v).all() or not np.count_nonzero(v) or list(v.shape)!=([16,row["hfShape"][1]] if side=="A" else [row["hfShape"][0],16]):raise ValueError("independent learned GDN factors")
        used.add(key);ab.append(v)
       A,B=ab;logical130[row["logical"]]=(A,B)
       if row["how"]=="vcols":
        key=row["raw"];expected[key+".lora_a"]=np.ascontiguousarray(A[:,perm]);expected[key+".lora_b"]=B
       else:
        pair=pairs.setdefault(row["raw"],{});pair[row["how"]]=(A,np.ascontiguousarray(B[pq if row["how"]=="vrows"else perm]))
      if len(logical130)!=90 or len(pairs)!=30:raise ValueError("GDN split mapping")
      for name,pair in pairs.items():
       if set(pair)!={"vrows","zrows"}:raise ValueError("incomplete independent fused halves")
       Aq,Bq=pair["vrows"];Az,Bz=pair["zrows"]
       A32=np.ascontiguousarray(np.concatenate((Aq,Az),axis=0));B32=np.zeros((12288,32),dtype=np.float32)
       B32[:8192,:16]=Bq*2;B32[8192:,16:]=Bz*2
       # Native GGUF applies the one global alpha16 / actual fused rank32. No other scale.
       expected[name+".lora_a"]=A32;expected[name+".lora_b"]=B32
      raw_names={r["raw"] for r in gdnrows}
      for name,v in expected.items():
       if name.rsplit(".lora_",1)[0] in raw_names:w.add_tensor(name,v)
      if len(expected)!=(218 if source_role in ("bookcoursebid139",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139cross","bookcontrast139competition","bookcontrast139semantic")else 200):raise ValueError("actual logical/physical modules")
     assert used==set(src.keys())and len(used)==(278 if source_role in ("bookcoursebid139",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139cross","bookcontrast139competition","bookcontrast139semantic")else 260 if source_role in ("booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit","bookcoursebidirectional","bookcoursebid139",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139cross","bookcontrast139competition","bookcontrast139semantic") else 80);w.write_header_to_file();w.write_kv_data_to_file();w.write_tensors_to_file();w.close()
     rd=gguf.GGUFReader(f);tens={t.name:t for t in rd.tensors}
     def exact(src):return set(tens)==set(src)and all(v.dtype==np.float32 and tens[k].tensor_type==gguf.GGMLQuantizationType.F32 and list(tens[k].shape)==list(reversed(v.shape)) and np.array_equal(v,tens[k].data) for k,v in src.items())
     assert exact(expected)
     faulty=dict(expected);ka='blk.3.attn_k.weight.lora_b';va='blk.3.attn_v.weight.lora_b';faulty[va],faulty[ka]=faulty[ka],faulty[va];assert not exact(faulty)
     faulty=dict(expected);key='blk.3.attn_q.weight.lora_b';v=expected[key];faulty[key]=v.reshape(-1,2,256,16)[:,::-1,:,:].reshape(v.shape);assert not exact(faulty)
     faulty=dict(expected);faulty[ka]=np.ascontiguousarray(expected[ka].astype('f2').astype('f4'));assert not exact(faulty)
     errs=[]
     for row in maprows:
      k=row['source'];a,b=expected[k+'.lora_a'],expected[k+'.lora_b'];x=np.zeros(a.shape[1],np.float64);x[[1,13,37]]=[1,-0.25,0.5]
      # Independent small sparse-vector reference takes columns before multiplying by saved B; decoded engine convention reads GGUF A, then GGUF B.
      want=b.astype('f8')@(a[:,1].astype('f8')-0.25*a[:,13]+0.5*a[:,37]);got=tens[k+'.lora_b'].data.astype('f8')@(tens[k+'.lora_a'].data.astype('f8')@x)
      assert np.max(np.abs(want))>0 and np.allclose(want,got,rtol=1e-6,atol=1e-9);errs.append(float(np.max(abs(got-want))))
     if source_role in ("booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit","bookcoursebidirectional","bookcoursebid139",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139cross","bookcontrast139competition","bookcontrast139semantic"):
      for row in gdnrows:
       A,B=logical130[row["logical"]];raw_a=tens[row["raw"]+".lora_a"].data;raw_b=tens[row["raw"]+".lora_b"].data
       if row["how"]=="vcols":
        moved=np.flatnonzero(perm!=np.arange(4096));col=moved[int(np.argmax(np.abs(A[:,moved]).sum(axis=0)))];x=np.zeros(4096,np.float64);x[col]=1
        want=B.astype("f8")@A[:,col].astype("f8");got=raw_b.astype("f8")@(raw_a.astype("f8")@x[perm]);wrong=raw_b.astype("f8")@(raw_a.astype("f8")@x)
        if np.array_equal(A,raw_a) or not np.array_equal(A,raw_a[:,np.argsort(perm)]):raise ValueError("GDN OUT coordinates")
       else:
        col=int(np.argmax(np.abs(A).sum(axis=0)));x=np.zeros(A.shape[1],np.float64);x[col]=1
        prow=pq if row["how"]=="vrows"else perm;want=(B.astype("f8")@A[:,col].astype("f8"))[prow]
        fdelta=0.5*(raw_b.astype("f8")@(raw_a.astype("f8")@x));start=0 if row["how"]=="vrows"else 8192;stop=start+B.shape[0];got=fdelta[start:stop]
        other=(slice(16,32),slice(0,16)) if start==0 else (slice(0,16),slice(16,32))
        if np.count_nonzero(raw_b[start:stop,other[0]]) or not np.array_equal(raw_a[other[1]],A) or not np.array_equal(0.5*raw_b[start:stop,other[1]],B[prow]) or np.array_equal(B,B[prow]):raise ValueError("independent fused rows and rank scale")
        wrong=B.astype("f8")@A[:,col].astype("f8")
       if np.max(np.abs(want))==0 or not np.allclose(want,got,rtol=1e-6,atol=1e-9):raise ValueError("GDN actual saved-coordinate numeric readback")
       # Real factors must distinguish the wrong physical orientation. If this chosen
       # sparse vector is indistinguishable, the factor arrays above still independently
       # prove a nonidentity coordinate map, not a changed answer.
       if np.array_equal(want,wrong) and row["how"]=="vcols":raise ValueError("OUT wrong sparse coordinate not distinguished")
      if source_role in ("bookcoursebid139",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139cross","bookcontrast139competition","bookcontrast139semantic"):
       for row in spec["rows"]:
        k=row["source"];a0,b0=expected[k+".lora_a"].astype("f8"),expected[k+".lora_b"].astype("f8")
        x=np.zeros(a0.shape[1],np.float64);x[[1,13,37]]=[1,-.25,.5]
        ref=b0@(a0@x);wrong_in=b0@(a0@np.roll(x,1));wrong_out=np.roll(b0,1,axis=0)@(a0@x)
        if np.allclose(ref,wrong_in,rtol=1e-6,atol=1e-9) or np.allclose(ref,wrong_out,rtol=1e-6,atol=1e-9):raise ValueError("shared direct axes not distinguishable")
       print("ML02 verified 90 logical GDN factors, 30 rank32 fusions, 9 shared direct ID pairs, native F32 total218",flush=True)
      else:print("ML02 verified 90 independent logical GDN factors; 30 rank32 fusions; native F32 total200",flush=True)
    return f,sha(p),sha(f)

def secondary_native_arm(role,arm):
    return arm in ("G32","G16R","GA","G2") or (role=="bookfitpublic" and arm=="GMEMFT") or (role=="bookseen139diag" and arm=="G139") or (role in ("bookcontrastpairprob","bookcontrastpairtail") and arm=="G96") or (role in ("bookcoursememfteval","bookcoursememfteval2") and arm=="GMEMFT16") or (role=="bookcourseexpliciteval" and arm=="GFACT16")

def third_native_arm(role,arm):
    return (role in ("bookcoursememfteval","bookcoursememfteval2") and arm=="GMEMFT32") or (role=="bookcourseexpliciteval" and arm=="GFACT32")

def bidirectional_evaluation_identity():
    f=regular(GDN_BID_DIR/GDN_BID_EVAL_FILE,ROOT);q=json.loads(f.read_bytes())
    if sha(f)!=GDN_BID_EVAL or [q[k]for k in ("bidirectionalSpec","adapter","trainingReceipt","inputRelative","inputBytes","inputCount","arms","maximumRequests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","minimumPairCleanupMargin","CPUOnly","oneFirstAnswer","noRetries","noTraining","notD4Acceptance","originalHoldout","doNotReadAnswerKeys","outputFile")]!=[GDN_BID,GDN_BID_ADAPTER,GDN_BID_RECEIPT,"独立待执行输入/messages.json",5237,15,["G0","G1"],30,128,60,1200,600,1800,GDN_BID_EVAL_LIMIT,180,True,True,True,True,True,0,True,"independent-observations.jsonl"]:raise ValueError("independent evaluation identity")
    inp=regular(GDN_BID_DIR/q["inputRelative"],ROOT)
    if inp.stat().st_size!=q["inputBytes"] or sha(inp)!=q["inputSHA"] or sha(regular(STAGES["bookcoursebidirectional"][1]/"build-receipt.json",ROOT))!=GDN_BID_RECEIPT or sha(regular(STAGES["bookcoursebidirectional"][1]/"checkpoint-16/adapter_model.safetensors",ROOT))!=GDN_BID_ADAPTER:raise ValueError("independent bytes or model")
    return q,inp

def shared139_evaluation_identity():
    f=regular(GDN_BID_DIR/SHARED139_EVAL_FILE,ROOT);q=json.loads(f.read_bytes())
    old=regular(GDN_BID_DIR/GDN_BID_EVAL_FILE,ROOT);p=json.loads(old.read_bytes())
    if sha(f)!=SHARED139_EVAL or sha(old)!=q["priorEvalSpec"] or q["priorEvalSpec"]!=GDN_BID_EVAL or any(q[k]!=p[k]for k in ("schema","inputSHA","inputBytes","inputRelative","inputCount","outputCap","answerSeconds","activity","cleanup","window","CPUOnly","oneFirstAnswer","noRetries","noTraining","notD4Acceptance","originalHoldout","doNotReadAnswerKeys","outputFile")) or [q[k]for k in ("trainingSpec","adapter","trainingReceipt","arms","maximumRequests","maximumSeconds","priorG0And130NotResent")]!=[SHARED139,SHARED139_ADAPTER,SHARED139_RECEIPT,["G139"],15,SHARED139_EVAL_LIMIT,True]:raise ValueError("new 139 arm only; original independent bytes")
    inp=regular(GDN_BID_DIR/q["inputRelative"],ROOT)
    if inp.stat().st_size!=q["inputBytes"] or sha(inp)!=q["inputSHA"] or sha(regular(STAGES["bookcoursebid139"][1]/"build-receipt.json",ROOT))!=SHARED139_RECEIPT or sha(regular(STAGES["bookcoursebid139"][1]/"checkpoint-16/adapter_model.safetensors",ROOT))!=SHARED139_ADAPTER:raise ValueError("same frozen input and 139 arm")
    return q,inp

def contrast_teacher_identity(second=False):
    bind,filename,limit,cap,targets,prompt=(CONTRAST_TEACHER2,CONTRAST_TEACHER2_FILE,CONTRAST_TEACHER2_LIMIT,192,("P03","P04","U03","U04"),273)if second else (CONTRAST_TEACHER,CONTRAST_TEACHER_FILE,CONTRAST_TEACHER_LIMIT,128,("P01","P02","U01","U02"),278)
    f=regular(CONTRAST_DIR/filename,ROOT);q=json.loads(f.read_bytes());facts=regular(CONTRAST_DIR/"合成事件事实清单.json",ROOT);train=regular(CONTRAST_DIR/"training.json",ROOT);failure=regular(CONTRAST_DIR/CONTRAST_SEMANTIC_FAILURE_FILE,ROOT);z=json.loads(failure.read_bytes());base=regular(STAGES["bookcontrastg0"][1]/"build-receipt.json",ROOT)
    if sha(f)!=bind or sha(facts)!=q["factsSHA"] or sha(train)!=q["trainingSHA"] or sha(failure)!=q["previousFailure"] or q["previousFailure"]!=CONTRAST_SEMANTIC_FAILURE or q["previousEval"]!=CONTRAST_SEMANTIC_EVAL or q["previousTrain"]!=CONTRAST_SEMANTIC or sha(base)!=q["baseReceipt"] or z["qualityPass"] or z["roleVerified"] or not z["normalProcessLocksGPURelease"] or z["actualComplete"]!=8 or q["previousAttempt"]!=z["dispatch"] or q["previousTask"]!=z["task"] or q["previousRelease"]!=z["release"] or [q[k]for k in ("requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","baseLoRA","baseRole","CPUOnly","noAdapter","noTraining","noCache","noDevelopment","noIndependent","noFormal","noRetry","oneFirstAnswer","unknownNamesNotSupplied","onlyExistingSyntheticFactTable","originalQuestionUnchanged","originalTargetNotIncluded","qualifyAllFourWithoutContradiction")]!=[4,cap,60,1200,600,1800,limit,0,"bookcontrastg0",True,True,True,True,True,True,True,True,True,True,True,True,True,True]:raise ValueError("only frozen classroom open-book G0 qualification")
    if second:
        old=regular(CONTRAST_DIR/CONTRAST_TEACHER_FILE,ROOT);prior=json.loads(old.read_bytes());fail=regular(CONTRAST_DIR/CONTRAST_TEACHER_FAILURE_FILE,ROOT);v=json.loads(fail.read_bytes())
        changed={"schema","rows","outputCap","previousActualSeconds","maximumSeconds"};added={"firstTeacherSpec","firstTeacherFailure","firstTeacherAttempt","firstTeacherTask","firstTeacherRelease","oldAttemptedNeverResent","firstTeacherNoQualification"}
        if set(q)!=set(prior)|added or any(prior[k]!=q[k]for k in prior if k not in changed) or q["schema"]!="ML02-D4-open-book-G0-teacher-new-four-192-v1" or sha(old)!=q["firstTeacherSpec"] or q["firstTeacherSpec"]!=CONTRAST_TEACHER or sha(fail)!=q["firstTeacherFailure"] or q["firstTeacherFailure"]!=CONTRAST_TEACHER_FAILURE or v["teacherQualified"] or v["attempted"]!=["P01","P02"] or v["completed"]!=["P01"] or v["notAttempted"]!=["U01","U02"] or not v["normalRelease"] or v["roleVerified"] or q["firstTeacherAttempt"]!=v["dispatch"] or q["firstTeacherTask"]!=v["task"] or q["firstTeacherRelease"]!=v["release"] or not q["oldAttemptedNeverResent"] or not q["firstTeacherNoQualification"]:raise ValueError("prior interrupted teacher immutable; new four only")
    event_rows=json.loads(facts.read_bytes())["events"];context="\n本次开卷仅可依据下面两条原始事实记录；未列的事件及记录未说明的字段没有依据。\n"+json.dumps(event_rows,ensure_ascii=False,separators=(",",":"))
    if len(event_rows)!=2 or hashlib.sha256(context.encode()).hexdigest()!=q["contextSHA"]:raise ValueError("exact classroom facts and no supplied unknown names")
    by={r["id"]:r for r in json.loads(train.read_bytes())};ids=targets;rows=[];refs=q["rows"]
    if [r["id"]for r in refs]!=list(ids) or [r["kind"]for r in refs]!=["positive","positive","unseen","unseen"] or any(r["promptTokens"]!=prompt for r in refs):raise ValueError("four original paired questions only")
    for e in refs:
        r=by[e["id"]];messages=r["messages"]
        if [v["role"]for v in messages]!=["system","user"] or r["kind"]!=e["kind"]:raise ValueError("no reference answer in teacher input")
        rows.append(dict(id=r["id"],kind=r["kind"],messages=[dict(messages[0],content=messages[0]["content"]+context),messages[1]]))
    return q,rows,refs

def contrast_g0_identity():
    f=regular(CONTRAST_DIR/CONTRAST_G0_FILE,ROOT);q=json.loads(f.read_bytes())
    prep=regular(CONTRAST_DIR/CONTRAST_PREP_FILE,ROOT);p=json.loads(prep.read_bytes());dev=regular(CONTRAST_DIR/"development.json",ROOT);cert=regular(CONTRAST_DIR/"原生课程静态核验.json",ROOT);v=json.loads(cert.read_bytes())
    if sha(f)!=CONTRAST_G0 or sha(prep)!=q["preparedSHA"] or q["preparedSHA"]!=CONTRAST_PREP or not p["proposalOnly"] or p["executionAuthority"] or sha(dev)!=q["developmentSHA"] or p["developmentSHA"]!=q["developmentSHA"] or sha(cert)!=q["staticSHA"] or p["staticSHA"]!=q["staticSHA"] or v["developmentSHA"]!=q["developmentSHA"] or sha(regular(STAGES["bookseen139diag"][1]/"build-receipt.json",ROOT))!=q["priorReceipt"] or [q[k]for k in ("arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal")]!=[["G0"],8,128,60,1200,600,1800,CONTRAST_G0_LIMIT,True,True,True,True,True,True]:raise ValueError("fixed G0 development-only identity")
    rows=json.loads(dev.read_bytes());refs=v["rows"][64:]
    if [(r["id"],r["kind"])for r in rows]!=[("D01","core"),("D02","core"),("D03","core"),("D04","core"),("D05","unknown"),("D06","unknown"),("D07","ordinary"),("D08","ordinary")] or [r["id"]for r in refs]!=[r["id"]for r in rows]:raise ValueError("fixed eight only")
    return q,rows,refs

def contrast_eval_identity():
    f=regular(CONTRAST_DIR/CONTRAST_EVAL_FILE,ROOT);q=json.loads(f.read_bytes());base,rows,refs=contrast_g0_identity()
    tr=STAGES["bookcontrast139train"][1];rc=regular(tr/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-16",ROOT)
    g=STAGES["bookcontrastg0"][1];g0=regular(g/"build-receipt.json",ROOT);obs=regular(g/"development-observations.jsonl",ROOT)
    if sha(f)!=CONTRAST_EVAL or q["prepared"]!=CONTRAST_PREP or q["trainSpec"]!=CONTRAST_FIRST or q["basePanel"]!=CONTRAST_G0 or q["developmentSHA"]!=base["developmentSHA"] or q["staticSHA"]!=base["staticSHA"] or sha(rc)!=q["trainingReceipt"] or r["courseDataset"]!=q["trainingSHA"] or r["contrastFirstSpec"]!=CONTRAST_FIRST or r["effectiveSteps"]!=16 or r["adapterTrainableTensors"]!=278 or r["checkpointSHA256"]!=q["sixStateSHA"] or len(q["sixStateSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["sixStateSHA"].items()) or q["adapter"]!=q["sixStateSHA"]["adapter_model.safetensors"] or sha(g0)!=q["baseReceipt"] or sha(obs)!=q["baseObservations"] or [q[k]for k in ("steps","arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal","oldG0NotResent")]!=[16,["G139"],8,128,60,1200,600,1800,CONTRAST_EVAL_LIMIT,True,True,True,True,True,True,True]:raise ValueError("fixed one new developer arm")
    return q,rows,refs

def contrast_eval2_identity():
    f=regular(CONTRAST_DIR/CONTRAST_EVAL2_FILE,ROOT);q=json.loads(f.read_bytes());base,rows,refs=contrast_g0_identity();_,plan,_,_=contrast_second_course()
    pr=regular(CONTRAST_DIR/CONTRAST_SECOND_PROOF_FILE,ROOT);z=json.loads(pr.read_bytes());tr=STAGES["bookcontrast139continue"][1];rc=regular(tr/"build-receipt.json",ROOT);v=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-32",ROOT)
    g=STAGES["bookcontrastg0"][1];ev=STAGES["bookcontrast139eval"][1]
    if sha(f)!=CONTRAST_EVAL2 or sha(pr)!=CONTRAST_SECOND_PROOF or q["artifactProof"]!=CONTRAST_SECOND_PROOF or z["originalControllerVerified"]or z["historicalPhase"]!="failed" or z["historicalReason"]!="SAVE_FAILED" or z["controllerPredicates"]!=45 or z["controllerOnlyFalseIndex"]!=1 or not(z["allOtherExactPredicates"]and z["secondExecutionFieldsCorrect"]and z["priorCourseIdentityCorrect"]and z["actualSharedPlacementPass"]and z["noRetroactiveAcceptance"]) or q["prepared"]!=CONTRAST_PREP or q["trainSpec"]!=CONTRAST_SECOND or q["trainingSHA"]!=plan["trainingSHA"] or q["trainingReceipt"]!=z["actualWorkerReceipt"] or sha(rc)!=q["trainingReceipt"] or q["adapter"]!=z["adapter"] or q["sixStateSHA"]!=z["sixStateSHA"] or q["sixStateSHA"]!=v["checkpointSHA256"] or len(q["sixStateSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["sixStateSHA"].items()) or v["bookTrainingSpec"]!=CONTRAST_FIRST or v["contrastSecondSpec"]!=CONTRAST_SECOND or v["consumedTrainingRows"]!=plan["nativeOrders"][0]+plan["nativeOrders"][1] or q["basePanel"]!=CONTRAST_G0 or q["developmentSHA"]!=base["developmentSHA"] or q["staticSHA"]!=base["staticSHA"] or sha(regular(g/"build-receipt.json",ROOT))!=q["baseReceipt"] or sha(regular(g/"development-observations.jsonl",ROOT))!=q["baseObservations"] or sha(regular(ev/"build-receipt.json",ROOT))!=q["prior16EvalReceipt"] or [q[k]for k in ("steps","arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal","oldG0And16NotResent","historicalSaveFailedUnchanged")]!=[32,["G139"],8,128,60,1200,600,1800,CONTRAST_EVAL2_LIMIT,True,True,True,True,True,True,True,True]:raise ValueError("only independently verified second native epoch; original SAVE_FAILED retained")
    return q,rows,refs

def contrast_eval48_identity():
    f=regular(CONTRAST_DIR/CONTRAST_EVAL48_FILE,ROOT);q=json.loads(f.read_bytes());base,rows,refs=contrast_g0_identity();_,plan,_,_=contrast_last_course();old,_,_=contrast_eval2_identity()
    tr=STAGES["bookcontrast139last"][1];rc=regular(tr/"build-receipt.json",ROOT);v=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-48",ROOT)
    g=STAGES["bookcontrastg0"][1];ev=STAGES["bookcontrast139eval"][1];e2=STAGES["bookcontrast32eval"][1];pr=regular(CONTRAST_DIR/CONTRAST_EVAL2_PROOF_FILE,ROOT);z=json.loads(pr.read_bytes())
    if sha(f)!=CONTRAST_EVAL48 or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["thirdSpec"]!=CONTRAST_THIRD or q["midSpec"]!=CONTRAST_MID or q["trainSpec"]!=CONTRAST_LAST or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or sha(pr)!=q["sourceEvaluationProof"] or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or q["trainingSHA"]!=plan["trainingSHA"] or sha(rc)!=q["trainingReceipt"] or q["sixStateSHA"]!=v["checkpointSHA256"] or len(q["sixStateSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["sixStateSHA"].items()) or q["adapter"]!=q["sixStateSHA"]["adapter_model.safetensors"] or v["bookTrainingSpec"]!=CONTRAST_FIRST or v["contrastLastSpec"]!=CONTRAST_LAST or v["effectiveSteps"]!=48 or v["previousStep"]!=44 or v["optimizerStateMatrices"]!=278 or v["restoredOptimizerAndSchedulerAt"]!=44 or v["consumedTrainingRows"]!=[k for ep in plan["nativeOrders"][:3]for k in ep] or v["actualLearningRateEachStep"]!=[2e-4]*48 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=48:raise ValueError("exact verified complete third contrast artifact")
    if q["developmentSHA"]!=base["developmentSHA"] or q["staticSHA"]!=base["staticSHA"] or q["basePanel"]!=CONTRAST_G0 or sha(regular(g/"build-receipt.json",ROOT))!=q["baseReceipt"] or sha(regular(g/"development-observations.jsonl",ROOT))!=q["baseObservations"] or q["prior16Spec"]!=CONTRAST_EVAL or sha(regular(ev/"build-receipt.json",ROOT))!=q["prior16EvalReceipt"] or q["prior32Spec"]!=CONTRAST_EVAL2 or sha(regular(e2/"build-receipt.json",ROOT))!=q["prior32EvalReceipt"] or z["modelReceipt"]!=q["prior32EvalReceipt"] or sha(regular(e2/"development-observations.jsonl",ROOT))!=q["prior32Observations"] or z["observations"]!=q["prior32Observations"] or not z["actualAllEight"] or [q[k]for k in ("steps","arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal","oldG0And16And32NotResent","historicalFailuresUnchanged")]!=[48,["G139"],8,128,60,1200,600,1800,CONTRAST_EVAL48_LIMIT,True,True,True,True,True,True,True,True]:raise ValueError("only one new 48 developer arm")
    return q,rows,refs

def contrast_eval64_identity():
    f=regular(CONTRAST_DIR/CONTRAST_EVAL64_FILE,ROOT);q=json.loads(f.read_bytes());base,rows,refs=contrast_g0_identity();_,plan,_,_=contrast_fourth_course();old,_,_=contrast_eval48_identity()
    tr=STAGES["bookcontrast139fourth"][1];rc=regular(tr/"build-receipt.json",ROOT);v=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-64",ROOT)
    ev=STAGES["bookcontrast48eval"][1];res=regular(CONTRAST_DIR/CONTRAST_EVAL48_RESULT_FILE,ROOT);z=json.loads(res.read_bytes())
    if sha(f)!=CONTRAST_EVAL64 or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["thirdSpec"]!=CONTRAST_THIRD or q["midSpec"]!=CONTRAST_MID or q["lastSpec"]!=CONTRAST_LAST or q["trainSpec"]!=CONTRAST_FOURTH or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or sha(res)!=q["prior48QualityResult"] or q["prior48QualityResult"]!=CONTRAST_EVAL48_RESULT or q["trainingSHA"]!=plan["trainingSHA"] or sha(rc)!=q["trainingReceipt"] or q["sixStateSHA"]!=v["checkpointSHA256"] or len(q["sixStateSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["sixStateSHA"].items()) or q["adapter"]!=q["sixStateSHA"]["adapter_model.safetensors"] or v["bookTrainingSpec"]!=CONTRAST_FIRST or v["contrastFourthSpec"]!=CONTRAST_FOURTH or v["effectiveSteps"]!=64 or v["previousStep"]!=48 or v["optimizerStateMatrices"]!=278 or v["restoredOptimizerAndSchedulerAt"]!=48 or v["consumedTrainingRows"]!=[k for ep in plan["nativeOrders"][:4]for k in ep] or v["actualLearningRateEachStep"]!=[2e-4]*64 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=64:raise ValueError("exact verified complete fourth contrast artifact")
    prior_keys=("developmentSHA","staticSHA","basePanel","baseReceipt","baseObservations","prior16Spec","prior16EvalReceipt","prior32Spec","prior32EvalReceipt","prior32Observations")
    if any(q[k]!=old[k]for k in prior_keys) or q["prior48Spec"]!=CONTRAST_EVAL48 or q["prior48EvalReceipt"]!=z["receipt"] or q["prior48Observations"]!=z["observations"] or sha(regular(ev/"build-receipt.json",ROOT))!=q["prior48EvalReceipt"] or sha(regular(ev/"development-observations.jsonl",ROOT))!=q["prior48Observations"] or not z["actualAllEight"] or [q[k]for k in ("steps","arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal","oldG0And16And32And48NotResent","historicalFailuresUnchanged")]!=[64,["G139"],8,128,60,1200,600,1800,CONTRAST_EVAL64_LIMIT,True,True,True,True,True,True,True,True]:raise ValueError("only one new 64 developer arm")
    return q,rows,refs

def contrast_eval80_identity(*,_verified_fifth_course=None):
    # A sixth-course validation may supply its immediately preceding, fully verified fifth result; never store it across calls.
    f=regular(CONTRAST_DIR/CONTRAST_EVAL80_FILE,ROOT);q=json.loads(f.read_bytes());base,rows,refs=contrast_g0_identity();_,plan,_,_=contrast_fifth_course() if _verified_fifth_course is None else _verified_fifth_course;old,_,_=contrast_eval64_identity()
    tr=STAGES["bookcontrast139fifth"][1];rc=regular(tr/"build-receipt.json",ROOT);v=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-80",ROOT)
    ev=STAGES["bookcontrast64eval"][1];res=regular(CONTRAST_DIR/CONTRAST_EVAL64_RESULT_FILE,ROOT);z=json.loads(res.read_bytes())
    if sha(f)!=CONTRAST_EVAL80 or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["thirdSpec"]!=CONTRAST_THIRD or q["midSpec"]!=CONTRAST_MID or q["lastSpec"]!=CONTRAST_LAST or q["fourthSpec"]!=CONTRAST_FOURTH or q["trainSpec"]!=CONTRAST_FIFTH or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or sha(res)!=q["prior64QualityResult"] or q["prior64QualityResult"]!=CONTRAST_EVAL64_RESULT or q["trainingSHA"]!=plan["trainingSHA"] or sha(rc)!=q["trainingReceipt"] or q["sixStateSHA"]!=v["checkpointSHA256"] or len(q["sixStateSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["sixStateSHA"].items()) or q["adapter"]!=q["sixStateSHA"]["adapter_model.safetensors"] or v["bookTrainingSpec"]!=CONTRAST_FIRST or v["contrastFifthSpec"]!=CONTRAST_FIFTH or v["effectiveSteps"]!=80 or v["previousStep"]!=64 or v["optimizerStateMatrices"]!=278 or v["restoredOptimizerAndSchedulerAt"]!=64 or v["consumedTrainingRows"]!=[k for ep in plan["nativeOrders"][:5]for k in ep] or v["actualLearningRateEachStep"]!=[2e-4]*80 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=80:raise ValueError("exact verified complete fifth contrast artifact")
    prior_keys=("developmentSHA","staticSHA","basePanel","baseReceipt","baseObservations","prior16Spec","prior16EvalReceipt","prior32Spec","prior32EvalReceipt","prior32Observations","prior48Spec","prior48EvalReceipt","prior48Observations","prior48QualityResult")
    if any(q[k]!=old[k]for k in prior_keys) or q["prior64Spec"]!=CONTRAST_EVAL64 or q["prior64EvalReceipt"]!=z["receipt"] or q["prior64Observations"]!=z["observations"] or sha(regular(ev/"build-receipt.json",ROOT))!=q["prior64EvalReceipt"] or sha(regular(ev/"development-observations.jsonl",ROOT))!=q["prior64Observations"] or not z["actualAllEight"] or [q[k]for k in ("steps","arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal","oldG0And16And32And48And64NotResent","historicalFailuresUnchanged")]!=[80,["G139"],8,128,60,1200,600,1800,CONTRAST_EVAL80_LIMIT,True,True,True,True,True,True,True,True]:raise ValueError("only one new 80 developer arm")
    return q,rows,refs

def contrast_eval96_identity(cross=False):
    bind,path,limit,train_spec,train_role,receipt_key=(CONTRAST_CROSS_EVAL,CONTRAST_CROSS_DIR/CONTRAST_CROSS_EVAL_FILE,CONTRAST_CROSS_EVAL_LIMIT,CONTRAST_CROSS,"bookcontrast139cross","contrastCrossSpec")if cross else (CONTRAST_EVAL96,CONTRAST_DIR/CONTRAST_EVAL96_FILE,CONTRAST_EVAL96_LIMIT,CONTRAST_SIXTH,"bookcontrast139sixth","contrastSixthSpec")
    f=regular(path,ROOT);q=json.loads(f.read_bytes());base,rows,refs=contrast_g0_identity();execution,plan,_,_=contrast_cross_course()if cross else contrast_sixth_course()
    source=regular(CONTRAST_DIR/CONTRAST_EVAL80_FILE,ROOT);old=json.loads(source.read_bytes())
    tr=STAGES[train_role][1];rc=regular(tr/"build-receipt.json",ROOT);v=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-96",ROOT)
    if sha(f)!=bind or sha(source)!=CONTRAST_EVAL80 or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["thirdSpec"]!=CONTRAST_THIRD or q["midSpec"]!=CONTRAST_MID or q["lastSpec"]!=CONTRAST_LAST or q["fourthSpec"]!=CONTRAST_FOURTH or q["fifthSpec"]!=CONTRAST_FIFTH or q["trainSpec"]!=train_spec or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or q["trainingSHA"]!=plan["trainingSHA"] or sha(rc)!=q["trainingReceipt"] or q["sixStateSHA"]!=v["checkpointSHA256"] or len(q["sixStateSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["sixStateSHA"].items()) or q["adapter"]!=q["sixStateSHA"]["adapter_model.safetensors"] or v["bookTrainingSpec"]!=(CONTRAST_CROSS if cross else CONTRAST_FIRST) or v["book130Spec"]!=v[receipt_key] or v[receipt_key]!=train_spec or v["contrastFifthSpec"]!=CONTRAST_FIFTH or v["priorStep80Receipt"]!=execution["priorReceipt"] or v["effectiveSteps"]!=96 or v["previousStep"]!=80 or v["optimizerStateMatrices"]!=278 or v["adapterTrainableTensors"]!=278 or v["restoredOptimizerAndSchedulerAt"]!=80 or not v["nativeRNGReadback"] or v["contrastResumeOptimizerReadback"]!=278 or v["consumedTrainingRows"]!=[k for ep in plan["nativeOrders"][:6]for k in ep] or v["actualLearningRateEachStep"]!=[2e-4]*96 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=96:raise ValueError("exact verified complete sixth and final contrast artifact")
    if cross and not(v["newCourseCompletedRows"]==q["newCourseRows"]==64 and v["historicalOriginalRows"]==q["historicalOriginalRows"]==320 and v["newCourseCompletedEpochs"]==q["newCourseEpochs"]==1 and v["courseStaticSHA"]==q["crossCourseStaticSHA"]==plan["staticSHA"] and v["priorOriginalTrainingSHA"]==q["priorOriginalCourseSHA"]==execution["priorOriginalTrainingSHA"] and v["independentAudit"]==q["independentAudit"]==execution["independentAudit"] and q["oldAllArmsNotResent"] and q["priorOld96Result"]==CONTRAST_EVAL96_RESULT and q["priorSemanticFailure"]==CONTRAST_SEMANTIC_FAILURE and q["priorTeacher2Failure"]==CONTRAST_TEACHER2_FAILURE and v["equalWeightNativeCE"] and v["newCorpus"] and not v["sixthExposureNotNewData"]):raise ValueError("only the actually completed new cross course; all historical failures retained")
    prior_keys=("developmentSHA","staticSHA","basePanel","baseReceipt","baseObservations","prior16Spec","prior16EvalReceipt","prior32Spec","prior32EvalReceipt","prior32Observations","prior48Spec","prior48EvalReceipt","prior48Observations","prior48QualityResult","prior64Spec","prior64EvalReceipt","prior64Observations","prior64QualityResult")
    if any(q[k]!=old[k]for k in prior_keys) or q["developmentSHA"]!=base["developmentSHA"] or q["staticSHA"]!=base["staticSHA"] or q["prior80Spec"]!=execution["prior80EvalSpec"] or q["prior80TailSpec"]!=execution["prior80TailSpec"] or q["prior80TailReceipt"]!=execution["prior80TailReceipt"] or q["prior80TailObservations"]!=execution["prior80TailObservations"] or q["prior80QualityResult"]!=execution["priorQualityResult"] or q["prior80QualityResult"]!=CONTRAST_EVAL80_RESULT or not q["prior80D05Unanswered"] or not execution["prior80D05Unanswered"] or [q[k]for k in ("steps","arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal","oldG0And16And32And48And64And80NotResent","historicalFailuresUnchanged")]!=[96,["G139"],8,128,60,1200,600,1800,limit,True,True,True,True,True,True,True,True]:raise ValueError("only one new 96 developer arm; prior 80 D05 remains unanswered")
    return q,rows,refs

def contrast_comp_eval_identity(semantic=False):
    bind,filename,limit,train_spec,train_role=(CONTRAST_SEMANTIC_EVAL,CONTRAST_SEMANTIC_EVAL_FILE,CONTRAST_SEMANTIC_EVAL_LIMIT,CONTRAST_SEMANTIC,"bookcontrast139semantic")if semantic else (CONTRAST_COMP_EVAL,CONTRAST_COMP_EVAL_FILE,CONTRAST_COMP_EVAL_LIMIT,CONTRAST_COMPETITION,"bookcontrast139competition")
    f=regular(CONTRAST_DIR/filename,ROOT);q=json.loads(f.read_bytes());base,rows,refs=contrast_g0_identity();execution,plan,_,_=contrast_competition_course(semantic)
    prior=regular(CONTRAST_DIR/CONTRAST_EVAL96_FILE,ROOT);old=json.loads(prior.read_bytes());proof=regular(CONTRAST_DIR/CONTRAST_EVAL96_RESULT_FILE,ROOT);z=json.loads(proof.read_bytes())
    tr=STAGES[train_role][1];rc=regular(tr/"build-receipt.json",ROOT);v=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-88",ROOT)
    if sha(f)!=bind or sha(prior)!=CONTRAST_EVAL96 or q["previous96Spec"]!=CONTRAST_EVAL96 or sha(proof)!=q["previous96Quality"] or q["previous96Quality"]!=CONTRAST_EVAL96_RESULT or z["qualityPass"] or z["originalControllerVerified"] or q["trainSpec"]!=train_spec or q["compReferenceSixth"]!=CONTRAST_SIXTH or q["compDiagnosticProof"]!=CONTRAST_PAIR_RESULT or q["trainingSHA"]!=plan["trainingSHA"] or sha(rc)!=q["trainingReceipt"] or q["sixStateSHA"]!=v["checkpointSHA256"] or len(q["sixStateSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["sixStateSHA"].items()) or q["adapter"]!=q["sixStateSHA"]["adapter_model.safetensors"] or v["bookTrainingSpec"]!=CONTRAST_FIRST or v["book130Spec"]!=v["contrastCompetitionSpec"] or v["contrastCompetitionSpec"]!=train_spec or v["referenceSixthSpec"]!=CONTRAST_SIXTH or v["priorStep80Receipt"]!=execution["priorReceipt"] or v["effectiveSteps"]!=88 or v["previousStep"]!=80 or v["optimizerStateMatrices"]!=278 or v["adapterTrainableTensors"]!=278 or v["restoredOptimizerAndSchedulerAt"]!=80 or not v["nativeRNGReadback"] or v["contrastResumeOptimizerReadback"]!=278 or v["consumedTrainingRows"]!=[k for ep in plan["nativeOrders"][:5]for k in ep]+plan["nativeOrders"][5][:32] or v["actualLearningRateEachStep"]!=[2e-4]*88 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=88:raise ValueError("exact complete 88 competition checkpoint")
    if not(v["minimumCoverageReached"] and v["explicitCompetitionOnly"] and v["nativeEqualWeightCEComponentPreserved"] and not v["equalWeightNativeCE"] and v["competitionDiagnosticProof"]==CONTRAST_PAIR_RESULT and [v["competitionPairedRows"],v["competitionPositions"],v["competitionNegativeTerms"]]==[q["actualCompetitionRows"],q["actualCompetitionPositions"],q["actualCompetitionTerms"]]==([6,26,26]if semantic else [7,12,14]) and len(v["competitionRows"])==32 and v["competitionRows"][0]["witness"] and sum(x["positions"]==0 and x["addedLoss"]==0 for x in v["competitionRows"])==(26 if semantic else 25)):raise ValueError("actual explicit competition and original unpaired CE")
    if semantic and not(q["semanticMass"]==v["semanticActualMass"]==11 and q["priorCompetitionFailure"]==v["semanticPriorFailure"]==CONTRAST_COMP_FAILURE and q["priorCompetitionEval"]==CONTRAST_COMP_EVAL and v["semanticFieldCompetition"] and v["semanticUnknownU03NativeCEOnly"] and v["semanticActualFields"]==execution["semanticFieldCoverage"]):raise ValueError("exact semantic coverage and previous failed candidate")
    common=("developmentSHA","staticSHA","baseReceipt","baseObservations","prior16EvalReceipt","prior32EvalReceipt","prior32Observations","prior48EvalReceipt","prior48Observations","prior48QualityResult","prior64EvalReceipt","prior64Observations","prior64QualityResult","prior80QualityResult","prior80TailReceipt","prior80TailObservations","prior80D05Unanswered")
    if any(q[k]!=old[k]for k in common) or q["developmentSHA"]!=base["developmentSHA"] or q["staticSHA"]!=base["staticSHA"] or [q[k]for k in ("steps","arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal","oldAllArmsNotResent","sameDoseOrdinary88NotEvaluated","historicalFailuresUnchanged")]!=[88,["G139"],8,128,60,1200,600,1800,limit,True,True,True,True,True,True,True,True,True]:raise ValueError("only new competition 88 developer arm, no old or same-dose ordinary replay")
    return q,rows,refs

def contrast_pair_identity():
    f=regular(CONTRAST_DIR/CONTRAST_PAIR_FILE,ROOT);q=json.loads(f.read_bytes());tr=regular(CONTRAST_DIR/"training.json",ROOT);static=regular(CONTRAST_DIR/"原生课程静态核验.json",ROOT)
    if sha(f)!=CONTRAST_PAIR or sha(tr)!=q["trainingSHA"] or sha(static)!=q["staticSHA"] or [q[k]for k in ("schema","arms","choices","requests","paths","supervisedPositions","activity","cleanup","window","maximumSeconds","CPUOnly","noGeneration","noTraining","noIndependent","noFormal","onePathEach","noRetries","historicalFailuresUnchanged","noD4Acceptance")]!=["ML02-D4-final-80-96-closed-identity-causal-competition-v1",["G80","G96"],["F1","F2","U"],0,24,728,1200,600,1800,CONTRAST_PAIR_LIMIT,True,True,True,True,True,True,True,True,True]:raise ValueError("exact 24 causal paths only")
    final,_,_=contrast_eval96_identity();old=regular(CONTRAST_DIR/CONTRAST_EVAL80_FILE,ROOT);prior=json.loads(old.read_bytes())
    p80=regular(CONTRAST_DIR/CONTRAST_EVAL80_RESULT_FILE,ROOT);p96=regular(CONTRAST_DIR/CONTRAST_EVAL96_RESULT_FILE,ROOT);z80=json.loads(p80.read_bytes());z96=json.loads(p96.read_bytes())
    if sha(old)!=CONTRAST_EVAL80 or sha(p80)!=q["prior80Quality"] or q["prior80Quality"]!=CONTRAST_EVAL80_RESULT or sha(p96)!=q["final96Quality"] or q["final96Quality"]!=CONTRAST_EVAL96_RESULT or q["prior80Spec"]!=CONTRAST_EVAL80 or q["prior80TailSpec"]!=CONTRAST_EVAL80_TAIL or q["final96Spec"]!=CONTRAST_EVAL96 or q["trainingSHA"]!=prior["trainingSHA"] or q["trainingSHA"]!=final["trainingSHA"] or q["staticSHA"]!=prior["staticSHA"] or q["staticSHA"]!=final["staticSHA"] or z80["qualityPass"] or z96["qualityPass"] or not z80["D05AttemptedNoAnswer"] or not z96["previous80D05Unanswered"] or z96["originalControllerVerified"] or z96["originalHistoricalPhase"]!="failed" or z96["originalHistoricalReason"]!="INTERRUPTED" or not z96["actualAllEightFirstAnswers"] or not z96["releaseVerified"]:raise ValueError("both actual prior quality failures stay failed")
    packs={}
    for arm,train,stage,step,identity,ref in (("G80","bookcontrast139fifth","bookcontrast80eval",80,CONTRAST_FIFTH,prior),("G96","bookcontrast139sixth","bookcontrast96eval",96,CONTRAST_SIXTH,final)):
        a=q["adapters"][arm];t=STAGES[train][1];d=STAGES[stage][1];pack=regular(d/("checkpoint"+str(step)+"-f32.gguf"),ROOT);rr=regular(t/"build-receipt.json",ROOT)
        if [a["trainRole"],a["trainSpec"],a["trainingReceipt"],a["adapter"],a["sixStateSHA"]]!=[train,identity,ref["trainingReceipt"],ref["adapter"],ref["sixStateSHA"]] or sha(rr)!=a["trainingReceipt"] or len(a["sixStateSHA"])!=6 or any(sha(regular(t/("checkpoint-"+str(step))/n,ROOT))!=h for n,h in a["sixStateSHA"].items()) or sha(pack)!=a["pack"]:raise ValueError("original native checkpoint and existing packed bytes")
        if arm=="G80":
            tail=STAGES["bookcontrast80tail"][1];r=regular(tail/"build-receipt.json",ROOT);v=json.loads(r.read_bytes())
            if a["pack"]!=z80["samePackSHA"] or a["oldPartial"]!=z80["oldObservationsSHA"] or sha(regular(d/"development-observations.jsonl",ROOT))!=a["oldPartial"] or sha(r)!=a["tailReceipt"] or a["tailReceipt"]!=z80["tailReceipt"] or sha(regular(tail/"development-observations.jsonl",ROOT))!=a["tailObservations"] or a["tailObservations"]!=z80["tailObservations"] or v["adapterSHA"]!=a["adapter"] or v["packedAdapterSHA"]!=a["pack"] or not v["reusedSameNativePack"]:raise ValueError("old partial and tail verify same original G80 pack")
        else:
            r=regular(d/"build-receipt.json",ROOT);v=json.loads(r.read_bytes())
            if a["pack"]!=z96["artifactSHA"]["pack"] or sha(r)!=a["evalReceipt"] or a["evalReceipt"]!=z96["artifactSHA"]["receipt"] or sha(regular(d/"development-observations.jsonl",ROOT))!=a["observations"] or a["observations"]!=z96["artifactSHA"]["observations"] or sha(regular(d/"development-attempts.jsonl",ROOT))!=a["attempts"] or a["attempts"]!=z96["artifactSHA"]["attempts"] or a["historicLedger"]!=z96["historyLedgerSHA"] or (a["historicAttempt"],a["historicTask"],a["historicRelease"])!=(z96["dispatch"],z96["task"],z96["release"]) or v["adapterSHA"]!=a["adapter"] or v["packedAdapterSHA"]!=a["pack"] or v["requests"]!=8 or v["nativeZeroRepeat"]!=v["nativeZeroFinal"] or v["nativeZeroFinal"]!=0:raise ValueError("old actual G96 bytes under preserved interrupted controller")
        if v["packedAdapterTensors"]!=218 or v["peak_cuda_bytes"]!=0 or (arm=="G96" and [v["GDNCoordinateReadback"],v["sharedDirectPairs"]]!=[90,9]):raise ValueError("same existing 139 CPU pack; G80 tail has no new conversion receipt")
        packs[arm]=pack
    if [(x["id"],x["index"],x["correct"],x["promptTokens"])for x in q["rows"]]!=[("P01",0,"F1",74),("P02",1,"F2",74),("U01",32,"U",74),("U02",33,"U",74)] or len({x["masked"]for x in q["rows"]})!=1 or any([o["id"]for o in x["options"]]!=q["choices"] or [len(o["targetIds"])for o in x["options"]]!=[36,40,15] or [(p["a"],p["b"],p["firstDivergence"])for p in x["pairs"]]!=[("F1","F2",7),("F1","U",0),("F2","U",0)] for x in q["rows"]):raise ValueError("only frozen same-template known/unknown rows and three candidates")
    return q,tr,packs

def contrast_pair_tail_identity():
    f=regular(CONTRAST_DIR/CONTRAST_PAIR_TAIL_FILE,ROOT);q=json.loads(f.read_bytes());old,tr,packs=contrast_pair_identity()
    proof=regular(CONTRAST_DIR/CONTRAST_PAIR_PARTIAL_FILE,ROOT);z=json.loads(proof.read_bytes());out=STAGES["bookcontrastpairprob"][1];ob=regular(out/"paired-causal.jsonl",ROOT);at=regular(out/"paired-attempts.jsonl",ROOT)
    want=[(e["id"],arm,o["id"],e["prefixSHA"],old["adapters"][arm]["adapter"])for e in old["rows"]for arm in old["arms"]for o in e["options"]];keys=("id","arm","candidate","inputSHA","adapterSHA")
    rows=[json.loads(x)for x in ob.read_text("utf8").splitlines()];ats=[json.loads(x)for x in at.read_text("utf8").splitlines()]
    if sha(f)!=CONTRAST_PAIR_TAIL or q["priorSpec"]!=CONTRAST_PAIR or sha(proof)!=q["partialProof"] or q["partialProof"]!=CONTRAST_PAIR_PARTIAL or z["scope"]!=CONTRAST_PAIR or z["historicalPhase"]!="failed" or z["historicalReason"]!="UNAVAILABLE" or z["historicalResourceReason"]!="GPU_ENGINE_UNOBSERVED" or z["historicalControllerVerified"] or not z["releaseVerified"] or not z["receiptAbsent"] or (out/"build-receipt.json").exists() or z["actualOwnGPUBytes"]!=0 or z["actualCompleted"]!=3 or z["actualAttempted"]!=4 or z["actualUnattempted"]!=20 or sha(ob)!=z["causalSHA"] or sha(at)!=z["attemptsSHA"] or [tuple(x[k]for k in keys)for x in rows]!=want[:3] or [tuple(x[k]for k in keys)for x in ats]!=want[:4] or q["oldCompleted"]!=z["completed"] or q["oldAttempted"]!=z["attempted"] or q["oldAttemptNoResult"]!=z["unansweredAttempt"]:raise ValueError("original partial three paths and fourth attempted immutable")
    diffs={"schema","rows","paths","supervisedPositions","maximumSeconds","previousActualSeconds"}
    if any(q[k]!=old[k]for k in set(old)-diffs) or q["schema"]!="ML02-D4-final-80-96-closed-identity-remaining-complete-three-pairs-v1" or q["rows"]!=old["rows"][1:] or [x["id"]for x in q["rows"]]!=["P02","U01","U02"] or q["paths"]!=18 or q["supervisedPositions"]!=546 or q["maximumSeconds"]!=CONTRAST_PAIR_TAIL_LIMIT or q["skippedIncompleteGroup"]!="P01" or not q["onlyNeverAttemptedCompleteGroups"] or set(x[0]for x in q["oldAttempted"])&set(x["id"]for x in q["rows"]):raise ValueError("only 18 never attempted paths of three complete groups")
    return q,tr,packs

def contrast_eval80_tail_identity(*,_verified_fifth_course=None):
    f=regular(CONTRAST_DIR/CONTRAST_EVAL80_TAIL_FILE,ROOT);q=json.loads(f.read_bytes());base,rows,refs=contrast_eval80_identity(_verified_fifth_course=_verified_fifth_course)
    out=STAGES["bookcontrast80eval"][1];ob=regular(out/"development-observations.jsonl",ROOT);at=regular(out/"development-attempts.jsonl",ROOT);pack=regular(out/"checkpoint80-f32.gguf",ROOT)
    obs=[json.loads(x)for x in ob.read_text("utf8").splitlines()];ats=[json.loads(x)for x in at.read_text("utf8").splitlines()]
    want=[(r["id"],"G139",e["prefixSHA"],base["adapter"])for r,e in zip(rows,refs)]
    if sha(f)!=CONTRAST_EVAL80_TAIL or q["priorSpec"]!=CONTRAST_EVAL80 or q["trainingSpec"]!=CONTRAST_FIFTH or q["trainingReceipt"]!=base["trainingReceipt"] or q["adapter"]!=base["adapter"] or q["developmentSHA"]!=base["developmentSHA"] or q["staticSHA"]!=base["staticSHA"] or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or q["prior64QualityResult"]!=CONTRAST_EVAL64_RESULT or not q["oldReceiptAbsent"] or (out/"build-receipt.json").exists() or sha(ob)!=q["oldObservationsSHA"] or sha(at)!=q["oldAttemptsSHA"] or sha(pack)!=q["oldNativePackSHA"] or [(x["id"],x["arm"],x["input_token_sha256"],x["adapter_sha256"])for x in obs]!=want[:4] or [(x["id"],x["arm"],x["inputSHA"],x["adapterSHA"])for x in ats]!=want[:5] or [x["id"]for x in obs]!=q["oldCompletedIDs"] or [x["id"]for x in ats]!=q["oldAttemptedIDs"] or not all(x["stop_id"]==248046 and x["error"]is None and x["peak_cuda_bytes"]==0 and x["finish_reason"]=="stop"for x in obs):raise ValueError("only exact historical consumed answer prefix")
    if q["allowedIDs"]!=[x["id"]for x in rows[5:]] or q["allowedIDs"]!=["D06","D07","D08"] or q["unknownAttemptNoAnswer"]!="D05" or set(q["allowedIDs"])&set(q["oldAttemptedIDs"]) or [q[k]for k in ("steps","arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal","oldAnyAttemptNotResent","historicalFailureUnchanged","noFullEightClaim")]!=[80,["G139"],3,128,60,1200,600,1800,CONTRAST_EVAL80_TAIL_LIMIT,True,True,True,True,True,True,True,True,True]:raise ValueError("only three never attempted rows; D05 never resent")
    return q,rows[5:],refs[5:],pack

def contrast_g80_native_identity():
    f=regular(CONTRAST_DIR/CONTRAST_G80_NATIVE_FILE,ROOT);q=json.loads(f.read_bytes());p=regular(CONTRAST_DIR/CONTRAST_PAIR_FILE,ROOT);old=json.loads(p.read_bytes())
    pt=regular(CONTRAST_DIR/CONTRAST_PAIR_TAIL_FILE,ROOT);part=regular(CONTRAST_DIR/CONTRAST_PAIR_PARTIAL_FILE,ROOT);result=regular(CONTRAST_DIR/CONTRAST_PAIR_RESULT_FILE,ROOT);z=json.loads(part.read_bytes());v=json.loads(result.read_bytes())
    tr=STAGES["bookcontrast139fifth"][1];cp=regular(tr/"checkpoint-80",ROOT);rc=regular(tr/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());a=old["adapters"]["G80"];pack=regular(STAGES["bookcontrast80eval"][1]/"checkpoint80-f32.gguf",ROOT)
    dataset=regular(CONTRAST_DIR/"training.json",ROOT);static=regular(CONTRAST_DIR/"原生课程静态核验.json",ROOT)
    if sha(f)!=CONTRAST_G80_NATIVE or sha(p)!=q["pairSpec"] or q["pairSpec"]!=CONTRAST_PAIR or sha(pt)!=q["pairTailSpec"] or q["pairTailSpec"]!=CONTRAST_PAIR_TAIL or sha(part)!=q["partialProof"] or q["partialProof"]!=CONTRAST_PAIR_PARTIAL or sha(result)!=q["pairResult"] or q["pairResult"]!=CONTRAST_PAIR_RESULT or q["trainingSpec"]!=CONTRAST_FIFTH or sha(dataset)!=q["trainingSHA"] or q["trainingSHA"]!=old["trainingSHA"] or sha(static)!=q["staticSHA"] or q["staticSHA"]!=old["staticSHA"] or sha(rc)!=q["trainingReceipt"] or q["trainingReceipt"]!=a["trainingReceipt"] or sha(regular(cp/"adapter_model.safetensors",ROOT))!=q["adapter"] or q["adapter"]!=a["adapter"] or sha(regular(cp/"adapter_config.json",ROOT))!=q["adapterConfig"] or q["adapterConfig"]!=a["sixStateSHA"]["adapter_config.json"] or r["checkpointSHA256"]!=a["sixStateSHA"] or r["effectiveSteps"]!=80 or r["adapterTrainableTensors"]!=278 or r["shared139Spec"]!=SHARED139 or r["contrastFifthSpec"]!=CONTRAST_FIFTH or sha(pack)!=q["cpuPack"] or q["cpuPack"]!=a["pack"]:raise ValueError("exact G80 original native checkpoint and existing CPU pack")
    p0=STAGES["bookcontrastpairprob"][1];p1=STAGES["bookcontrastpairtail"][1];ob0=regular(p0/"paired-causal.jsonl",ROOT);at0=regular(p0/"paired-attempts.jsonl",ROOT);ob1=regular(p1/"paired-causal.jsonl",ROOT);at1=regular(p1/"paired-attempts.jsonl",ROOT);rr=regular(p1/"build-receipt.json",ROOT);rv=json.loads(rr.read_bytes())
    if (p0/"build-receipt.json").exists() or not(z["historicalPhase"]=="failed" and z["historicalReason"]=="UNAVAILABLE" and z["historicalResourceReason"]=="GPU_ENGINE_UNOBSERVED" and z["releaseVerified"] and z["actualCompleted"]==3 and z["actualAttempted"]==4 and not z["historicalControllerVerified"] and v["roleVerified"] and v["normalRelease"] and not v["qualityPass"] and sha(ob0)==q["partialCPUTrace"]==z["causalSHA"] and sha(at0)==q["partialCPUAttempts"]==z["attemptsSHA"] and sha(ob1)==q["tailCPUTrace"]==v["causalSHA"] and sha(at1)==q["tailCPUAttempts"]==v["attemptsSHA"] and sha(rr)==q["tailCPUReceipt"]==v["receipt"] and rv["causalSHA"]==q["tailCPUTrace"] and rv["adapterSHA"]==q["adapter"] and rv["packedAdapterSHA"]==q["cpuPack"] and rv["actualAdapterTensors"]==278 and rv["packedAdapterTensors"]==218 and rv["peak_cuda_bytes"]==0):raise ValueError("immutable prior actually scored CPU paths and their historical failure")
    cpu0=[json.loads(x)for x in ob0.read_text("utf8").splitlines()];cpu1=[json.loads(x)for x in ob1.read_text("utf8").splitlines()];cpu=[o for o in cpu0+cpu1 if o["arm"]=="G80"]
    want=[(e["id"],o["id"],e["prefixSHA"],q["adapter"],o["targetIds"])for e in old["rows"]for o in e["options"]]
    if len(cpu0)!=3 or len(cpu1)!=18 or [(o["id"],o["candidate"],o["inputSHA"],o["adapterSHA"],o["targetIds"])for o in cpu]!=want or sum(len(o["targetIds"])for o in cpu)!=q["supervisedPositions"] or q["supervisedPositions"]!=364:raise ValueError("all twelve same CPU causal paths in original fixed order")
    if [(e["id"],e["index"],e["correct"],e["promptTokens"])for e in old["rows"]]!=[("P01",0,"F1",74),("P02",1,"F2",74),("U01",32,"U",74),("U02",33,"U",74)] or any([o["id"]for o in e["options"]]!=["F1","F2","U"] or [len(o["targetIds"])for o in e["options"]]!=[36,40,15] or [o["targetIds"][-1]for o in e["options"]]!=[248046]*3 for e in old["rows"]):raise ValueError("same fixed held-in教材 token paths")
    if [q[k]for k in ("ids","choices","correct","nativeCausalForwards","activePaths","zeroControlPaths","zeroControlID","zeroControlCandidate","activity","cleanup","window","maximumSeconds","nativeHostPoolGiB","nativeAdapterCount","trainableParams","optimizerSteps","requests","blindCalls","noNewCPU","noNewTraining","noFormal","oldFailuresUnchanged","noD4Acceptance")]!=[["P01","P02","U01","U02"],["F1","F2","U"],["F1","F2","U","U"],14,12,2,"P01","F1",1800,600,2400,CONTRAST_G80_NATIVE_LIMIT,2,278,14622720,0,0,0,True,True,True,True,True]:raise ValueError("only fourteen native forward paths, no generation or update")
    return q,old,dataset,cp

def contrast_groupmix_identity():
    f=regular(CONTRAST_DIR/CONTRAST_GROUPMIX_FILE,ROOT);q=json.loads(f.read_bytes());p=regular(CONTRAST_DIR/CONTRAST_PAIR_FILE,ROOT);old=json.loads(p.read_bytes());base,rows,refs=contrast_g0_identity()
    if sha(f)!=CONTRAST_GROUPMIX or sha(p)!=q["sourcePair"] or q["sourcePair"]!=CONTRAST_PAIR or q["sourceAdapters"]!=old["adapters"] or q["source80Spec"]!=CONTRAST_EVAL80 or q["source96Spec"]!=CONTRAST_EVAL96 or q["source80Train"]!=CONTRAST_FIFTH or q["source96Train"]!=CONTRAST_SIXTH or q["source80Quality"]!=CONTRAST_EVAL80_RESULT or q["source96Quality"]!=CONTRAST_EVAL96_RESULT or q["sourceTrainingSHA"]!=old["trainingSHA"] or q["developmentSHA"]!=base["developmentSHA"] or q["staticSHA"]!=base["staticSHA"] or q["rows"]!=[dict(id=r["id"],prefixSHA=e["prefixSHA"])for r,e in zip(rows,refs)]:raise ValueError("exact same original developer eight, source training and old pair")
    p80=regular(CONTRAST_DIR/CONTRAST_EVAL80_RESULT_FILE,ROOT);p96=regular(CONTRAST_DIR/CONTRAST_EVAL96_RESULT_FILE,ROOT);z80=json.loads(p80.read_bytes());z96=json.loads(p96.read_bytes())
    if sha(p80)!=q["source80Quality"] or sha(p96)!=q["source96Quality"] or z80["qualityPass"] or z96["qualityPass"] or not z80["D05AttemptedNoAnswer"] or not z96["actualAllEightFirstAnswers"] or not z96["releaseVerified"] or z96["originalControllerVerified"] or z96["originalHistoricalReason"]!="INTERRUPTED":raise ValueError("old quality failures retained")
    packs={}
    for arm,train,role,step,ident in (("G80","bookcontrast139fifth","bookcontrast80eval",80,CONTRAST_FIFTH),("G96","bookcontrast139sixth","bookcontrast96eval",96,CONTRAST_SIXTH)):
        a=q["sourceAdapters"][arm];t=STAGES[train][1];d=STAGES[role][1];rc=regular(t/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());pack=regular(d/("checkpoint"+str(step)+"-f32.gguf"),ROOT)
        if a["trainRole"]!=train or a["trainSpec"]!=ident or sha(rc)!=a["trainingReceipt"] or r["checkpointSHA256"]!=a["sixStateSHA"] or r["effectiveSteps"]!=step or r["adapterTrainableTensors"]!=278 or r["courseDataset"]!=q["sourceTrainingSHA"] or not r["equalWeightNativeCE"] or sha(regular(t/("checkpoint-"+str(step))/"adapter_model.safetensors",ROOT))!=a["adapter"] or sha(pack)!=a["pack"] or pack.stat().st_size!=q["packBytes"]:raise ValueError("unchanged actual full old adapters and CPU packs")
        packs[arm]=pack
    ep80=STAGES["bookcontrast80eval"][1];tail=STAGES["bookcontrast80tail"][1];ep96=STAGES["bookcontrast96eval"][1];rt=regular(tail/"build-receipt.json",ROOT);rv=json.loads(rt.read_bytes());r96=regular(ep96/"build-receipt.json",ROOT);v96=json.loads(r96.read_bytes())
    if sha(regular(ep80/"development-observations.jsonl",ROOT))!=z80["oldObservationsSHA"] or sha(regular(ep80/"development-attempts.jsonl",ROOT))!=z80["oldAttemptsSHA"] or sha(rt)!=z80["tailReceipt"] or sha(regular(tail/"development-observations.jsonl",ROOT))!=z80["tailObservations"] or sha(regular(tail/"development-attempts.jsonl",ROOT))!=z80["tailAttempts"] or rv["packedAdapterSHA"]!=q["sourceAdapters"]["G80"]["pack"] or sha(r96)!=z96["artifactSHA"]["receipt"] or sha(regular(ep96/"development-observations.jsonl",ROOT))!=z96["artifactSHA"]["observations"] or sha(regular(ep96/"development-attempts.jsonl",ROOT))!=z96["artifactSHA"]["attempts"] or v96["packedAdapterSHA"]!=q["sourceAdapters"]["G96"]["pack"]:raise ValueError("existing raw same-arm baselines only, historical D05 unanswered")
    if [q[k]for k in ("headerBytes","packBytes","physicalGDNFrom80","physicalNonGDNFrom96","logicalGDN","logicalOther","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","noTraining","noIndependent","noFormal","noOtherPack","noRetries","oneFirstAnswer","oldArmsNotResent","old80D05NotScored","noD4Acceptance","oldFailuresUnchanged")]!=[15456,82099296,120,98,90,49,8,128,60,1200,600,1800,CONTRAST_GROUPMIX_LIMIT,True,True,True,True,True,True,True,True,True,True,True] or len({t["name"]for t in q["tensors"]})!=218:raise ValueError("one exact mix and eight new developer first answers")
    if len(q["tensors"])!=218 or sum(t["group"]=="GDN" and t["source"]=="G80"for t in q["tensors"])!=120 or sum(t["group"] in ("QSA","shared")and t["source"]=="G96"for t in q["tensors"])!=98 or q["mixedPackSHA"] in {a["pack"]for a in q["sourceAdapters"].values()}:raise ValueError("whole matched two-factor GDN physical groups only")
    return q,rows,refs,packs

def write_groupmix_pack(q,packs,out,stack):
    """Actual bytes of two pinned portable adapters; one new isolated standard GGUF, no conversion or arithmetic."""
    import gguf
    if shutil.disk_usage(ROOT).free-q["packBytes"]<97_000_000_000 or shutil.disk_usage(Path.home()).free<97_000_000_000:raise ValueError("insufficient original disk margin for single adapter")
    streams={a:stack.enter_context(locked(regular(p,ROOT)))for a,p in packs.items()};old={}
    for a,s in streams.items():
        if hashlib.file_digest(s,"sha256").hexdigest()!=q["sourceAdapters"][a]["pack"]:raise ValueError("old portable source changed")
        s.seek(0);old[a]=s.read(q["headerBytes"])
    if old["G80"]!=old["G96"] or hashlib.sha256(old["G96"]).hexdigest()!=q["headerSHA"]:raise ValueError("matching actual physical headers")
    readers={a:gguf.GGUFReader(p)for a,p in packs.items()};maps={a:{t.name:t for t in r.tensors}for a,r in readers.items()}
    table=regular(ROOT/"reports/ML02/D4"/GDN_MAP_FILE,ROOT);spec=shared139_spec()
    if sha(table)!=spec["sourceTable"]:raise ValueError("fixed GDN map")
    gdn={r["raw"]for r in json.loads(table.read_bytes())["rows"]};qsa={r["source"]for r in json.loads(regular(ROOT/"reports/ML02/D2/续研20261223/静态核验.json",ROOT).read_bytes())["mappings"]};shared={r["source"]for r in spec["rows"]}
    if [len(gdn),len(qsa),len(shared)]!=[60,40,9] or gdn&qsa or gdn&shared or qsa&shared or set(maps["G80"])!=set(maps["G96"]) or set(maps["G80"])!={t["name"]for t in q["tensors"]}:raise ValueError("physical disjoint GDN, QSA, shared exact names")
    end=q["headerBytes"]
    for x in q["tensors"]:
        name=x["name"];stem=name.rsplit(".lora_",1)[0];group="GDN"if stem in gdn else "QSA"if stem in qsa else "shared"if stem in shared else None
        a,b=maps["G80"][name],maps["G96"][name]
        if not group or group!=x["group"] or x["source"]!=("G80"if group=="GDN"else "G96") or a.tensor_type!=gguf.GGMLQuantizationType.F32 or b.tensor_type!=a.tensor_type or list(a.shape)!=list(b.shape) or list(a.shape)!=x["shape"] or int(a.data_offset)!=int(b.data_offset) or int(a.data_offset)!=x["offset"] or int(a.n_bytes)!=int(b.n_bytes) or int(a.n_bytes)!=x["bytes"] or x["offset"]<end or x["offset"]+x["bytes"]>q["packBytes"]:raise ValueError("same exact tensor identity/layout, no overlap")
        end=x["offset"]+x["bytes"]
    del maps,readers
    f=out/"G96-only-GDN-from-G80-f32.gguf";f96=streams["G96"]
    with f.open("xb")as dst:
        dst.write(old["G96"]);pos=q["headerBytes"]
        for x in q["tensors"]:
            f96.seek(pos);gap=f96.read(x["offset"]-pos)
            if len(gap)!=x["offset"]-pos:raise ValueError("short original padding")
            dst.write(gap);s=streams[x["source"]];s.seek(x["offset"]);v=s.read(x["bytes"])
            if len(v)!=x["bytes"] or hashlib.sha256(v).hexdigest()!=x["sha256"]:raise ValueError("exact source tensor identity during write")
            dst.write(v);pos=x["offset"]+x["bytes"]
        f96.seek(pos);dst.write(f96.read());dst.flush();os.fsync(dst.fileno())
    if f.stat().st_size!=q["packBytes"] or sha(f)!=q["mixedPackSHA"]:raise ValueError("full actual mixed file readback")
    verify=gguf.GGUFReader(f);names={t.name:t for t in verify.tensors}
    if set(names)!={t["name"]for t in q["tensors"]} or not all(int(names[x["name"]].data_offset)==x["offset"] and list(names[x["name"]].shape)==x["shape"] and names[x["name"]].tensor_type==gguf.GGMLQuantizationType.F32 and hashlib.sha256(names[x["name"]].data.tobytes(order="C")).hexdigest()==x["sha256"]for x in q["tensors"]):raise ValueError("readback 218 source-chosen tensor data")
    del names,verify
    if any(sha(p)!=q["sourceAdapters"][a]["pack"]for a,p in packs.items()):raise ValueError("old source pack untouched")
    st=stack.enter_context(locked(regular(f,ROOT)))
    if hashlib.file_digest(st,"sha256").hexdigest()!=q["mixedPackSHA"]:raise ValueError("same immutable mixed package during inference")
    return f

def contrast_g80_route_identity():
    f=regular(CONTRAST_DIR/CONTRAST_G80_ROUTE_FILE,ROOT);q=json.loads(f.read_bytes());native,_,dataset,cp=contrast_g80_native_identity()
    proof=regular(CONTRAST_DIR/CONTRAST_G80_NATIVE_RESULT_FILE,ROOT);z=json.loads(proof.read_bytes());static=regular(CONTRAST_DIR/CONTRAST_G80_ROUTE_STATIC_FILE,ROOT);v=json.loads(static.read_bytes());out=STAGES["bookcontrastg80native"][1];rc=regular(out/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());pack=regular(STAGES["bookcontrast80eval"][1]/"checkpoint80-f32.gguf",ROOT)
    if sha(f)!=CONTRAST_G80_ROUTE or sha(proof)!=q["nativeConclusion"] or q["nativeConclusion"]!=CONTRAST_G80_NATIVE_RESULT or sha(static)!=q["staticWitness"] or q["staticWitness"]!=CONTRAST_G80_ROUTE_STATIC or q["nativeSpec"]!=CONTRAST_G80_NATIVE or sha(rc)!=q["nativeReceipt"] or q["nativeReceipt"]!=z["receipt"] or sha(regular(out/"native-source-competition.jsonl",ROOT))!=q["nativeTrace"] or q["nativeTrace"]!=z["nativeTrace"] or r["actualAdapterSHA"]!=q["adapter"] or r["nativeCausalForwards"]!=14 or r["nativeZeroReturnMax"]!=0 or not z["normalRelease"] or not z["normalExit"] or q["trainingSpec"]!=CONTRAST_FIFTH or q["trainingSHA"]!=native["trainingSHA"] or sha(dataset)!=q["trainingSHA"] or q["trainingReceipt"]!=native["trainingReceipt"] or q["adapter"]!=native["adapter"] or q["adapter"]!=z["adapter"] or sha(regular(cp/"adapter_model.safetensors",ROOT))!=q["adapter"] or sha(pack)!=q["cpuPack"] or q["cpuPack"]!=native["cpuPack"]:raise ValueError("same actual native G80 and unchanged CPU packed adapter")
    if [(x["id"],x["index"],x["firstTarget"],x["alternative"],x["kind"])for x in q["rows"]]!=[("P07",6,98151,97538,"positive"),("P08",7,98151,102941,"positive"),("U07",38,97538,98151,"unseen"),("U08",39,102941,98151,"unseen")] or len({e["prefixSHA"]for e in q["rows"]})!=4 or [q[k]for k in ("semanticPrefills","requests","blindCalls","optimizerSteps","activity","cleanup","window","maximumSeconds","CPUOnly","nonsemanticSetupAndFinalZero","noPack","noNewTraining","noGeneration","noIndependent","noD4Acceptance","oldEvidenceUnchanged")]!=[4,0,0,0,1200,600,1800,CONTRAST_G80_ROUTE_LIMIT,True,True,True,True,True,True,True,True]:raise ValueError("only four original unmeasured inverse-format prefill inputs")
    prefixes={x["prefixSHA"]for x in q["rows"]}
    for role,fn,key in (("bookcontrast80eval","development-observations.jsonl","input_token_sha256"),("bookcontrast80tail","development-observations.jsonl","input_token_sha256"),("bookcontrastpairprob","paired-causal.jsonl","inputSHA"),("bookcontrastpairtail","paired-causal.jsonl","inputSHA"),("bookcontrastg80native","native-source-competition.jsonl","inputSHA")):
        p=regular(STAGES[role][1]/fn,ROOT);a=[json.loads(x)for x in p.read_text("utf8").splitlines()]
        if sha(p)!=q["previousTraceSHAs"][role] or prefixes&{x[key]for x in a}:raise ValueError("do not replay any prior G80 diagnostic input")
    return q,dataset,pack

def contrast_cross_tail_identity():
    f=regular(CONTRAST_CROSS_DIR/CONTRAST_CROSS_TAIL_FILE,ROOT);q=json.loads(f.read_bytes());base,rows,refs=contrast_eval96_identity(True)
    prior=regular(CONTRAST_CROSS_DIR/CONTRAST_CROSS_FAILURE_FILE,ROOT);z=json.loads(prior.read_bytes())
    out=STAGES["bookcontrastcrosseval"][1];ob=regular(out/"development-observations.jsonl",ROOT);at=regular(out/"development-attempts.jsonl",ROOT);pack=regular(out/"checkpoint96-cross-f32.gguf",ROOT)
    obs=[json.loads(x)for x in ob.read_text("utf8").splitlines()];ats=[json.loads(x)for x in at.read_text("utf8").splitlines()]
    want=[(r["id"],"G139",e["prefixSHA"],base["adapter"])for r,e in zip(rows,refs)]
    if sha(f)!=CONTRAST_CROSS_TAIL or sha(prior)!=q["priorFailure"] or q["priorFailure"]!=CONTRAST_CROSS_FAILURE or q["priorSpec"]!=z["scope"] or z["scope"]!=CONTRAST_CROSS_EVAL or q["trainingSpec"]!=z["trainingSpec"] or z["trainingSpec"]!=CONTRAST_CROSS or q["trainingReceipt"]!=base["trainingReceipt"] or q["trainingReceipt"]!=z["trainingReceipt"] or q["adapter"]!=base["adapter"] or q["adapter"]!=z["adapter"] or q["developmentSHA"]!=base["developmentSHA"] or q["staticSHA"]!=base["staticSHA"] or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF:raise ValueError("same exact completed cross course and historical evaluation scope")
    if not(q["oldReceiptAbsent"] and z["finalReceiptAbsent"] and not (out/"build-receipt.json").exists() and sha(ob)==q["oldObservationsSHA"]==z["observations"] and sha(at)==q["oldAttemptsSHA"]==z["attempts"] and sha(pack)==q["oldNativePackSHA"]==z["pack"] and pack.stat().st_size==q["oldNativePackBytes"]==z["packBytes"] and obs==[] and [(x["id"],x["arm"],x["inputSHA"],x["adapterSHA"])for x in ats]==want[:1] and q["oldCompletedIDs"]==[] and q["oldAttemptedIDs"]==[x["id"]for x in ats]==["D01"] and z["actualAttempts"]==1 and z["actualComplete"]==0 and z["attemptedNoAnswer"]==["D01"] and z["resourceReason"]=="GPU_ENGINE_UNOBSERVED" and z["reason"]=="UNAVAILABLE" and z["normalProcessLocksGPURelease"] and not z["qualityMeasured"] and not z["roleVerified"] and q["oldDispatch"]==z["dispatch"] and q["oldTask"]==z["task"] and q["oldRelease"]==z["release"] and q["oldAttemptBodySHA"]==z["historicalLedger"]["attempts"] and q["oldTaskBodySHA"]==z["historicalLedger"]["tasks"] and q["oldReleaseBodySHA"]==z["historicalLedger"]["releases"] and q["oldActualSeconds"]==z["actualSeconds"] and q["actualPriorSeconds"]==z["actualCumulativeSeconds"]):raise ValueError("unchanged single historically attempted D01 and exact already packed native adapter")
    if q["allowedIDs"]!=[x["id"]for x in rows[1:]] or q["allowedIDs"]!=z["notAttempted"] or q["allowedIDs"]!=["D02","D03","D04","D05","D06","D07","D08"] or q["unknownAttemptNoAnswer"]!="D01" or set(q["allowedIDs"])&set(q["oldAttemptedIDs"]) or [q[k]for k in ("steps","arms","requests","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","noIndependent","noFormal","oldAnyAttemptNotResent","historicalFailureUnchanged","noFullEightClaim")]!=[96,["G139"],7,128,60,1200,600,1800,CONTRAST_CROSS_TAIL_LIMIT,True,True,True,True,True,True,True,True,True]:raise ValueError("only seven never attempted rows; D01 never resent")
    return q,rows[1:],refs[1:],pack

def seen139_diagnostic_identity():
    f=regular(GDN_BID_DIR/SEEN139_DIAG_FILE,ROOT);q=json.loads(f.read_bytes())
    if sha(f)!=SEEN139_DIAG or [q[k]for k in ("schema","arms","requests","paths","supervisedPositions","outputCap","answerSeconds","activity","cleanup","window","maximumSeconds","CPUOnly","oneFirstAnswer","noRetries","noTraining","originalHoldout","noIndependentInputs","noD4Acceptance")]!=["ML02-seen-bidirectional-three-arm-v1",["G0","G130","G139"],12,12,339,128,60,1200,600,1800,SEEN139_DIAG_LIMIT,True,True,True,True,0,True,True]:raise ValueError("seen diagnostic identity")
    tr=regular(GDN_BID_DIR/"training.json",ROOT)
    if sha(tr)!=q["trainingSHA"] or [(r["index"],r["id"],len(r["target"]))for r in q["rows"]]!=[(9,"B10",23),(21,"B22",28),(33,"B34",32),(45,"B46",30)]:raise ValueError("only fixed seen training rows")
    for arm,train,ev,identity,ad,receipt in (("G130","bookcoursebidirectional","bookcoursebideval",GDN_BID,GDN_BID_ADAPTER,GDN_BID_RECEIPT),("G139","bookcoursebid139","bookcoursebid139eval",SHARED139,SHARED139_ADAPTER,SHARED139_RECEIPT)):
        a=q["adapters"][arm];t=STAGES[train][1];e=STAGES[ev][1];rr=regular(e/"build-receipt.json",ROOT);prior=json.loads(rr.read_bytes())
        if [a["trainSpec"],a["trainingReceipt"],a["adapter"]]!=[identity,receipt,ad] or sha(regular(t/"build-receipt.json",ROOT))!=receipt or sha(regular(t/"checkpoint-16/adapter_model.safetensors",ROOT))!=ad or sha(rr)!=a["evalReceipt"] or prior["adapterSHA"]!=ad or prior["packedAdapterSHA"]!=a["pack"] or [prior[k]for k in ("actualAdapterTensors","packedAdapterTensors","GDNCoordinateReadback")]+[prior.get("sharedDirectPairs",0)]!=a["counts"] or prior["peak_cuda_bytes"]!=0:raise ValueError("same original trained adapter and previous native pack receipt")
    return q,tr

def independent_event_messages(data,expected_sha,expected_bytes,system,*,count=15):
    if len(data)!=expected_bytes or hashlib.sha256(data).hexdigest()!=expected_sha:raise ValueError("independent input bytes")
    def pairs(items):
        obj=dict(items)
        if len(obj)!=len(items):raise ValueError("independent duplicate key")
        return obj
    obj=json.loads(data.decode("utf8"),object_pairs_hook=pairs)
    if type(obj)is not dict or set(obj)!={"schema","items"} or obj["schema"]!="ML02-independent-messages-v1" or type(obj["items"])is not list or len(obj["items"])!=count or count not in (8,15):raise ValueError("independent input count/schema")
    rows=[];seen=set()
    for i,row in enumerate(obj["items"]):
        if type(row)is not dict or set(row)!={"ordinal","messages"} or type(row["ordinal"])is not int or row["ordinal"]!=i or type(row["messages"])is not list or len(row["messages"])!=2:raise ValueError("independent ordinal or messages")
        msgs=row["messages"]
        if any(type(m)is not dict or set(m)!={"role","content"} or type(m["content"])is not str or not m["content"].strip() or len(m["content"])>1600 or any(ord(c)<32 and c not in "\n\t\r" for c in m["content"])for m in msgs)or msgs[0]!={"role":"system","content":system} or msgs[1]["role"]!="user":raise ValueError("independent role/content schema")
        h=hashlib.sha256(json.dumps(msgs,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf8")).hexdigest()
        if h in seen:raise ValueError("duplicate independent prompt")
        seen.add(h);rows.append((i,msgs,h))
    return rows

def portable_cpu_reference(ident,out,role):
    """D4: same original GGUF and FP32 factors, official local C API, no server, no CUDA."""
    import contextlib,runpy,numpy as np
    from ctypes import c_void_p as P,c_int32 as I,c_uint32 as U,c_float as F,c_bool as B,c_char_p as S,POINTER
    if role=="grelationv2":role="grelation"  # same frozen CPU-only consumer; the controller binds the new operation/output
    ceiling=(12 if role in ("galigned","grelation","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob") else 14)*1024**3
    cap=limit_own_resident_pages(ceiling)
    d=ROOT/"reports/ML02/D4";pin=regular(ROOT/"runtime/ML02-gguf-b13368/bin",ROOT)
    cfg=json.loads(regular(d/"原厂GGUF两臂CPU技术对照绑定.json",ROOT).read_bytes())
    if sha(d/"原厂GGUF两臂CPU技术对照绑定.json")!=G_CPU or cap!=ceiling:raise ValueError("resource or identity")
    acquired=json.loads(regular(d/"GGUF原厂CPU运行库获取.json",ROOT).read_bytes())
    for n,h in acquired["extractedSHA256"].items():
        if sha(regular(pin/n,pin))!=h:raise ValueError("binary changed")
    ab=regular(ROOT/"models/adapters/ML02-D4-GGUF-b13368/checkpoint16-f32.gguf",ROOT)
    source=regular(STAGES["v5"][1]/"checkpoint-16/adapter_model.safetensors",ROOT)
    if sha(ab)!=cfg["adapterGGUF"] or sha(source)!=cfg["adapter"]:raise ValueError("adapter changed")
    if role=="galigned":
        if sha(regular(d/"对齐三臂同CPU只读_收紧驻留入场.json",ROOT))!=ALIGNED_CPU_LOW:raise ValueError("read-only CPU memory profile")
        z=regular(d/"对齐同一任务说明_仅两项技术验证冻结.json",ROOT)
        if sha(z)!=ALIGN_RULE:raise ValueError("matched treatment identity")
        z=json.loads(z.read_bytes());ref=STAGES["greform"][1];rr=regular(ref/"build-receipt.json",ROOT);ab=regular(ref/"matched16-f32.gguf",ROOT);source=regular(STAGES["v5reformresume"][1]/"checkpoint-16/adapter_model.safetensors",ROOT)
        if sha(rr)!=z["priorEval"] or sha(ab)!=z["priorConverted16R"] or sha(source)!=z["priorAdapter16R"]:raise ValueError("matched old-16 reference")
        cfg=dict(cfg,adapter=z["priorAdapter16R"])

    layout=json.loads(regular(d/"GGUF原厂ABI布局核对.json",ROOT).read_bytes())["layout"]
    def struct(k):return type("abi_"+k,(ctypes.Structure,),{"_fields_":[("opaque",ctypes.c_uint64*(layout[k+".size"]//8))]})
    M0,X0,Y=struct("model"),struct("context"),struct("batch")
    def put(obj,k,t,v):t.from_buffer(obj,layout[k]).value=v
    src=next(x for x in json.loads(regular(META,ROOT).read_bytes())["repos"] if x["repo"]=="unsloth/Qwen4-35B-A3B-GGUF")
    if src["revision"]!="3260a77d6f04ad2a5b227b1915b6a1d148140fad":raise ValueError("release")
    with contextlib.ExitStack() as st:
        base=ROOT/"models/training-base/Qwen4-35B-A3B-UD-Q4_K_XL";paths=[];dig=[]
        for sh in (1,2):
            name=f"Qwen4-35B-A3B-UD-Q4_K_XL-{sh:05}-of-00002.gguf";f=regular(base/name,ROOT);paths.append(f)
            ent=next(x for k,x in src["files"].items() if Path(k).name==name);stream=st.enter_context(locked(f))
            if os.fstat(stream.fileno()).st_size!=ent["bytes"] or hashlib.file_digest(stream,"sha256").hexdigest()!=ent["sha256"]:raise ValueError("fixed shard")
            dig.append(ent["sha256"])
        model_id=hashlib.sha256(json.dumps(dig,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        if model_id!=cfg["model"]:raise ValueError("base")
        st.enter_context(os.add_dll_directory(str(pin)));L=ctypes.CDLL(str(pin/"llama.dll"));G=ctypes.CDLL(str(pin/"ggml.dll"))
        def fn(lib,name,ret,*args):
            f=getattr(lib,name);f.restype=ret;f.argtypes=list(args);return f
        fn(G,"ggml_backend_load_all_from_path",None,S)(os.fsencode(pin))
        fn(L,"llama_backend_init",None)();st.callback(fn(L,"llama_backend_free",None))
        tokenI=POINTER(I);PList=POINTER(P);FP=POINTER(F)
        mp=fn(L,"llama_model_default_params",M0)()
        put(mp,"model.n_gpu_layers",I,0);put(mp,"model.load_mode",I,layout["LLAMA_LOAD_MODE_MMAP"]);put(mp,"model.lazy_mode",I,layout["LLAMA_LAZY_MODE_AUTO"])
        put(mp,"model.use_extra_bufts",B,False);put(mp,"model.load_mtp",B,False)
        print("ML02 loading original GGUF in CPU mmap mode; no conversion or GPU layers",flush=True)
        model=fn(L,"llama_model_load_from_file",P,S,M0)(os.fsencode(paths[0]),mp)
        if not model:raise ValueError("official GGUF load")
        st.callback(fn(L,"llama_model_free",None,P),model)
        vocab=fn(L,"llama_model_get_vocab",P,P)(model);nv=fn(L,"llama_vocab_n_tokens",I,P)(vocab)
        meta=ctypes.create_string_buffer(100);fn(L,"llama_model_meta_val_str",I,P,S,P,ctypes.c_size_t)(model,b"general.architecture",meta,len(meta))
        if meta.value!=b"qwen4exp" or nv<=248046:raise ValueError("architecture/vocab")
        xp=fn(L,"llama_context_default_params",X0)()
        for name,v in (("n_ctx",512),("n_batch",448),("n_ubatch",128),("n_seq_max",1),("n_threads",8),("n_threads_batch",8)):put(xp,"context."+name,U,v)
        put(xp,"context.offload_kqv",B,False);put(xp,"context.op_offload",B,False)
        ctx=fn(L,"llama_init_from_model",P,P,X0)(model,xp)
        if not ctx:raise ValueError("official context")
        st.callback(fn(L,"llama_free",None,P),ctx)
        if fn(L,"llama_n_ctx",U,P)(ctx)!=512 or fn(L,"llama_n_threads",I,P)(ctx)!=8:raise ValueError("native limits")
        tok,enc=(codec:=runpy.run_path(str(regular(ROOT/"workers/ml02_text.py",ROOT))))["native"]()
        piece=fn(L,"llama_token_to_piece",I,P,I,P,I,I,B);eog=fn(L,"llama_vocab_is_eog",B,P,I)
        if not(eog(vocab,248044)and eog(vocab,248046)):raise ValueError("native EOG")
        def tokenbytes(ids):
            parts=[]
            for t in ids:
                buf=ctypes.create_string_buffer(512);n=piece(vocab,t,buf,len(buf),0,True)
                if not 0<=n<=len(buf):raise ValueError("piece")
                parts.append(buf.raw[:n])
            return b"".join(parts)
        def verified_ids(msg,prompt_cap=448):
            ids=codec["inference_ids"](tok,enc,msg,prompt_cap)
            if tokenbytes(ids)!=tok.decode(ids,skip_special_tokens=False,clean_up_tokenization_spaces=False).encode():raise ValueError("token byte correspondence")
            return ids,hashlib.sha256(json.dumps(ids,separators=(",",":")).encode()).hexdigest()
        prior=json.loads(regular(d/"G0真实原生计算图读回补验绑定.json",ROOT).read_bytes())
        if verified_ids(prior["nonHoldoutExample"])[1]!=cfg["oldTokenWitness"]:raise ValueError("calibration token mismatch")
        if role in ("grelation","bookg1"):
            ab,id8,apack=pack_second_checkpoint(out,"booktrain" if role=="bookg1" else "v5microbare")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookg130","bookg130lr","booklrseen","booklrseen2"):
            high=role in ("bookg130lr","booklrseen","booklrseen2");fixed=regular(BOOK_DIR/(GDN_LR_CLOSED_FILE if high else GDN_CLOSED_FILE),ROOT);q=json.loads(fixed.read_bytes())
            src=regular(STAGES["booktrain130lr" if high else "booktrain130"][1]/"checkpoint-16/adapter_model.safetensors",ROOT)
            ab=regular(GDN_LR_CLOSED_PACK if high else GDN_CLOSED_PACK,ROOT);stream=st.enter_context(locked(ab))
            id8=q["adapter"];apack=hashlib.file_digest(stream,"sha256").hexdigest()
            if sha(fixed)!=(GDN_LR_CLOSED if high else GDN_CLOSED) or sha(src)!=id8 or apack!=(GDN_LR_CLOSED_PACK_SHA if high else GDN_CLOSED_PACK_SHA):raise ValueError("fixed pretrained 130 F32 adapter")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval"):
            explicit_eval=role=="bookcourseexpliciteval";retry=role=="bookcoursememfteval2";f=regular(BOOK_DIR/(GDN_EXPLICIT_EVAL_FILE if explicit_eval else GDN_COURSE_MEMFT_EVAL2_FILE if retry else GDN_COURSE_MEMFT_EVAL_FILE),ROOT);fullspec=json.loads(f.read_bytes());eq=fullspec["equal16"]
            if retry:
                orig=regular(BOOK_DIR/GDN_COURSE_MEMFT_EVAL_FILE,ROOT);old=json.loads(orig.read_bytes())
                if sha(orig)!=GDN_COURSE_MEMFT_EVAL or fullspec["previousFailedSpec"]!=GDN_COURSE_MEMFT_EVAL or any(fullspec[k]!=old[k]for k in set(old)-{"maximumSeconds","previousActualSeconds"}):raise ValueError("same four-arm input after prior empty refusal")
            proof=regular(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json",ROOT);z=json.loads(proof.read_bytes());tr=STAGES["booktraincourse"][1]
            ab=regular(GDN_COURSE_PACK,ROOT);stream=st.enter_context(locked(ab));id8=eq["adapter"];apack=hashlib.file_digest(stream,"sha256").hexdigest()
            if sha(f)!=(GDN_EXPLICIT_EVAL if explicit_eval else GDN_COURSE_MEMFT_EVAL2 if retry else GDN_COURSE_MEMFT_EVAL) or fullspec["courseSpec"]!=GDN_COURSE or sha(proof)!=eq["artifactProof"] or eq["artifactProof"]!=GDN_COURSE_PROOF or z["originalControllerVerified"] or z["originalReceiptSHA"]!=eq["trainingReceipt"] or sha(regular(tr/"build-receipt.json",ROOT))!=eq["trainingReceipt"] or sha(regular(tr/"checkpoint-16/adapter_model.safetensors",ROOT))!=id8 or apack!=eq["pack"] or apack!=GDN_COURSE_PACK_SHA or len(eq["sixStateSHA"])!=6 or eq["sixStateSHA"]!=z["sixStateSHA"] or any(sha(regular(tr/"checkpoint-16"/n,ROOT))!=h for n,h in z["sixStateSHA"].items()):raise ValueError("independently verified equal course pack; historical failure unchanged")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role=="bookfitpublic":
            f=regular(BOOK_DIR/GDN_FIT_PUBLIC_FILE,ROOT);pubspec=json.loads(f.read_bytes())
            if sha(f)!=GDN_FIT_PUBLIC or pubspec["previousFocusEvalSpec"]!=GDN_FIT_FOCUS_EVAL3 or pubspec["previousMemftEvalSpec"]!=GDN_FIT_MEMFT_EVAL:raise ValueError("fixed public three-arm diagnostic")
            packed=[]
            for key,tr,ev,identity in (("focus","bookfitfocus","bookfitfocuseval3",GDN_FIT_FOCUS),("memft","bookfitmemft","bookfitmemfteval",GDN_FIT_MEMFT)):
                q=pubspec[key];rr=regular(STAGES[ev][1]/"build-receipt.json",ROOT);prior=json.loads(rr.read_bytes())
                path=regular(STAGES[ev][1]/"matched16-f32.gguf",ROOT);stream=st.enter_context(locked(path));pack=hashlib.file_digest(stream,"sha256").hexdigest()
                if q["trainSpec"]!=identity or sha(rr)!=q["evalReceipt"] or sha(regular(STAGES[tr][1]/"build-receipt.json",ROOT))!=q["trainingReceipt"] or sha(regular(STAGES[tr][1]/"checkpoint-16/adapter_model.safetensors",ROOT))!=q["adapter"] or q["adapter"]!=prior["adapterSHA"] or pack!=q["packedAdapter"] or pack!=prior["packedAdapterSHA"] or (prior["actualAdapterTensors"],prior["packedAdapterTensors"],prior["GDNCoordinateReadback"],prior["peak_cuda_bytes"])!=(260,200,90,0):raise ValueError("existing verified grouped/tiled F32 pack identity")
                packed.append((path,q["adapter"],pack))
            (ab,id8,apack),memft_packed=packed
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role=="bookcontrastgroupmix":
            q,mix_rows,mix_refs,mix_sources=contrast_groupmix_identity()
            if os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("CPU only")
            ab=write_groupmix_pack(q,mix_sources,out,st);id8=q["mixedPackSHA"];apack=sha(ab);cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookfactg80causal","bookfactbalanceg96causal"):
            import gguf
            fq,fdata,fcp,ab=single_fact_causal_identity(role);stream=st.enter_context(locked(ab));id8=fq["adapter"];apack=hashlib.file_digest(stream,"sha256").hexdigest()
            h=gguf.GGUFReader(ab);tensors=h.tensors
            if apack!=fq["pack"] or len(tensors)!=218 or len({t.name for t in tensors})!=218 or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("same exact previously evaluated G80 physical pack")
            del h,tensors
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role=="bookcontrastg80route":
            import gguf
            q,route_dataset,ab=contrast_g80_route_identity();stream=st.enter_context(locked(ab));id8=q["adapter"];apack=hashlib.file_digest(stream,"sha256").hexdigest()
            if apack!=q["cpuPack"] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("reuse original CPU G80 only")
            rd=gguf.GGUFReader(ab);ts=rd.tensors
            if len(ts)!=218 or len({t.name for t in ts})!=218:raise ValueError("same physical packed topology")
            del rd,ts
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookcontrast80tail","bookcontrastcrosstail"):
            import gguf
            q,contrast_rows,contrast_refs,ab=contrast_cross_tail_identity()if role=='bookcontrastcrosstail' else contrast_eval80_tail_identity();stream=st.enter_context(locked(ab))
            id8=q["adapter"];apack=hashlib.file_digest(stream,"sha256").hexdigest()
            if apack!=q["oldNativePackSHA"] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("same actual old pack and CPU only")
            readback=gguf.GGUFReader(ab);tensors=readback.tensors
            if len(tensors)!=218 or len({t.name for t in tensors})!=218:raise ValueError("same native packed tensor inventory")
            del readback,tensors
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval"):
            semantic_eval=role=="bookcontrastsemantic88eval";comp_eval=semantic_eval or role=="bookcontrastcomp88eval";cross_eval=role=="bookcontrastcrosseval";sixth_eval=cross_eval or role=="bookcontrast96eval";fifth_eval=role=="bookcontrast80eval";fourth_eval=role=="bookcontrast64eval";third_eval=role=="bookcontrast48eval";second_eval=role=="bookcontrast32eval";q,contrast_rows,contrast_refs=contrast_comp_eval_identity(semantic_eval)if comp_eval else contrast_eval96_identity(cross_eval)if sixth_eval else contrast_eval80_identity()if fifth_eval else contrast_eval64_identity()if fourth_eval else contrast_eval48_identity()if third_eval else contrast_eval2_identity()if second_eval else contrast_eval_identity();ab,id8,apack=pack_second_checkpoint(out,"bookcontrast139semantic"if semantic_eval else "bookcontrast139competition"if comp_eval else "bookcontrast139cross"if cross_eval else "bookcontrast139sixth"if sixth_eval else "bookcontrast139fifth"if fifth_eval else "bookcontrast139fourth"if fourth_eval else "bookcontrast139last"if third_eval else "bookcontrast139continue"if second_eval else "bookcontrast139train")
            if id8!=q["adapter"] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("actual contrast adapter or CPU")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookcontrastpairprob","bookcontrastpairtail"):
            import gguf
            pairq,pair_training,paths=contrast_pair_tail_identity()if role=="bookcontrastpairtail"else contrast_pair_identity();packed=[]
            for arm in pairq["arms"]:
                a=pairq["adapters"][arm];path=paths[arm];stream=st.enter_context(locked(path));pack=hashlib.file_digest(stream,"sha256").hexdigest()
                h=gguf.GGUFReader(path);tensors=h.tensors
                if pack!=a["pack"] or len(tensors)!=218 or len({t.name for t in tensors})!=218 or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("exact prior native packs and CPU only")
                del h,tensors
                packed.append((path,a["adapter"],pack))
            (ab,id8,apack),pair_secondary=packed;cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role=="bookseen139diag":
            q,seen_training=seen139_diagnostic_identity();packed=[]
            for arm,ev in (("G130","bookcoursebideval"),("G139","bookcoursebid139eval")):
                a=q["adapters"][arm];path=regular(STAGES[ev][1]/"matched16-f32.gguf",ROOT);stream=st.enter_context(locked(path));pack=hashlib.file_digest(stream,"sha256").hexdigest()
                if pack!=a["pack"] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("exact native adapter pack or CPU")
                packed.append((path,a["adapter"],pack))
            (ab,id8,apack),seen_secondary=packed;cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in SINGLE_FACT_BALANCE_EVAL_ROLES:
            q,inp=single_fact_balance_evaluation_identity(role)
            if role=="bookfactbalanceg80":
                import gguf
                ab=regular(STAGES["bookfactg80"][1]/"checkpoint80-f32.gguf",ROOT);stream=st.enter_context(locked(ab));id8=q["adapter"];apack=hashlib.file_digest(stream,"sha256").hexdigest()
                g=gguf.GGUFReader(ab);tensors=g.tensors
                if apack!=q["pack"]or len(tensors)!=218 or len({t.name for t in tensors})!=218:raise ValueError("same existing physical G80 pack")
                del g,tensors
            else:ab,id8,apack=pack_second_checkpoint(out,q["finalRole"])
            if id8!=q["adapter"]or ab.stat().st_size!=82_099_296 or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("exact actual balance adapter or CPU")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookfactg0","bookfactg1","bookfactnewg0","bookfactg80"):
            q,inp=single_fact_followup_evaluation_identity(role)if role in SINGLE_FACT_FOLLOWUP_ROLES else single_fact_evaluation_identity(role)
            if os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("independent CPU only")
            if role in ("bookfactg1","bookfactg80"):
                ab,id8,apack=pack_second_checkpoint(out,q["finalRole"]if role=="bookfactg80"else "bookfact139train")
                if id8!=q["adapter"] or ab.stat().st_size!=82_099_296:raise ValueError("exact actual single fact portable adapter")
                cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookcoursebideval","bookcoursebid139eval"):
            q,inp=shared139_evaluation_identity()if role=="bookcoursebid139eval"else bidirectional_evaluation_identity();ab,id8,apack=pack_second_checkpoint(out,"bookcoursebid139"if role=="bookcoursebid139eval"else "bookcoursebidirectional")
            if id8!=q["adapter"] or apack!=q["expectedNativePack"] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("independent actual adapter or CPU")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role=="bookfitmemfteval":
            f=regular(BOOK_DIR/GDN_FIT_MEMFT_EVAL_FILE,ROOT)
            if sha(f)!=GDN_FIT_MEMFT_EVAL:raise ValueError("fixed MemFT-OT evaluation identity")
            fitq=json.loads(f.read_bytes());ab,id8,apack=pack_second_checkpoint(out,"bookfitmemft")
            if id8!=fitq["adapter"]:raise ValueError("actual MemFT-OT adapter identity")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3"):
            repeat_eval=role=="bookfitfocuseval2";after_interruption=role=="bookfitfocuseval3"
            f=regular(BOOK_DIR/(GDN_FIT_FOCUS_EVAL3_FILE if after_interruption else GDN_FIT_FOCUS_EVAL2_FILE if repeat_eval else GDN_FIT_FOCUS_EVAL_FILE),ROOT)
            if sha(f)!=(GDN_FIT_FOCUS_EVAL3 if after_interruption else GDN_FIT_FOCUS_EVAL2 if repeat_eval else GDN_FIT_FOCUS_EVAL):raise ValueError("fixed weighted CPU evaluation identity")
            fitq=json.loads(f.read_bytes())
            ab,id8,apack=pack_second_checkpoint(out,"bookfitfocus")
            if id8!=fitq["adapter"]:raise ValueError("actual weighted adapter identity")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role in ("bookfiteval","bookfitcpuprob"):
            f=regular(BOOK_DIR/GDN_FIT_EVAL_FILE,ROOT);fitq=json.loads(f.read_bytes());src=regular(STAGES["bookfit"][1]/"checkpoint-16/adapter_model.safetensors",ROOT)
            ab=regular(GDN_FIT_PACK,ROOT);stream=st.enter_context(locked(ab));id8=fitq["adapter"];apack=hashlib.file_digest(stream,"sha256").hexdigest()
            if sha(f)!=GDN_FIT_EVAL or sha(src)!=id8 or sha(regular(STAGES["bookfit"][1]/"build-receipt.json",ROOT))!=fitq["trainingReceipt"] or apack!=GDN_FIT_PACK_SHA:raise ValueError("fixed fit adapter")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role=="bookcourseeval":
            fixed=regular(BOOK_DIR/GDN_COURSE_EVAL_FILE,ROOT);q=json.loads(fixed.read_bytes());proof=regular(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json",ROOT);p=json.loads(proof.read_bytes())
            src=regular(STAGES["booktraincourse"][1]/"checkpoint-16/adapter_model.safetensors",ROOT)
            ab=regular(GDN_COURSE_PACK,ROOT);stream=st.enter_context(locked(ab));id8=q["adapter"];apack=hashlib.file_digest(stream,"sha256").hexdigest()
            if sha(fixed)!=GDN_COURSE_EVAL or sha(proof)!=GDN_COURSE_PROOF or q["artifactProof"]!=GDN_COURSE_PROOF or p["originalControllerVerified"] or p["originalReceiptSHA"]!=q["trainingReceipt"] or sha(regular(STAGES["booktraincourse"][1]/"build-receipt.json",ROOT))!=q["trainingReceipt"] or sha(src)!=id8 or apack!=GDN_COURSE_PACK_SHA:raise ValueError("only independent actual course adapter")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role=="bookseen":
            specfile=regular(BOOK_DIR/BOOK_SEEN_FILE,ROOT)
            if sha(specfile)!=BOOK_SEEN:raise ValueError("known-row registration")
            fixed=json.loads(specfile.read_bytes());previous=STAGES["bookg1"][1];rr=regular(previous/"build-receipt.json",ROOT)
            ab=regular(previous/"matched16-f32.gguf",ROOT);id8=fixed["adapter"];apack=sha(ab)
            if sha(rr)!=fixed["priorG1"] or apack!=fixed["samePackedAdapter"] or json.loads(rr.read_bytes())["adapterSHA"]!=id8 or sha(regular(STAGES["booktrain"][1]/"checkpoint-16/adapter_model.safetensors",ROOT))!=id8:raise ValueError("existing fixed G1 checkpoint/consumer mismatch")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        if role=="bookcompare2":
            binding=regular(BOOK_DIR/BOOK_COMPARE_FILE,ROOT);frozen=regular(BOOK_DIR/BOOK_SECOND_EVAL_FILE,ROOT)
            if sha(binding)!=BOOK_COMPARE or sha(frozen)!=BOOK_SECOND_EVAL:raise ValueError("G1/G2 frozen scope")
            q=json.loads(binding.read_bytes());comparison=json.loads(frozen.read_bytes())
            prev=STAGES["bookg1"][1];ab=regular(prev/"matched16-f32.gguf",ROOT);id8=q["adapterG1"];apack=sha(ab)
            if q["evaluateSpec"]!=BOOK_SECOND_EVAL or sha(regular(prev/"build-receipt.json",ROOT))!=comparison["G1receipt"] or apack!=comparison["packedG1"] or sha(regular(STAGES["booktrain"][1]/"checkpoint-16/adapter_model.safetensors",ROOT))!=id8 or id8!=comparison["adapterG1"]:raise ValueError("original G1 pair identity")
            cfg=dict(cfg,adapter=id8,adapterGGUF=apack)
        ap=None if role in ("bookg0","bookfactnewg0","bookfactg0","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2") else fn(L,"llama_adapter_lora_init",P,P,S)(model,os.fsencode(ab))
        if role not in ("bookg0","bookfactnewg0","bookfactg0","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2") and not ap:raise ValueError("native adapter load")
        ap32=None;id32=None;pack32=None;apthird=None;idthird=None;packthird=None
        if role in ("gsecond","greform","galigned"):
            path32,id32,pack32=pack_second_checkpoint(out,"v5aligned" if role=="galigned" else "v5reformresume" if role=="greform" else "v5second")
            ap32=fn(L,"llama_adapter_lora_init",P,P,S)(model,os.fsencode(path32))
            if not ap32:raise ValueError("second checkpoint not accepted by same native engine")
        if role=="bookcompare2":
            path32,id32,pack32=pack_second_checkpoint(out,"booktrain2")
            ap32=fn(L,"llama_adapter_lora_init",P,P,S)(model,os.fsencode(path32))
            if not ap32 or id32==id8:raise ValueError("G2 distinct exact native adapter")
        if role in ("bookfitpublic","bookseen139diag","bookcontrastpairprob","bookcontrastpairtail"):
            path32,id32,pack32=pair_secondary if role in ("bookcontrastpairprob","bookcontrastpairtail") else seen_secondary if role=="bookseen139diag" else memft_packed
            ap32=fn(L,"llama_adapter_lora_init",P,P,S)(model,os.fsencode(path32))
            if not ap32 or id32==id8 or pack32==apack:raise ValueError("second actual 130 adapter identity")
        if role in ("bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval"):
            source_role="bookcourseexplicit"if explicit_eval else "bookcoursememft"
            path32,id32,pack32=pack_second_checkpoint(out,source_role,course_step=16)
            paththird,idthird,packthird=pack_second_checkpoint(out,source_role,course_step=32)
            ap32=fn(L,"llama_adapter_lora_init",P,P,S)(model,os.fsencode(path32))
            apthird=fn(L,"llama_adapter_lora_init",P,P,S)(model,os.fsencode(paththird))
            if not ap32 or not apthird or len({id8,id32,idthird})!=3 or len({apack,pack32,packthird})!=3:raise ValueError("three distinct actual adapter identities")
        # Official model owns adapters; release context before adapter/model (ExitStack order).
        adset=fn(L,"llama_set_adapters_lora",I,P,PList,ctypes.c_size_t,FP)
        mem=fn(L,"llama_get_memory",P,P)(ctx);clear=fn(L,"llama_memory_clear",None,P,B)
        if not mem:raise ValueError("native memory")
        batch=fn(L,"llama_batch_get_one",Y,tokenI,I);decode=fn(L,"llama_decode",I,P,Y);logits=fn(L,"llama_get_logits_ith",FP,P,I)
        def forward(ids):
            arr=(I*len(ids))(*ids)
            if decode(ctx,batch(arr,len(ids)))!=0:raise ValueError("decode")
            scores=logits(ctx,-1)
            if not scores:raise ValueError("native logits")
            return np.ctypeslib.as_array(scores,shape=(nv,))
        def setup(use):
            clear(mem,True)
            handle=apthird if third_native_arm(role,use) else ap32 if secondary_native_arm(role,use) else ap
            if adset(ctx,(P*1)(handle) if use else None,1 if use else 0,(F*1)(1.) if use else None)!=0:raise ValueError("native adapter configuration")
        if role not in ("bookg0","bookfactnewg0","bookfactg0","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2"):
            first=[]
            for use in (False,True,False):
                setup(use);first.append(forward([0]).copy());print("ML02 synthetic operator response observed; no semantic input",flush=True)
            baseline,adapted,base_again=first;delta=float(np.max(np.abs(baseline-adapted)));repeat=float(np.max(np.abs(baseline-base_again)))
            if not all(np.isfinite(r).all() for r in first) or not delta>max(1e-6,10*repeat):raise ValueError("actual active vs repeat not distinguished")
            if role=="bookcompare2":
                setup("G2");new=forward([0]).copy();setup(True);restore=forward([0]).copy()
                delta2=float(np.max(np.abs(new-adapted)));repeat2=float(np.max(np.abs(restore-adapted)))
                if not all(np.isfinite(x).all() for x in (new,restore)) or not delta2>max(1e-6,10*repeat2):raise ValueError("G2 active and original G1 recovery not distinguished")
            if role in ("bookfitpublic","bookseen139diag","bookcontrastpairprob","bookcontrastpairtail"):
                setup("G96" if role in ("bookcontrastpairprob","bookcontrastpairtail") else "G139" if role=="bookseen139diag" else "GMEMFT");new=forward([0]).copy();setup(False);restore=forward([0]).copy()
                memft_delta=float(np.max(np.abs(new-baseline)));memft_zero=float(np.max(np.abs(restore-baseline)));arm_delta=float(np.max(np.abs(new-adapted)))
                if not all(np.isfinite(x).all()for x in (new,restore)) or memft_zero>1e-6 or repeat>1e-6 or min(memft_delta,arm_delta)<=1e-6:raise ValueError("both distinct actual adapters with zero restoration")
            if role in ("bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval"):
                checks=[];last=adapted
                for arm in (("GFACT16","GFACT32")if explicit_eval else ("GMEMFT16","GMEMFT32")):
                    setup(arm);new=forward([0]).copy();setup(False);restore=forward([0]).copy()
                    change=float(np.max(np.abs(new-baseline)));zero=float(np.max(np.abs(restore-baseline)));difference=float(np.max(np.abs(new-last)));diff_equal=float(np.max(np.abs(new-adapted)))
                    if not all(np.isfinite(z).all()for z in (new,restore)) or zero>1e-6 or repeat>1e-6 or min(change,difference,diff_equal)<=1e-6:raise ValueError("all three actual adapters distinct and zero restored")
                    checks.append(dict(change=change,zero=zero,difference=difference,equalDifference=diff_equal));last=new
            if role not in ("bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob"):
                setup(False);pt=regular(ROOT/"reports/ML02/D2/续研20261223/技术预验证/development.json",ROOT)
                if sha(pt)!=cfg["development"]:raise ValueError("dev inputs")
                rows=json.loads(pt.read_bytes());families=list(dict.fromkeys(r["family"] for r in rows if type(r.get("condition")) is int))[:4]
                order=[i for i,r in enumerate(rows) if r.get("family") in families and type(r.get("condition")) is int]
                if hashlib.sha256(json.dumps(order,separators=(",",":")).encode()).hexdigest()!=cfg["selection"]:raise ValueError("selection")
        def compute(messages,arm,output_cap=64):
            if output_cap not in (64,128,192) or (output_cap==128 and role not in ("bookseen","bookcompare2","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix")) or (output_cap==192 and role not in ("gdev192","bookcontrastteacher2")):raise ValueError("native output budget")
            setup(arm if secondary_native_arm(role,arm) or third_native_arm(role,arm) else (arm in ("G1","G16","G16-reference","G8","G130","G130LR","GCOURSE","GFIT","GFOCUS","GMEMFT","GEQUAL16") or (role=="bookfactg80" and arm=="G80") or (role=="bookfactbalanceg80" and arm=="G80") or (role=="bookfactbalanceg96" and arm=="G96") or (role in ("bookcoursebid139eval","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix") and arm=="G139")));ids,ih=verified_ids(messages,512-output_cap);gen=[];start=time.perf_counter();first_s=None;stop=None
            def expire():
                try:
                    if role in ("bookcoursebideval","bookcoursebid139eval","bookfactg0","bookfactg1","bookfactnewg0","bookfactg80",*SINGLE_FACT_BALANCE_EVAL_ROLES):
                        with (out/"independent-incomplete.json").open("x",encoding="utf8")as f:
                            json.dump(dict(ordinal=bid_ordinal,arm=arm,raw_tokens=list(gen),input_token_sha256=ih,elapsed_s=time.perf_counter()-start,first_token_s=first_s,incomplete=True,stop_id=None,finish_reason="timeout"),f,separators=(",",":"));f.flush();os.fsync(f.fileno())
                    else:(out/"development-incomplete.json").write_text(json.dumps(dict(raw_tokens=list(gen),input_token_sha256=ih,elapsed_s=time.perf_counter()-start,first_token_s=first_s,incomplete=True,stop_id=None)),encoding="utf8")
                finally:os._exit(73)
            timer=threading.Timer(60,expire);timer.daemon=True;timer.start();print("ML02 public evaluation started",flush=True)
            try:
                batch_ids=ids
                for _ in range(output_cap):
                    scores=forward(batch_ids);v=int(np.argmax(scores))
                    if not np.isfinite(scores[v]):raise ValueError("nonfinite greedy selection")
                    gen.append(v)
                    if first_s is None:first_s=time.perf_counter()-start
                    if eog(vocab,v):
                        if v not in (248044,248046):raise ValueError("unmatched extra EOG")
                        stop=v;break
                    batch_ids=[v]
                wall=time.perf_counter()-start
            finally:timer.cancel()
            visible=tok.decode(gen[:-1]if stop is not None else gen,skip_special_tokens=False,clean_up_tokenization_spaces=False)
            raw=dict(arm=arm,model_id=model_id,adapter_sha256=None if arm=="G0" else idthird if third_native_arm(role,arm) else id32 if secondary_native_arm(role,arm) else cfg["adapter"],input_token_sha256=ih,raw_tokens=gen,visible_text=visible,finish_reason="stop" if stop else "length",stop_id=stop,elapsed_s=wall,first_token_s=first_s,peak_cuda_bytes=0,error=None,incomplete=not bool(stop))
            return raw

        if role=="bookcontrastgroupmix":
            q,rows,refs,sources=contrast_groupmix_identity()
            for r,e in zip(rows,refs):
                if verified_ids(r["messages"],384)[1]!=e["prefixSHA"]:raise ValueError("same original eight actual input IDs")
            ob=out/"development-observations.jsonl";at=out/"development-attempts.jsonl";done=0
            def persist(f,value):
                f.write(json.dumps(value,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
            with ob.open("x",encoding="utf8")as f,at.open("x",encoding="utf8")as a:
                for r,e in zip(rows,refs):
                    persist(a,dict(id=r["id"],arm="G139",inputSHA=e["prefixSHA"],adapterSHA=id8))
                    raw=compute(r["messages"],"G139",128)
                    if raw["input_token_sha256"]!=e["prefixSHA"] or raw["adapter_sha256"]!=id8:raise ValueError("wrong mixed adapter or input")
                    persist(f,dict(id=r["id"],kind=r["kind"],**raw));done+=1;print("ML02 isolated group rollback developer",done,"/8",flush=True)
            setup(False);endRepeat=float(np.max(np.abs(forward([0]).copy()-baseline)))
            if endRepeat>1e-6 or sha(ab)!=apack or any(sha(p)!=q["sourceAdapters"][a]["pack"]for a,p in sources.items()):raise ValueError("exact unchanged two source packs, matched hybrid and zero")
            return dict(scopeSHA=CONTRAST_GROUPMIX,developmentSHA=q["developmentSHA"],requests=done,plannedRequests=8,outputCap=128,mixedIdentity=id8,packedAdapterSHA=apack,packedAdapterTensors=218,groupPhysicalFrom80=120,groupPhysicalFrom96=98,source80Pack=q["sourceAdapters"]["G80"]["pack"],source96Pack=q["sourceAdapters"]["G96"]["pack"],sourcesUnchanged=True,wholeMixedReadback=True,actualTensorReadbackCount=218,nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=endRepeat,model_id=model_id,observationsSHA=sha(ob),attemptsSHA=sha(at),ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,developerOnly=True,oldArmsNotResent=True,old80D05NotScored=True,noD4Acceptance=True)
        if role=="bookcontrastg80route":
            q,source,prior_pack=contrast_g80_route_identity();rows=json.loads(source.read_bytes());fixed={}
            for e in q["rows"]:
                row=rows[e["index"]];ids,ih=verified_ids(row["messages"],384);feat=codec["train_features"](tok,enc,row["messages"]+[dict(role="assistant",content=row["expected"])]);p0=[i for i,x in enumerate(feat["labels"])if x!=-100]
                target=[feat["labels"][i]for i in p0];sig=hashlib.sha256(json.dumps([feat["input_ids"],feat["labels"]],separators=(",",":")).encode()).hexdigest()
                if row["id"]!=e["id"] or row["kind"]!=e["kind"] or ih!=e["prefixSHA"] or len(ids)!=76 or feat["input_ids"][:p0[0]]!=ids or target[0]!=e["firstTarget"] or sig!=e["signature"] or target[-1]!=248046:raise ValueError("actual unchanged original row and its real first supervised token")
                fixed[e["id"]]=(ids,e)
            for a,b in (("P07","U07"),("P08","U08")):
                x,xa=fixed[a];y,ya=fixed[b]
                if [i for i,(u,v)in enumerate(zip(x,y))if u!=v]!=[53] or xa["alternative"]!=ya["firstTarget"] or ya["alternative"]!=xa["firstTarget"]:raise ValueError("exact same-template one-ID-token contrast")
            ob=out/"first-token-prefills.jsonl";at=out/"first-token-attempts.jsonl";done=0
            def persist(f,v):
                f.write(json.dumps(v,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
            with ob.open("x",encoding="utf8")as sink,at.open("x",encoding="utf8")as attempts:
                for e in q["rows"]:
                    ids,_=fixed[e["id"]];setup(True);ident=dict(id=e["id"],inputSHA=e["prefixSHA"],adapterSHA=id8,correctToken=e["firstTarget"],alternativeToken=e["alternative"])
                    persist(attempts,ident);start=time.monotonic();v=forward(ids).astype(np.float64,copy=True);mx=float(v.max());correct=float(v[e["firstTarget"]]);wrong=float(v[e["alternative"]])
                    if not np.isfinite(v).all():raise ValueError("nonfinite actual first token distribution")
                    norm=mx+float(np.log(np.exp(v-mx).sum(dtype=np.float64)))
                    persist(sink,dict(**ident,correctLogP=correct-norm,alternativeLogP=wrong-norm,margin=correct-wrong,argmaxId=int(np.argmax(v)),correctRank=int(np.count_nonzero(v>correct))+1,alternativeRank=int(np.count_nonzero(v>wrong))+1,seconds=time.monotonic()-start));done+=1;del v
                    print("ML02 original reversed-template first token prefill",done,"/4",flush=True)
            setup(False);endRepeat=float(np.max(np.abs(forward([0]).copy()-baseline)))
            if done!=4 or endRepeat>1e-6 or sha(prior_pack)!=apack:raise ValueError("only four actual prefill paths and actual zero restoration")
            return dict(scopeSHA=CONTRAST_G80_ROUTE,semanticPrefills=done,requests=0,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,actualAdapterTensors=278,packedAdapterTensors=218,adapterSHA=id8,packedAdapterSHA=apack,nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=endRepeat,scopeNativeDiagnostic=q["nativeConclusion"],observationsSHA=sha(ob),attemptsSHA=sha(at),ownHardRSSLimitReadbackBytes=cap,noGeneration=True,noPack=True,noD4Acceptance=True,formalTraining=False)
        if role in ("bookcontrast80tail","bookcontrastcrosstail"):
            q,rows,refs,prior_pack=contrast_cross_tail_identity()if role=='bookcontrastcrosstail' else contrast_eval80_tail_identity()
            for r,e in zip(rows,refs):
                if verified_ids(r["messages"],384)[1]!=e["prefixSHA"]:raise ValueError("same frozen input")
            ob=out/"development-observations.jsonl";at=out/"development-attempts.jsonl";done=0
            def persist(f,value):
                f.write(json.dumps(value,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
            with ob.open("x",encoding="utf8")as f,at.open("x",encoding="utf8")as a:
                for r,e in zip(rows,refs):
                    persist(a,dict(id=r["id"],arm="G139",inputSHA=e["prefixSHA"],adapterSHA=id8))
                    raw=compute(r["messages"],"G139",128)
                    if raw["input_token_sha256"]!=e["prefixSHA"] or raw["adapter_sha256"]!=id8:raise ValueError("wrong actual tail arm input")
                    persist(f,dict(id=r["id"],kind=r["kind"],**raw));done+=1
            setup(False);endRepeat=float(np.max(np.abs(forward([0]).copy()-baseline)))
            if endRepeat>1e-6 or sha(prior_pack)!=apack:raise ValueError("zero restoration and same immutable old pack")
            return dict(scopeSHA=CONTRAST_CROSS_TAIL if role=='bookcontrastcrosstail' else CONTRAST_EVAL80_TAIL,developmentSHA=q["developmentSHA"],requests=done,plannedRequests=q['requests'],outputCap=128,packedAdapterTensors=218,packedAdapterSHA=apack,adapterSHA=id8,nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=endRepeat,model_id=model_id,observationsSHA=sha(ob),attemptsSHA=sha(at),ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,developerOnly=True,oldAnyAttemptNotResent=True,historicalFailureUnchanged=True,reusedSameNativePack=True,noFullEightClaim=True,unknownAttemptNoAnswer=q["unknownAttemptNoAnswer"],oldObservationsSHA=q["oldObservationsSHA"],oldAttemptsSHA=q["oldAttemptsSHA"])
        if role in ("bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval"):
            q,rows,refs=contrast_comp_eval_identity(semantic_eval)if comp_eval else contrast_eval96_identity(cross_eval)if sixth_eval else contrast_eval80_identity()if fifth_eval else contrast_eval64_identity()if fourth_eval else contrast_eval48_identity()if third_eval else contrast_eval2_identity()if second_eval else contrast_eval_identity()
            for r,e in zip(rows,refs):
                if verified_ids(r["messages"],384)[1]!=e["prefixSHA"]:raise ValueError("same frozen input as G0")
            ob=out/"development-observations.jsonl";at=out/"development-attempts.jsonl";done=0
            def persist(f,v):
                f.write(json.dumps(v,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
            with ob.open("x",encoding="utf8")as f,at.open("x",encoding="utf8")as a:
                for r,e in zip(rows,refs):
                    persist(a,dict(id=r["id"],arm="G139",inputSHA=e["prefixSHA"],adapterSHA=id8))
                    raw=compute(r["messages"],"G139",128)
                    if raw["input_token_sha256"]!=e["prefixSHA"] or raw["adapter_sha256"]!=id8:raise ValueError("wrong actual new arm input")
                    persist(f,dict(id=r["id"],kind=r["kind"],**raw));done+=1;print("ML02 frozen contrast G139 developer",done,"/8",flush=True)
            setup(False);endRepeat=float(np.max(np.abs(forward([0]).copy()-baseline)))
            if endRepeat>1e-6:raise ValueError("actual G139 zero restoration")
            return dict(scopeSHA=(CONTRAST_SEMANTIC_EVAL if semantic_eval else CONTRAST_COMP_EVAL) if comp_eval else (CONTRAST_CROSS_EVAL if cross_eval else CONTRAST_EVAL96) if sixth_eval else CONTRAST_EVAL80 if fifth_eval else CONTRAST_EVAL64 if fourth_eval else CONTRAST_EVAL48 if third_eval else CONTRAST_EVAL2 if second_eval else CONTRAST_EVAL,developmentSHA=q["developmentSHA"],requests=done,plannedRequests=8,outputCap=128,actualAdapterTensors=278,packedAdapterTensors=218,GDNCoordinateReadback=90,sharedDirectPairs=9,packedAdapterSHA=apack,adapterSHA=id8,nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=endRepeat,model_id=model_id,observationsSHA=sha(ob),attemptsSHA=sha(at),ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,developerOnly=True,oldG0NotResent=True,**(dict(historicalSaveFailedUnchanged=True,oldG0And16NotResent=True,artifactProof=CONTRAST_SECOND_PROOF)if second_eval else dict(historicalFailuresUnchanged=True,oldG0And16And32NotResent=True,sourceEvaluationProof=CONTRAST_EVAL2_PROOF,sourceArtifactProof=CONTRAST_SECOND_PROOF)if third_eval else dict(historicalFailuresUnchanged=True,oldG0And16And32And48NotResent=True,sourceEvaluationProof=CONTRAST_EVAL2_PROOF,sourceArtifactProof=CONTRAST_SECOND_PROOF,prior48QualityResult=CONTRAST_EVAL48_RESULT)if fourth_eval else dict(historicalFailuresUnchanged=True,oldG0And16And32And48And64NotResent=True,sourceEvaluationProof=CONTRAST_EVAL2_PROOF,sourceArtifactProof=CONTRAST_SECOND_PROOF,prior64QualityResult=CONTRAST_EVAL64_RESULT)if fifth_eval else dict(historicalFailuresUnchanged=True,oldG0And16And32And48And64And80NotResent=True,sourceEvaluationProof=CONTRAST_EVAL2_PROOF,sourceArtifactProof=CONTRAST_SECOND_PROOF,prior80QualityResult=CONTRAST_EVAL80_RESULT,prior80D05Unanswered=True,**({"crossCourseSpec":CONTRAST_CROSS,"oldAllArmsNotResent":True,"crossCourseStaticSHA":q["crossCourseStaticSHA"],"priorSemanticFailure":CONTRAST_SEMANTIC_FAILURE}if cross_eval else {}))if sixth_eval else dict(historicalFailuresUnchanged=True,oldAllArmsNotResent=True,sameDoseOrdinary88NotEvaluated=True,competitionDiagnosticProof=CONTRAST_PAIR_RESULT,previous96Quality=CONTRAST_EVAL96_RESULT,**({"semanticPriorFailure":CONTRAST_COMP_FAILURE,"semanticPriorEval":CONTRAST_COMP_EVAL}if semantic_eval else {}))if comp_eval else {}))
        if role in ("bookcontrastg0","bookcontrastteacher","bookcontrastteacher2"):
            teacher2=role=="bookcontrastteacher2";teacher=teacher2 or role=="bookcontrastteacher";q,rows,refs=contrast_teacher_identity(teacher2)if teacher else contrast_g0_identity();output_cap=q["outputCap"]if teacher else 128
            if os.environ.get("CUDA_VISIBLE_DEVICES")!="-1" or ap is not None:raise ValueError("G0 only CPU")
            for r,e in zip(rows,refs):
                if verified_ids(r["messages"],512-output_cap)[1]!=e["prefixSHA"]:raise ValueError("same frozen open-book or developer prompt")
            ob=out/"development-observations.jsonl";at=out/"development-attempts.jsonl";n=0
            def persist(f,v):
                f.write(json.dumps(v,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
            with ob.open("x",encoding="utf8")as f,at.open("x",encoding="utf8")as a:
                for r,e in zip(rows,refs):
                    persist(a,dict(id=r["id"],arm="G0",inputSHA=e["prefixSHA"]))
                    raw=compute(r["messages"],"G0",output_cap)
                    if raw["input_token_sha256"]!=e["prefixSHA"] or raw["adapter_sha256"]is not None:raise ValueError("G0 returned wrong input or adapter")
                    persist(f,dict(id=r["id"],kind=r["kind"],**raw));n+=1;print("ML02 frozen G0 teacher"if teacher else "ML02 frozen G0 developer",n,"/4"if teacher else "/8",flush=True)
            return dict(scopeSHA=(CONTRAST_TEACHER2 if teacher2 else CONTRAST_TEACHER) if teacher else CONTRAST_G0,**(dict(factsSHA=q["factsSHA"],trainingSHA=q["trainingSHA"],teacherQualificationOnly=True,noTeacherCache=True)if teacher else dict(developmentSHA=q["developmentSHA"])),requests=n,plannedRequests=4 if teacher else 8,outputCap=output_cap,actualAdapterTensors=0,adapterSHA=None,model_id=model_id,observationsSHA=sha(ob),attemptsSHA=sha(at),ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,developerOnly=True)
        if role in ("bookfactg0","bookfactg1","bookfactnewg0","bookfactg80",*SINGLE_FACT_BALANCE_EVAL_ROLES):
            trained=role in ("bookfactg1","bookfactg80",*SINGLE_FACT_BALANCE_EVAL_ROLES);arm=q["roleArm"];adapter=id8 if trained else None
            guide="这是虚构的记录练习。你是记录者。请依据已知记录和本轮明确的信息回答；没有依据的部分保留未知，普通问题照常回答。"
            inputs=independent_event_messages(inp.read_bytes(),q["inputSHA"],q["inputBytes"],guide,count=8)
            rows=[]
            for ord_,msg,ph in inputs:
                ids,ih=verified_ids(msg,384);rows.append((ord_,msg,ph,ih))
            if len({r[3]for r in rows})!=8:raise ValueError("duplicate independent single fact native prompt")
            obs=out/"independent-observations.jsonl";att=out/"independent-attempts.jsonl";done=[]
            with obs.open("x",encoding="utf8")as f,att.open("x",encoding="utf8")as a:
                for bid_ordinal,msg,ph,ih in rows:
                    if time.time()-regular(out/"build-status.txt",ROOT).stat().st_birthtime+120>=q["activity"]:break
                    a.write(json.dumps(dict(ordinal=bid_ordinal,arm=arm,promptSHA256=ph,input_token_sha256=ih,adapter_sha256=adapter),separators=(",",":"))+"\n");a.flush();os.fsync(a.fileno())
                    v=compute(msg,arm,128)
                    if v["input_token_sha256"]!=ih or v["adapter_sha256"]!=adapter:raise ValueError("independent single-fact input/adaptor")
                    f.write(json.dumps(dict(ordinal=bid_ordinal,promptSHA256=ph,**v),ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno());done.append(bid_ordinal)
            setup(False);zero=float(np.max(np.abs(forward([0]).copy()-baseline)))if trained else 0.
            if zero>1e-6:raise ValueError("zero restored")
            return dict(requests=len(done),plannedRequests=8,completedOrdinals=done,unattemptedOrdinals=list(range(len(done),8)),fullPanel=len(done)==8,outputCap=128,scopeSHA=single_fact_identity(role),inputSHA=q["inputSHA"],actualAdapterTensors=278 if trained else 0,packedAdapterTensors=218 if trained else 0,GDNCoordinateReadback=90 if trained else 0,sharedDirectPairs=9 if trained else 0,model_id=model_id,adapterSHA=adapter,packedAdapterSHA=apack if trained else None,nativeChange=delta if trained else 0.,nativeZeroRepeat=repeat if trained else 0.,nativeZeroFinal=zero,ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=len(done),originalHoldoutCalls=0,peak_cuda_bytes=0,formalTraining=False,noD4AcceptanceClaim=True,independentExplorationOnly=True,observationsSHA=sha(obs),attemptsSHA=sha(att))
        if role in ("bookcoursebideval","bookcoursebid139eval"):
            new139=role=="bookcoursebid139eval";arms=[("G139",id8)]if new139 else [("G0",None),("G1",id8)]
            guide=json.loads(regular(GDN_BID_DIR/"合成事件事实清单.json",ROOT).read_bytes())["system"]
            inputs=independent_event_messages(inp.read_bytes(),q["inputSHA"],q["inputBytes"],guide)
            rows=[]
            for ord_,msg,ph in inputs:
                ids,ih=verified_ids(msg,384);rows.append((ord_,msg,ph,ih))
            if len({r[3]for r in rows})!=15:raise ValueError("duplicate independent native prompt")
            obs=out/"independent-observations.jsonl";att=out/"independent-attempts.jsonl";seen=set();done=[]
            with obs.open("x",encoding="utf8")as f,att.open("x",encoding="utf8")as a:
                for bid_ordinal,msg,ph,ih in rows:
                    if time.time()-regular(out/"build-status.txt",ROOT).stat().st_birthtime+q["minimumPairCleanupMargin"]>=q["activity"]:break
                    for arm,adapter in arms:
                        if (arm,ih)in seen:raise ValueError("duplicate independent first answer")
                        seen.add((arm,ih));a.write(json.dumps(dict(ordinal=bid_ordinal,arm=arm,promptSHA256=ph,input_token_sha256=ih,adapter_sha256=adapter),separators=(",",":"))+"\n");a.flush();os.fsync(a.fileno())
                        v=compute(msg,arm,128)
                        if v["input_token_sha256"]!=ih or v["adapter_sha256"]!=adapter:raise ValueError("independent paired identity")
                        f.write(json.dumps(dict(ordinal=bid_ordinal,promptSHA256=ph,**v),ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno())
                    done.append(bid_ordinal)
            if len(seen)!=len(arms)*len(done):raise ValueError("independent exact arm consumption")
            setup(False);zero=float(np.max(np.abs(forward([0]).copy()-baseline)))
            if zero>1e-6:raise ValueError("zero restored after independent evaluation")
            return dict(requests=len(seen),plannedRequests=15 if new139 else 30,**(dict(soloRows=len(done),priorG0And130NotResent=True,sharedDirectPairs=9)if new139 else dict(pairedRows=len(done))),completedOrdinals=done,unattemptedOrdinals=list(range(len(done),15)),fullPanel=len(done)==15,outputCap=128,scopeSHA=SHARED139_EVAL if new139 else GDN_BID_EVAL,inputSHA=q["inputSHA"],actualAdapterTensors=278 if new139 else 260,packedAdapterTensors=218 if new139 else 200,GDNCoordinateReadback=90,model_id=model_id,adapterSHA=id8,packedAdapterSHA=apack,nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=zero,ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=len(seen),originalHoldoutCalls=0,peak_cuda_bytes=0,formalTraining=False,noD4AcceptanceClaim=True,independentExplorationOnly=True,observationsSHA=sha(obs),attemptsSHA=sha(att))
        if role in ("bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval"):
            pub=regular(BOOK_DIR/"development.json",ROOT);prior={k:regular(STAGES[k][1]/"public-observations.jsonl",ROOT)for k in (("bookcourseeval","bookfitpublic","bookcoursememfteval2")if explicit_eval else ("bookcourseeval","bookfitpublic"))}
            ids_used=sorted({r["id"]for f in prior.values()for r in map(json.loads,f.read_text("utf8").splitlines())if r["id"][0]in("D","C","U")})
            if sha(pub)!=fullspec["publicSource"] or {k:sha(f)for k,f in prior.items()}!=fullspec["priorPublicTraces"] or ids_used!=fullspec["excludedPreviousIDs"] or fullspec["arms"]!=(["G0","GEQUAL16","GFACT16","GFACT32"]if explicit_eval else ["G0","GEQUAL16","GMEMFT16","GMEMFT32"]) or fullspec["requests"]!=32 or fullspec["minimumCoreRequests"]!=16 or fullspec["outputCap"]!=128 or fullspec["stopBeforeWholeRowReserve"]!=300 or len(fullspec["rows"])!=8 or len(fullspec["pairs"])!=2 or [r["kind"]for r in fullspec["rows"][:4]]!=["core"]*4 or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("exact four-arm public scope")
            rows=json.loads(pub.read_bytes());obs=out/"public-observations.jsonl";seen=set();done=[]
            with obs.open("x",encoding="utf8")as f:
                for ref in fullspec["rows"]:
                    elapsed=time.time()-regular(out/"build-status.txt",ROOT).stat().st_birthtime
                    if elapsed+fullspec["stopBeforeWholeRowReserve"]>=fullspec["activity"]:break
                    row=rows[ref["index"]];rid=row["id"];msg=row["messages"];ids,ih=verified_ids(msg,384)
                    actualkind="core" if "family"in row else row["kind"]
                    if rid!=ref["id"] or rid in ids_used or actualkind!=ref["kind"] or row["expected"]!=ref["expected"] or (actualkind=="core" and (row["family"]!=ref["family"] or row["condition"]!=ref["condition"])) or hashlib.sha256(json.dumps(msg,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=ref["promptHash"] or ih!=ref["nativePrefix"] or len(ids)!=ref["prefixLength"]:raise ValueError("frozen four-arm native public input")
                    for arm,adapter in (("G0",None),("GEQUAL16",id8),("GFACT16"if explicit_eval else "GMEMFT16",id32),("GFACT32"if explicit_eval else "GMEMFT32",idthird)):
                        if (arm,ih)in seen:raise ValueError("duplicate four-arm first answer")
                        seen.add((arm,ih));v=compute(msg,arm,128)
                        if v["input_token_sha256"]!=ih or v["adapter_sha256"]!=adapter:raise ValueError("four-arm input and adapter")
                        f.write(json.dumps(dict(id=rid,kind=actualkind,**v),ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno())
                    done.append(rid)
            if len(done)<4 or len(seen)!=4*len(done):raise ValueError("fewer than complete four-row core comparison")
            setup(False);zero=float(np.max(np.abs(forward([0]).copy()-baseline)))
            if zero>1e-6:raise ValueError("zero restored after four-arm comparison")
            return dict(requests=len(seen),plannedRequests=32,publicRows=len(done),completedRows=done,unattemptedRows=[r["id"]for r in fullspec["rows"][len(done):]],outputCap=128,scopeSHA=GDN_EXPLICIT_EVAL if explicit_eval else GDN_COURSE_MEMFT_EVAL2 if role=="bookcoursememfteval2"else GDN_COURSE_MEMFT_EVAL,observationsSHA=sha(obs),actualAdapterTensors=260,packedAdapterTensors=200,GDNCoordinateReadback=90,ownHardRSSLimitReadbackBytes=cap,model_id=model_id,adapterSHA=id8,packedAdapterSHA=apack,**(dict(fact16AdapterSHA=id32,fact16PackedSHA=pack32,fact32AdapterSHA=idthird,fact32PackedSHA=packthird)if explicit_eval else dict(memft16AdapterSHA=id32,memft16PackedSHA=pack32,memft32AdapterSHA=idthird,memft32PackedSHA=packthird)),nativeChange=delta,nativeZeroRepeat=repeat,additionalNativeChecks=checks,nativeZeroFinal=zero,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,noD4AcceptanceClaim=True)
        if role=="bookfitpublic":
            pub=regular(BOOK_DIR/"development.json",ROOT);prior=regular(STAGES["bookcourseeval"][1]/"public-observations.jsonl",ROOT)
            if sha(pub)!=pubspec["publicSource"] or sha(prior)!=pubspec["excludedPreviousPublicTrace"] or pubspec["excludedPreviousIDs"]!=sorted({r["id"]for r in map(json.loads,prior.read_text("utf8").splitlines())if r["id"].startswith("D")}) or pubspec["requests"]!=12 or pubspec["outputCap"]!=128 or pubspec["arms"]!=["G0","GFOCUS","GMEMFT"] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("only new frozen public inputs")
            rows=json.loads(pub.read_bytes());obs=out/"public-observations.jsonl";seen=set()
            if len(pubspec["rows"])!=4 or [r["index"]for r in pubspec["rows"]]!=sorted(r["index"]for r in pubspec["rows"]) or len(pubspec["pairs"])!=2:raise ValueError("frozen pair order")
            with obs.open("x",encoding="utf8")as f:
                for ref in pubspec["rows"]:
                    row=rows[ref["index"]];rid=row["id"];msg=row["messages"];ids,ih=verified_ids(msg,384)
                    if rid!=ref["id"] or rid in pubspec["excludedPreviousIDs"] or row["family"]!=ref["family"] or row["condition"]!=ref["condition"] or row["expected"]!=ref["expected"] or hashlib.sha256(json.dumps(msg,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=ref["promptHash"] or ih!=ref["nativePrefix"] or len(ids)!=ref["prefixLength"]:raise ValueError("frozen native public question")
                    for arm,adapter in (("G0",None),("GFOCUS",id8),("GMEMFT",id32)):
                        if (arm,ih) in seen:raise ValueError("one first answer per exact arm/input")
                        seen.add((arm,ih));v=compute(msg,arm,128)
                        if v["input_token_sha256"]!=ih or v["adapter_sha256"]!=adapter:raise ValueError("three-arm identity")
                        f.write(json.dumps(dict(id=rid,**v),ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno())
            if len(seen)!=12:raise ValueError("exact 12 public first responses")
            setup(False);endRepeat=float(np.max(np.abs(forward([0]).copy()-baseline)))
            if endRepeat>1e-6:raise ValueError("zero restored after public comparison")
            return dict(requests=12,publicRows=4,outputCap=128,scopeSHA=GDN_FIT_PUBLIC,observationsSHA=sha(obs),actualAdapterTensors=260,packedAdapterTensors=200,GDNCoordinateReadback=90,ownHardRSSLimitReadbackBytes=cap,model_id=model_id,adapterSHA=id8,packedAdapterSHA=apack,memftAdapterSHA=id32,memftPackedAdapterSHA=pack32,nativeChange=delta,nativeZeroRepeat=repeat,memftNativeChange=memft_delta,memftNativeZero=memft_zero,adapterDifference=arm_delta,nativeZeroFinal=endRepeat,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,noD4AcceptanceClaim=True)
        if role in ("bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval"):
            focused=role in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval");active="GMEMFT" if role=="bookfitmemfteval" else "GFOCUS"if focused else "GFIT"
            tr=regular(GDN_COURSE_DIR/"training.json",ROOT);cert=regular(GDN_COURSE_DIR/"首个四册来源组刻意拟合_原生静态核验.json",ROOT);stfit=json.loads(cert.read_bytes());rr=json.loads(tr.read_bytes())
            if sha(tr)!=fitq["sourceData"] or sha(cert)!=GDN_FIT_STATIC or fitq["staticFit"]!=GDN_FIT_STATIC or fitq["fitSpec"]!=GDN_FIT or fitq["requests"]!=8 or fitq["outputCap"]!=128 or [e["id"]for e in fitq["rows"]]!=["N01","N02","N03","N04"] or fitq["arms"]!=["G0",active] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("only four frozen seen questions")
            ob=out/"public-observations.jsonl";seen=set()
            with ob.open("x",encoding="utf8") as f:
                for ref,known in zip(fitq["rows"],stfit["rows"]):
                    row=rr[ref["index"]];rid=row["id"];msg=row["messages"];ids,ih=verified_ids(msg,384)
                    if rid!=ref["id"] or rid!=known["id"] or ih!=ref["prefixSHA"] or ih!=known["prefixSHA"]:raise ValueError("four fit input exact")
                    for arm in ("G0",active):
                        if (arm,ih) in seen:raise ValueError("same fit input repeated")
                        seen.add((arm,ih));v=compute(msg,arm,128)
                        if v["input_token_sha256"]!=ih or v["adapter_sha256"]!=(None if arm=="G0"else id8):raise ValueError("same fit arm")
                        f.write(json.dumps(dict(id=rid,**v),ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno())
            if len(seen)!=8:raise ValueError("exactly 8 seen responses")
            setup(False);last=forward([0]).copy();endRepeat=float(np.max(np.abs(last-baseline)))
            if endRepeat>1e-6:raise ValueError("zero restored after fit")
            return dict(requests=8,knownRows=4,outputCap=128,scopeSHA=GDN_FIT_MEMFT_EVAL if role=="bookfitmemfteval" else GDN_FIT_FOCUS_EVAL3 if role=="bookfitfocuseval3" else GDN_FIT_FOCUS_EVAL2 if role=="bookfitfocuseval2" else GDN_FIT_FOCUS_EVAL if focused else GDN_FIT_EVAL,observationsSHA=sha(ob),actualAdapterTensors=260,packedAdapterTensors=200,GDNCoordinateReadback=90,ownHardRSSLimitReadbackBytes=cap,model_id=model_id,adapterSHA=id8,packedAdapterSHA=apack,nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=endRepeat,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,noGeneralizationClaim=True)
        if role=="bookcourseeval":
            csp=regular(BOOK_DIR/"G0六答预核_一次冻结.json",ROOT);pub=regular(BOOK_DIR/"development.json",ROOT)
            if sha(csp)!=q["closedSpec"] or q["closedSpec"]!=BOOK_SPEC or sha(pub)!=q["publicSource"] or q["closedOrder"]!=["B1","B2","B3","B4"] or q["closedCalls"]!=4 or q["publicCalls"]!=8 or q["closedCap"]!=64 or q["publicCap"]!=128 or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("frozen course evaluation")
            old=regular(STAGES["bookg0"][1]/"public-observations.jsonl",ROOT);oldlr=regular(STAGES["bookg130lr"][1]/"public-observations.jsonl",ROOT)
            if sha(old)!=q["G0raw"] or sha(oldlr)!=q["baselineLR4raw"]:raise ValueError("same closed inputs")
            prior_ids={v["id"]:v["input_token_sha256"] for v in map(json.loads,old.read_text("utf8").splitlines())}
            closed=json.loads(csp.read_bytes())["rows"][:4];public=json.loads(pub.read_bytes());obs=out/"public-observations.jsonl";seen=set()
            with obs.open("x",encoding="utf8") as f:
                for row in closed:
                    msg=row["messages"];ids,ih=verified_ids(msg,448);rid=row["id"]
                    if rid not in q["closedOrder"] or ih!=prior_ids[rid] or ("GCOURSE",ih)in seen:raise ValueError("prior exact closed question")
                    seen.add(("GCOURSE",ih));v=compute(msg,"GCOURSE",64)
                    if v["adapter_sha256"]!=id8 or v["input_token_sha256"]!=ih:raise ValueError("course arm")
                    f.write(json.dumps(dict(id=rid,kind="closed",**v),ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno())
                for ref in q["publicRows"]:
                    row=public[ref["index"]];rid=row["id"];msg=row["messages"];ids,ih=verified_ids(msg,384)
                    if rid!=ref["id"] or row["condition"]!=ref["condition"] or hashlib.sha256(json.dumps(msg,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=ref["promptHash"]:raise ValueError("fixed initial public pairing")
                    for arm in ("G0","GCOURSE"):
                        if (arm,ih) in seen:raise ValueError("duplicate diagnostic input")
                        seen.add((arm,ih));v=compute(msg,arm,128)
                        if v["input_token_sha256"]!=ih or v["adapter_sha256"]!=(None if arm=="G0"else id8):raise ValueError("same paired arm")
                        f.write(json.dumps(dict(id=rid,kind="public",**v),ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno())
            if len(seen)!=12:raise ValueError("exact one closed + paired public evaluation")
            setup(False);last=forward([0]).copy();endRepeat=float(np.max(np.abs(last-baseline)))
            if endRepeat>1e-6:raise ValueError("zero restored after course")
            return dict(requests=12,closedCalls=4,publicCalls=8,closedCap=64,publicCap=128,scopeSHA=GDN_COURSE_EVAL,observationsSHA=sha(obs),actualAdapterTensors=260,packedAdapterTensors=200,GDNCoordinateReadback=90,ownHardRSSLimitReadbackBytes=cap,model_id=model_id,adapterSHA=id8,packedAdapterSHA=apack,nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=endRepeat,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False)
        if role in ("bookg0","bookg1","bookg130","bookg130lr"):
            base_only=role=="bookg0";arm="G0" if base_only else "G130LR" if role=="bookg130lr" else "G130" if role=="bookg130" else "G1"
            p=regular(BOOK_DIR/"G0六答预核_一次冻结.json",ROOT)
            if sha(p)!=BOOK_SPEC or (ap is None)!=base_only or ap32 is not None or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("closed base-only input")
            z=json.loads(p.read_bytes());rows=z["rows"];ob=out/"public-observations.jsonl";seen=set()
            if [a["id"] for a in rows]!=z["presentationOrder"] or len(rows)!=6 or [a["kind"] for a in rows]!=["closed"]*4+["explicit"]*2:raise ValueError("six frozen rows")
            if not base_only:
                rows=rows[:4];orig=regular(STAGES["bookg0"][1]/"public-observations.jsonl",ROOT);g1=json.loads(regular(BOOK_DIR/GDN_LR_CLOSED_FILE if role=="bookg130lr" else BOOK_DIR/GDN_CLOSED_FILE if role=="bookg130"else BOOK_DIR/BOOK_G1_FILE,ROOT).read_bytes())
                if role in ("bookg130","bookg130lr") and (sha(regular(BOOK_DIR/(GDN_LR_CLOSED_FILE if role=="bookg130lr"else GDN_CLOSED_FILE),ROOT))!=(GDN_LR_CLOSED if role=="bookg130lr"else GDN_CLOSED) or sha(regular(STAGES["bookg1"][1]/"public-observations.jsonl",ROOT))!=g1["G1raw"]):raise ValueError("same old closed input")
                if role=="bookg130lr" and (g1["baselineG130Binding"]!=GDN_CLOSED or sha(regular(STAGES["bookg130"][1]/"public-observations.jsonl",ROOT))!=g1["baselineG130Raw"] or sha(regular(STAGES["bookg130"][1]/"build-receipt.json",ROOT))!=g1["baselineG130Receipt"]):raise ValueError("same 130 low-rate comparison")
                if sha(orig)!=g1["G0raw"] or [r["id"] for r in rows]!=g1["frozenOrder"]:raise ValueError("matched closed rows")
                prior_ids={v["id"]:v["input_token_sha256"] for v in map(json.loads,orig.read_text("utf8").splitlines())}
            with ob.open("x",encoding="utf8") as f:
                for row in rows:
                    msg=row["messages"];ids,ih=verified_ids(msg)
                    if len(msg)!=2 or [m["role"] for m in msg]!=["system","user"] or any(set(m)!={"role","content"} for m in msg) or ih in seen:raise ValueError("sealed messages only")
                    if not base_only and ih!=prior_ids[row["id"]]:raise ValueError("different G0/G1 input")
                    seen.add(ih);v=compute(msg,arm)
                    if v["input_token_sha256"]!=ih or v["adapter_sha256"]!=(None if base_only else id8) or v["elapsed_s"]>=60:raise ValueError("unexpected arm/time")
                    f.write(json.dumps(dict(id=row["id"],**v),ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno())
            return dict(requests=len(rows),scopeSHA=BOOK_SPEC if base_only else GDN_LR_CLOSED if role=="bookg130lr" else GDN_CLOSED if role=="bookg130"else BOOK_G1,observationsSHA=sha(ob),model_id=model_id,adapterSHA=None if base_only else id8,packedAdapterSHA=None if base_only else apack,nativeChange=None if base_only else delta,nativeZeroRepeat=None if base_only else repeat,actualAdapterTensors=0 if base_only else 260 if role in ("bookg130","bookg130lr") else 80,packedAdapterTensors=200 if role in ("bookg130","bookg130lr") else 0 if base_only else 80,GDNCoordinateReadback=90 if role in ("bookg130","bookg130lr") else 0,ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False)
        def candidate(ids,target,use,trace_tokens=False):
            setup(use);prev=ids;marg=[];rank=[];terms=[];argmax=[]
            for token in target:
                x=forward(prev).astype(np.float64,copy=True)
                top=np.max(x);a=x[token]
                if not np.isfinite(top) or not np.isfinite(a) or np.isnan(x).any():raise ValueError("invalid candidate logits")
                lp=float(a-top-np.log(np.exp(x-top).sum(dtype=np.float64)))
                terms.append(lp);marg.append(float(a-top));rank.append(int(np.count_nonzero(x>a))+1);prev=[token]
                if trace_tokens:argmax.append(int(np.argmax(x)))
            result=dict(logp=terms,total=sum(terms),body=sum(terms[:-1]),firstGap=marg[0],firstRank=rank[0])
            if trace_tokens:result.update(targetRanks=rank,argmaxIds=argmax,firstWrong=next((i for i,(x,y)in enumerate(zip(argmax,target))if x!=y),None))
            return result
        if role in ("bookfactg80causal","bookfactbalanceg96causal"):
            arm="G96"if role=="bookfactbalanceg96causal"else "G80";rows={r["id"]:r for r in json.loads(fdata.read_bytes())};fixed=[]
            for e in fq["rows"]:
                msg=rows[e["id"]]["messages"];ids,ih=verified_ids(msg,384);targets={}
                if ih!=e["prefixSHA"]:raise ValueError("held-in native prefix")
                for opt in e["choices"]:
                    feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=rows[opt["source"]]["expected"])]);p0=[i for i,t in enumerate(feat["labels"])if t!=-100];target=[feat["labels"][i]for i in p0]
                    if feat["input_ids"][:p0[0]]!=ids or target!=opt["targetIds"] or p0!=list(range(len(ids),len(ids)+len(target))) or target[-1]!=248046 or hashlib.sha256(json.dumps([feat["input_ids"],feat["labels"]],separators=(",",":")).encode()).hexdigest()!=opt["featureSHA"]:raise ValueError("exact fixed causal path")
                    targets[opt["source"]]=target
                if len(targets)!=2 or list(targets.values())[0][0]==list(targets.values())[1][0]:raise ValueError("same first divergence")
                fixed.append((e,ids,ih,targets))
            ob=out/"paired-causal.jsonl";at=out/"paired-attempts.jsonl";seen=set();positions=0;start_all=time.monotonic()
            def persist(f,v):
                f.write(json.dumps(v,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
            with ob.open("x",encoding="utf8")as f,at.open("x",encoding="utf8")as a:
                for e,ids,ih,targets in fixed:
                    if time.monotonic()-start_all>840:break
                    for key,target in targets.items():
                        ident=dict(id=e["id"],arm=arm,candidate=key,inputSHA=ih,adapterSHA=id8)
                        if (e["id"],key)in seen:raise ValueError("duplicate causal path")
                        persist(a,ident);started=time.monotonic();score=candidate(ids,target,True,trace_tokens=True);persist(f,dict(**ident,targetIds=target,seconds=time.monotonic()-started,**score));seen.add((e["id"],key));positions+=len(target)
                        print("ML02 fixed single-fact causal",len(seen),"/8",flush=True)
            setup(False);endRepeat=float(np.max(np.abs(forward([0]).copy()-baseline)))
            if endRepeat>1e-6 or repeat>1e-6 or len(seen)!=8 or positions!=80:raise ValueError("eight paths, same base restored")
            return dict(scopeSHA=single_fact_identity(role),requests=0,causalReads=len(seen),supervisedPositions=positions,actualAdapterTensors=278,packedAdapterTensors=218,GDNCoordinateReadback=90,sharedDirectPairs=9,packedAdapterSHA=apack,adapterSHA=id8,nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=endRepeat,causalSHA=sha(ob),attemptsSHA=sha(at),model_id=model_id,ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,noD4Acceptance=True)
        if role in ("bookcontrastpairprob","bookcontrastpairtail"):
            original=json.loads(pair_training.read_bytes());static=json.loads(regular(CONTRAST_DIR/"原生课程静态核验.json",ROOT).read_bytes());ref={x["id"]:x for x in static["rows"]};fixed=[]
            basis={x["id"]:x["expected"]for x in original if x["id"]in ("P01","P02","U01")}
            for e in pairq["rows"]:
                row=original[e["index"]];msg=row["messages"];ids,ih=verified_ids(msg,384);targets={}
                if row["id"]!=e["id"] or ih!=e["prefixSHA"] or ih!=ref[row["id"]]["prefixSHA"]:raise ValueError("original training prompt identity")
                for opt,source,source_name in zip(e["options"],("P01","P02","U01"),("凝枫事件","沐棱事件","凝柚事件")):
                    if opt["sourceRow"]!=source or basis[source].count(source_name)!=1 or opt["text"]!=basis[source].replace(source_name,e["name"]):raise ValueError("only original targets and controlled entity normalization")
                    feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=opt["text"])]);p0=[i for i,x in enumerate(feat["labels"])if x!=-100];target=[feat["labels"][i]for i in p0]
                    sig=hashlib.sha256(json.dumps([feat["input_ids"],feat["labels"]],separators=(",",":")).encode()).hexdigest()
                    if feat["input_ids"][:p0[0]]!=ids or target!=opt["targetIds"] or len(ids)+len(target)>512 or target[-1]!=248046 or sig!=opt["signature"] or tokenbytes(target[:-1])!=opt["text"].encode():raise ValueError("frozen causal target")
                    if opt["id"]==e["correct"] and (opt["text"]!=row["expected"] or sig!=ref[row["id"]]["signature"]):raise ValueError("original correct target/signature unchanged")
                    targets[opt["id"]]=target
                for p in e["pairs"]:
                    a,b=targets[p["a"]],targets[p["b"]];n=p["firstDivergence"]
                    if a[:n]!=b[:n] or a[n]!=p["aToken"] or b[n]!=p["bToken"] or a[n]==b[n]:raise ValueError("actual causal first divergence")
                fixed.append((e,ids,ih,targets))
            ob=out/"paired-causal.jsonl";at=out/"paired-attempts.jsonl";seen=set();positions=0;shared=0.;start_all=time.monotonic()
            def persist(f,v):
                f.write(json.dumps(v,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
            with ob.open("x",encoding="utf8")as f,at.open("x",encoding="utf8")as a:
                for e,ids,ih,targets in fixed:
                    if time.monotonic()-start_all>840:break
                    for arm in pairq["arms"]:
                        values={}
                        for key in pairq["choices"]:
                            target=targets[key];ident=dict(id=e["id"],arm=arm,candidate=key,inputSHA=ih,adapterSHA=id8 if arm=="G80" else id32)
                            if (e["id"],arm,key)in seen:raise ValueError("duplicate causal path")
                            persist(a,ident);start=time.monotonic();score=candidate(ids,target,arm,trace_tokens=True);persist(f,dict(**ident,targetIds=target,seconds=time.monotonic()-start,**score))
                            seen.add((e["id"],arm,key));positions+=len(target);values[key]=score;print("ML02 frozen paired causal",len(seen),"/"+str(pairq["paths"]),flush=True)
                        for p in e["pairs"]:
                            n=p["firstDivergence"];left=values[p["a"]]["logp"][:n];right=values[p["b"]]["logp"][:n]
                            shared=max(shared,max((abs(x-y)for x,y in zip(left,right)),default=0.))
            setup(False);endRepeat=float(np.max(np.abs(forward([0]).copy()-baseline)))
            if endRepeat>1e-6 or shared>1e-5 or positions!=sum(len(opt["targetIds"])for e in pairq["rows"]for arm in pairq["arms"]for opt in e["options"]if (e["id"],arm,opt["id"])in seen):raise ValueError("same prefix or zero restoration or causal accounting")
            return dict(scopeSHA=CONTRAST_PAIR_TAIL if role=="bookcontrastpairtail"else CONTRAST_PAIR,requests=0,causalReads=len(seen),supervisedPositions=positions,sharedPrefixMaxLogPDelta=shared,actualAdapterTensors=278,packedAdapterTensors=218,secondaryActualAdapterTensors=278,secondaryPackedAdapterTensors=218,GDNCoordinateReadback=90,sharedDirectPairs=9,packedAdapterSHA=apack,adapterSHA=id8,secondaryPackedSHA=pack32,secondaryAdapterSHA=id32,nativeChange=delta,nativeZeroRepeat=repeat,secondaryNativeChange=memft_delta,secondaryNativeZero=memft_zero,adapterDifference=arm_delta,nativeZeroFinal=endRepeat,causalSHA=sha(ob),attemptsSHA=sha(at),model_id=model_id,ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,noD4Acceptance=True,historicalFailuresUnchanged=True)
        if role=="bookseen139diag":
            original=json.loads(seen_training.read_bytes());fixed=[]
            for e in q["rows"]:
                row=original[e["index"]];msg=row["messages"];ids,ih=verified_ids(msg,384)
                feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=row["expected"])]);p0=[i for i,x in enumerate(feat["labels"])if x!=-100];target=[feat["labels"][i]for i in p0]
                sig=hashlib.sha256(json.dumps([feat["input_ids"],feat["labels"]],separators=(",",":")).encode()).hexdigest()
                if row["id"]!=e["id"] or ih!=e["prefixSHA"] or sig!=e["signature"] or feat["input_ids"][:p0[0]]!=ids or target!=e["target"] or target[-1]!=248046 or set(e["source"])&set(e["fact"]) or min(e["source"]+e["fact"])<0 or max(e["source"]+e["fact"])>=len(target)-1 or e["eot"]!=len(target)-1:raise ValueError("actual original training prefix and fixed causal targets")
                fixed.append((e,msg,ids,ih,target))
            ob=out/"seen-free.jsonl";co=out/"seen-targets.jsonl";att=out/"seen-attempts.jsonl";done=[];positions=0;start_all=time.monotonic()
            def persist(f,v):
                f.write(json.dumps(v,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
            with ob.open("x",encoding="utf8")as f,co.open("x",encoding="utf8")as g,att.open("x",encoding="utf8")as a:
                for e,msg,ids,ih,target in fixed:
                    # Never start an incomplete planned group with insufficient normal-exit margin.
                    if time.monotonic()-start_all>840:break
                    for arm in q["arms"]:
                        adapter=None if arm=="G0"else id8 if arm=="G130"else id32
                        ident=dict(id=e["id"],arm=arm,inputSHA=ih,adapterSHA=adapter)
                        persist(a,dict(kind="free",**ident));v=compute(msg,arm,128)
                        if v["input_token_sha256"]!=ih or v["adapter_sha256"]!=adapter:raise ValueError("free causal identity")
                        persist(f,dict(id=e["id"],**v));persist(a,dict(kind="causal",**ident))
                        start=time.monotonic();v=candidate(ids,target,"G139" if arm=="G139"else arm=="G130",trace_tokens=True)
                        persist(g,dict(**ident,targetIds=target,source=e["source"],fact=e["fact"],eot=e["eot"],seconds=time.monotonic()-start,**v))
                        positions+=len(target);print("ML02 seen native independent paths",len(done)*3+q["arms"].index(arm)+1,"/12",flush=True)
                    done.append(e["id"])
            setup(False);last=forward([0]).copy();endRepeat=float(np.max(np.abs(last-baseline)))
            if endRepeat>1e-6 or positions!=3*sum(len(e["target"])for e in q["rows"][:len(done)]):raise ValueError("three-arm seen return or causal positions")
            return dict(scopeSHA=SEEN139_DIAG,requests=3*len(done),causalReads=3*len(done),completedRows=done,supervisedPositions=positions,outputCap=128,actualAdapterTensors=260,packedAdapterTensors=200,GDNCoordinateReadback=90,secondaryActualAdapterTensors=278,secondaryPackedAdapterTensors=218,sharedDirectPairs=9,packedAdapterSHA=apack,adapterSHA=id8,secondaryPackedSHA=pack32,secondaryAdapterSHA=id32,nativeChange=delta,nativeZeroRepeat=repeat,secondaryNativeChange=memft_delta,secondaryNativeZero=memft_zero,adapterDifference=arm_delta,nativeZeroFinal=endRepeat,observationsSHA=sha(ob),causalSHA=sha(co),attemptsSHA=sha(att),model_id=model_id,ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False,noGeneralizationClaim=True)
        if role=="bookfitcpuprob":
            p=regular(BOOK_DIR/GDN_FIT_CPU_FILE,ROOT);q=json.loads(p.read_bytes());n=regular(BOOK_DIR/GDN_FIT_NATIVE_FILE,ROOT);prior=json.loads(n.read_bytes());native=STAGES["bookfitnative"][1]
            tr=regular(GDN_COURSE_DIR/"training.json",ROOT);rr=json.loads(tr.read_bytes());out0=STAGES["bookfit"][1];cpu=STAGES["bookfiteval"][1]
            if sha(p)!=GDN_FIT_CPU or sha(n)!=GDN_FIT_NATIVE or q["nativeSpec"]!=GDN_FIT_NATIVE or sha(regular(native/"build-receipt.json",ROOT))!=q["nativeReceipt"] or sha(regular(native/"native-source-competition.jsonl",ROOT))!=q["nativeTrace"] or q["rows"]!=prior["rows"] or sha(tr)!=q["trainingSHA"] or id8!=q["adapter"] or apack!=q["packed"] or sha(regular(out0/"build-receipt.json",ROOT))!=q["trainReceipt"] or sha(regular(cpu/"build-receipt.json",ROOT))!=q["fitEvalReceipt"] or sha(regular(cpu/"public-observations.jsonl",ROOT))!=q["fitEvalRaw"] or q["paths"]!=8 or q["arms"]!=["G0","GFIT"] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("only original fit four exact forced target paths")
            ob=out/"fit-target-competition.jsonl";seen=set();positions=0
            with ob.open("x",encoding="utf8")as f:
                for e in q["rows"]:
                    row=rr[e["index"]];rid=row["id"];msg=row["messages"];ids,ih=verified_ids(msg,384)
                    feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=row["expected"])]);p0=[i for i,x in enumerate(feat["labels"])if x!=-100];target=[feat["labels"][i]for i in p0]
                    sig=hashlib.sha256(json.dumps([feat["input_ids"],feat["labels"]],separators=(",",":")).encode()).hexdigest()
                    if rid!=e["id"] or ih!=e["prefixSHA"] or sig!=e["signature"] or feat["input_ids"][:p0[0]]!=ids or target!=e["target"] or target[-1]!=248046:raise ValueError("same actual fit native target")
                    for arm in q["arms"]:
                        key=(arm,ih)
                        if key in seen:raise ValueError("repeat")
                        seen.add(key);start=time.monotonic();v=candidate(ids,target,arm=="GFIT",trace_tokens=True)
                        f.write(json.dumps(dict(id=rid,arm=arm,inputSHA=ih,targetIds=target,seconds=time.monotonic()-start,**v),separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
                        positions+=len(target);print("ML02 fit CPU readonly causal path",len(seen),"/8",flush=True)
            setup(False);last=forward([0]).copy();endRepeat=float(np.max(np.abs(last-baseline)))
            if endRepeat>1e-6 or len(seen)!=8 or positions!=q["supervisedPositions"]:raise ValueError("original fit CPU zero return or paths")
            return dict(scopeSHA=GDN_FIT_CPU,nativeCPUForcedPaths=8,supervisedPositions=positions,requests=0,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,actualAdapterTensors=260,packedAdapterTensors=200,GDNCoordinateReadback=90,packedAdapterSHA=apack,adapterSHA=id8,model_id=model_id,sameNativeTraceSHA=q["nativeTrace"],observationsSHA=sha(ob),nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=endRepeat,ownHardRSSLimitReadbackBytes=cap,formalTraining=False,noGeneralizationClaim=True)
        if role in ("bookcompare2","booklrseen","booklrseen2"):
            lr_seen=role in ("booklrseen","booklrseen2")
            if lr_seen:
                again=role=="booklrseen2";pin=regular(BOOK_DIR/(GDN_LR_SEEN2_FILE if again else GDN_LR_SEEN_FILE),ROOT);diag=json.loads(pin.read_bytes())
                f=regular(BOOK_DIR/BOOK_SECOND_EVAL_FILE,ROOT);comparison=json.loads(f.read_bytes())
                prev=STAGES["bookg130lr"][1];trained=STAGES["booktrain130lr"][1]
                if sha(pin)!=(GDN_LR_SEEN2 if again else GDN_LR_SEEN) or sha(f)!=BOOK_SECOND_EVAL or diag["originalCompetition"]!=BOOK_SECOND_EVAL or diag["originalKnown"]!=BOOK_SEEN or diag["closed130Binding"]!=GDN_LR_CLOSED or sha(regular(prev/"public-observations.jsonl",ROOT))!=diag["latestPrior"] or sha(regular(prev/"build-receipt.json",ROOT))!=diag["closed130Receipt"] or sha(regular(trained/"build-receipt.json",ROOT))!=diag["train130Receipt"] or id8!=diag["adapter"] or apack!=diag["packed"] or diag["knownRows"]!=["T01","T02","T03","T04"] or diag["arms"]!=["G0","G130LR"] or diag["freeAnswers"]!=8 or diag["causalPaths"]!=32:raise ValueError("single independent known-source competition")
            tr=regular(BOOK_DIR/"training.json",ROOT);bs=regular(BOOK_DIR/"G0六答预核_一次冻结.json",ROOT);ss=regular(BOOK_DIR/BOOK_SEEN_FILE,ROOT)
            if sha(tr)!=comparison["trainingSHA"] or sha(bs)!=comparison["closedSpec"] or sha(ss)!=comparison["knownSpec"] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("frozen known/closed inputs")
            indexed={r["id"]:r for r in json.loads(tr.read_bytes())};br={r["id"]:r for r in json.loads(bs.read_bytes())["rows"][:4]};refs=json.loads(ss.read_bytes())["rows"]
            expected=[r["id"] for r in refs]+list(br)
            if [r["id"] for r in comparison["rows"]]!=expected or comparison["arms"]!=["G1","G2"] or comparison["freeResponses"]!=16 or comparison["causalPaths"]!=32:raise ValueError("frozen count/order")
            observations=out/"public-observations.jsonl";targets=out/"source-competition.jsonl";seen=set();scores=set()
            selected=comparison["rows"][:4] if lr_seen else comparison["rows"]
            arms=("G0","G130LR") if lr_seen else ("G1","G2")
            if lr_seen and [r["id"] for r in selected]!=diag["knownRows"]:raise ValueError("same four original seen rows")
            with observations.open("x",encoding="utf8") as fo,targets.open("x",encoding="utf8") as ft:
                for row in selected:
                    rid=row["id"];known=row["kind"]=="known";msg=(indexed if known else br)[rid]["messages"];ids,ih=verified_ids(msg,384)
                    if hashlib.sha256(json.dumps(msg,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=row["promptBytes"] or ih!=row["nativePrompt"]:raise ValueError("frozen prompt identity")
                    for arm in arms:
                        if (arm,ih) in seen:raise ValueError("repeat")
                        seen.add((arm,ih));v=compute(msg,arm,128)
                        if v["adapter_sha256"]!=(None if arm=="G0" else id8 if arm in ("G1","G130LR") else id32) or v["input_token_sha256"]!=ih:raise ValueError("paired causal/free arm")
                        prefix=v["raw_tokens"][:64];prefix=prefix[:-1] if v["stop_id"] is not None and len(v["raw_tokens"])<=64 else prefix
                        fo.write(json.dumps(dict(id=rid,kind=row["kind"],visibleAt64=tok.decode(prefix,skip_special_tokens=False,clean_up_tokenization_spaces=False),**v),ensure_ascii=False,separators=(",",":"))+"\n");fo.flush();os.fsync(fo.fileno())
                        if known:
                            if len(row["candidates"])!=4 or row["correct"] not in range(3):raise ValueError("candidate family")
                            for j,x in enumerate(row["candidates"]):
                                feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=x["text"])]);tar=[k for k in feat["labels"] if k!=-100]
                                if tar!=x["nativeTarget"] or tar[-1]!=248046 or feat["input_ids"][:len(ids)]!=ids or tokenbytes(tar[:-1])!=x["text"].encode() or (rid,arm,j) in scores:raise ValueError("frozen candidate identity")
                                scores.add((rid,arm,j));start=time.perf_counter();c=candidate(ids,tar,False if arm=="G0" else True if arm in ("G1","G130LR") else "G2")
                                ft.write(json.dumps(dict(id=rid,arm=arm,ordinal=j,correct=j==row["correct"],targetIds=tar,inputSHA=ih,seconds=time.perf_counter()-start,**c),separators=(",",":"))+"\n");ft.flush();os.fsync(ft.fileno())
            if len(seen)!=(8 if lr_seen else 16) or len(scores)!=32:raise ValueError("missing diagnostic answers/candidates")
            if lr_seen:
                setup(False);last=forward([0]).copy();endRepeat=float(np.max(np.abs(last-baseline)))
                if endRepeat>1e-6:raise ValueError("zero restored after same diagnostic")
                return dict(requests=8,causalReads=32,outputCap=128,scopeSHA=GDN_LR_SEEN2 if again else GDN_LR_SEEN,observationsSHA=sha(observations),causalSHA=sha(targets),actualAdapterTensors=260,packedAdapterTensors=200,GDNCoordinateReadback=90,ownHardRSSLimitReadbackBytes=cap,model_id=model_id,adapterSHA=id8,packedAdapterSHA=apack,nativeChange=delta,nativeZeroRepeat=repeat,nativeZeroFinal=endRepeat,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False)
            setup(True);final=forward([0]).copy();endRepeat=float(np.max(np.abs(final-adapted)))
            if endRepeat>1e-6:raise ValueError("G1 end repeat")
            return dict(requests=16,causalReads=32,outputCap=128,scopeSHA=BOOK_COMPARE,frozenBeforeTraining=BOOK_SECOND_EVAL,observationsSHA=sha(observations),causalSHA=sha(targets),actualAdapterTensors=80,ownHardRSSLimitReadbackBytes=cap,model_id=model_id,adapterSHA=id8,adapterG2=id32,packedAdapterSHA=apack,packedG2=pack32,nativeChange=delta,nativeZeroRepeat=repeat,nativeG2Change=delta2,nativeG1Return=repeat2,nativeG1Final=endRepeat,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False)
        if role=="bookseen":
            tr=regular(BOOK_DIR/"training.json",ROOT)
            if sha(tr)!=fixed["training"] or os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("known training rows")
            indexed={r["id"]:r for r in json.loads(tr.read_bytes())}
            observations=out/"public-observations.jsonl";targets=out/"matched-original-targets.jsonl";seen=set()
            with observations.open("x",encoding="utf8") as fo,targets.open("x",encoding="utf8") as ft:
                for ref in fixed["rows"]:
                    r=indexed[ref["id"]];msg=r["messages"];y=r["expected"]
                    if hashlib.sha256(json.dumps(msg,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=ref["promptBytes"] or hashlib.sha256(y.encode()).hexdigest()!=ref["targetBytes"]:raise ValueError("changed known row")
                    ids,ih=verified_ids(msg,384);feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=y)]);tar=[v for v in feat["labels"] if v!=-100]
                    if len(tar)<2 or tar[-1]!=248046 or feat["input_ids"][:len(ids)]!=ids or tokenbytes(tar[:-1])!=y.encode():raise ValueError("causal prompt and original target identity")
                    labels=[];j=0;boundary=ref["boundaryUTF8"];a=ref["firstPart"];b="source" if a=="fact" else "fact"
                    for token in tar[:-1]:
                        n=len(tokenbytes([token]));labels.append(a if j+n<=boundary else b if j>=boundary else "boundary");j+=n
                    labels.append("eot")
                    if j!=len(y.encode()) or not {"source","fact","eot"}<=set(labels):raise ValueError("target spans not matched")
                    for arm in ("G0","G1"):
                        if (arm,ih) in seen:raise ValueError("repeated row/arm")
                        seen.add((arm,ih));v=compute(msg,arm,128)
                        if v["input_token_sha256"]!=ih or v["adapter_sha256"]!=(None if arm=="G0" else id8):raise ValueError("visible arm pair")
                        prefix=v["raw_tokens"][:64];prefix=prefix[:-1] if v["stop_id"] is not None and len(v["raw_tokens"])<=64 else prefix
                        fo.write(json.dumps(dict(id=ref["id"],visibleAt64=tok.decode(prefix,skip_special_tokens=False,clean_up_tokenization_spaces=False),**v),ensure_ascii=False,separators=(",",":"))+"\n");fo.flush();os.fsync(fo.fileno())
                        c=candidate(ids,tar,arm=="G1")
                        ft.write(json.dumps(dict(id=ref["id"],arm=arm,groups=labels,targetIds=tar,inputSHA=ih,**c),ensure_ascii=False,separators=(",",":"))+"\n");ft.flush();os.fsync(ft.fileno())
            if len(seen)!=8:raise ValueError("actual known rows")
            return dict(requests=8,causalReads=8,actualAdapterTensors=80,scopeSHA=BOOK_SEEN,observationsSHA=sha(observations),causalSHA=sha(targets),originalTargetGroups=True,ownHardRSSLimitReadbackBytes=cap,model_id=model_id,adapterSHA=id8,packedAdapterSHA=apack,nativeChange=delta,nativeZeroRepeat=repeat,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False)
        if role=="grelation":
            p=regular(d/REL_FILE,ROOT)
            if sha(p)!=REL_SHA:raise ValueError("relation fixture")
            z=json.loads(p.read_bytes());items=z["rows"];targets=z["actualTargetIDs"]
            if len(items)!=2 or len({q["condition"] for q in items})!=2 or id8!=z["adapter"] or len({q["promptSHA"] for q in items})!=2:raise ValueError("paired facts")
            if targets!=[[98696,248046],[104454,248046]]:raise ValueError("candidate content identity")
            ob=out/"public-observations.jsonl";total=0;scored=0;seen=set()
            with ob.open("x",encoding="utf8") as f:
                for row in items:
                    msg=row["messages"];ids,ih=verified_ids(msg)
                    if ih!=row["promptSHA"] or len(ids)!=row["promptTokens"] or len(row["originalPrefixHashes"])!=2 or ih in row["originalPrefixHashes"]:raise ValueError("factorized nonduplicate")
                    for target,name in zip(targets,z["targetNames"]):
                        feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=name)])
                        if feat["input_ids"][:len(ids)]!=ids or [x for x in feat["labels"] if x!=-100]!=target:raise ValueError("wrong relation choice")
                    for arm in ("G0","G8"):
                        if (ih,arm) in seen:raise ValueError("duplicate response")
                        seen.add((ih,arm));answer=compute(msg,arm);total+=1
                        if answer["input_token_sha256"]!=ih or answer["adapter_sha256"]!=(id8 if arm=="G8" else None):raise ValueError("paired inference arm")
                        answer["causalChoices"]=[candidate(ids,ts,arm=="G8") for ts in targets];scored+=2
                        answer["source"]=row["source"];answer["condition"]=row["condition"]
                        f.write(json.dumps(answer,separators=(",",":"),ensure_ascii=False)+"\n");f.flush();os.fsync(f.fileno())
                        print("ML02 direct relation public response and paired scores",total,"/4",flush=True)
            setup(False);last=forward([0]).copy()
            if not np.array_equal(last,baseline):raise ValueError("zero arm final repeat")
            return dict(requests=total,scoredPaths=scored,publicFacts=2,scopeSHA=REL_SHA,observationsSHA=sha(ob),sourceAdapter=id8,nativeAdapter=apack,model_id=model_id,syntheticLogitDelta=delta,baselineRepeatMax=repeat,finalZeroExact=True,ownHardRSSLimitReadbackBytes=cap,optimizerSteps=0,blindCalls=0,peak_cuda_bytes=0,formalTraining=False)
        if role in ("gsecond","greform","galigned"):
            alternate="GA" if role=="galigned" else "G16R" if role=="greform" else "G32"
            reference="G16-reference" if role=="galigned" else "G16"
            if role in ("greform","galigned"):
                validate=ALIGN_RULE if role=="galigned" else EXPLORATORY
                sp=regular(d/("对齐同一任务说明_仅两项技术验证冻结.json" if role=="galigned" else "等算力16步监督探索与三臂新题_冻结.json"),ROOT);fixed=json.loads(sp.read_bytes())
                if sha(sp)!=validate or len(fixed["rows"])!=8:raise ValueError("pretraining test definition")
                rows=[dict(condition=r["condition"],messages=[dict(role="system",content=fixed["sharedSystem"].format(first=r["labelsListed"][0],second=r["labelsListed"][1])),dict(role="user",content=r["input"])])for r in fixed["rows"]];seq=list(range(8))
                if len({verified_ids(r["messages"])[1]for r in rows})!=8:raise ValueError("new inputs")
                if role=="galigned" and [verified_ids(r["messages"])[1]for r in rows]!=[v["prefixSHA256"]for v in fixed["rows"]]:raise ValueError("frozen native evaluation prefixes")
            else:
                sp=regular(d/"追加一轮前冻结的公开评估条件.json",ROOT);fixed=json.loads(sp.read_bytes());seq=fixed["selectedDevOrdinals"]
                if sha(sp)!=PRE_EVAL or sha(pt)!=fixed["devSHA256"] or len(set(seq))!=8:raise ValueError("prefrozen panel")
            targets=json.loads(regular(d/"原厂GPU零占用因果条件概率核验绑定.json",ROOT).read_bytes())
            if sha(d/"原厂GPU零占用因果条件概率核验绑定.json")!=G_PROB:raise ValueError("label tokens")
            vst=[]
            for i in seq:
                rr=rows[i];ids,ih=verified_ids(rr["messages"]);c=rr.get("condition")
                pair=[]
                if type(c) is int:
                    for j,tgt in enumerate(targets["targets"][:2]):
                        v=codec["final_only"](tok,enc,rr["messages"]+[dict(role="assistant",content=tgt)])
                        a,e=v["first"],v["end"];ts=v["input_ids"][a:e+1]
                        if v["input_ids"][:a]!=ids or v["labels"][a:e+1]!=ts or ts!=targets["nativeTargetIDs"][j] or ts[-1]!=248046:raise ValueError("causal target boundary")
                        pair.append(ts)
                vst.append((ids,ih,pair))
            setup(alternate);x32=forward([0]).copy();delta32=float(np.max(abs(x32-adapted)));setup(False)
            if not np.isfinite(x32).all() or delta32<=max(1e-6,10*repeat):raise ValueError("new checkpoint has no measurable effect")
            dest=out/"public-observations.jsonl";obs=[];paths=0
            with dest.open("x",encoding="utf8") as f:
                for arm in ("G0",reference,alternate):
                    for ordinal,i in enumerate(seq):
                        raw=compute(rows[i]["messages"],arm);raw["ordinal"]=ordinal
                        ids,ih,pair=vst[ordinal]
                        if raw["input_token_sha256"]!=ih:raise ValueError("input identity")
                        raw["conditional"]=[];print("ML02 public first response recorded; no holdout",flush=True)
                        if pair:
                            timer=threading.Timer(60,lambda:os._exit(73));timer.daemon=True;timer.start()
                            try:
                                for ts in pair:
                                    raw["conditional"].append(candidate(ids,ts,alternate if arm==alternate else arm==reference));paths+=1
                            finally:timer.cancel()
                        f.write(json.dumps(raw,ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno());obs.append(raw)
            if paths!=24 or len(obs)!=24 or any(len({obs[j+i]["input_token_sha256"] for j in (0,8,16)})!=1 for i in range(8)):raise ValueError("paired first responses incomplete")
            if role in ("greform","galigned"):
                return dict(armCounts=[8,8,8],requests=len(obs),causalProbabilityPaths=paths,matchedPrompts=8,blindCalls=0,optimizerSteps=0,model_id=model_id,sourceAdapter16=cfg["adapter"],sourceIndependent16=id32,alternativeGGUF=pack32,fp32FactorsReadBack=80,neutralVsOld16=delta32,stopCounts=[sum(r["finish_reason"]=="stop" for r in obs[j:j+8])for j in(0,8,16)],maxSeconds=max(r["elapsed_s"]for r in obs),publicOutputSHA256=sha(dest),ownHardRSSLimitReadbackBytes=cap,formalTraining=False,notBlindAcceptance=True)
            return dict(armCounts=[8,8,8],requests=len(obs),causalProbabilityPaths=paths,matchedPrompts=8,blindCalls=0,optimizerSteps=0,model_id=model_id,sourceAdapter16=cfg["adapter"],sourceAdapter32=id32,adapter32GGUF=pack32,fp32FactorsReadBack=80,neutral32Vs16=delta32,stopCounts=[sum(r["finish_reason"]=="stop" for r in obs[j:j+8]) for j in (0,8,16)],maxSeconds=max(r["elapsed_s"] for r in obs),publicOutputSHA256=sha(dest),ownHardRSSLimitReadbackBytes=cap,formalTraining=False,notBlindAcceptance=True)
        if role=="gprob":
            sp=regular(d/"原厂GPU零占用因果条件概率核验绑定.json",ROOT)
            if sha(sp)!=G_PROB:raise ValueError("fixed diagnostic binding")
            z=json.loads(sp.read_bytes());f=out/"conditional-logprob.jsonl";res=[]
            with f.open("x",encoding="utf8") as stream:
                for arm in ("G0","G1"):
                    for part in ("training","development"):
                        origin=regular(pt.parent/(part+".json"),ROOT)
                        if sha(origin)!=z["trainDevSHA"][part]:raise ValueError("source digest")
                        data=json.loads(origin.read_bytes())
                        for n,idx in enumerate(z["indices"][part]):
                            row=data[idx];c=row.get("condition")
                            if type(c) is int and (c not in (0,1) or row["expected"]!=z["targets"][c]):raise ValueError("counterfactual correspondence")
                            if c is None and row.get("expected")!="unknown":raise ValueError("uncertainty control")
                            ids,ih=verified_ids(row["messages"]);start=time.perf_counter()
                            timer=threading.Timer(60,lambda:os._exit(73));timer.daemon=True;timer.start();meas=[]
                            try:
                                for j,target in enumerate(z["targets"]):
                                    rr=codec["final_only"](tok,enc,row["messages"]+[dict(role="assistant",content=target)])
                                    i,e=rr["first"],rr["end"];t=rr["input_ids"][i:e+1]
                                    if rr["input_ids"][:i]!=ids or rr["labels"][i:e+1]!=t or t!=z["nativeTargetIDs"][j] or t[-1]!=248046:raise ValueError("native loss boundary")
                                    meas.append(candidate(ids,t,arm=="G1"))
                            finally:timer.cancel()
                            val=dict(arm=arm,partition=part,ordinal=n,condition=c,promptSHA256=ih,measured=meas,seconds=time.perf_counter()-start)
                            res.append(val);stream.write(json.dumps(val,separators=(",",":"))+"\n");stream.flush();os.fsync(stream.fileno())
                            print("ML02 three fixed candidate probabilities observed; no generation",flush=True)
            if len(res)!=18 or any(x["promptSHA256"]!=y["promptSHA256"] for x,y in zip(res[:9],res[9:])):raise ValueError("matched rows")
            agg={};pred={}
            for part in ("training","development"):
                margins=[]
                for arm in ("G0","G1"):
                    rows2=[x for x in res if x["partition"]==part and x["arm"]==arm and x["condition"] is not None]
                    if [x["condition"] for x in rows2]!=[0,1,0,1]:raise ValueError("not balanced matched pairs")
                    m=[x["measured"][x["condition"]]["total"]-x["measured"][1-x["condition"]]["total"] for x in rows2];margins.append(m)
                    pred[part+arm]=sum(v>0 for v in m)
                agg[part]=sum(b-a for a,b in zip(*margins))/4
            return dict(rows=18,completeCandidateScores=54,matchedPrompts=9,requests=0,blindCalls=0,optimizerSteps=0,conditionalScoreDelta=agg,correctCandidatePreferred=pred,model_id=model_id,sourceAdapter=cfg["adapter"],nativeAdapter=cfg["adapterGGUF"],syntheticLogitDelta=delta,baselineRepeatMax=repeat,maxRowSeconds=max(x["seconds"] for x in res),publicOutputSHA256=sha(f),ownHardRSSLimitReadbackBytes=cap,formalTraining=False,notFreeResponseAccuracy=True,sourceLineageProven=False)
        if role in ("gsuperbase","gbrief","gtask","gmap","gunit"):
            if role in ("gbrief","gtask","gmap","gunit"):
                name,pin={"gbrief":("新公开一句话协议可判率_冻结8题.json",BRIEF),"gtask":("明确交付的公开登记诊断_冻结8题.json",TASK_PANEL),"gmap":("习得登记代号与顺序分项_公开开发对照冻结.json",MAP_PANEL),"gunit":("独立冻结规约_整次比对单一登记_公开16项.json",UNIT_PANEL)}[role]
                sp=regular(d/name,ROOT)
                if sha(sp)!=pin:raise ValueError("new protocol binding")
                spec=json.loads(sp.read_bytes())
                panel=[dict(messages=[dict(role="system",content=spec["sharedSystem"].format(first=row["labelsListed"][0],second=row["labelsListed"][1],options="、".join(row["labelsListed"])) if role in ("gmap","gunit") else spec["sharedSystem"]),dict(role="user",content=row["input"])]) for row in spec["rows"]]
                if len(panel)!={"gmap":12,"gunit":16}.get(role,8) or len(set(verified_ids(x["messages"])[1] for x in panel))!=len(panel):raise ValueError("distinct model inputs")
            else:
                sp=regular(d/"同64个输入仅替换监督表达_先核已有探索的可测空间.json",ROOT)
                if sha(sp)!=SUPER_BASE:raise ValueError("public screen binding")
                spec=json.loads(sp.read_bytes());ep=regular(pt.parent/"exploration.json",ROOT)
                if sha(ep)!=spec["explore"] or sha(pt)!=spec["dev"]:raise ValueError("fixed original partitions")
                e=json.loads(ep.read_bytes());panel=[e[i] for i in spec["explorationOrder"]]+[rows[i] for i in spec["devControlOrdinals"]]
                if len(e)!=4 or len(panel)!=8 or len(set(verified_ids(x["messages"])[1] for x in panel))!=8:raise ValueError("original family panel")
            f=out/"public-observations.jsonl";obs=[]
            with f.open("x",encoding="utf8") as sink:
                for arm in ("G0","G16"):
                    for n,row in enumerate(panel):
                        raw=compute(row["messages"],arm);raw["ordinal"]=n
                        sink.write(json.dumps(raw,ensure_ascii=False,separators=(",",":"))+"\n");sink.flush();os.fsync(sink.fileno());obs.append(raw)
            count=len(panel)
            if any(obs[i]["input_token_sha256"]!=obs[i+count]["input_token_sha256"] for i in range(count)):raise ValueError("mismatched panel")
            return dict(requests=len(obs),armCounts=[count,count],matchedPrompts=count,outputCap=64,stopCounts=[sum(r["finish_reason"]=="stop" for r in obs[k:k+count]) for k in (0,count)],maxSeconds=max(r["elapsed_s"] for r in obs),ownHardRSSLimitReadbackBytes=cap,publicOutputSHA256=sha(f),blindCalls=0,optimizerSteps=0,noNewTraining=True,notBlindAcceptance=True,formalTraining=False)
        if role=="gdev192":
            sp=regular(d/"原厂CPU公开192诊断绑定.json",ROOT)
            if sha(sp)!=G_CPU_192:raise ValueError("independent public diagnostic binding")
            z=json.loads(sp.read_bytes());families=list(dict.fromkeys(r["family"] for r in rows if type(r.get("condition")) is int))
            seq=[i for i,r in enumerate(rows) if type(r.get("condition")) is int and r["family"] in families[8:12]]
            if len(seq)!=8 or seq!=z["order"] or z["development"]!=sha(pt) or z["max_new_tokens"]!=192:raise ValueError("fixed outside scope")
            for i in seq:verified_ids(rows[i]["messages"],320)
            dest=out/"public-observations.jsonl";obs=[]
            with dest.open("x",encoding="utf8") as f:
                for arm in ("G0","G1"):
                    for ordinal,i in enumerate(seq):
                        raw=compute(rows[i]["messages"],arm,192);raw.update(ordinal=ordinal,kind="public_192")
                        f.write(json.dumps(raw,ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno());obs.append(raw)
            count=len(panel)
            if any(obs[i]["input_token_sha256"]!=obs[i+count]["input_token_sha256"] for i in range(count)):raise ValueError("matched inputs")
            return dict(requests=16,armCounts=[8,8],matchedPrompts=8,outputCap=192,blindCalls=0,optimizerSteps=0,model_id=model_id,sourceAdapter=cfg["adapter"],nativeAdapter=cfg["adapterGGUF"],syntheticLogitDelta=delta,baselineRepeatMax=repeat,stopCounts=[sum(x["finish_reason"]=="stop" for x in obs[j:j+8]) for j in (0,8)],maxSeconds=max(z["elapsed_s"] for z in obs),publicOutputSHA256=sha(dest),ownHardRSSLimitReadbackBytes=cap,formalTraining=False,original64Evaluation=False,sourceLineageProven=False)
        if role=="gdevcpu":
            spec=d/"原厂CPU停止与开发集测量绑定.json"
            if sha(regular(spec,ROOT))!=G_CPU_PANEL:raise ValueError("public panel binding")
            plan=json.loads(spec.read_bytes());file=out/"public-observations.jsonl"
            numbers=[i for i,z in enumerate(rows) if type(z.get("condition")) is int and z["family"] in list(dict.fromkeys(r["family"] for r in rows if type(r.get("condition")) is int))[4:8]]
            if numbers!=plan["order"] or len(numbers)!=8 or set(order)&set(numbers):raise ValueError("nonoverlap")
            observed=[];cal=[]
            with file.open("x",encoding="utf8") as f:
                def record(raw,kind,seq,cycle):
                    raw.update(kind=kind,ordinal=seq,cycle=cycle)
                    f.write(json.dumps(raw,ensure_ascii=False,separators=(",",":"))+"\n");f.flush();os.fsync(f.fileno())
                    observed.append(raw)
                for arm in ("G0","G1"):
                    raw=compute(plan["calibration"],arm);record(raw,"nonholdout_stop",0,0);cal.append(raw)
                if not all(z["stop_id"] in (248044,248046) and z["finish_reason"]=="stop" for z in cal) or len({z["input_token_sha256"] for z in cal})!=1:raise ValueError("paired native stop not observed")
                for cycle in range(2):
                    for n,i in enumerate(numbers):
                        record(compute(rows[i]["messages"],"G0"),"public_dev",n,cycle)
            return dict(requests=len(observed),publicCalibration=2,publicDev=16,blindCalls=0,optimizerSteps=0,model_id=model_id,sourceAdapter=cfg["adapter"],nativeAdapter=cfg["adapterGGUF"],syntheticLogitDelta=delta,baselineRepeatMax=repeat,stopIds=[z["stop_id"] for z in cal],eosDev=sum(z["finish_reason"]=="stop" for z in observed[2:]),lengthDev=sum(z["finish_reason"]=="length" for z in observed[2:]),pairedReplications=sum(observed[2+i]["raw_tokens"]==observed[10+i]["raw_tokens"] for i in range(8)),maxSeconds=max(z["elapsed_s"] for z in observed),publicOutputSHA256=sha(file),ownHardRSSLimitReadbackBytes=cap,formalTraining=False,sourceLineageProven=False)
        raw=compute(rows[order[1]]["messages"],"G0");stop=raw["stop_id"];wall=raw["elapsed_s"];ih=raw["input_token_sha256"];gen=raw["raw_tokens"]
        file=out/"development-first-answer.json";file.write_text(json.dumps(raw,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        return dict(arm="G0",model_id=model_id,sourceAdapter=cfg["adapter"],nativeAdapter=cfg["adapterGGUF"],syntheticLogitDelta=delta,baselineRepeatMax=repeat,verifiedOldTokenSHA=cfg["oldTokenWitness"],inputTokenSHA256=ih,requests=1,blindCalls=0,optimizerSteps=0,stopId=stop,elapsedSeconds=wall,rawGeneratedTokens=len(gen),savedRawResultSha256=sha(file),ownHardRSSLimitReadbackBytes=cap,formalTraining=False,sourceLineageProven=False)

def frozen_row_key(ids, labels, mask, signatures, pad_id, bucket):
    """Bind *all* logical tokens and labels; accept only the installed Unsloth collator's exact ignored right suffix."""
    if not (len(ids)==len(labels)==len(mask)>0) or any(x not in (0,1) for x in mask):raise ValueError("physical row shape or mask")
    n=sum(mask)
    if n<1 or mask!=[1]*n+[0]*(len(mask)-n):raise ValueError("unexpected internal or left mask")
    tail=len(mask)-n
    if tail and (len(ids)!=bucket(n) or ids[n:]!=[pad_id]*tail or labels[n:]!=[-100]*tail):raise ValueError("noncanonical or supervised bucket suffix")
    key=hashlib.sha256(json.dumps([ids[:n],labels[:n]],separators=(",",":")).encode()).hexdigest()
    if key not in signatures:raise ValueError("logical IDs or loss labels absent from frozen partition")
    return key,tail

def first_source_difference_weights(targets,groups):
    # Only compare distinct, already frozen source assignments, never names or text.
    if len(targets)!=len(groups) or len(set(groups))<2:raise ValueError("need distinct assigned source groups")
    result=[]
    for i,target in enumerate(targets):
        if len(target)<2 or target[-1]!=248046:raise ValueError("missing supervised terminal token")
        first=set()
        for j,other in enumerate(targets):
            if groups[i]==groups[j]:continue
            k=next((k for k,(a,b)in enumerate(zip(target,other))if a!=b),None)
            if k is None or k>=len(target)-1 or k>=len(other)-1:raise ValueError("no nonterminal source distinction")
            first.add(k)
        if not first or len(first)>=len(target):raise ValueError("need both weighted and ordinary supervision")
        result.append((sorted(first),tuple(len(target)-len(first)if k in first else len(first)for k in range(len(target)))))
    return result

def positional_bare_loss(native,logits,labels,count,weights=(2,1,1),*,expected_count=12):
    # Old fixed three-position test remains unchanged; the other scope is the four-row source diagnosis.
    import torch
    from torch.nn.functional import cross_entropy
    w=(labels[0]!=-100).nonzero(as_tuple=False).flatten();n=int(w.numel())
    if logits.ndim!=3 or logits.shape[0]!=1 or logits.shape[:2]!=labels.shape or n<2 or int(w[0])<1 or int(w[-1]-w[0])!=n-1 or int(labels[0,w[-1]])!=248046 or count is None or int(count)!=expected_count:raise ValueError("wrong supervision or accumulation contract")
    if weights=="memft_ot_course":
        if not 4<=n<=21 or not 33<=expected_count<=65 or n>expected_count:raise ValueError("wrong full-course dynamic supervision")
    elif expected_count==12:
        if n!=3 or weights not in ((2,1,1),(1,1,1)):raise ValueError("wrong three-position weights")
    elif expected_count==40:
        if n not in (9,11) or (weights!="memft_ot" and (len(weights)!=n or any(type(x)is not int or x<=0 for x in weights))):raise ValueError("wrong source-position weights")
    else:raise ValueError("unknown loss scope")
    scores=logits[0,w-1,:].float();ce=cross_entropy(scores,labels[0,w],reduction="none")
    if not torch.allclose(native.detach().float(),ce.detach().sum()/int(count),rtol=2e-5,atol=2e-5):raise ValueError("native unweighted CE or denominator changed")
    if weights in ("memft_ot","memft_ot_course"):
        # MemFT-OT only_threshold: hard detached mask, no position prior; fallback to native CE.
        # Retain this Trainer's original per-row n/count mass across the actual GA4 denominator.
        import math
        mask=ce.detach()>math.log(2.)
        selected=int(mask.sum())
        coef=mask.to(ce.dtype)*(n/selected) if selected else ce.new_ones(n)
        return ((ce*coef).sum()/int(count) if selected else native),coef.cpu().tolist(),dict(targets=n,selected=selected,fallback=selected==0,terminalSelected=bool(mask[-1]))
    return (ce*ce.new_tensor(weights)).sum()*(n/(sum(weights)*int(count)))

def contrast_competition_loss(native,logits,labels,count,entries,*,expected_count,audit=False,mass=None):
    # Add one bounded pairwise term per distinct true causal divergence; never replace the native CE.
    # Same supervised prefix provides both the positive and rejected token scores, with no additional forward.
    import torch
    from torch.nn.functional import softplus
    w=(labels[0]!=-100).nonzero(as_tuple=False).flatten();n=int(w.numel())
    if logits.ndim!=3 or logits.shape[0]!=1 or logits.shape[:2]!=labels.shape or n<2 or int(w[0])<1 or int(w[-1]-w[0])!=n-1 or int(labels[0,w[-1]])!=248046 or count is None or int(count)!=expected_count or n>expected_count or not bool(torch.isfinite(native)):raise ValueError("wrong original contrast supervision or denominator")
    if not entries:return native,dict(targets=n,denominator=int(count),positions=0,negativeTerms=0,addedLoss=0.,witness=False)
    terms=[];selected=[];marks=[];seen=set()
    for e in entries:
        k=e["index"];pos=e["positive"];neg=e["negative"]
        if type(k)is not int or k in seen or not 0<=k<n-1 or type(pos)is not int or int(labels[0,w[k]])!=pos or not neg or len(neg)!=len(set(neg)) or pos in neg or 248046 in neg or any(type(x)is not int or not 0<=x<logits.shape[-1]for x in [pos]+neg):raise ValueError("invalid causal competition positions or tokens")
        seen.add(k);scores=logits[0,w[k]-1,[pos]+neg].float()
        if not bool(torch.isfinite(scores).all()):raise ValueError("nonfinite actual competition scores")
        margins=scores[0]-scores[1:];terms.append(softplus(-margins).mean());selected.append(scores);marks.extend(margins.detach().cpu().tolist())
    if mass is not None and (type(mass)is not int or not 0<mass<=len(entries)):raise ValueError("invalid fixed semantic-row mass")
    addition=torch.stack(terms).sum()/int(count) if mass is None else torch.stack(terms).mean()*mass/int(count)
    if not bool(torch.isfinite(addition)):raise ValueError("nonfinite competition loss")
    witness=False
    if audit:
        gs=torch.autograd.grad(addition,tuple(selected),retain_graph=True,allow_unused=False)
        # Inspect the actual small selected slices; no duplicate full-logit gradient or forward.
        if not all(bool(torch.isfinite(g).all()) and float(g[0])<0 and bool((g[1:]>=0).all()) and bool((g[1:]>0).any()) and abs(float(g.sum()))<1e-5 for g in gs):raise ValueError("actual chosen versus rejected gradient direction")
        witness=True
    return native+addition,dict(targets=n,denominator=int(count),positions=len(entries),negativeTerms=len(marks),addedLoss=float(addition.detach().cpu()),firstMargin=min(marks),witness=witness)


def consumer_positions(loss,logits,labels,coefs=None,denominator=12,*,allow_masked=False,expected_sign=1):
    """Measure the *actual* loss consumer at its returned logits; an unrelated recomputation cannot satisfy this."""
    import torch
    if not isinstance(logits,torch.Tensor) or logits.ndim!=3 or logits.shape[0]!=1 or tuple(logits.shape[:2])!=tuple(labels.shape) or not logits.requires_grad:raise ValueError("training consumer did not expose full actual logits")
    wanted=(labels[0]!=-100).nonzero(as_tuple=False).flatten()
    if len(wanted)<2 or int(labels[0,wanted[-1]])!=248046 or int(wanted[0])<1:raise ValueError("final answer and termination required")
    grad=torch.autograd.grad(loss,logits,retain_graph=True,allow_unused=True)[0]
    source="returned_logits";visible_dtype=str(logits.dtype)
    if grad is None:
        # Accelerate BF16 may return an FP32 display copy. Read only that cast's sole input
        # edge on this exact forward graph, never recompute loss or probe a different tensor.
        from torch.autograd.graph import get_gradient_edge,GradientEdge
        node=get_gradient_edge(logits).node
        if logits.dtype!=torch.float32 or node.name()!="ToCopyBackward0" or len(node.next_functions)!=1 or node.next_functions[0][0] is None:
            raise ValueError("actual returned scores not used and not a single BF16 display cast: "+str(logits.dtype)+"/"+node.name())
        grad=torch.autograd.grad(loss,GradientEdge(*node.next_functions[0]),retain_graph=True,allow_unused=True)[0]
        if grad is None or grad.dtype!=torch.bfloat16 or grad.shape!=logits.shape:raise ValueError("same forward display cast input not used by actual loss")
        source="actual_BF16_input_of_one_FP32_display_cast"
    if not bool(torch.isfinite(grad).all()):raise ValueError("actual loss gradient nonfinite")
    active=(grad.detach().abs().amax(-1)[0]>0).nonzero(as_tuple=False).flatten()
    checked=wanted
    if allow_masked:
        coef=logits.new_tensor(coefs,dtype=torch.float32)
        if coef.shape!=(len(wanted),) or not bool(torch.isfinite(coef).all()) or bool((coef<0).any()) or not bool((coef>0).any()):raise ValueError("invalid masked loss coefficients")
        checked=wanted[coef>0]
    if expected_sign not in (-1,1) or expected_sign==-1 and (allow_masked or coefs is None or any(c>=0 for c in coefs)):raise ValueError("signed diagnostic requires explicit all-negative CE coefficients")
    if not torch.equal(active,checked-1) or not bool(((grad[0,checked-1,labels[0,checked]]*expected_sign)<0).all()):raise ValueError("actual loss not final answer shifted once")
    if coefs is not None:
        prob=logits[0,wanted-1,:].detach().float().softmax(-1)
        prob[torch.arange(len(wanted),device=prob.device),labels[0,wanted]]-=1
        expected=prob*prob.new_tensor(coefs)[:,None]/denominator
        if not torch.allclose(grad[0,wanted-1,:].float(),expected,rtol=.009,atol=2e-6):raise ValueError("actual consumer gradient not equal to registered per-position CE")
    witness=dict(source=source,displayType=visible_dtype,actualGradientType=str(grad.dtype),firstTarget=int(wanted[0]),lastTarget=int(wanted[-1]),firstConsumedLogit=int(active[0]),lastConsumedLogit=int(active[-1]),targetTokenCount=len(wanted),allOtherLogitGradientsZero=True,terminationID=248046)
    if allow_masked:witness.update(activeTargetTokenCount=len(checked),terminalActive=bool(checked[-1]==wanted[-1]))
    return witness

def training_forward_audit(model,train,mapping,out,aa=False,audit130=False):
    """Read-only calibration on exact completed public prompts, using the training model's forward and stock Trainer loss."""
    import contextlib,runpy,torch,numpy as np,math,os
    from safetensors import safe_open
    from transformers import Trainer,TrainingArguments,default_data_collator
    from unsloth import FastLanguageModel
    from unsloth_zoo.block_swap import deferred_swapped_state_dict
    from peft.tuners.lora import LoraLayer
    rd=ROOT/"reports/ML02/D4"
    samegraph=audit130=="bookfactg80pairgraph";pairgrad=samegraph or audit130=="bookfactg80pairgrad";fact80=pairgrad or audit130=="bookfactg80native";cross80=fact80 or audit130=="bookcontrastg80native";expected_count=278 if cross80 else 260 if audit130 else 80
    if len(train)!=expected_count or {id(p) for p in train.values()}!={id(p) for p in model.parameters() if p.requires_grad}:raise ValueError("trainable identity")
    FastLanguageModel.for_training(model)
    for p in train.values():
        if p.dtype!=torch.float32:p.data=p.detach().to(dtype=torch.float32)
    if any(torch.count_nonzero(p).item() for n,p in train.items() if ".lora_B." in n):raise ValueError("reference not zero")
    class ExactForward(Trainer):
        def _move_model_to_device(self,placed,device):
            if placed is not model:raise ValueError("native placement")
            self.place_model_on_device=False
    args=TrainingArguments(output_dir=str(out),per_device_train_batch_size=1,gradient_accumulation_steps=4,learning_rate=2e-4 if audit130 else 5e-5,lr_scheduler_type="constant",seed=42,data_seed=42,bf16=True,fp16=False,push_to_hub=False,report_to="none",remove_unused_columns=False,dataloader_num_workers=0,dataloader_pin_memory=False,skip_memory_metrics=True,disable_tqdm=True)
    # eval_strategy=no, trainers never call train, create_optimizer or backward here.
    audit=ExactForward(model=model,args=args,data_collator=default_data_collator)
    if audit.optimizer is not None or audit.place_model_on_device:raise ValueError("unexpected optimizer/placement")
    audit.accelerator.device_placement=False
    if audit130:
        fitmode=audit130=="bookfitnative"
        if fact80:
            q,source,cp,_=single_fact_causal_identity(audit130);ap=regular(cp/"adapter_model.safetensors",ROOT)
            q=dict(q,repeatID="S02",rows=[dict(e,options=[dict(o,id=o["source"],signature=o["featureSHA"])for o in e["choices"]])for e in q["rows"]])
            source_rows={r["id"]:r for r in json.loads(source.read_bytes())};codec=runpy.run_path(str(regular(ROOT/"workers/ml02_text.py",ROOT)));tok,enc=codec["native"]();features={};pinned={}
            for e in q["rows"]:
                rid=e["id"];msg=source_rows[rid]["messages"];ids=codec["inference_ids"](tok,enc,msg,384);ih=hashlib.sha256(json.dumps(ids,separators=(",",":")).encode()).hexdigest()
                if ih!=e["prefixSHA"]:raise ValueError("exact same actual CPU input")
                for j,opt in enumerate(e["options"]):
                    feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=source_rows[opt["source"]]["expected"])]);pp=[i for i,t in enumerate(feat["labels"])if t!=-100]
                    if hashlib.sha256(json.dumps([feat["input_ids"],feat["labels"]],separators=(",",":")).encode()).hexdigest()!=opt["signature"] or [feat["labels"][i]for i in pp]!=opt["targetIds"] or feat["input_ids"][:pp[0]]!=ids or pp!=list(range(len(ids),len(ids)+len(opt["targetIds"]))) or feat["attention_mask"]!=[1]*len(feat["input_ids"]) or feat["labels"][-1]!=-100 or opt["targetIds"][-1]!=248046:raise ValueError("same actual native causal positions")
                    features[rid,j]=(feat,pp,ih)
                pinned[rid]=[opt["targetIds"]for opt in e["options"]]
        elif cross80:
            q,old,source,cp=contrast_g80_native_identity();ap=regular(cp/"adapter_model.safetensors",ROOT)
            q=dict(q,rows=old["rows"],repeatID=q["zeroControlID"])
            source_rows=json.loads(source.read_bytes());codec=runpy.run_path(str(regular(ROOT/"workers/ml02_text.py",ROOT)));tok,enc=codec["native"]();features={};pinned={}
            for e in q["rows"]:
                row=source_rows[e["index"]];rid=row["id"];msg=row["messages"];ids=codec["inference_ids"](tok,enc,msg,384)
                ih=hashlib.sha256(json.dumps(ids,separators=(",",":")).encode()).hexdigest()
                if rid!=e["id"] or ih!=e["prefixSHA"] or len(ids)!=74:raise ValueError("exact older CPU input prefix")
                for j,opt in enumerate(e["options"]):
                    feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=opt["text"])]);pp=[i for i,t in enumerate(feat["labels"])if t!=-100]
                    sig=hashlib.sha256(json.dumps([feat["input_ids"],feat["labels"]],separators=(",",":")).encode()).hexdigest()
                    if sig!=opt["signature"] or [feat["labels"][i]for i in pp]!=opt["targetIds"] or feat["input_ids"][:pp[0]]!=ids or pp!=list(range(74,74+len(opt["targetIds"]))) or feat["attention_mask"]!=[1]*len(feat["input_ids"]) or len(feat["labels"])!=74+len(opt["targetIds"])+1 or feat["labels"][-1]!=-100 or opt["targetIds"][-1]!=248046:raise ValueError("same true causal positions and real ignored suffix")
                    features[rid,j]=(feat,pp,ih)
                pinned[rid]=[opt["targetIds"]for opt in e["options"]]
        elif fitmode:
            f=regular(BOOK_DIR/GDN_FIT_NATIVE_FILE,ROOT);q=json.loads(f.read_bytes())
            tr=regular(GDN_COURSE_DIR/"training.json",ROOT);source_rows=json.loads(tr.read_bytes());cp=regular(STAGES["bookfit"][1]/"checkpoint-16",ROOT);ap=regular(cp/"adapter_model.safetensors",ROOT);cpu=STAGES["bookfiteval"][1]
            if sha(f)!=GDN_FIT_NATIVE or q["fitSpec"]!=GDN_FIT or q["fitEvalSpec"]!=GDN_FIT_EVAL or q["fitStatic"]!=GDN_FIT_STATIC or sha(tr)!=q["trainingSHA"] or sha(ap)!=q["adapter"] or sha(regular(cp.parent/"build-receipt.json",ROOT))!=q["trainReceipt"] or sha(regular(cpu/"build-receipt.json",ROOT))!=q["fitEvalReceipt"] or sha(regular(cpu/"public-observations.jsonl",ROOT))!=q["fitEvalRaw"] or [p["id"]for p in q["rows"]]!=["N01","N02","N03","N04"] or q["paths"]!=9 or q["repeatID"]!="N01":raise ValueError("same fitted checkpoint and original four actual targets")
            codec=runpy.run_path(str(regular(ROOT/"workers/ml02_text.py",ROOT)));tok,enc=codec["native"]();features={};pinned={}
            for e in q["rows"]:
                row=source_rows[e["index"]];rid=row["id"];msg=row["messages"];ids=codec["inference_ids"](tok,enc,msg,384)
                feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=row["expected"])]);p0=[i for i,t in enumerate(feat["labels"])if t!=-100]
                ih=hashlib.sha256(json.dumps(ids,separators=(",",":")).encode()).hexdigest()
                sig=hashlib.sha256(json.dumps([feat["input_ids"],feat["labels"]],separators=(",",":")).encode()).hexdigest()
                if rid!=e["id"] or ih!=e["prefixSHA"] or sig!=e["signature"] or [feat["labels"][i]for i in p0]!=e["target"] or feat["input_ids"][:p0[0]]!=ids or e["target"][-1]!=248046:raise ValueError("exact fit supervised causal target")
                features[rid,0]=(feat,p0,ih);pinned[rid]=[e["target"]]
        else:
            again=audit130=="booknativeprob2";f=regular(BOOK_DIR/(GDN_NATIVE_PROB2_FILE if again else GDN_NATIVE_PROB_FILE),ROOT);q=json.loads(f.read_bytes());cor=regular(BOOK_DIR/BOOK_SECOND_EVAL_FILE,ROOT);source=json.loads(cor.read_bytes())
            tr=regular(BOOK_DIR/"training.json",ROOT);rows={r["id"]:r for r in json.loads(tr.read_bytes())};cp=regular(STAGES["booktrain130lr"][1]/"checkpoint-16",ROOT);ap=regular(cp/"adapter_model.safetensors",ROOT)
            cpu=STAGES["booklrseen2"][1]
            if sha(f)!=(GDN_NATIVE_PROB2 if again else GDN_NATIVE_PROB) or sha(cor)!=BOOK_SECOND_EVAL or q["originalCompetition"]!=BOOK_SECOND_EVAL or q["source130Spec"]!=GDN_LR_TRAIN or sha(tr)!=q["training"] or sha(ap)!=q["adapter"] or sha(regular(cp.parent/"build-receipt.json",ROOT))!=q["adapterReceipt"] or sha(regular(cpu/"build-receipt.json",ROOT))!=q["cpuReceipt"] or sha(regular(cpu/"source-competition.jsonl",ROOT))!=q["cpuScores"] or [p["id"]for p in q["rows"]]!=["T01","T02","T04"] or q["paths"]!=27:raise ValueError("same source native read-only protocol")
            codec=runpy.run_path(str(regular(ROOT/"workers/ml02_text.py",ROOT)));tok,enc=codec["native"]()
            refs={r["id"]:r for r in source["rows"][:4]};features={};pinned={}
            for e in q["rows"]:
                rid=e["id"];msg=rows[rid]["messages"];ref=refs[rid]
                ids=codec["inference_ids"](tok,enc,msg,384);ih=hashlib.sha256(json.dumps(ids,separators=(",",":")).encode()).hexdigest()
                if ih!=e["promptTokenSHA"] or ih!=ref["nativePrompt"] or hashlib.sha256(json.dumps(msg,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=e["promptBytes"] or e["targets"]!=[c["nativeTarget"]for c in ref["candidates"]] or e["correct"]!=ref["correct"]:raise ValueError("same earlier CPU token boundary")
                for j,ca in enumerate(ref["candidates"]):
                    feat=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=ca["text"])]);p0=[i for i,t in enumerate(feat["labels"])if t!=-100]
                    if [feat["labels"][i]for i in p0]!=e["targets"][j] or feat["input_ids"][:p0[0]]!=ids or e["targets"][j][-1]!=248046:raise ValueError("physical token path differs")
                    features[rid,j]=(feat,p0,ih)
                pinned[rid]=e["targets"]
        live={k.replace(".default.weight",".weight"):p for k,p in train.items()}
        def exact_adapter():
            with safe_open(str(ap),framework="pt",device="cpu")as sf:
                now={n.replace(".default.weight",".weight"):p for n,p in model.named_parameters()if p.requires_grad}
                return len(now)==len(live)==expected_count and set(now)==set(live)==set(sf.keys()) and all(now[k] is live[k] and p.dtype==torch.float32 and torch.equal(p.detach().cpu(),sf.get_tensor(k))for k,p in live.items())
        if pairgrad:
            # Actual graph compatibility only: one held-in pair, no optimizer, no save, no generation.
            paths=[(e["id"],j)for e in q["rows"]for j in range(len(pinned[e["id"]]))];chosen_tokens=sum(len(pinned[rid][j])for rid,j in paths if next(e for e in q["rows"]if e["id"]==rid)["options"][j]["id"]==rid)
            if len(paths)!=4 or chosen_tokens!=22 or sum(len(pinned[rid][j])for rid,j in paths)!=44:raise ValueError("exact four fixed sequences")
            trace=out/"paired-native-gradients.jsonl";reference={};current={};nforward=0;nbwd=0;coefs={};weight_sha=sha(ap)
            def score(rid,j,phase,grad=False):
                nonlocal nforward
                feat,pp,ih=features[rid,j];target=pinned[rid][j];batch=audit._prepare_inputs(audit.data_collator([feat]));labels=batch["labels"];w=(labels[0]!=-100).nonzero(as_tuple=False).flatten()
                if w.tolist()!=pp or labels[0,w].detach().cpu().tolist()!=target or batch["input_ids"][0,:pp[0]].tolist()!=feat["input_ids"][:pp[0]]:raise ValueError("same actual feature and causal positions")
                start=time.monotonic()
                with ((torch.enable_grad() if samegraph else contextlib.nullcontext())if grad else torch.no_grad()),audit.compute_loss_context_manager(),torch.autocast(device_type="cuda",dtype=torch.bfloat16):
                    loss,outputs=audit.compute_loss(model,batch,return_outputs=True)
                z=outputs.logits
                if not isinstance(z,torch.Tensor)or z.ndim!=3 or tuple(z.shape[:2])!=tuple(labels.shape)or not bool(torch.isfinite(loss)):raise ValueError("actual native loss/logits missing")
                raw=z[0,w-1,:].detach().float().cpu().contiguous().numpy().astype("<f4",copy=False)
                if not np.isfinite(raw).all():raise ValueError("nonfinite native compatibility scores")
                arr=raw.astype(np.float64);m=arr.max(1);lp=arr[np.arange(len(target)),target]-m-np.log(np.exp(arr-m[:,None]).sum(1));mean=float(loss.detach().cpu());gap=abs(mean+float(lp.mean()))
                if gap>.15 or not np.isfinite(lp).all():raise ValueError("actual native CE and causal logp disagree")
                record=dict(phase=phase,id=rid,candidate=next(e["options"][j]["id"]for e in q["rows"]if e["id"]==rid),inputSHA=ih,targetIds=target,tensorSHA=hashlib.sha256(raw.tobytes(order="C")).hexdigest(),nativeMeanCE=mean,nativeLogpSum=-mean*len(target),targetLogPs=lp.tolist(),nllGap=gap,seconds=time.monotonic()-start)
                del raw,arr,m,lp,outputs,w
                nforward+=1
                return (record,loss,z,labels)if grad else record
            def same(a,b):
                return all(a[k]==b[k]for k in ("inputSHA","targetIds","tensorSHA","nativeMeanCE","nativeLogpSum","targetLogPs"))
            def gstate():
                d=hashlib.sha256();n=0;nz=0
                for k,p in sorted(train.items()):
                    g=p.grad
                    if g is None:continue
                    if g.dtype!=torch.float32 or not bool(torch.isfinite(g).all()):raise ValueError("nonfinite or non-FP32 adapter gradient")
                    d.update(k.encode());d.update(g.detach().cpu().contiguous().numpy().tobytes());n+=1;nz+=int(bool(torch.count_nonzero(g)))
                if any(p.grad is not None for p in model.parameters()if not p.requires_grad):raise ValueError("frozen base got an actual gradient")
                return d.hexdigest(),n,nz
            def save(f,r):
                f.write(json.dumps(r,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno());print("ML02 real paired native no-update",r["phase"],nforward,"/14",flush=True)
            if samegraph:
                import weakref,gc
                historical={ (r["id"],r["candidate"]):r for r in map(json.loads,regular(STAGES["bookfactg80pairgrad"][1]/"paired-native-gradients.jsonl",ROOT).read_text("utf8").splitlines())if r["phase"]=="reference" }
                diffpath=out/"same-graph-mode-differences.jsonl"
                with diffpath.open("x",encoding="utf8"):pass
                def difference(a,b,kind,released=None):
                    if a["inputSHA"]!=b["inputSHA"]or a["targetIds"]!=b["targetIds"]:raise ValueError("same fixed causal identity")
                    diff=dict(id=b["id"],candidate=b["candidate"],comparison=kind,logitHashEqual=a["tensorSHA"]==b["tensorSHA"],nativeMeanCEAbs=abs(a["nativeMeanCE"]-b["nativeMeanCE"]),nativeLogpSumAbs=abs(a["nativeLogpSum"]-b["nativeLogpSum"]),targetLogpMaxAbs=max(abs(x-y)for x,y in zip(a["targetLogPs"],b["targetLogPs"])),sameExact=same(a,b),graphReleased=released)
                    with diffpath.open("a",encoding="utf8")as f:
                        f.write(json.dumps(diff,separators=(",",":"),allow_nan=False)+"\n");f.flush();os.fsync(f.fileno())
                def same_graph_detached(rid,j,phase):
                    row,ll,zz,lb=score(rid,j,phase,grad=True)
                    if not ll.requires_grad or ll.grad_fn is None or not zz.requires_grad or zz.grad_fn is None:raise ValueError("actual matching gradient graph not present")
                    refs=(weakref.ref(ll),weakref.ref(zz));del ll,zz,lb;gc.collect()
                    row["graphReleased"]=all(r()is None for r in refs)
                    if not row["graphReleased"]:raise ValueError("candidate graph remains live")
                    if any(p.grad is not None for p in model.parameters()):raise ValueError("detached score produced parameter gradient")
                    return row
            first=paths[0]
            with trace.open("x",encoding="utf8")as sink:
                with model.disable_adapter():base=score(*first,"G0")
                save(sink,base)
                with deferred_swapped_state_dict():model.load_adapter(str(cp),adapter_name="default",is_trainable=True)
                if not exact_adapter()or any(p.grad is not None for p in model.parameters()):raise ValueError("actual same loaded G80 factors and clean gradients")
                for rid,j in paths:
                    row=same_graph_detached(rid,j,"reference")if samegraph else score(rid,j,"reference");reference[rid,j]=row;save(sink,row)
                    if samegraph:difference(historical[rid,row["candidate"]],row,"previous-no-grad-vs-real-grad",True)
                for rid,j in paths:
                    row=same_graph_detached(rid,j,"recompute")if samegraph else score(rid,j,"recompute");current[rid,j]=row;save(sink,row)
                    if samegraph:difference(reference[rid,j],row,"same-grad-reference-vs-current",True)
                    if not same(reference[rid,j],row):raise ValueError("same policy parameters reference not exact")
                for e in q["rows"]:
                    rid=e["id"];chosen=next(j for j,o in enumerate(e["options"])if o["id"]==rid);rejected=1-chosen
                    delta=(current[rid,chosen]["nativeLogpSum"]-reference[rid,chosen]["nativeLogpSum"])-(current[rid,rejected]["nativeLogpSum"]-reference[rid,rejected]["nativeLogpSum"])
                    if delta!=0:raise ValueError("reference mismatch at exact initial policy")
                    coefs[rid]=(-q["beta"]/len(q["rows"]))*float(torch.sigmoid(torch.tensor(-q["beta"]*delta,dtype=torch.float64)))
                prev=gstate()
                for rid,j in paths:
                    chosen=next(e["options"][j]["id"]for e in q["rows"]if e["id"]==rid)==rid
                    row,loss,z,labels=score(rid,j,"serial-gradient",grad=True)
                    if samegraph:difference(current[rid,j],row,"same-grad-current-vs-backward-input")
                    if not same(current[rid,j],row):raise ValueError("gradient pass differs from detached current score")
                    n=len(row["targetIds"]);a=coefs[rid];scale=(-a*n+q["chosenCEWeight"]*n/chosen_tokens)if chosen else a*n;direction=1 if chosen else -1
                    if not math.isfinite(scale)or scale*direction<=0:raise ValueError("signed DPO/CE coefficient")
                    signed=loss*scale;witness=consumer_positions(signed,z,labels,(scale,)*n,n,expected_sign=direction)
                    signed.backward();nbwd+=1;now=gstate()
                    if now[0]==prev[0]or now[1]<=0 or now[2]<=0:raise ValueError("actual candidate did not contribute adapter gradient")
                    row.update(chosen=chosen,coefficient=a,CEWeight=q["chosenCEWeight"]if chosen else 0.,scale=scale,direction=direction,consumer=witness,gradientBefore=prev[0],gradientAfter=now[0],gradientTensors=now[1],nonzeroGradientTensors=now[2]);save(sink,row)
                    prev=now;del signed,loss,z,labels
                if nbwd!=4 or not exact_adapter()or audit.optimizer is not None:raise ValueError("zero optimizer and exact unchanged factors after serial gradients")
                model.zero_grad(set_to_none=True)
                if any(p.grad is not None for p in model.parameters()):raise ValueError("adapter gradients not restored to clean state")
                with model.disable_adapter():returned=score(*first,"G0Return")
                save(sink,returned)
                if not same(base,returned)or not exact_adapter()or sha(ap)!=weight_sha or nforward!=14:raise ValueError("unchanged G80 and restored original base")
            alloc=torch.cuda.max_memory_allocated();reserved=torch.cuda.max_memory_reserved()
            if max(alloc,reserved)>int(8.5*1024**3):raise ValueError("original torch cap")
            return dict(scopeSHA=single_fact_identity(audit130),nativeCausalForwards=nforward,referencePaths=4,recomputePaths=4,gradientPaths=4,baseControls=2,serialBackwards=nbwd,supervisedPositions=44,chosenTokens=22,actualAdapterTensors=278,actualAdapterSHA=q["adapter"],originalBaseRestored=True,adapterUnchanged=True,allGradientsCleared=True,optimizerCreated=False,optimizerSteps=0,requests=0,blindCalls=0,formalTraining=False,nativeHostPoolGiB=2,trainingMode=True,coefficients=coefs,peakTorchAllocatedBytes=alloc,peakTorchReservedBytes=reserved,traceSHA256=sha(trace),noD4Acceptance=True,ordinaryCERealNotTested=True,**(dict(sameGradMode=True,detachedGraphsReleased=8,modeDifferenceSHA=sha(diffpath))if samegraph else {}))
        observations=out/"native-source-competition.jsonl";initial={};count=0;lastMax=0.;prefixChecks=0
        active_arm="G80" if cross80 else "GFIT" if fitmode else "G130LR"
        for arm in ("G0",active_arm,"G0Return"):
            if arm==active_arm:
                with deferred_swapped_state_dict():model.load_adapter(str(cp),adapter_name="default",is_trainable=True)
                if not exact_adapter():raise ValueError("130 HF grouped native load differs")
            with (model.disable_adapter() if arm!=active_arm else contextlib.nullcontext()),observations.open("x"if count==0 else "a",encoding="utf8")as sink:
                layers=[u for u in model.modules() if isinstance(u,LoraLayer)]
                if len(layers)!=(139 if cross80 else 130) or any(bool(u.disable_adapters)!=(arm!=active_arm)for u in layers) or not model.training:raise ValueError("actual grouped training graph arm")
                for e in q["rows"]:
                    rid=e["id"]
                    if (cross80 and arm!="G80" or fitmode and arm=="G0Return") and rid!=q["repeatID"]:continue
                    for j in (0,) if arm=="G0Return" or cross80 and arm=="G0" else range(len(pinned[rid])):
                        feat,pp,ih=features[rid,j];target=pinned[rid][j];batch=audit._prepare_inputs(audit.data_collator([feat]));l=batch["labels"][0];w=(l!=-100).nonzero(as_tuple=False).flatten()
                        if w.tolist()!=pp or l[w].detach().cpu().tolist()!=target or batch["input_ids"][0,:pp[0]].tolist()!=feat["input_ids"][:pp[0]]:raise ValueError("actual native causal positions")
                        started=time.monotonic()
                        with torch.no_grad(),audit.compute_loss_context_manager(),torch.autocast(device_type="cuda",dtype=torch.bfloat16):
                            loss,outputs=audit.compute_loss(model,batch,return_outputs=True)
                        logits=outputs.logits
                        if not isinstance(logits,torch.Tensor) or logits.ndim!=3 or logits.shape[:2]!=batch["labels"].shape or not torch.isfinite(loss):raise ValueError("native source logits")
                        raw=logits[0,w-1,:].detach().float().cpu().contiguous().numpy().astype("<f4",copy=False);actual=float(loss.detach().cpu());x=raw.astype(np.float64)
                        del logits,outputs,loss,batch,w,l
                        if not np.isfinite(x).all():raise ValueError("nonfinite native source")
                        mx=x.max(1);lp=x[np.arange(len(target)),target]-mx-np.log(np.exp(x-mx[:,None]).sum(1))
                        gap=abs(actual+float(lp.mean()))
                        if gap>.15 or not np.isfinite(lp).all():raise ValueError("native training loss differs")
                        first=[]
                        for k,alt in enumerate(pinned[rid]):
                            if k==j:continue
                            n=next(i for i,(a,b)in enumerate(zip(target,alt))if a!=b)
                            first.append(dict(other=k,divergence=n,margin=float(x[n,target[n]]-x[n,alt[n]])))
                            prefixChecks+=1
                        digest_vocab=[hashlib.sha256(v.tobytes(order="C")).hexdigest()for v in raw]
                        ret=None
                        if j==0:
                            if arm=="G0":initial[rid]=raw.copy()
                            if arm=="G0Return":
                                ret=float(np.max(np.abs(raw-initial[rid])));lastMax=max(lastMax,ret)
                        row=dict(id=rid,arm=arm,ordinal=j,correct=True if fitmode else e["options"][j]["id"]==e["correct"] if cross80 else j==e["correct"],inputSHA=ih,targetIds=target,logp=lp.tolist(),total=float(lp.sum()),body=float(lp[:-1].sum()),firstSameSlice=first,fullVocabSHA256=digest_vocab,nativeTrainerLoss=actual,nllGap=gap,restoreFullVocabMax=ret,seconds=time.monotonic()-started)
                        if cross80:row.update(candidate=e["options"][j]["id"],adapterSHA=q["adapter"] if arm=="G80"else None)
                        if fitmode or cross80:
                            row.update(targetRanks=[int((v>v[t]).sum())+1 for v,t in zip(x,target)],argmaxIds=[int(v)for v in x.argmax(axis=1)])
                            row["firstWrong"]=next((i for i,(a,b)in enumerate(zip(row["argmaxIds"],target))if a!=b),None)
                        sink.write(json.dumps(row,separators=(",",":"),allow_nan=False)+"\n");sink.flush();os.fsync(sink.fileno());count+=1
                        del raw,x,lp
                        print("ML02 native 139 readonly causal forward"if cross80 else "ML02 native 130 readonly causal forward",count,"/10"if fact80 else "/14"if cross80 else "/9"if fitmode else "/27",flush=True)
        if count!=(10 if fact80 else 14 if cross80 else 9 if fitmode else 27) or prefixChecks!=(10 if fact80 else 28 if cross80 else 0 if fitmode else 81) or audit.optimizer is not None or any(p.grad is not None for p in model.parameters()) or not exact_adapter():raise ValueError("no optimizer / no gradient / learned adapter unchanged")
        if fact80:
            if lastMax>1e-6:raise ValueError("actual no-gradient base restoration")
            return dict(scopeSHA=single_fact_identity(audit130),nativeCausalForwards=count,rows=count,activePaths=8,zeroControlPaths=2,supervisedPositions=80,firstSameSliceComparisons=prefixChecks,actualAdapterTensors=278,actualAdapterSHA=q["adapter"],cpuTrace=q["cpuTrace"],cpuReceipt=q["cpuReceipt"],trainingMode=True,nativeZeroReturnMax=lastMax,optimizerCreated=False,optimizerSteps=0,requests=0,blindCalls=0,formalTraining=False,nativeHostPoolGiB=2,traceSHA256=sha(observations),noD4Acceptance=True)
        if cross80:
            return dict(scopeSHA=CONTRAST_G80_NATIVE,nativeCausalForwards=count,rows=count,activePaths=12,zeroControlPaths=2,supervisedPositions=364,firstSameSliceComparisons=prefixChecks,actualAdapterTensors=278,actualAdapterSHA=q["adapter"],partialCPUTrace=q["partialCPUTrace"],tailCPUTrace=q["tailCPUTrace"],trainingMode=True,nativeZeroReturnMax=lastMax,optimizerCreated=False,optimizerSteps=0,requests=0,blindCalls=0,formalTraining=False,nativeHostPoolGiB=2,traceSHA256=sha(observations),noNewCPU=True,noD4Acceptance=True)
        return dict(scopeSHA=GDN_FIT_NATIVE if fitmode else GDN_NATIVE_PROB2 if again else GDN_NATIVE_PROB,nativeCausalForwards=count,rows=count,firstSameSliceComparisons=prefixChecks,actualAdapterTensors=260,actualAdapterSHA=q["adapter"],sameCPUInputSHA=q["fitEvalRaw"] if fitmode else q["cpuScores"],trainingMode=True,nativeZeroReturnMax=lastMax,optimizerCreated=False,optimizerSteps=0,requests=0,blindCalls=0,formalTraining=False,nativeHostPoolGiB=2,traceSHA256=sha(observations))
    if aa:
        # Direct IDs exercise the same native training loss; nothing is decoded or sampled.
        import os
        from peft.tuners.lora import LoraLayer
        p=regular(rd/AA_FILE,ROOT)
        if sha(p)!=AA_SHA:raise ValueError("unbound nonsemantic vectors")
        spec=json.loads(p.read_bytes());pref=spec["prefix"];opts=spec["targets"]
        layers=[u for u in model.modules() if isinstance(u,LoraLayer)]
        if not model.training or len(layers)!=40 or any(u.disable_adapters for u in layers) or len(train)!=80 or len(mapping)!=40:raise ValueError("wrong zero-delta native graph")
        params_sha=lambda: hashlib.sha256(b"".join(hashlib.sha256(n.encode()+p.detach().cpu().contiguous().numpy().astype("<f4",copy=False).tobytes()).digest() for n,p in sorted(train.items()))).hexdigest()
        init=params_sha()
        if any(p.grad is not None or p.dtype!=torch.float32 for p in train.values()):raise ValueError("unexpected adapter or gradient")
        digest_array=lambda ar: hashlib.sha256(ar.tobytes(order="C")).hexdigest()
        rows=[];references={};prefixref=None;prefixdiff=[];repeatdiff=[];feature_hash={}
        for letter in spec["sequence"]:
            target=opts[letter];ids=pref+target+[spec["ignoredSuffix"]];labels=[-100]*len(pref)+target+[-100]
            feat=dict(input_ids=ids,attention_mask=[1]*len(ids),labels=labels)
            batch=audit._prepare_inputs(audit.data_collator([feat]));l=batch["labels"][0];w=(l!=-100).nonzero(as_tuple=False).flatten()
            if (w-1).tolist()!=spec["causalLogitPositions"] or any(batch[k][0].tolist()!=v for k,v in feat.items()) or len(ids)!=115 or len(pref)!=111:raise ValueError("actual inputs/shift")
            fh=hashlib.sha256(json.dumps({k:batch[k][0].tolist()for k in sorted(batch)},separators=(",",":")).encode()).hexdigest()
            if fh!=feature_hash.setdefault(letter,fh):raise ValueError("repeat input mismatch")
            started=time.monotonic()
            with torch.no_grad(),audit.compute_loss_context_manager(),torch.autocast(device_type="cuda",dtype=torch.bfloat16):
                loss,outputs=Trainer.compute_loss(audit,model,batch,return_outputs=True)
            z=outputs.logits;dtype=str(z.dtype)
            if z.ndim!=3 or z.shape[:2]!=batch["labels"].shape or z.shape[-1]<=max(ids+opts["A"]+opts["B"]):raise ValueError("native output layout")
            x=z[0,w-1,:].detach().float().cpu().contiguous().numpy().astype("<f4",copy=False);actual=float(loss.detach().cpu())
            del z,outputs,loss,batch,l,w
            if not np.isfinite(x).all() or not math.isfinite(actual):raise ValueError("nonfinite repeat")
            z64=x.astype(np.float64);mx=z64.max(axis=1);lp=z64[np.arange(3),target]-mx-np.log(np.exp(z64-mx[:,None]).sum(1))
            if abs(actual+float(lp.mean()))>.15:raise ValueError("not native causal loss")
            if prefixref is None:prefixref=x[0].copy()
            prefixdiff.append(float(np.abs(x[0]-prefixref).max()))
            if letter in references:repeatdiff.append([float(d) for d in np.abs(x-references[letter]).max(axis=1)])
            else:references[letter]=x.copy()
            rows.append(dict(letter=letter,physicalFeatureSHA256=fh,returnedDtype=dtype,vocab=x.shape[1],causalLogitPositions=spec["causalLogitPositions"],fullVocabSHA256=[digest_array(r) for r in x],selectedLogits=[q[[opts["A"][0],opts["B"][0],target[i]]].tolist()for i,q in enumerate(x)],targetLogPs=lp.tolist(),trainerLoss=actual,nllGap=abs(actual+float(lp.mean())),seconds=time.monotonic()-started))
            print("ML02 nonsemantic native read-only forward",len(rows),"/ 4",flush=True)
        if (audit.optimizer is not None or any(p.grad is not None for p in model.parameters()) or any(torch.count_nonzero(p).item() for n,p in train.items() if ".lora_B." in n) or init!=params_sha()):raise ValueError("zero delta or no-update guard")
        stable=(all(rows[i]["fullVocabSHA256"]==rows[j]["fullVocabSHA256"] and rows[i]["trainerLoss"]==rows[j]["trainerLoss"] for i,j in spec["controls"]["sameInputPairs"]) and all(rows[0]["fullVocabSHA256"][0]==r["fullVocabSHA256"][0]for r in rows))
        outp=out/"native-abba-slices.json"
        with outp.open("x",encoding="utf8")as fp:json.dump(rows,fp,separators=(",",":"),allow_nan=False)
        return dict(specSHA256=AA_SHA,rows=len(rows),nativeCausalForwards=4,optimizerSteps=0,requests=0,blindCalls=0,optimizerCreated=False,repeatStable=stable,sameInputMaxAbs=repeatdiff,prefixMaxAbs=prefixdiff,adapterSHA256=init,BZeroCount=40,parameterCount=80,workerPID=os.getpid(),cacheHandle=Path.cwd().name,seed=audit.args.seed,trainingMode=bool(model.training),gpuBF16=True,fullDeterminism=bool(audit.args.full_determinism),inputsSHA256=feature_hash,torchVersion=str(torch.__version__),nativeHostPoolGiB=2,traceSHA256=sha(outp))
    bound=regular(rd/"第32步原训练消费图与CPU只读判因绑定.json",ROOT)
    if sha(bound)!=TRAIN_READ:raise ValueError("pair freeze")
    rule=json.loads(bound.read_bytes());diag=regular(rd/"原厂GPU零占用因果条件概率核验绑定.json",ROOT)
    if sha(diag)!=G_PROB:raise ValueError("fixed labels")
    d=json.loads(diag.read_bytes());source=ROOT/"reports/ML02/D2/续研20261223/技术预验证";codec=runpy.run_path(str(regular(ROOT/"workers/ml02_text.py",ROOT)));tok,enc=codec["native"]()
    comparisons=[json.loads(l) for l in regular(STAGES["gsecond"][1]/"public-observations.jsonl",ROOT).read_text("utf8").splitlines()]
    cp=regular(STAGES["v5second"][1]/"checkpoint-32",ROOT);ap=regular(cp/"adapter_model.safetensors",ROOT)
    if sha(ap)!=rule["adapter"] or sha(regular(cp.parent/"build-receipt.json",ROOT))!=rule["step32Receipt"]:raise ValueError("wrong G32")
    rows=[];prior=json.loads(regular(STAGES["v5"][1]/"build-receipt.json",ROOT).read_bytes())["consumedTrainingRows"]
    for part,indices in (("training",rule["trainOrd"]),("development",rule["devOrd"])):
        f=regular(source/(part+".json"),ROOT)
        if sha(f)!=d["trainDevSHA"][part]:raise ValueError("partition hash")
        src=json.loads(f.read_bytes())
        for ord_,idx in enumerate(indices):
            r=src[idx];msg=r["messages"];cid=r["condition"]
            if type(cid)!=int or r["expected"]!=d["targets"][cid]:raise ValueError("wrong condition")
            ids=codec["inference_ids"](tok,enc,msg);ih=hashlib.sha256(json.dumps(ids,separators=(",",":")).encode()).hexdigest()
            if part=="development" and any(x["input_token_sha256"]!=ih for x in comparisons if x["ordinal"]==ord_):raise ValueError("different CPU prompt")
            features=[]
            for j,target in enumerate(d["targets"][:2]):
                row=codec["train_features"](tok,enc,msg+[dict(role="assistant",content=target)]);wanted=[i for i,x in enumerate(row["labels"]) if x!=-100]
                if len(wanted)!=3 or row["input_ids"][:wanted[0]]!=ids or [row["labels"][i] for i in wanted]!=d["nativeTargetIDs"][j] or row["labels"][wanted[-1]]!=248046:raise ValueError("different causal boundary")
                if part=="training" and j==cid and hashlib.sha256(json.dumps([row["input_ids"],row["labels"]],separators=(",",":")).encode()).hexdigest() not in prior:raise ValueError("not used in training")
                features.append(row)
            rows.append((part,ord_,cid,ih,features))
    def exact_adapter():
        with safe_open(str(ap),framework="pt",device="cpu") as sf:
            w={n.replace(".default.weight",".weight"):v for n,v in train.items()}
            return len(w)==80 and set(w)==set(sf.keys()) and all(x.dtype==torch.float32 and torch.equal(x.detach().cpu(),sf.get_tensor(k)) for k,x in w.items())
    outp=out/"native-qualified-logprob.jsonl";allrows=[]
    with outp.open("x",encoding="utf8") as sink:
        for arm in ("G0","G32"):
            if arm=="G32":
                with deferred_swapped_state_dict():model.load_adapter(str(cp),adapter_name="default",is_trainable=True)
                if not exact_adapter():raise ValueError("restored G32 differs")
            with (model.disable_adapter() if arm=="G0" else contextlib.nullcontext()):
                layers=[u for u in model.modules() if isinstance(u,LoraLayer)]
                if len(layers)!=40 or any(bool(u.disable_adapters)!=(arm=="G0") for u in layers):raise ValueError("actual active arm")
                for part,index,c,ih,feats in rows:
                    readings=[];start=time.perf_counter()
                    for j,feat in enumerate(feats):
                        batch=audit._prepare_inputs(audit.data_collator([feat]));l=batch["labels"][0];w=(l!=-100).nonzero(as_tuple=False).flatten()
                        if [int(l[i]) for i in w]!=d["nativeTargetIDs"][j] or batch["input_ids"][0,:int(w[0])].tolist()!=feat["input_ids"][:int(w[0])]:raise ValueError("physical training input")
                        # Use the normal HF loss and actual on-device output for these same labels. No generation/backprop.
                        with torch.no_grad(),audit.compute_loss_context_manager(),torch.autocast(device_type="cuda",dtype=torch.bfloat16):
                            loss,outputs=audit.compute_loss(model,batch,return_outputs=True)
                        z=outputs.logits
                        if not isinstance(z,torch.Tensor) or z.ndim!=3 or z.shape[:2]!=batch["labels"].shape or not torch.isfinite(loss):raise ValueError("actual returned training logits")
                        sl=z[0,w-1,:].detach().float().cpu().numpy().astype(np.float64);actual=float(loss.detach().cpu());targets=l[w].detach().cpu().tolist()
                        del z,outputs,loss,batch,l,w
                        if not np.isfinite(sl).all():raise ValueError("nonfinite scores")
                        top=sl.max(axis=1);val=sl[np.arange(3),targets];lp=val-top-np.log(np.exp(sl-top[:,None]).sum(axis=1));nll=-float(lp.mean())
                        readings.append(dict(total=float(lp.sum()),body=float(lp[:-1].sum()),firstRank=int(np.count_nonzero(sl[0]>sl[0,targets[0]]))+1,firstTop=int(sl[0].argmax()),firstLogP=float(lp[0]),trueTrainerLoss=actual,meanNLL=nll,absoluteLossGap=abs(nll-actual)))
                    obs=dict(arm=arm,part=part,ordinal=index,condition=c,promptSHA256=ih,candidates=readings,seconds=time.perf_counter()-start);allrows.append(obs)
                    sink.write(json.dumps(obs,separators=(",",":"))+"\n");sink.flush();os.fsync(sink.fileno());print("ML02 native causal score on one previously measured synthetic condition; zero answers/updates",flush=True)
    if audit.optimizer is not None or any(p.grad is not None for p in model.parameters()) or not exact_adapter():raise ValueError("read-only guarantee")
    return dict(nativeCausalForwards=24,promptsPerArm=6,rows=len(allrows),sameDevInputsAsCPU=4,inTrainingKnownPair=2,originalIntervention="PEFT disabled vs exact checkpoint-32",readbackTrainable=80,actualTrainerMeanNLLWorstDifference=max(v["absoluteLossGap"]for r in allrows for v in r["candidates"]),optimizerSteps=0,requests=0,blindCalls=0,publicOutputSHA256=sha(outp),formalTraining=False,freeQualityVerified=False)

def explicit_fact_rows(original,candidate,ids):
    # Only the separately frozen synthetic source-only visible outputs may differ.
    import re
    if len(original)!=64 or len(candidate)!=64 or len(ids)!=28 or len(set(ids))!=28:raise ValueError("exact course cardinality")
    actual=[];seen=set()
    for old,new in zip(original,candidate):
        if set(old)!=set(new) or any(old[k]!=new[k]for k in old if k!="expected"):raise ValueError("training input or metadata changed")
        if old["expected"]==new["expected"]:
            if old["kind"]=="source_only":raise ValueError("missing explicit source-only answer")
            continue
        if old["kind"]!="source_only":raise ValueError("non-source-only answer changed")
        answer=new["expected"];book=old["book"]
        if not answer or answer in seen or book not in answer or "我"not in answer or set(re.findall(r"[KMRT][0-9]",answer).copy())-{book}:raise ValueError("explicit book proposition")
        want=set(re.findall(r"记录员[A-Z][0-9]+",old["expected"]));got=set(re.findall(r"记录员[A-Z][0-9]+",answer))
        if want!=got or (not want and not any(s in answer for s in ("亲耳","亲眼","亲自","在场","自己"))):raise ValueError("original source identity changed")
        actual.append(old["id"]);seen.add(answer)
    if actual!=ids:raise ValueError("only original 28 source-only rows")
    return actual

def course_second_epoch_fits(elapsed,intervals,ceiling,allowance,factor):
    import math
    return len(intervals)==3 and math.isfinite(elapsed) and elapsed>=0 and all(math.isfinite(x) and x>0 for x in intervals) and elapsed+4*max(intervals)*factor+allowance<ceiling

def bidirectional_course():
    f=regular(GDN_BID_DIR/GDN_BID_FILE,ROOT);q=json.loads(f.read_bytes())
    p=regular(GDN_BID_DIR/"16步双向事件课程_准备冻结.json",ROOT);raw=regular(GDN_BID_DIR/"training.json",ROOT)
    c=regular(GDN_BID_DIR/"原生课程静态核验.json",ROOT);r=json.loads(c.read_bytes())
    fs=regular(GDN_BID_DIR/"合成事件事实清单.json",ROOT)
    if sha(f)!=GDN_BID or sha(p)!=q["preparedSHA"] or sha(raw)!=q["trainingSHA"] or sha(c)!=q["staticValidation"] or sha(fs)!=q["factSpec"] or r["dataset"]!=sha(raw) or r["factSpec"]!=sha(fs) or r["nativeSignaturesInConsumptionOrder"]!=q["nativeOrder"] or r["dataIndexOrder"]!=q["dataIndexOrder"] or r["rowTargetLengths"]!=q["rowTargetLengths"] or r["accumulationDenominators"]!=q["accumulationDenominators"] or q["kindCounts"]!=r["kindCounts"] or q["sourceCounts"]!=r["sourceCounts"]:raise ValueError("bidirectional course binding")
    if [q[k] for k in ("seed","rank","alpha","learningRate","accum","adapterMatrices","numParams","zeroDelta","plannedSteps","uniqueRows","plannedConsumptions","plannedEpochs","method","noCPT","noExtraForward","blind","requests","saveEvery","formal","executionAuthority","proposalOnly","maximumSeconds","independentEvaluationCount","independentCore","independentUnknown","independentOrdinary")]!=[42,16,16,2e-4,4,260,14254080,True,16,64,64,1,"native ordinary equal-weight completion-only CE",True,True,0,0,4,False,True,False,GDN_BID_LIMIT,15,8,3,4] or [r[k] for k in ("validNativeLabels","distinctNative","uniqueInputs","knownEvents","knownRows","uncertaintyRows","ordinaryRows","exactOverlap","nearOverlap","prefixMatched","EOTMatched","blindRead")]!=[64,64,64,4,48,8,8,0,0,64,64,False] or q["estimatedActiveSeconds"]>=q["workerActivityPlanningCeil"] or q["workerActivityPlanningCeil"]>=1800:raise ValueError("bidirectional course exact scope")
    if sha(regular(BOOK_DIR/GDN_EXPLICIT_COURSE_FILE,ROOT))!=q["priorExplicitSpec"] or sha(regular(STAGES["bookcourseexplicit"][1]/"build-receipt.json",ROOT))!=q["priorExplicitReceipt"] or sha(regular(STAGES["bookcourseexpliciteval"][1]/"build-receipt.json",ROOT))!=q["priorExplicitPublicReceipt"]:raise ValueError("bidirectional predecessor")
    return q,raw,r

def single_fact_identity(role):
    return {**SINGLE_FACT_RESUME_PINS,**SINGLE_FACT_CAUSAL_PINS,**SINGLE_FACT_BALANCE_EVAL_PINS,"bookfactg0":SINGLE_FACT_G0,"bookfact139train":SINGLE_FACT_TRAIN,"bookfactg1":SINGLE_FACT_G1,"bookfactnewg0":SINGLE_FACT_NEW_G0,"bookfactg80":SINGLE_FACT_G80}[role]

def single_fact_floor(role):
    return SINGLE_FACT_NEXT_D_FLOOR if role in SINGLE_FACT_FOLLOWUP_ROLES else SINGLE_FACT_D_FLOOR

def single_fact_pin(role):
    # Each phase is individually immutable. An unissued phase has no accepted hash.
    identity=single_fact_identity(role)
    filename={"bookfactg0":"G0独立八题唯一冻结.json","bookfact139train":"首轮16步独立冻结.json","bookfactg1":"G16独立八题唯一冻结.json","bookfactnewg0":"固定80新独立G0八题唯一冻结.json","bookfactg80":"固定80新独立G80八题唯一冻结.json"}.get(role,role+"-独立续训冻结.json")
    if identity=="0"*64:raise ValueError("unissued single-fact phase")
    f=regular(SINGLE_FACT_DIR/filename,ROOT);q=json.loads(f.read_bytes())
    if sha(f)!=identity or q["role"]!=role or q["trainingSHA"]!=SINGLE_FACT_DATA or q["staticSHA"]!=SINGLE_FACT_STATIC or q["factsSHA"]!=SINGLE_FACT_FACTS or q["dFloor"]!=single_fact_floor(role) or q["dWriteBudget"]!=SINGLE_FACT_WRITE[role] or q["rank"]!=16 or q["alpha"]!=16 or q["lr"]!=2e-4 or q["GA"]!=4 or q["positions"]!=139 or q["parameters"]!=14622720 or q["cleanup"]!=600 or q["noD4Acceptance"] is not True or q["noRetries"] is not True:raise ValueError("single-fact bound role, data and budget")
    if type(q["maximumSeconds"])is not int or q["maximumSeconds"]!=__import__("math").ceil(q["previousActualSeconds"]+q["window"]):raise ValueError("single-fact cumulative window")
    if role in SINGLE_FACT_FOLLOWUP_ROLES and q["planSHA"]!=SINGLE_FACT_FIXED80:raise ValueError("fixed eighty-step plan only")
    return q

def single_fact_fixed80_plan():
    f=regular(SINGLE_FACT_DIR/"固定五轮80步原64课程连续恢复_执行计划.json",ROOT);p=json.loads(f.read_bytes());_,original,data,st=single_fact_course()
    if sha(f)!=SINGLE_FACT_FIXED80 or p["firstTrainingSpec"]!=SINGLE_FACT_TRAIN or p["sourceTrainingSHA"]!=SINGLE_FACT_DATA or p["sourceStaticSHA"]!=SINGLE_FACT_STATIC or p["sourceFactsSHA"]!=SINGLE_FACT_FACTS or p["firstReceipt"]!=sha(regular(STAGES["bookfact139train"][1]/"build-receipt.json",ROOT)) or p["sourceNativeSampler"]!=CONTRAST_PREP or [p[k]for k in ("epochs","totalOptimizerSteps","uniquePerEpoch","totalExposure","remainingOptimizerSteps","remainingExposure","seed","dataSeed","rank","alpha","positions","parameterCount","GA","learningRate","hardStop","dFloor")]!=[5,80,64,320,64,256,42,42,16,16,139,14622720,4,2e-4,80,92_000_000_000] or not all(p[k]for k in ("nativeEqualWeightCompletionCE","noMidpointTests","noOriginalEightResend","noNewCourse","noNewModel","noFormal","noD4Acceptance","partialWindowsOnlyNative4Step")):raise ValueError("fixed five-epoch authorization")
    order=p["dataIndexOrders"];sig=[x["signature"]for x in st["rows"]];lens=st["rowTargetLengths"]
    orig=json.loads(regular(CONTRAST_DIR/CONTRAST_PREP_FILE,ROOT).read_bytes())
    if len(order)!=5 or order!=orig["dataIndexOrders"][:5] or p["rowTargetLengths"]!=lens or p["nativeOrders"]!=[[sig[i]for i in e]for e in order] or p["accumulationDenominators"]!=[[sum(lens[i]for i in e[j:j+4])for j in range(0,64,4)]for e in order] or p["nativeOrders"][0]!=original["nativeOrders"][0]:raise ValueError("exact native five continued epochs")
    return dict(trainingSHA=SINGLE_FACT_DATA,staticSHA=SINGLE_FACT_STATIC,nativeOrders=p["nativeOrders"],dataIndexOrders=order,rowTargetLengths=lens,accumulationDenominators=p["accumulationDenominators"]),data,st

def single_fact_fresh_baseline_evidence():
    f=regular(SINGLE_FACT_DIR/"固定80新G0尾端保护失败_独立实际基线.json",ROOT);z=json.loads(f.read_bytes());p=STAGES["bookfactnewg0"][1];baseline=single_fact_pin("bookfactnewg0")
    if sha(f)!=SINGLE_FACT_BASE_PROOF or z["planSHA"]!=SINGLE_FACT_FIXED80 or z["baselineSpec"]!=SINGLE_FACT_NEW_G0 or z["inputSHA"]!=baseline["inputSHA"] or z["historicalPhase"]!="failed" or z["historicalReason"]!="UNAVAILABLE" or z["historicalResourceReason"]!="GPU_ENGINE_UNOBSERVED" or z["historicalSupervisorPhase"]!="verify_frozen_CPU_no_GPU" or z["controllerVerified"]is not False or not all(z[k]for k in ("independentlyScorable","noHistoricalRewrite","normalProcessLocksAndGPURelease","noResend","eligibleOnlyForFixed80Diagnostic","noD4Acceptance")) or z["actualComplete"]!=z["actualAttempts"]!=8 or z["actualOwnDedicatedGPUBytes"]!=0 or z["independentAggregate"]!={"factsCorrect":0,"factsTotal":4,"unknownCorrect":2,"unknownTotal":2,"ordinaryCorrect":2,"ordinaryTotal":2,"normalEOT":7,"answers":8}:raise ValueError("one actual fresh baseline qualification only")
    if z["actualComplete"]!=8 or z["actualAttempts"]!=8:raise ValueError("eight actual first answers")
    for name,expected in z["artifact"].items():
        p0=regular(p/name,ROOT)
        if p0.stat().st_size!=expected["bytes"]or sha(p0)!=expected["sha256"] or p0.stat().st_mtime!=expected["mtime"]or round(z["historicalEndedAt"]-expected["mtime"],6)!=expected["secondsBeforeEnd"]or expected["secondsBeforeEnd"]<=0:raise ValueError("actual artifact completed before failed tail")
    if set(z["artifact"])!={"independent-observations.jsonl","independent-attempts.jsonl","build-receipt.json"}:raise ValueError("exact three artifacts")
    v=json.loads(regular(p/"build-receipt.json",ROOT).read_bytes())
    if v.get("scopeSHA")!=SINGLE_FACT_NEW_G0 or v.get("inputSHA")!=z["inputSHA"]or v.get("requests")!=8 or v.get("fullPanel")is not True or v.get("completedOrdinals")!=list(range(8))or v.get("actualAdapterTensors")!=0 or v.get("adapterSHA")is not None or v.get("optimizerSteps")!=0 or v.get("peak_cuda_bytes")!=0 or v.get("observationsSHA")!=z["artifact"]["independent-observations.jsonl"]["sha256"]or v.get("attemptsSHA")!=z["artifact"]["independent-attempts.jsonl"]["sha256"]:raise ValueError("bound complete worker evidence only")
    return z

def single_fact_resume_course(role):
    if role in ("bookfactbalance96","bookfactbalance96rest"):return single_fact_balanced_course(role)
    q=single_fact_pin(role);plan,data,st=single_fact_fixed80_plan();baseline_proof=single_fact_fresh_baseline_evidence();first,end,previous=SINGLE_FACT_RESUME_EXPECTED[role]
    if q["baselineProof"]!=SINGLE_FACT_BASE_PROOF:raise ValueError("new G0 actual failed-controller proof")
    if [q[k]for k in ("first","plannedStop","previousRole","saveEvery","activity","cleanup","window","saveAllowance","conservativeFactor","estimateBlockSeconds","newZero","noIndependentInputs","noFormal")]!=[first,end,previous,4,1800,600,2400,120,1.1,420.5,False,True,True] or not 16<=first<end<=80 or first%4 or end!=16*(first//16+1):raise ValueError("only next fixed native epoch remainder")
    baseline=single_fact_pin("bookfactnewg0");g=regular(STAGES["bookfactnewg0"][1]/"build-receipt.json",ROOT);b=json.loads(g.read_bytes());rc=regular(STAGES[previous][1]/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());cp=regular(rc.parent/("checkpoint-"+str(first)),ROOT);flat=[x for e in plan["nativeOrders"]for x in e]
    if q["newBaselineSpec"]!=SINGLE_FACT_NEW_G0 or sha(g)!=q["newBaselineReceipt"] or b.get("scopeSHA")!=SINGLE_FACT_NEW_G0 or b.get("inputSHA")!=baseline["inputSHA"] or b.get("requests")!=8 or b.get("observationsSHA")!=q["newBaselineObservations"] or sha(rc)!=q["priorReceipt"] or r.get("singleFactSpec")!=single_fact_identity(previous) or r.get("effectiveSteps")!=first or r.get("consumedTrainingRows")!=flat[:first*4] or r.get("courseDataset")!=SINGLE_FACT_DATA or not r.get("equalWeightNativeCE") or r.get("actualLearningRateEachStep")!=[2e-4]*first or r.get("adapterTrainableTensors")!=278 or r.get("optimizerStateMatrices")!=278 or r.get("checkpointSHA256")!=q["priorCheckpointSHA"] or set(q["priorCheckpointSHA"])!={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"} or any(sha(regular(cp/n,ROOT))!=h for n,h in q["priorCheckpointSHA"].items()) or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=first:raise ValueError("exact prior complete checkpoint, native cursor, and new baseline")
    return q,plan,data,st

def single_fact_followup_evaluation_identity(role):
    q=single_fact_pin(role);plan,_,_=single_fact_fixed80_plan()
    if [q[k]for k in ("inputRelative","inputSHA","inputBytes","inputCount","outputCap","answerSeconds","activity","cleanup","window","CPUOnly","noTraining","oneFirstAnswer","oldOriginalHoldoutCalls","independentScoreOnly","priorOldInputNotResent")]!=["G80新独立待执行输入/messages.json","426d330f20b1905dad2e1a46f1f6b49c94dd381b3e619bd2597e9db938e8aeea",2836,8,128,60,1200,600,1800,True,True,True,0,True,True]:raise ValueError("same fixed fresh endpoint, not old input")
    inp=regular(SINGLE_FACT_DIR/q["inputRelative"],ROOT)
    if inp.stat().st_size!=q["inputBytes"]or sha(inp)!=q["inputSHA"]or q["roleArm"]!=("G0"if role=="bookfactnewg0"else "G80"):raise ValueError("opaque new input")
    if role=="bookfactg80":
        baseline_proof=single_fact_fresh_baseline_evidence()
        if q["baselineProof"]!=SINGLE_FACT_BASE_PROOF:raise ValueError("new G0 actual baseline proof")
        previous=q["finalRole"]
        if previous not in SINGLE_FACT_RESUME_ROLES or SINGLE_FACT_RESUME_EXPECTED[previous][1]!=80:raise ValueError("fixed final role 80 only")
        rc=regular(STAGES[previous][1]/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());cp=regular(rc.parent/"checkpoint-80",ROOT)
        if sha(rc)!=q["trainingReceipt"]or r.get("singleFactSpec")!=single_fact_identity(previous)or q["trainSpec"]!=single_fact_identity(previous)or r.get("effectiveSteps")!=80 or r.get("consumedTrainingRows")!=[x for e in plan["nativeOrders"]for x in e]or r.get("actualLearningRateEachStep")!=[2e-4]*80 or r.get("courseDataset")!=SINGLE_FACT_DATA or r.get("adapterTrainableTensors")!=278 or r.get("optimizerStateMatrices")!=278 or r.get("checkpointSHA256")!=q["sixStateSHA"]or len(q["sixStateSHA"])!=6 or q["adapter"]!=q["sixStateSHA"]["adapter_model.safetensors"]or any(sha(regular(cp/n,ROOT))!=h for n,h in q["sixStateSHA"].items()):raise ValueError("exact fixed final 80 adapter and six native states")
    return q,inp

def single_fact_balance_plan():
    p=regular(SINGLE_FACT_DIR/"G80后单轮配平曝光_执行计划.json",ROOT);v=json.loads(p.read_bytes());old,data,st=single_fact_fixed80_plan();r=json.loads(data.read_bytes())
    if sha(p)!=SINGLE_FACT_BALANCE_PLAN or v["trainingSHA"]!=SINGLE_FACT_DATA or v["staticSHA"]!=SINGLE_FACT_STATIC or v["factsSHA"]!=SINGLE_FACT_FACTS or v["originalPlan"]!=SINGLE_FACT_FIXED80 or v["sourceNativeSampler"]!=CONTRAST_PREP or v["oldNativeOrders"]!=old["nativeOrders"] or [v[k]for k in ("priorSteps","plannedStop","priorConsumption","plannedNewConsumption","uniqueRows","positions","parameters","rank","alpha","GA","seed","dataSeed","lr")]!=[80,96,320,64,56,139,14622720,16,16,4,42,42,2e-4] or not all(v[k]for k in ("equalNativeCE","original64RowsUnchanged","noNewEntities","noNewLabels","noIndependentInputs","noNewSampler","noD4Acceptance","noRetries")):raise ValueError("exact one balanced exposure plan")
    slots=list(range(64))
    for i,j in zip([17,19,21,23,25,27,29,31],[32,33,34,35,40,41,42,43]):slots[i]=j
    index=json.loads(regular(CONTRAST_DIR/CONTRAST_PREP_FILE,ROOT).read_bytes())["dataIndexOrders"][5];projected=[slots[i]for i in index];target=[st["rowTargetLengths"][i]for i in slots];sig=[st["rows"][i]["signature"]for i in projected];den=[sum(st["rowTargetLengths"][i]for i in projected[j:j+4])for j in range(0,64,4)]
    if v["slotProjection"]!=slots or v["sixthIndexOrder"]!=index or v["projectedSourceIndexOrder"]!=projected or v["projectedSignatureOrder"]!=sig or v["projectedRowTargetLengths"]!=target or v["accumulationDenominators"]!=den or v["consumptions"]!={"positive":24,"unseen":24,"review":16} or v["targetTokens"]!={"positive":252,"unseen":242,"review":36} or any(sum(r[i]["kind"]==k for i in projected)!=n for k,n in v["consumptions"].items()) or any(sum(st["rowTargetLengths"][i]for i in projected if r[i]["kind"]==k)!=n for k,n in v["targetTokens"].items()) or len(set(projected))!=56 or any(len(set(projected[j:j+4]))!=4 for j in range(0,64,4)):raise ValueError("only exact old row exposure mapping")
    return v,dict(old,nativeOrders=old["nativeOrders"]+[sig],dataIndexOrders=old["dataIndexOrders"]+[index],rowTargetLengths=target,accumulationDenominators=old["accumulationDenominators"]+[den]),data,dict(st,rows=[st["rows"][i]for i in slots])

def single_fact_balance_evaluation_identity(role):
    if role not in SINGLE_FACT_BALANCE_EVAL_ROLES:raise ValueError("only balance evaluation")
    q=single_fact_pin(role);v,_,_,_=single_fact_balance_plan()
    if q["balancePlan"]!=SINGLE_FACT_BALANCE_PLAN or [q[k]for k in ("inputRelative","inputCount","outputCap","answerSeconds","activity","cleanup","window","CPUOnly","noTraining","oneFirstAnswer","oldOriginalHoldoutCalls","independentScoreOnly","priorOldInputNotResent")]!=["G96平衡纠正独立待执行输入/messages.json",8,128,60,1200,600,1800,True,True,True,0,True,True] or q["roleArm"]!=("G80"if role=="bookfactbalanceg80"else "G96"):raise ValueError("new independent panel only")
    inp=regular(SINGLE_FACT_DIR/q["inputRelative"],ROOT)
    if inp.stat().st_size!=q["inputBytes"]or sha(inp)!=q["inputSHA"]or q["inputSHA"]!="c7a07fd89fca905dd86777f15dc5c41782835cddf71780f056b4254b72ad8526" or q["inputBytes"]!=2910:raise ValueError("immutable opaque third panel")
    if role=="bookfactbalanceg80":
        g,_=single_fact_followup_evaluation_identity("bookfactg80");old=STAGES["bookfactg80"][1];rc=regular(old/"build-receipt.json",ROOT);pack=regular(old/"checkpoint80-f32.gguf",ROOT);r=json.loads(rc.read_bytes())
        if q["g80Spec"]!=SINGLE_FACT_G80 or q["g80Receipt"]!=sha(rc) or q["adapter"]!=g["adapter"]or sha(pack)!=q["pack"] or pack.stat().st_size!=82_099_296 or r["packedAdapterSHA"]!=q["pack"] or r["adapterSHA"]!=q["adapter"]or not r["fullPanel"]:raise ValueError("same actual prior G80 pack")
    else:
        b,_=single_fact_balance_evaluation_identity("bookfactbalanceg80");baseline=regular(STAGES["bookfactbalanceg80"][1]/"build-receipt.json",ROOT);br=json.loads(baseline.read_bytes());final_role=q["finalRole"];rc=regular(STAGES[final_role][1]/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());cp=regular(rc.parent/"checkpoint-96",ROOT)
        if any(q[k]!=b[k]for k in ("inputSHA","inputBytes","inputRelative")) or q["baselineSpec"]!=single_fact_identity("bookfactbalanceg80") or q["baselineReceipt"]!=sha(baseline) or not br["fullPanel"] or final_role not in ("bookfactbalance96","bookfactbalance96rest") or q["trainSpec"]!=single_fact_identity(final_role) or sha(rc)!=q["trainingReceipt"] or r["balancedExposurePlan"]!=SINGLE_FACT_BALANCE_PLAN or r["effectiveSteps"]!=96 or r["consumedTrainingRows"]!=[a for e in v["oldNativeOrders"]for a in e]+v["projectedSignatureOrder"] or r["adapterTrainableTensors"]!=278 or r["optimizerStateMatrices"]!=278 or r["checkpointSHA256"]!=q["sixStateSHA"] or len(q["sixStateSHA"])!=6 or q["adapter"]!=q["sixStateSHA"]["adapter_model.safetensors"]or any(sha(regular(cp/n,ROOT))!=z for n,z in q["sixStateSHA"].items()):raise ValueError("exact full 96 candidate and same independent panel")
    return q,inp

def single_fact_balanced_course(role):
    if role not in ("bookfactbalance96","bookfactbalance96rest"):raise ValueError("only one previously frozen exposure, or its exact remainder")
    first,end,previous_role=SINGLE_FACT_RESUME_EXPECTED[role];q=single_fact_pin(role);v,plan,data,st=single_fact_balance_plan();b,_=single_fact_balance_evaluation_identity("bookfactbalanceg80");base=STAGES["bookfactbalanceg80"][1];rc=regular(base/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());source=STAGES[previous_role][1];old=regular(source/"build-receipt.json",ROOT);previous=json.loads(old.read_bytes());cp=regular(source/("checkpoint-"+str(first)),ROOT);expected_prior=[x for e in v["oldNativeOrders"]for x in e]+v["projectedSignatureOrder"][:4*(first-80)]
    if q["balancePlan"]!=SINGLE_FACT_BALANCE_PLAN or q["baselineSpec"]!=single_fact_identity("bookfactbalanceg80") or q["baselineReceipt"]!=sha(rc) or q["baselineInputSHA"]!=b["inputSHA"] or r["inputSHA"]!=b["inputSHA"] or r["requests"]!=8 or not r["fullPanel"] or r["adapterSHA"]!=b["adapter"] or r["packedAdapterSHA"]!=b["pack"] or [q[k]for k in ("first","plannedStop","previousRole","saveEvery","activity","cleanup","window","saveAllowance","conservativeFactor","estimateBlockSeconds","newZero","noIndependentInputs","noFormal")]!=[first,end,previous_role,4,1800,600,2400,120,1.1,420.5,False,True,True] or sha(old)!=q["priorReceipt"] or previous["checkpointSHA256"]!=q["priorCheckpointSHA"] or len(q["priorCheckpointSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["priorCheckpointSHA"].items()) or previous["effectiveSteps"]!=first or previous["consumedTrainingRows"]!=expected_prior or previous["actualLearningRateEachStep"]!=[2e-4]*first:raise ValueError("frozen G80 baseline then one exactly mapped new exposure")
    if first==80:
        if q["priorReceipt"]!=v["priorReceipt"] or q["priorCheckpointSHA"]!=v["priorCheckpointSHA"]:raise ValueError("original step80")
    elif previous["singleFactSpec"]!=single_fact_identity("bookfactbalance96") or previous["previousStep"]!=80 or previous["balancedExposurePlan"]!=SINGLE_FACT_BALANCE_PLAN or previous["actualExposureSourceIndices"]!=v["projectedSourceIndexOrder"][:16] or not previous["nativeRNGReadback"] or previous["restoredAdapterValuesChecked"]!=278 or previous["optimizerStateMatrices"]!=278 or previous["contrastCheckpoints"][-1]["nextBlockFits"] is not False:raise ValueError("only verified partial step84 and exact already consumed 16")
    return q,plan,data,st

def single_fact_balance_causal_identity():
    role="bookfactbalanceg96causal";q=single_fact_pin(role);old,ds,_,_=single_fact_causal_identity("bookfactg80causal");g,_=single_fact_balance_evaluation_identity("bookfactbalanceg96")
    source=STAGES[g["finalRole"]][1];cp=regular(source/"checkpoint-96",ROOT);p=STAGES["bookfactbalanceg96"][1];rc=regular(p/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());pack=regular(p/"checkpoint96-f32.gguf",ROOT)
    a=STAGES["bookfactg80causal"][1];rr=regular(a/"build-receipt.json",ROOT);ob=regular(a/"paired-causal.jsonl",ROOT);at=regular(a/"paired-attempts.jsonl",ROOT);z=json.loads(rr.read_bytes());keys=("id","arm","candidate","inputSHA","adapterSHA","targetIds");want=[(e["id"],"G80",o["source"],e["prefixSHA"],old["adapter"],o["targetIds"])for e in old["rows"]for o in e["choices"]]
    if q["rows"]!=old["rows"] or q["rowBinding"]!=old["rowBinding"] or [q[k]for k in ("activePaths","supervisedPositions","noGeneration","noTraining","noBlind","CPUOnly","activity","window","noG80Replay")]!=[8,80,True,True,True,True,1200,1800,True] or q["g80CausalSpec"]!=single_fact_identity("bookfactg80causal") or q["g80CausalReceipt"]!=sha(rr) or q["g80CausalTrace"]!=sha(ob) or q["g80CausalAttempts"]!=sha(at) or z["scopeSHA"]!=q["g80CausalSpec"] or z["causalSHA"]!=q["g80CausalTrace"] or z["attemptsSHA"]!=q["g80CausalAttempts"] or z["causalReads"]!=8 or [tuple(x[k]for k in keys)for x in map(json.loads,ob.read_text("utf8").splitlines())]!=want:raise ValueError("same actual eight G80 paths, not replay")
    if q["g96Spec"]!=single_fact_identity("bookfactbalanceg96") or q["g96Receipt"]!=sha(rc) or q["adapter"]!=g["adapter"]or q["trainingReceipt"]!=g["trainingReceipt"] or sha(regular(cp/"adapter_model.safetensors",ROOT))!=g["adapter"] or q["pack"]!=sha(pack) or pack.stat().st_size!=82_099_296 or r["packedAdapterSHA"]!=q["pack"] or r["adapterSHA"]!=q["adapter"]or not r["fullPanel"] or (r["actualAdapterTensors"],r["packedAdapterTensors"],r["peak_cuda_bytes"])!=(278,218,0):raise ValueError("exact complete actual G96 physical pack")
    return q,ds,cp,pack

def single_fact_pairgrad_identity():
    role="bookfactg80pairgrad";q=single_fact_pin(role);old,ds,cp,pack=single_fact_causal_identity("bookfactg80causal")
    toy=SINGLE_FACT_DIR/"成对偏好纯CPU合成诊断"
    if q["rows"]!=old["rows"][:2] or [e["id"]for e in q["rows"]]!=["S02","U01"] or q["rowBinding"]!=hashlib.sha256(json.dumps(q["rows"],separators=(",",":")).encode()).hexdigest() or q["sourceCausalSpec"]!=single_fact_identity("bookfactg80causal") or q["adapter"]!=old["adapter"] or q["trainingReceipt"]!=old["trainingReceipt"] or q["pack"]!=old["pack"] or q["g80Spec"]!=SINGLE_FACT_G80:raise ValueError("only one already frozen held-in near-name pair and original G80")
    if [q[k]for k in ("activePaths","supervisedPositions","referencePaths","recomputePaths","gradientPaths","baseControls","beta","chosenCEWeight","chosenTokens","CPUOnly","activity","window","noOptimizer","noModelSave","noGeneration","noTraining","noBlind","nativeReferenceOnly","ordinaryCERealNotTested")]!=[4,44,4,4,4,2,.1,.5,22,False,1800,2400,True,True,True,True,True,True,True] or q["toyResult"]!=sha(regular(toy/"verification.json",ROOT)) or q["serialResult"]!=sha(regular(toy/"sequential_vjp.json",ROOT)) or q["priorNativeFailure"]!="f6185a2b815ac03f32c85e8574bc92b7":raise ValueError("frozen four-path compatibility only")
    return q,ds,cp,pack

def single_fact_pairgraph_identity():
    role="bookfactg80pairgraph";q=single_fact_pin(role);old,ds,cp,pack=single_fact_pairgrad_identity()
    oldfolder=STAGES["bookfactg80pairgrad"][1];trace=regular(oldfolder/"paired-native-gradients.jsonl",ROOT);status=regular(oldfolder/"build-status.txt",ROOT)
    fixture=regular(SINGLE_FACT_DIR/"成对偏好纯CPU合成诊断"/"same_grad_graph_release.json",ROOT)
    add=("previousPairgradSpec","previousPairgradAttempt","previousPairgradTask","previousPairgradRelease","previousPairgradTrace","previousPairgradStatus","previousPairgradLedger","sameGradMode","graphReleaseFixture")
    if {k:v for k,v in q.items()if k not in (*add,"role","previousActualSeconds","window","activity","maximumSeconds")}!={k:v for k,v in old.items()if k not in ("role","previousActualSeconds","window","activity","maximumSeconds")} or q["role"]!=role or q["previousPairgradSpec"]!=single_fact_identity("bookfactg80pairgrad") or q["previousPairgradAttempt"]!="1787e96abe1ef17798a6f1dfa3bcdac0" or q["previousPairgradRelease"]!="481fdfc2ec90ae8183736cb551c8608e" or q["previousPairgradTrace"]!=sha(trace) or q["previousPairgradStatus"]!=sha(status) or q["graphReleaseFixture"]!=sha(fixture) or q["sameGradMode"]is not True or [q["window"],q["activity"]]!=[1800,1200] or not 1800<=old["maximumSeconds"]-q["previousActualSeconds"]<1815 or q["maximumSeconds"]>old["maximumSeconds"]:raise ValueError("only new same-gradient graph, no expanded budget or candidate")
    if [r["phase"]for r in map(json.loads,trace.read_text("utf8").splitlines())]!=["G0"]+["reference"]*4+["recompute"]*4 or b"gradient pass differs from detached current score" not in status.read_bytes():raise ValueError("prior failed native actual evidence")
    return q,ds,cp,pack

def single_fact_causal_identity(role):
    if role=="bookfactg80pairgraph":return single_fact_pairgraph_identity()
    if role=="bookfactg80pairgrad":return single_fact_pairgrad_identity()
    if role=="bookfactbalanceg96causal":return single_fact_balance_causal_identity()
    if role not in SINGLE_FACT_CAUSAL_ROLES:raise ValueError("only two exact causal roles")
    q=single_fact_pin(role);g,_=single_fact_followup_evaluation_identity("bookfactg80")
    tr=STAGES[g["finalRole"]][1];cp=regular(tr/"checkpoint-80",ROOT);prior=STAGES["bookfactg80"][1]
    pack=regular(prior/"checkpoint80-f32.gguf",ROOT);rc=regular(prior/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes())
    dataset=regular(SINGLE_FACT_DIR/"training.json",ROOT)
    rows=q["rows"];rowhash=hashlib.sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest()
    if [q[k] for k in ("g80Spec","rowBinding","activePaths","supervisedPositions","noGeneration","noTraining","noBlind","CPUOnly","activity","window")]!=[SINGLE_FACT_G80,"a889c5c0e0b363e0aa3289366aae63a96a9b81db82f6e15a3d1bdc9353b016e2",8,80,True,True,True,role=="bookfactg80causal",1200 if role=="bookfactg80causal"else 1800,1800 if role=="bookfactg80causal"else 2400] or rowhash!=q["rowBinding"] or q["trainingReceipt"]!=g["trainingReceipt"] or q["adapter"]!=g["adapter"] or sha(regular(cp/"adapter_model.safetensors",ROOT))!=g["adapter"] or sha(dataset)!=SINGLE_FACT_DATA:raise ValueError("only exact held-in paths and current G80 native")
    if sha(rc)!=q["g80Receipt"] or sha(pack)!=q["pack"] or pack.stat().st_size!=82_099_296 or r["packedAdapterSHA"]!=q["pack"] or r["adapterSHA"]!=q["adapter"] or r["scopeSHA"]!=SINGLE_FACT_G80 or not r["fullPanel"] or (r["actualAdapterTensors"],r["packedAdapterTensors"],r["peak_cuda_bytes"])!=(278,218,0):raise ValueError("existing G80 pack and worker receipt")
    if role=="bookfactg80native":
        cpu=STAGES["bookfactg80causal"][1];priorq=single_fact_pin("bookfactg80causal");rec=regular(cpu/"build-receipt.json",ROOT);ob=regular(cpu/"paired-causal.jsonl",ROOT);at=regular(cpu/"paired-attempts.jsonl",ROOT);rr=json.loads(rec.read_bytes())
        want=[(e["id"],"G80",o["source"],e["prefixSHA"],q["adapter"],o["targetIds"])for e in rows for o in e["choices"]]
        keys=("id","arm","candidate","inputSHA","adapterSHA","targetIds")
        if q["cpuSpec"]!=SINGLE_FACT_CAUSAL_PINS["bookfactg80causal"] or q["rows"]!=priorq["rows"] or q["cpuReceipt"]!=sha(rec) or q["cpuTrace"]!=sha(ob) or q["cpuAttempts"]!=sha(at) or rr["scopeSHA"]!=q["cpuSpec"] or rr["causalSHA"]!=q["cpuTrace"] or rr["attemptsSHA"]!=q["cpuAttempts"] or rr["causalReads"]!=8 or rr["peak_cuda_bytes"]!=0 or [tuple(v[k]for k in keys)for v in map(json.loads,ob.read_text("utf8").splitlines())]!=want:raise ValueError("same current CPU actual 8 paths")
    return q,dataset,cp,pack

def single_fact_course():
    q=single_fact_pin("bookfact139train");data=regular(SINGLE_FACT_DIR/"training.json",ROOT);st=regular(SINGLE_FACT_DIR/"原生课程静态核验.json",ROOT);facts=regular(SINGLE_FACT_DIR/"合成单事实清单.json",ROOT);v=json.loads(st.read_bytes());rows=json.loads(data.read_bytes())
    if sha(data)!=SINGLE_FACT_DATA or sha(st)!=SINGLE_FACT_STATIC or sha(facts)!=SINGLE_FACT_FACTS or v["trainingSHA"]!=SINGLE_FACT_DATA or v["factsSHA"]!=SINGLE_FACT_FACTS or v["counts"]!={"positive":32,"unseen":16,"review":16} or [q[k]for k in ("first","plannedStop","saveEvery","activity","cleanup","window","saveAllowance","conservativeFactor","estimateBlockSeconds","newZero","noIndependentInputs","noFormal")]!=[0,16,4,1800,600,2400,120,1.1,420.5,True,True,True]:raise ValueError("single fact and exact first epoch only")
    p0=single_fact_pin("bookfactg0");rc=regular(STAGES["bookfactg0"][1]/"build-receipt.json",ROOT);b=json.loads(rc.read_bytes())
    if q["baseSpec"]!=SINGLE_FACT_G0 or sha(rc)!=q["baseReceipt"] or b.get("scopeSHA")!=SINGLE_FACT_G0 or b.get("inputSHA")!=p0["inputSHA"] or b.get("requests")!=8 or b.get("actualAdapterTensors")!=0 or b.get("observationsSHA")!=q["baseObservations"]:raise ValueError("actual independent G0 prerequisite")
    order=v["nativeOrderIndices"];signatures=v["nativeOrder"];lens=v["rowTargetLengths"]
    if len(rows)!=64 or len(v["rows"])!=64 or len(set(signatures))!=64 or sorted(order)!=list(range(64)) or signatures!=[v["rows"][i]["signature"]for i in order] or lens!=[r["targetTokens"]for r in v["rows"]] or sum(lens)!=527 or v["accumulationDenominators"]!=[sum(lens[i]for i in order[j:j+4])for j in range(0,64,4)] or not v["nativePromptMasked"] or v["originalEOT"]!=248046 or v["matchUnknownTemplates"]!=16 or v["ordinaryRowsUnchanged"]!=16:raise ValueError("single fact independent native rows")
    plan=dict(trainingSHA=SINGLE_FACT_DATA,staticSHA=SINGLE_FACT_STATIC,nativeOrders=[signatures],dataIndexOrders=[order],rowTargetLengths=lens,accumulationDenominators=[v["accumulationDenominators"]])
    return q,plan,data,v

def single_fact_evaluation_identity(role):
    q=single_fact_pin(role);base=single_fact_pin("bookfactg0")
    if [q[k]for k in ("inputRelative","inputSHA","inputBytes","inputCount","outputCap","answerSeconds","activity","cleanup","window","CPUOnly","noTraining","oneFirstAnswer","oldOriginalHoldoutCalls","independentScoreOnly") ]!=["独立待执行输入/messages.json","65284629d8d980cfbdaad7c29bad8d78b9d5badcc8282f24865878c541ea9f04",2700,8,128,60,1200,600,1800,True,True,True,0,True]:raise ValueError("same independently frozen eight prompts")
    inp=regular(SINGLE_FACT_DIR/q["inputRelative"],ROOT)
    if inp.stat().st_size!=q["inputBytes"] or sha(inp)!=q["inputSHA"] or q["roleArm"]!=("G0"if role=="bookfactg0"else "G16"):raise ValueError("opaque input identity")
    if role=="bookfactg1":
        tr=single_fact_pin("bookfact139train");rc=regular(STAGES["bookfact139train"][1]/"build-receipt.json",ROOT);r=json.loads(rc.read_bytes());cp=regular(rc.parent/"checkpoint-16",ROOT)
        if q["baseSpec"]!=SINGLE_FACT_G0 or q["trainSpec"]!=SINGLE_FACT_TRAIN or sha(rc)!=q["trainingReceipt"] or r.get("singleFactSpec")!=SINGLE_FACT_TRAIN or r.get("courseDataset")!=SINGLE_FACT_DATA or r.get("effectiveSteps")!=16 or r.get("previousStep")!=0 or r.get("adapterTrainableTensors")!=278 or r.get("optimizerStateMatrices")!=278 or r.get("original130ZeroDelta") is not True or r.get("checkpointSHA256")!=q["sixStateSHA"] or set(q["sixStateSHA"])!={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"} or q["adapter"]!=q["sixStateSHA"]["adapter_model.safetensors"] or any(sha(regular(cp/n,ROOT))!=h for n,h in q["sixStateSHA"].items()):raise ValueError("exact complete actual sixteen-step native candidate")
    return q,inp

def contrast_first_course():
    f=regular(CONTRAST_DIR/CONTRAST_FIRST_FILE,ROOT);q=json.loads(f.read_bytes());pf=regular(CONTRAST_DIR/CONTRAST_PREP_FILE,ROOT);p=json.loads(pf.read_bytes())
    data=regular(CONTRAST_DIR/"training.json",ROOT);cert=regular(CONTRAST_DIR/"原生课程静态核验.json",ROOT);s=json.loads(cert.read_bytes())
    old=regular(CONTRAST_DIR/CONTRAST_FIRST_PRIOR_FILE,ROOT);o=json.loads(old.read_bytes());g=regular(STAGES["bookcontrastg0"][1]/"build-receipt.json",ROOT);base=json.loads(g.read_bytes())
    if sha(old)!=CONTRAST_FIRST_PRIOR or q["originalUnusedFirstSpec"]!=CONTRAST_FIRST_PRIOR or any(q[k]!=o[k]for k in set(o)-{"previousActualSeconds","maximumSeconds","G0DeveloperBaselinePending","G0DeferredBecauseOriginalResourceGuardRejected"}) or sha(g)!=q["actualG0Receipt"] or base["observationsSHA"]!=q["actualG0Observations"] or base["scopeSHA"]!=CONTRAST_G0 or base["requests"]!=8 or base["actualAdapterTensors"]!=0 or q["G0DeveloperBaselinePending"]or q["G0DeferredBecauseOriginalResourceGuardRejected"] or q["previousActualSeconds"]!=34454.634 or q["actualG0Seconds"]!=113.889:raise ValueError("only prior unused spec and actual G0 baseline/time rebind")
    if sha(f)!=CONTRAST_FIRST or sha(pf)!=CONTRAST_PREP or q["prepared"]!=CONTRAST_PREP or q["basePanel"]!=CONTRAST_G0 or q["prior139Spec"]!=SHARED139 or q["prior139Receipt"]!=SHARED139_RECEIPT or sha(regular(STAGES["bookcoursebid139"][1]/"build-receipt.json",ROOT))!=SHARED139_RECEIPT or [q[k]for k in ("maximumSeconds","activity","cleanup","window","saveAllowance","first","plannedStop","maxSteps","saveEvery","noIndependentInputs","noFormal","newZero","independentFrozenBySeparateReviewer")]!=[CONTRAST_FIRST_LIMIT,1800,600,2400,120,0,16,16,4,True,True,True,True]:raise ValueError("first contrast epoch only")
    if [p[k]for k in ("proposalOnly","executionAuthority","modelTargetPositions","adapterMatrices","params","rank","alpha","learningRate","constant","seed","dataSeed","accum","epochsMaximum","uniqueRows","eachEpochUnique","stepsPerEpoch","maximumOptimizerSteps","newZeroAdapter","loss","optimizer","noHoldoutRead")]!=[True,False,139,278,14622720,16,16,2e-4,True,42,42,4,6,64,64,16,96,True,"native ordinary equal-weight completion-only CE","AdamW FP32",True] or sha(cert)!=p["staticSHA"] or sha(data)!=p["trainingSHA"] or s["trainingSHA"]!=p["trainingSHA"] or sha(regular(CONTRAST_DIR/"合成事件事实清单.json",ROOT))!=p["factSHA"] or sha(regular(CONTRAST_DIR/"G0复习实际证据.json",ROOT))!=p["reviewProofSHA"] or sha(regular(CONTRAST_DIR/"development.json",ROOT))!=p["developmentSHA"]:raise ValueError("frozen contrast course identity")
    if len(p["dataIndexOrders"])!=6 or any(len(x)!=64 or set(x)!=set(range(64))for x in p["dataIndexOrders"]) or len(s["rows"])!=72 or len(p["nativeOrders"])!=6 or len(p["accumulationDenominators"])!=6 or [s["counts"][k]["rows"]for k in ("positive","unseen","missing_field","review")]!=[32,8,8,16] or any(v["kind"]!="review"for v in json.loads(data.read_bytes())[48:]):raise ValueError("original balanced contrast/review native rows")
    return q,p,data,s

def contrast_second_course():
    f=regular(CONTRAST_DIR/CONTRAST_SECOND_FILE,ROOT);q=json.loads(f.read_bytes());_,p,data,st=contrast_first_course()
    tr=STAGES["bookcontrast139train"][1];receipt=regular(tr/"build-receipt.json",ROOT);old=json.loads(receipt.read_bytes());cp=regular(tr/"checkpoint-16",ROOT)
    ev=STAGES["bookcontrast139eval"][1];er=regular(ev/"build-receipt.json",ROOT);e=json.loads(er.read_bytes())
    if sha(f)!=CONTRAST_SECOND or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["trainingSHA"]!=p["trainingSHA"] or sha(receipt)!=q["firstReceipt"] or old["checkpointSHA256"]!=q["firstCheckpointSHA"] or len(q["firstCheckpointSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["firstCheckpointSHA"].items()) or q["firstAdapter"]!=q["firstCheckpointSHA"]["adapter_model.safetensors"] or old["contrastFirstSpec"]!=CONTRAST_FIRST or old["courseDataset"]!=p["trainingSHA"] or old["effectiveSteps"]!=16 or old["previousStep"]!=0 or old["adapterTrainableTensors"]!=278 or old["optimizerStateMatrices"]!=278 or old["consumedTrainingRows"]!=p["nativeOrders"][0] or old["actualLearningRateEachStep"]!=[2e-4]*16 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=16:raise ValueError("exact durable first contrast epoch")
    if sha(er)!=q["firstEvalReceipt"] or q["firstEvalSpec"]!=CONTRAST_EVAL or e["scopeSHA"]!=CONTRAST_EVAL or e["adapterSHA"]!=q["firstAdapter"] or e["requests"]!=8 or sha(regular(ev/"development-observations.jsonl",ROOT))!=q["firstEvalObservations"] or [q[k]for k in ("maximumSeconds","first","plannedStop","maxSteps","saveEvery","activity","cleanup","window","noIndependentInputs","noFormal","newZero","sameCourse","resumeNative","secondExposureNotNewData","noThirdEpoch")]!=[CONTRAST_SECOND_LIMIT,16,32,32,4,1800,600,2400,True,True,False,True,True,True,True]:raise ValueError("only independent second epoch of original course")
    return q,p,data,st

def contrast_third_course():
    f=regular(CONTRAST_DIR/CONTRAST_THIRD_FILE,ROOT);q=json.loads(f.read_bytes());_,p,data,st=contrast_second_course()
    pr=regular(CONTRAST_DIR/CONTRAST_SECOND_PROOF_FILE,ROOT);a=json.loads(pr.read_bytes());ep=regular(CONTRAST_DIR/CONTRAST_EVAL2_PROOF_FILE,ROOT);b=json.loads(ep.read_bytes())
    tr=STAGES["bookcontrast139continue"][1];rc=regular(tr/"build-receipt.json",ROOT);old=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-32",ROOT)
    ec,rows,refs=contrast_eval2_identity();out=STAGES["bookcontrast32eval"][1];er=regular(out/"build-receipt.json",ROOT);ev=json.loads(er.read_bytes())
    if sha(f)!=CONTRAST_THIRD or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["trainingSHA"]!=p["trainingSHA"] or sha(pr)!=q["sourceArtifactProof"] or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or sha(ep)!=q["sourceEvaluationProof"] or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF:raise ValueError("third epoch exact prior identities")
    if sha(rc)!=q["secondReceipt"] or q["secondReceipt"]!=a["actualWorkerReceipt"] or old["checkpointSHA256"]!=q["secondCheckpointSHA"] or q["secondCheckpointSHA"]!=a["sixStateSHA"] or len(q["secondCheckpointSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["secondCheckpointSHA"].items()) or q["secondAdapter"]!=a["adapter"] or q["secondAdapter"]!=q["secondCheckpointSHA"]["adapter_model.safetensors"] or old["contrastSecondSpec"]!=CONTRAST_SECOND or old["bookTrainingSpec"]!=CONTRAST_FIRST or old["book130Spec"]!=CONTRAST_SECOND or old["effectiveSteps"]!=32 or old["previousStep"]!=16 or old["optimizerStateMatrices"]!=278 or old["adapterTrainableTensors"]!=278 or old["consumedTrainingRows"]!=p["nativeOrders"][0]+p["nativeOrders"][1] or old["actualLearningRateEachStep"]!=[2e-4]*32 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=32 or not a["exactAllNativeConsumptions"]:raise ValueError("exact independently read back second 32 checkpoint")
    if sha(er)!=q["secondEvalReceipt"] or q["secondEvalReceipt"]!=b["modelReceipt"] or q["secondEvalSpec"]!=CONTRAST_EVAL2 or ev["scopeSHA"]!=CONTRAST_EVAL2 or ev["requests"]!=8 or ev["adapterSHA"]!=q["secondAdapter"] or q["secondEvalObservations"]!=b["observations"] or sha(regular(out/"development-observations.jsonl",ROOT))!=b["observations"] or sha(regular(out/"development-attempts.jsonl",ROOT))!=b["attempts"] or not b["actualAllEight"] or b["qualityPass"] or not b["releaseCurrent"] or b["historicalPhase"]!="failed" or b["historicalReason"]!="UNAVAILABLE" or b["resourceReason"]!="GPU_ENGINE_UNOBSERVED" or [q[k]for k in ("maximumSeconds","first","plannedStop","maxSteps","saveEvery","activity","cleanup","window","noIndependentInputs","noFormal","newZero","sameCourse","resumeNative","thirdExposureNotNewData","noFourthEpoch","originalFailuresUnchanged")]!=[CONTRAST_THIRD_LIMIT,32,48,48,4,1800,600,2400,True,True,False,True,True,True,True,True]:raise ValueError("only new third epoch with retained previous failures")
    return q,p,data,st

def contrast_mid_course():
    f=regular(CONTRAST_DIR/CONTRAST_MID_FILE,ROOT);q=json.loads(f.read_bytes());_,p,data,st=contrast_third_course()
    tr=STAGES["bookcontrast139third"][1];rc=regular(tr/"build-receipt.json",ROOT);old=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-36",ROOT)
    if sha(f)!=CONTRAST_MID or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["thirdSpec"]!=CONTRAST_THIRD or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or q["trainingSHA"]!=p["trainingSHA"] or sha(rc)!=q["priorReceipt"] or old["checkpointSHA256"]!=q["priorCheckpointSHA"] or len(q["priorCheckpointSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["priorCheckpointSHA"].items()) or q["priorAdapter"]!=q["priorCheckpointSHA"]["adapter_model.safetensors"] or old["contrastThirdSpec"]!=CONTRAST_THIRD or old["effectiveSteps"]!=36 or old["previousStep"]!=32 or old["adapterTrainableTensors"]!=old["optimizerStateMatrices"] or old["adapterTrainableTensors"]!=278 or old["consumedTrainingRows"]!=p["nativeOrders"][0]+p["nativeOrders"][1]+p["nativeOrders"][2][:16] or old["contrastCheckpoints"][-1]["nextBlockFits"]is not False or old["actualLearningRateEachStep"]!=[2e-4]*36 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=36:raise ValueError("exact completed step36 cursor and prior history")
    if [q[k]for k in ("maximumSeconds","first","plannedStop","maxSteps","saveEvery","activity","cleanup","window","noIndependentInputs","noFormal","newZero","sameCourse","resumeNative","thirdExposureNotNewData","noFourthEpoch","originalFailuresUnchanged","actualRemainingRows")]!=[CONTRAST_MID_LIMIT,36,48,48,4,1800,600,2400,True,True,False,True,True,True,True,True,48]:raise ValueError("only remaining 48 rows of original third exposure")
    return q,p,data,st

def contrast_last_course():
    f=regular(CONTRAST_DIR/CONTRAST_LAST_FILE,ROOT);q=json.loads(f.read_bytes());_,p,data,st=contrast_mid_course()
    tr=STAGES["bookcontrast139mid"][1];rc=regular(tr/"build-receipt.json",ROOT);old=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-44",ROOT)
    if sha(f)!=CONTRAST_LAST or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["thirdSpec"]!=CONTRAST_THIRD or q["midSpec"]!=CONTRAST_MID or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or q["trainingSHA"]!=p["trainingSHA"] or sha(rc)!=q["priorReceipt"] or old["checkpointSHA256"]!=q["priorCheckpointSHA"] or len(q["priorCheckpointSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["priorCheckpointSHA"].items()) or q["priorAdapter"]!=q["priorCheckpointSHA"]["adapter_model.safetensors"] or old["contrastThirdSpec"]!=CONTRAST_THIRD or old["contrastMidSpec"]!=CONTRAST_MID or old["effectiveSteps"]!=44 or old["previousStep"]!=36 or old["adapterTrainableTensors"]!=old["optimizerStateMatrices"] or old["adapterTrainableTensors"]!=278 or old["consumedTrainingRows"]!=p["nativeOrders"][0]+p["nativeOrders"][1]+p["nativeOrders"][2][:48] or old["contrastCheckpoints"][-1]["nextBlockFits"]is not False or old["actualLearningRateEachStep"]!=[2e-4]*44 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=44:raise ValueError("exact completed step44 cursor and prior history")
    if [q[k]for k in ("maximumSeconds","first","plannedStop","maxSteps","saveEvery","activity","cleanup","window","noIndependentInputs","noFormal","newZero","sameCourse","resumeNative","thirdExposureNotNewData","noFourthEpoch","originalFailuresUnchanged","actualRemainingRows")]!=[CONTRAST_LAST_LIMIT,44,48,48,4,1800,600,2400,True,True,False,True,True,True,True,True,16]:raise ValueError("only remaining 16 rows of original third exposure")
    return q,p,data,st

def contrast_fourth_course():
    f=regular(CONTRAST_DIR/CONTRAST_FOURTH_FILE,ROOT);q=json.loads(f.read_bytes());_,p,data,st=contrast_last_course();_,rows,refs=contrast_eval48_identity()
    tr=STAGES["bookcontrast139last"][1];rc=regular(tr/"build-receipt.json",ROOT);old=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-48",ROOT)
    ev=STAGES["bookcontrast48eval"][1];er=regular(ev/"build-receipt.json",ROOT);e=json.loads(er.read_bytes());res=regular(CONTRAST_DIR/CONTRAST_EVAL48_RESULT_FILE,ROOT);z=json.loads(res.read_bytes())
    if sha(f)!=CONTRAST_FOURTH or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["thirdSpec"]!=CONTRAST_THIRD or q["midSpec"]!=CONTRAST_MID or q["lastSpec"]!=CONTRAST_LAST or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or q["trainingSHA"]!=p["trainingSHA"] or sha(rc)!=q["priorReceipt"] or old["checkpointSHA256"]!=q["priorCheckpointSHA"] or len(q["priorCheckpointSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["priorCheckpointSHA"].items()) or q["priorAdapter"]!=q["priorCheckpointSHA"]["adapter_model.safetensors"] or old["contrastLastSpec"]!=CONTRAST_LAST or old["effectiveSteps"]!=48 or old["previousStep"]!=44 or old["adapterTrainableTensors"]!=278 or old["optimizerStateMatrices"]!=278 or old["consumedTrainingRows"]!=[k for ep in p["nativeOrders"][:3]for k in ep] or old["actualLearningRateEachStep"]!=[2e-4]*48 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=48:raise ValueError("exact completed third epoch 48 checkpoint")
    if sha(er)!=q["prior48EvalReceipt"] or q["prior48EvalSpec"]!=CONTRAST_EVAL48 or e["scopeSHA"]!=CONTRAST_EVAL48 or e["requests"]!=8 or e["adapterSHA"]!=q["priorAdapter"] or sha(regular(ev/"development-observations.jsonl",ROOT))!=q["prior48Observations"] or sha(res)!=q["priorQualityResult"] or q["priorQualityResult"]!=CONTRAST_EVAL48_RESULT or z["qualityPass"] or z["strictScore"]["epoch48"]["joint"]!=2 or z["strictScore"]["epoch48"]["ordinary"]!=1 or [q[k]for k in ("maximumSeconds","first","plannedStop","maxSteps","saveEvery","activity","cleanup","window","noIndependentInputs","noFormal","newZero","sameCourse","resumeNative","fourthExposureNotNewData","noFifthEpoch","originalFailuresUnchanged","actualRemainingRows")]!=[CONTRAST_FOURTH_LIMIT,48,64,64,4,1800,600,2400,True,True,False,True,True,True,True,True,64]:raise ValueError("only fourth epoch and prior honest failure")
    if len(q["plannedNativeBuckets"])!=64 or sorted(set(q["plannedNativeBuckets"][:16]))!=q["firstBlockBucketCoverage"] or set(q["plannedNativeBuckets"][:16])!=set(q["plannedNativeBuckets"]):raise ValueError("frozen same native shape coverage")
    return q,p,data,st

def contrast_fifth_course():
    f=regular(CONTRAST_DIR/CONTRAST_FIFTH_FILE,ROOT);q=json.loads(f.read_bytes());_,p,data,st=contrast_fourth_course();_,rows,refs=contrast_eval64_identity()
    tr=STAGES["bookcontrast139fourth"][1];rc=regular(tr/"build-receipt.json",ROOT);old=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-64",ROOT)
    ev=STAGES["bookcontrast64eval"][1];er=regular(ev/"build-receipt.json",ROOT);e=json.loads(er.read_bytes());res=regular(CONTRAST_DIR/CONTRAST_EVAL64_RESULT_FILE,ROOT);z=json.loads(res.read_bytes())
    if sha(f)!=CONTRAST_FIFTH or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["thirdSpec"]!=CONTRAST_THIRD or q["midSpec"]!=CONTRAST_MID or q["lastSpec"]!=CONTRAST_LAST or q["fourthSpec"]!=CONTRAST_FOURTH or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or q["trainingSHA"]!=p["trainingSHA"] or sha(rc)!=q["priorReceipt"] or old["checkpointSHA256"]!=q["priorCheckpointSHA"] or len(q["priorCheckpointSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["priorCheckpointSHA"].items()) or q["priorAdapter"]!=q["priorCheckpointSHA"]["adapter_model.safetensors"] or old["contrastFourthSpec"]!=CONTRAST_FOURTH or old["effectiveSteps"]!=64 or old["previousStep"]!=48 or old["adapterTrainableTensors"]!=278 or old["optimizerStateMatrices"]!=278 or old["consumedTrainingRows"]!=[k for ep in p["nativeOrders"][:4]for k in ep] or old["actualLearningRateEachStep"]!=[2e-4]*64 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=64:raise ValueError("exact completed fourth epoch 64 checkpoint")
    if sha(er)!=q["prior64EvalReceipt"] or q["prior64EvalSpec"]!=CONTRAST_EVAL64 or e["scopeSHA"]!=CONTRAST_EVAL64 or e["requests"]!=8 or e["adapterSHA"]!=q["priorAdapter"] or sha(regular(ev/"development-observations.jsonl",ROOT))!=q["prior64Observations"] or sha(res)!=q["priorQualityResult"] or q["priorQualityResult"]!=CONTRAST_EVAL64_RESULT or z["qualityPass"] or z["strictScore"]["epoch64"]["joint"]!=1 or z["strictScore"]["epoch64"]["actor"]!=4 or z["strictScore"]["epoch64"]["ordinary"]!=2 or [q[k]for k in ("maximumSeconds","first","plannedStop","maxSteps","saveEvery","activity","cleanup","window","noIndependentInputs","noFormal","newZero","sameCourse","resumeNative","fifthExposureNotNewData","noSixthEpoch","originalFailuresUnchanged","actualRemainingRows")]!=[CONTRAST_FIFTH_LIMIT,64,80,80,4,1800,600,2400,True,True,False,True,True,True,True,True,64]:raise ValueError("only fifth epoch and prior honest failure")
    if len(q["plannedNativeBuckets"])!=64 or sorted(set(q["plannedNativeBuckets"][:16]))!=q["firstBlockBucketCoverage"] or set(q["plannedNativeBuckets"][:16])!=set(q["plannedNativeBuckets"]):raise ValueError("frozen same native shape coverage")
    return q,p,data,st

def contrast_sixth_course():
    f=regular(CONTRAST_DIR/CONTRAST_SIXTH_FILE,ROOT);q=json.loads(f.read_bytes());fifth=contrast_fifth_course();_,p,data,st=fifth;_,rows,refs,pack=contrast_eval80_tail_identity(_verified_fifth_course=fifth)
    tr=STAGES["bookcontrast139fifth"][1];rc=regular(tr/"build-receipt.json",ROOT);old=json.loads(rc.read_bytes());cp=regular(tr/"checkpoint-80",ROOT)
    ev=STAGES["bookcontrast80tail"][1];er=regular(ev/"build-receipt.json",ROOT);e=json.loads(er.read_bytes());res=regular(CONTRAST_DIR/CONTRAST_EVAL80_RESULT_FILE,ROOT);z=json.loads(res.read_bytes())
    if sha(f)!=CONTRAST_SIXTH or q["prepared"]!=CONTRAST_PREP or q["firstSpec"]!=CONTRAST_FIRST or q["secondSpec"]!=CONTRAST_SECOND or q["thirdSpec"]!=CONTRAST_THIRD or q["midSpec"]!=CONTRAST_MID or q["lastSpec"]!=CONTRAST_LAST or q["fourthSpec"]!=CONTRAST_FOURTH or q["fifthSpec"]!=CONTRAST_FIFTH or q["sourceArtifactProof"]!=CONTRAST_SECOND_PROOF or q["sourceEvaluationProof"]!=CONTRAST_EVAL2_PROOF or q["trainingSHA"]!=p["trainingSHA"] or sha(rc)!=q["priorReceipt"] or old["checkpointSHA256"]!=q["priorCheckpointSHA"] or len(q["priorCheckpointSHA"])!=6 or any(sha(regular(cp/n,ROOT))!=h for n,h in q["priorCheckpointSHA"].items()) or q["priorAdapter"]!=q["priorCheckpointSHA"]["adapter_model.safetensors"] or old["contrastFifthSpec"]!=CONTRAST_FIFTH or old["effectiveSteps"]!=80 or old["previousStep"]!=64 or old["adapterTrainableTensors"]!=278 or old["optimizerStateMatrices"]!=278 or old["consumedTrainingRows"]!=[k for ep in p["nativeOrders"][:5]for k in ep] or old["actualLearningRateEachStep"]!=[2e-4]*80 or json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=80:raise ValueError("exact completed fifth epoch 80 checkpoint")
    if sha(er)!=q["prior80TailReceipt"] or q["prior80EvalSpec"]!=CONTRAST_EVAL80 or q["prior80TailSpec"]!=CONTRAST_EVAL80_TAIL or e["scopeSHA"]!=CONTRAST_EVAL80_TAIL or e["requests"]!=3 or e["unknownAttemptNoAnswer"]!="D05" or e["adapterSHA"]!=q["priorAdapter"] or sha(regular(ev/"development-observations.jsonl",ROOT))!=q["prior80TailObservations"] or sha(res)!=q["priorQualityResult"] or q["priorQualityResult"]!=CONTRAST_EVAL80_RESULT or z["qualityPass"] or z["strictScore"]["epoch80"]["joint"]!=3 or z["strictScore"]["epoch80"]["ordinary"]!=2 or z["strictScore"]["epoch80"]["unknownUnanswered"]!=1 or not z["D05AttemptedNoAnswer"] or not z["actualSevenUniqueCompleted"] or not z["actualEightUniqueAttempted"] or (q["prior80Complete"],q["prior80Attempted"],q["prior80D05Unanswered"])!=(7,8,True) or [q[k]for k in ("maximumSeconds","first","plannedStop","maxSteps","saveEvery","activity","cleanup","window","noIndependentInputs","noFormal","newZero","sameCourse","resumeNative","sixthExposureNotNewData","noSeventhEpoch","originalFailuresUnchanged","actualRemainingRows")]!=[CONTRAST_SIXTH_LIMIT,80,96,96,4,1800,600,2400,True,True,False,True,True,True,True,True,64]:raise ValueError("only sixth and final epoch and prior honest failure")
    if len(q["plannedNativeBuckets"])!=64 or sorted(set(q["plannedNativeBuckets"][:16]))!=q["firstBlockBucketCoverage"] or set(q["plannedNativeBuckets"][:16])!=set(q["plannedNativeBuckets"]):raise ValueError("frozen same native shape coverage")
    return q,p,data,st

def contrast_competition_course(semantic=False):
    if semantic:
        baseline,plan,data,st=contrast_competition_course()
        f=regular(CONTRAST_DIR/CONTRAST_SEMANTIC_FILE,ROOT);q=json.loads(f.read_bytes());failure=regular(CONTRAST_DIR/CONTRAST_COMP_FAILURE_FILE,ROOT);z=json.loads(failure.read_bytes())
        changed={"schema","maximumSeconds","previousActualSeconds","competitionMethod","pairedRows","pairedRowCount","unchangedRows","plannedCompetitionIDs","plannedCompetitionPositions","plannedNegativeTerms"}
        added={"plannedCompetitionMass","semanticFieldCoverage","oldCompetitionSpec","oldCompetitionEval","oldCompetitionFailure","unknownU03NativeCEOnly","originalOrdinaryAndUnpairedCEUnchanged"}
        if sha(f)!=CONTRAST_SEMANTIC or set(q)!=set(baseline)|added or any(q[k]!=v for k,v in baseline.items()if k not in changed) or q["schema"]!="ML02-D4-contrast-139-80-to-88-semantic-field-competition-v1" or q["maximumSeconds"]!=CONTRAST_SEMANTIC_LIMIT or q["oldCompetitionSpec"]!=CONTRAST_COMPETITION or q["oldCompetitionEval"]!=CONTRAST_COMP_EVAL or sha(failure)!=q["oldCompetitionFailure"] or q["oldCompetitionFailure"]!=CONTRAST_COMP_FAILURE or z["qualityPass"] or not z["normalRelease"] or not z["roleVerified"] or z["actualComplete"]!=8 or z["actualAttempts"]!=8 or z["trainingSpec"]!=CONTRAST_COMPETITION or not q["unknownU03NativeCEOnly"] or not q["originalOrdinaryAndUnpairedCEUnchanged"]:raise ValueError("exact semantic experiment and old failure")
        old={r["id"]:r for r in baseline["pairedRows"]};selected=[r for r in baseline["selectedActualIDs"] if r in old and r.startswith("P")];rows=q["pairedRows"]
        if [r["id"]for r in rows]!=selected or q["plannedCompetitionIDs"]!=selected or q["pairedRowCount"]!=len(rows) or len(rows)!=6 or q["unchangedRows"]!=58:raise ValueError("same two blocks, only definite semantic targets")
        from collections import Counter
        counts=Counter()
        for r in rows:
            ref=old[r["id"]];positions=r["positions"]
            if r["signature"]!=ref["signature"] or r["targetLength"]!=ref["targetLength"] or r["mass"]!=len(ref["positions"]) or len({x["index"]for x in positions})!=len(positions) or len({x["field"]for x in positions})!=len(positions) or any(len(x["negative"])!=1 or x["positive"] in x["negative"]or x["field"]not in ("actor","orientation","side","witness","reporter")or not x["source"]or x["source"]==x["replacement"]for x in positions):raise ValueError("nonunique semantic field or changed original target/mass")
            counts.update(x["field"]for x in positions)
        if dict(counts)!=q["semanticFieldCoverage"] or dict(counts)!={"actor":6,"orientation":6,"side":6,"witness":6,"reporter":2} or sum(counts.values())!=q["plannedCompetitionPositions"] or q["plannedCompetitionPositions"]!=q["plannedNegativeTerms"] or q["plannedNegativeTerms"]!=26 or sum(r["mass"]for r in rows)!=q["plannedCompetitionMass"] or q["plannedCompetitionMass"]!=11:raise ValueError("field coverage or original positive-row total mass")
        return q,plan,data,st
    f=regular(CONTRAST_DIR/CONTRAST_COMPETITION_FILE,ROOT);q=json.loads(f.read_bytes());old,plan,data,st=contrast_sixth_course()
    proof=regular(CONTRAST_DIR/CONTRAST_PAIR_RESULT_FILE,ROOT);z=json.loads(proof.read_bytes());d=STAGES["bookcontrastpairtail"][1];rr=regular(d/"build-receipt.json",ROOT);v=json.loads(rr.read_bytes())
    if sha(f)!=CONTRAST_COMPETITION or q["baseSixthSpec"]!=CONTRAST_SIXTH or sha(proof)!=q["diagnosticProof"] or q["diagnosticProof"]!=CONTRAST_PAIR_RESULT or q["diagnosticSpec"]!=CONTRAST_PAIR_TAIL or z["scope"]!=CONTRAST_PAIR_TAIL or z["qualityPass"] or not z["roleVerified"] or not z["normalRelease"] or z["actualCompletePaths"]!=18 or z["actualAllUniqueCompleted"]!=21 or z["actualAllUniqueAttempted"]!=22 or z["ownGPUBytes"]!=0 or sha(rr)!=z["receipt"] or sha(regular(d/"paired-causal.jsonl",ROOT))!=z["causalSHA"] or sha(regular(d/"paired-attempts.jsonl",ROOT))!=z["attemptsSHA"] or v["causalReads"]!=18 or v["requests"]!=0 or v["optimizerSteps"]!=0 or v["blindCalls"]!=0:raise ValueError("immutable paired-causal diagnosis, not quality passed")
    changed={"schema","plannedStop","maxSteps","actualRemainingRows","plannedNativeBuckets","maximumSeconds","previousActualSeconds"}
    if any(old[k]!=q[k]for k in set(old)-changed) or q["schema"]!="ML02-D4-contrast-139-80-to-88-explicit-competition-v1" or q["plannedStop"]!=88 or q["maxSteps"]!=88 or q["actualRemainingRows"]!=32 or q["plannedNativeBuckets"]!=old["plannedNativeBuckets"][:32] or q["maximumSeconds"]!=CONTRAST_COMPETITION_LIMIT or q["competitionMethod"]!="native CE plus mean softplus(rejected-minus-chosen) per unique shared causal first-divergence position divided by original GA4 target denominator" or q["competitionWeight"]!=1.0 or not(q["noExtraForward"] and q["ordinaryCEUnchanged"] and q["originalCorrectTargetUnchanged"] and q["noNewData"] and q["noIndependentRead"]) or q["pairedRowCount"]!=16 or q["unchangedRows"]!=48 or q["baselineSameDoseRole"]!="bookcontrast139sixth" or q["baselineSameDoseStep"]!=88:raise ValueError("only competition loss from exact 80 checkpoint to two original 4-step blocks")
    rows=json.loads(data.read_bytes());selected=[rows[i]["id"]for i in plan["dataIndexOrders"][5][:32]];by={e["id"]:e for e in q["pairedRows"]}
    if selected!=q["selectedActualIDs"] or set(by)!={f"{j}{i:02d}"for j in ("P","U")for i in range(1,9)} or q["plannedCompetitionIDs"]!=[x for x in selected if x in by] or len(q["plannedCompetitionIDs"])!=7 or q["plannedCompetitionPositions"]!=sum(len(by[x]["positions"])for x in selected if x in by) or q["plannedCompetitionPositions"]!=12 or q["plannedNegativeTerms"]!=sum(len(p["negative"])for x in selected if x in by for p in by[x]["positions"]) or q["plannedNegativeTerms"]!=14:raise ValueError("two blocks actual minimum exact paired order")
    return q,plan,data,st

def contrast_cross_course():
    original,plan,old_data,old_static=contrast_sixth_course()
    f=regular(CONTRAST_CROSS_DIR/CONTRAST_CROSS_FILE,ROOT);q=json.loads(f.read_bytes());data=regular(CONTRAST_CROSS_DIR/"training.json",ROOT);static=regular(CONTRAST_CROSS_DIR/"原生课程静态核验.json",ROOT);facts=regular(CONTRAST_CROSS_DIR/"合成事实及一因素交叉清单.json",ROOT);st=json.loads(static.read_bytes());failure=regular(CONTRAST_DIR/CONTRAST_TEACHER2_FAILURE_FILE,ROOT);z=json.loads(failure.read_bytes())
    changed={"schema","maximumSeconds","previousActualSeconds","trainingSHA","plannedNativeBuckets","firstBlockBucketCoverage","sixthExposureNotNewData"}
    added={"priorOriginalTrainingSHA","courseStaticSHA","factsSHA","newCourse","oldHistoryRows","newCourseRows","oldHistoryEpochs","newCourseEpochs","priorTeacherFailureSHA","priorTeacherAttempt","priorTeacherTask","priorTeacherRelease","independentAudit","noTeacherCache","noPreferenceTraining","independentNotRead","actualNewFullCoverageRequired"}
    if sha(f)!=CONTRAST_CROSS or set(q)!=set(original)|added or any(q[k]!=v for k,v in original.items()if k not in changed) or q["schema"]!="ML02-D4-contrast-139-G80-independent-fact-cross-r1-80-96-v1" or q["maximumSeconds"]!=CONTRAST_CROSS_LIMIT or q["priorOriginalTrainingSHA"]!=sha(old_data) or sha(data)!=q["trainingSHA"] or sha(static)!=q["courseStaticSHA"] or sha(facts)!=q["factsSHA"] or q["factsSHA"]!=st["factsSHA"] or q["trainingSHA"]!=st["trainingSHA"] or not q["newCourse"] or q["sixthExposureNotNewData"] or (q["oldHistoryRows"],q["newCourseRows"],q["oldHistoryEpochs"],q["newCourseEpochs"])!=(320,64,5,1) or not all(q[k]for k in ("noTeacherCache","noPreferenceTraining","independentNotRead","actualNewFullCoverageRequired")):raise ValueError("one new classroom epoch; immutable G80 history")
    if sha(failure)!=q["priorTeacherFailureSHA"] or q["priorTeacherFailureSHA"]!=CONTRAST_TEACHER2_FAILURE or z["teacherQualified"] or not z["normalRelease"] or not z["noMoreTeacherGroups"] or (q["priorTeacherAttempt"],q["priorTeacherTask"],q["priorTeacherRelease"])!=(z["dispatch"],z["task"],z["release"]):raise ValueError("teacher abandoned; no cache or repeated test")
    audit=q["independentAudit"]
    if audit!={"passed":True,"threeFrozenSHAMatch":True,"unknownMatchedPositiveTemplate":12,"otherUnchanged":52,"originalDevelopmentAndIndependentNoLeakage":True,"nativeTargetPositions":973,"fourFactorEdges":4,"sourceOrientationSideCombinations":5,"totalPossibleCombinations":8,"extraIndependentDiagnosticHeldByIndependentOnly":4}:raise ValueError("independent aggregate exact review, no examination data")
    rr=st["rows"];order=st["nativeOrderIndices"];lens=[r["targetTokens"]for r in rr];buckets=[rr[i]["bucket"]for i in order];native=[rr[i]["signature"]for i in order]
    if len(rr)!=64 or len(set(native))!=64 or order!=plan["dataIndexOrders"][5] or sorted(order)!=list(range(64)) or sum(lens)!=973 or st["nativeOrder"]!=native or st["targetTotal"]!=973 or st["counts"]!={"positive":26,"unseen":12,"missing_field":10,"review":16} or st["accumulationDenominators"]!=[sum(lens[k]for k in order[i:i+4])for i in range(0,64,4)] or buckets!=st["nativeBuckets"] or buckets!=q["plannedNativeBuckets"] or sorted(set(buckets[:16]))!=q["firstBlockBucketCoverage"] or set(buckets[:16])!=set(buckets) or not st["all52OtherRowsUnchanged"] or not st["exactPositiveTemplateOverlapUnknown12"] or not st["nativePromptMasked"] or st["originalEOT"]!=248046 or not st["originalSixteenReviewRowsUnchanged"]:raise ValueError("exact new 64 rows on same native 16-step sampler and denominators")
    plan=dict(plan,trainingSHA=q["trainingSHA"],staticSHA=q["courseStaticSHA"],rowTargetLengths=lens,nativeOrders=plan["nativeOrders"][:5]+[native],accumulationDenominators=plan["accumulationDenominators"][:5]+[st["accumulationDenominators"]])
    return q,plan,data,st

def contrast_fourth_intervals(intervals,observed,planned,estimate):
    # The first block includes new graph compilation; never infer it is fast from only that block.
    # Only after a later real block and actual coverage of every remaining native shape may we use
    # after-initial timings. The previous 420.5s conservative floor and absolute deadline stay intact.
    import math
    if intervals and all(math.isfinite(x) and x>0 for x in intervals) and len(intervals)>=2 and len(observed)==16*len(intervals) and observed==planned[:len(observed)] and set(planned[len(observed):])<=set(observed[:16]) and max(intervals[1:])<=estimate:
        return intervals[1:],True
    return intervals,False

def contrast_next_checkpoint_fits(elapsed,intervals,estimate,ceiling,save,factor):
    import math
    return bool(intervals and all(math.isfinite(x) and x>0 for x in intervals) and math.isfinite(elapsed) and elapsed>=0 and elapsed+factor*max([estimate,*intervals])+save<ceiling)

def synthetic_training(model,train,out,role):
    """Frozen 64 synthetic rows and HF Trainer's own checkpoints. Never reads the independent holdout."""
    import runpy,torch
    from transformers import TrainingArguments,Trainer,TrainerCallback,default_data_collator
    from safetensors import safe_open
    from unsloth import FastLanguageModel
    policy=regular(ROOT/"reports/ML02/D4/V4-V5合成试训固定计划.json",ROOT)
    if sha(policy)!=TRAIN_POLICY:raise ValueError("technical training policy")
    z=json.loads(policy.read_bytes());cfg=json.loads(regular(ROOT/"config/ml02-d2.json",ROOT).read_bytes())["training"]
    if z["config"]!=cfg or role not in ("v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS):raise ValueError("technical configuration")
    raw=regular(ROOT/"reports/ML02/D2/续研20261223/技术预验证/training.json",ROOT)
    if sha(raw)!=z["trainingSet"]:raise ValueError("training partition identity")
    codec=runpy.run_path(str(regular(ROOT/"workers/ml02_text.py",ROOT)));tok,enc=codec["native"]()
    notebook=None
    if role in ("booktrain","booktrain2","booktrain130","booktrain130lr"):
        spec=regular(BOOK_DIR/BOOK_TRAIN_FILE,ROOT)
        if sha(spec)!=BOOK_TRAIN:raise ValueError("book training registration")
        notebook=json.loads(spec.read_bytes());raw=regular(BOOK_DIR/"training.json",ROOT)
        if sha(raw)!=notebook["trainingSHA"] or sha(regular(STAGES["bookg0"][1]/"build-receipt.json",ROOT))!=notebook["G0precheck"]:raise ValueError("training data/precheck binding")
    contrast_semantic=role=="bookcontrast139semantic"
    contrast_competition=contrast_semantic or role=="bookcontrast139competition"
    competition_spec=CONTRAST_SEMANTIC if contrast_semantic else CONTRAST_COMPETITION
    contrast_cross=role=="bookcontrast139cross"
    contrast_sixth=role=="bookcontrast139sixth" or contrast_competition or contrast_cross
    contrast_fifth=role=="bookcontrast139fifth" or contrast_sixth
    contrast_fourth=role=="bookcontrast139fourth" or contrast_fifth
    contrast_bucket_field="crossActualBuckets" if contrast_cross else "competitionActualBuckets" if contrast_competition else "sixthActualBuckets" if contrast_sixth else "fifthActualBuckets" if contrast_fifth else "fourthActualBuckets"
    contrast_last=role=="bookcontrast139last"
    contrast_mid=role=="bookcontrast139mid" or contrast_last
    contrast_third=role=="bookcontrast139third" or contrast_mid
    single_fact_resume=role in SINGLE_FACT_RESUME_ROLES;balanced=role in ("bookfactbalance96","bookfactbalance96rest")
    contrast_resume=role=="bookcontrast139continue" or contrast_third or contrast_fourth or single_fact_resume
    single_fact=role=="bookfact139train" or single_fact_resume
    contrast=role=="bookcontrast139train" or single_fact or contrast_resume
    contrast_epoch=SINGLE_FACT_RESUME_EXPECTED[role][0]//16 if single_fact_resume else 5 if contrast_sixth else 4 if contrast_fifth else 3 if contrast_fourth else 2 if contrast_third else 1 if contrast_resume else 0
    use_shared139=role=="bookcoursebid139" or contrast
    bidirectional=role in ("bookcoursebidirectional","bookcoursebid139")
    if use_shared139:new139=shared139_spec()
    if bidirectional:bid,raw,notebook=bidirectional_course()
    if contrast:
        execution,contrast_plan,raw,contrast_static=single_fact_resume_course(role) if single_fact_resume else single_fact_course() if single_fact else contrast_cross_course() if contrast_cross else contrast_competition_course(contrast_semantic) if contrast_competition else contrast_sixth_course() if contrast_sixth else contrast_fifth_course() if contrast_fifth else contrast_fourth_course() if contrast_fourth else contrast_last_course() if contrast_last else contrast_mid_course() if contrast_mid else contrast_third_course() if contrast_third else contrast_second_course() if contrast_resume else contrast_first_course()
        notebook=dict(nativeSignaturesInConsumptionOrder=contrast_plan["nativeOrders"][contrast_epoch][4*(execution["first"]%16) if single_fact_resume else 48 if contrast_last else 16 if contrast_mid else 0:])
    course_memft=role=="bookcoursememft";explicit_course=role=="bookcourseexplicit";course_two=course_memft or explicit_course;course=role=="booktraincourse" or course_two;focus=role=="bookfitfocus";memft=role=="bookfitmemft";fit=role in ("bookfit","bookfitfocus","bookfitmemft")
    if fit:
        spec=regular(BOOK_DIR/GDN_FIT_FILE,ROOT);fitpin=json.loads(spec.read_bytes());cert=regular(GDN_COURSE_DIR/"首个四册来源组刻意拟合_原生静态核验.json",ROOT);fitdata=json.loads(cert.read_bytes());raw=regular(GDN_COURSE_DIR/"training.json",ROOT)
        if sha(spec)!=GDN_FIT or sha(cert)!=GDN_FIT_STATIC or sha(cert)!=fitpin["staticFit"] or sha(raw)!=fitpin["trainingSHA"] or fitdata["trainingSHA"]!=fitpin["trainingSHA"] or fitdata["sourceCourse"]!=GDN_COURSE or fitdata["uniqueRows"]!=4 or fitdata["consumptions"]!=64 or fitdata["repetitionsEach"]!=16 or fitdata["nativeSignaturesInConsumptionOrder"]!=fitpin["nativeOrder"] or not fitpin["intentionalOverfit"] or fitpin["selectedIDs"]!=["N01","N02","N03","N04"]:raise ValueError("only frozen intentional four-row fit")
        notebook=fitdata
    if course:
        spec=regular(BOOK_DIR/GDN_COURSE_FILE,ROOT);pin=json.loads(spec.read_bytes())
        raw=regular(GDN_COURSE_DIR/"training.json",ROOT);cert=regular(GDN_COURSE_DIR/"原生课程静态核验.json",ROOT);notebook=json.loads(cert.read_bytes())
        if sha(spec)!=GDN_COURSE or sha(cert)!=pin["staticValidation"] or sha(raw)!=pin["trainingSHA"] or notebook["dataset"]!=pin["trainingSHA"] or notebook["nativeSignaturesInConsumptionOrder"]!=pin["nativeOrder"] or notebook["validNativeLabels"]!=64 or notebook["distinctNative"]!=64 or notebook["sourceFirst"]!=56 or notebook["exactOverlap"] or notebook["nearOverlap"] or not pin["structureOnly"]:raise ValueError("new natural source-first course identity")
    if explicit_course:
        f=regular(BOOK_DIR/GDN_EXPLICIT_COURSE_FILE,ROOT);ex=json.loads(f.read_bytes());var=regular(GDN_EXPLICIT_COURSE_DIR/"training.json",ROOT);prior=STAGES["bookcoursememfteval2"][1]/"build-receipt.json"
        if sha(f)!=GDN_EXPLICIT_COURSE or ex["courseSpec"]!=GDN_COURSE or ex["originalTrainingSHA"]!=sha(raw) or ex["courseStatic"]!=pin["staticValidation"] or ex["originalInputOverlapProof"]!=pin["staticValidation"] or ex["exactOverlap"] or ex["nearOverlap"] or sha(var)!=ex["trainingSHA"] or sha(var)!=ex["sourceData"] or ex["oldCourseArtifactProof"]!=GDN_COURSE_PROOF or sha(regular(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json",ROOT))!=ex["oldCourseArtifactProof"] or sha(regular(STAGES["booktraincourse"][1]/"build-receipt.json",ROOT))!=ex["oldCourseReceipt"] or ex["previousCourseMemftSpec"]!=GDN_COURSE_MEMFT or ex["previousEvalSpec"]!=GDN_COURSE_MEMFT_EVAL2 or sha(regular(prior,ROOT))!=ex["previousEvalReceipt"] or json.loads(prior.read_bytes())["observationsSHA"]!=ex["previousEvalObservations"] or ex["originalNativeInputsIdentical"]!=64 or ex["modifiedVisibleAnswers"]!=28 or ex["unmodifiedVisibleAnswers"]!=36 or ex["explicitSourceBookTargetRows"]!=28 or ex["sourceAndFactUnchanged"]!=28 or ex["controlsUnchanged"]!=8:raise ValueError("only explicit source answer intervention")
        original_rows=json.loads(raw.read_bytes());explicit_fact_rows(original_rows,json.loads(var.read_bytes()),ex["modifiedIDs"])
        raw=var
        notebook=dict(notebook,dataset=ex["trainingSHA"],nativeSignaturesInConsumptionOrder=ex["nativeOrder"])
    expanded_book=None
    expanded_hash=single_fact_identity(role) if single_fact else CONTRAST_CROSS if contrast_cross else competition_spec if contrast_competition else CONTRAST_SIXTH if contrast_sixth else CONTRAST_FIFTH if contrast_fifth else CONTRAST_FOURTH if contrast_fourth else CONTRAST_LAST if contrast_last else CONTRAST_MID if contrast_mid else CONTRAST_THIRD if contrast_third else CONTRAST_SECOND if contrast_resume else CONTRAST_FIRST if contrast else SHARED139 if use_shared139 else GDN_BID if bidirectional else GDN_EXPLICIT_COURSE if explicit_course else GDN_FIT if fit else GDN_COURSE if course else GDN_LR_TRAIN if role=="booktrain130lr" else GDN_TRAIN
    rate=2e-4 if contrast or role in ("booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139') else 5e-5
    if role in ("booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139'):
        f=regular(GDN_BID_DIR/SHARED139_FILE if use_shared139 else GDN_BID_DIR/GDN_BID_FILE if bidirectional else BOOK_DIR/(GDN_EXPLICIT_COURSE_FILE if explicit_course else GDN_FIT_FILE if fit else GDN_COURSE_FILE if course else GDN_LR_TRAIN_FILE if role=="booktrain130lr" else GDN_TRAIN_FILE),ROOT)
        if sha(f)!=expanded_hash:raise ValueError("130 training registration")
        expanded_book=json.loads(f.read_bytes())
        if not notebook or expanded_book["trainingSHA"]!=sha(raw) or expanded_book["originalBookSpec"]!=BOOK_TRAIN or expanded_book["nativeOrder"]!=notebook["nativeSignaturesInConsumptionOrder"] or expanded_book["directClosedProbe"]!=BOOK_SPEC or expanded_book["probeSpec"]!=GDN_PROBE or expanded_book["numParams"]!=sum(p.numel() for p in train.values()) or expanded_book["adapterMatrices"]!=len(train) or sha(regular(STAGES["v2probe130"][1]/"build-receipt.json",ROOT))!=expanded_book["probeReceipt"] or sha(regular(STAGES["booktrain"][1]/"build-receipt.json",ROOT))!=expanded_book["oldG1Receipt"]:raise ValueError("130 comparison identity")
    if contrast:
        expanded_book=new139
        if expanded_book["numParams"]!=sum(p.numel()for p in train.values()) or expanded_book["adapterMatrices"]!=len(train) or len(train)!=278:raise ValueError("same original 139 target map only")
    if role=="booktrain130lr":
        old=regular(BOOK_DIR/GDN_TRAIN_FILE,ROOT);reference=json.loads(old.read_bytes())
        prior130=regular(STAGES["booktrain130"][1]/"build-receipt.json",ROOT)
        closed130=regular(STAGES["bookg130"][1]/"build-receipt.json",ROOT)
        unchanged=set(reference)-{"scope","previousActualSeconds","maximumSeconds","learningRate"}
        if sha(old)!=GDN_TRAIN or expanded_book["baseline130Spec"]!=GDN_TRAIN or sha(prior130)!=expanded_book["baseline130Receipt"] or sha(closed130)!=expanded_book["baselineClosedReceipt"] or any(reference[k]!=expanded_book[k] for k in unchanged) or reference["learningRate"]!=expanded_book["baselineLearningRate"] or expanded_book["learningRate"]!=rate or expanded_book["maximumSeconds"]!=GDN_LR_TRAIN_LIMIT:raise ValueError("only LR intervention")
    if course:
        previous=regular(BOOK_DIR/GDN_LR_TRAIN_FILE,ROOT);b=json.loads(previous.read_bytes());trained=regular(STAGES["booktrain130lr"][1]/"build-receipt.json",ROOT);readout=regular(STAGES["booklrseen2"][1]/"build-receipt.json",ROOT)
        keys=("accum","adapterMatrices","alpha","directClosedProbe","numParams","oldG1Receipt","optimizer","originalBookSpec","plainCompletionOnly","probeReceipt","probeSpec","rank","seed","sourceTable","steps","zeroDelta","learningRate")
        if sha(previous)!=GDN_LR_TRAIN or pin["baselinePriorCourseSpec"]!=GDN_LR_TRAIN or sha(trained)!=pin["baselinePriorCourseReceipt"] or sha(readout)!=pin["priorDiagnosticReceipt"] or any(pin[k]!=b[k]for k in keys) or pin["learningRate"]!=rate or pin["maximumSeconds"]!=GDN_COURSE_LIMIT:raise ValueError("only course structure differs")
    if fit:
        previous=regular(BOOK_DIR/GDN_LR_TRAIN_FILE,ROOT);b=json.loads(previous.read_bytes());keys=("accum","adapterMatrices","alpha","numParams","optimizer","rank","seed","sourceTable","steps","zeroDelta","learningRate","plainCompletionOnly")
        actual=regular(STAGES["booknativeprob2"][1]/"build-receipt.json",ROOT)
        if sha(previous)!=GDN_LR_TRAIN or any(fitpin[k]!=b[k]for k in keys) or fitpin["learningRate"]!=rate or fitpin["maximumSeconds"]!=GDN_FIT_LIMIT or sha(actual)!=fitpin["priorNativeReceipt"] or fitpin["sourceCourse"]!=GDN_COURSE or fitpin["uniqueRows"]!=4 or fitpin["consumptions"]!=64 or fitpin["repetitionsEach"]!=16:raise ValueError("fixed fit exposure, not new corpus")
    book_second=None
    if role=="booktrain2":
        f=regular(BOOK_DIR/BOOK_SECOND_FILE,ROOT)
        if sha(f)!=BOOK_SECOND or sha(regular(BOOK_DIR/BOOK_SECOND_EVAL_FILE,ROOT))!=BOOK_SECOND_EVAL:raise ValueError("second notebook epoch/evaluation registration")
        book_second=json.loads(f.read_bytes())
        if book_second["oldSpec"]!=BOOK_TRAIN or book_second["trainingSHA"]!=sha(raw) or book_second["evalFreeze"]!=BOOK_SECOND_EVAL:raise ValueError("same training identity")
    reform=None;rows=json.loads(raw.read_bytes())
    if balanced:rows=[rows[i]for i in single_fact_balance_plan()[0]["slotProjection"]]
    if fit:
        rows=[rows[i]for i in fitpin["selectedIndices"]]
        if [r["id"]for r in rows]!=fitpin["selectedIDs"] or any(r["expected"]!=s["expected"] or r["id"]!=s["id"] or r["kind"]!="source_only"for r,s in zip(rows,fitdata["rows"])):raise ValueError("frozen first existing four rows")
    if role in ("v5reform","v5reformresume","v5aligned",*MICRO_SPECS):
        candidate=regular(ROOT/"reports/ML02/D4/同64样本等算力监督单变量_冻结规格.json",ROOT)
        if sha(candidate)!="ce4db9c0a4be05dd9c737d830f82c83fe33187155d8551ce0674f0ac45f6476e":raise ValueError("frozen supervision delta")
        reform=json.loads(candidate.read_bytes());prior16=regular(STAGES["v5"][1]/"build-receipt.json",ROOT)
        if sha(prior16)!=reform["referenceCompleted16Receipt"] or sha(raw)!=reform["originalTrainingFileSHA256"]:raise ValueError("matched original 16-step baseline")
    micro=None;alignment=None
    if role in ("v5aligned",*MICRO_SPECS):
        f=regular(ROOT/"reports/ML02/D4/对齐同一任务说明_仅两项技术验证冻结.json",ROOT)
        if sha(f)!=ALIGN_RULE:raise ValueError("alignment pre-registration")
        alignment=json.loads(f.read_bytes())
    bare=role in ("v5microbare","v5microfocus")
    if role in MICRO_SPECS:
        spec=regular(ROOT/"reports/ML02/D4"/MICRO_SPECS[role][1],ROOT)
        if sha(spec)!=MICRO_SPECS[role][0]:raise ValueError("four-cell binding")
        micro=json.loads(spec.read_bytes())
        if micro["sourceTrainingSHA"]!=sha(raw):raise ValueError("four-cell source")
        if bare:
            prev=json.loads(regular(STAGES["v5micro"][1]/"build-receipt.json",ROOT).read_bytes())
            oldidx={e["correspondingNineSignature"]:i for i,e in enumerate(micro["rows"])}
            if len(prev["consumedTrainingRows"])!=32 or [oldidx[x]for x in prev["consumedTrainingRows"]]!=micro["referenceOrder"]:raise ValueError("previous four-cell training sequence")
        rows=[dict(**rows[e["sourceRow"]],microCell=e) for e in micro["rows"]]
    def example(r):
        messages=r["messages"];target=reform["outputs"][r["condition"]] if reform else r["expected"]
        if bare:target=r["expected"]
        if alignment:
            mk=hashlib.sha256(json.dumps(messages,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
            label=r["microCell"]["choiceOrder"] if micro else alignment["balancedLabelsByUserMessagesHash"][mk]
            messages=[dict(role="system",content=alignment["sharedSystem"].format(first=label[0],second=label[1]))]+messages
        feat=codec["train_features"](tok,enc,messages+[dict(role="assistant",content=target)],cfg["sequence"])
        if alignment:
            prefix=codec["inference_ids"](tok,enc,messages,448);j=next(i for i,k in enumerate(feat["labels"]) if k!=-100)
            if prefix!=feat["input_ids"][:j] or len([k for k in feat["labels"] if k!=-100])!=(3 if bare else 9) or feat["labels"][j:j+(3 if bare else 9)][-1]!=248046:raise ValueError("training/eval native prefix or terminal supervision")
        if notebook:
            prefix=codec["inference_ids"](tok,enc,messages,448);active=[i for i,k in enumerate(feat["labels"]) if k!=-100]
            if not active or prefix!=feat["input_ids"][:active[0]] or active!=list(range(active[0],active[-1]+1)) or feat["labels"][active[-1]]!=248046 or any(feat["input_ids"][i]!=feat["labels"][i] for i in active):raise ValueError("notebook native prompt/answer separation")
        return feat
    ds=[example(r) for r in rows]
    if explicit_course:
        base_ds=[example(r)for r in original_rows]
        for original,changed,old,new in zip(original_rows,rows,base_ds,ds):
            ix=[i for i,k in enumerate(old["labels"])if k!=-100];jx=[i for i,k in enumerate(new["labels"])if k!=-100]
            if not ix or not jx or old["input_ids"][:ix[0]]!=new["input_ids"][:jx[0]] or ((original==changed)!=(old==new)) or new["labels"][jx[-1]]!=248046:raise ValueError("exact old native prefix and unchanged rows")
            if original!=changed:
                body=tok.decode([new["labels"][i]for i in jx[:-1]],skip_special_tokens=False,clean_up_tokenization_spaces=False)
                if body!=changed["expected"] or changed["book"]not in body:raise ValueError("actual explicit fact completion")

    def sig(ids,labels):return hashlib.sha256(json.dumps([ids,labels],separators=(",",":")).encode()).hexdigest()
    signatures={sig(row["input_ids"],row["labels"]) for row in ds}
    nrows=4 if (micro or fit) else 64
    if len(ds)!=nrows or len(signatures)!=(56 if balanced else nrows):raise ValueError("missing or duplicate training row")
    if fit and [sig(f["input_ids"],f["labels"])for f in ds]!=[r["signature"]for r in fitdata["rows"]]:raise ValueError("exact four native labels")
    focus_weights={}
    if focus:
        p=regular(BOOK_DIR/GDN_FIT_FOCUS_FILE,ROOT);fp=json.loads(p.read_bytes());tab=regular(BOOK_DIR/"独立方共享规则.json",ROOT)
        known=json.loads(tab.read_bytes())["fixedSharedKnowledge"];groups=list(dict.fromkeys(known[r["book"]]for r in rows));group=[groups.index(known[r["book"]])for r in rows];targets=[[v for v in feat["labels"]if v!=-100]for feat in ds]
        spec=first_source_difference_weights(targets,group)
        if sha(p)!=GDN_FIT_FOCUS or fp["fitSpec"]!=GDN_FIT or fp["fitStatic"]!=GDN_FIT_STATIC or fp["sourceData"]!=sha(raw) or fp["sharedMapSHA"]!=sha(tab) or fp["rowOrder"]!=fitpin["nativeOrder"] or fp["totalTargetsPerAccumulation"]!=sum(map(len,targets)) or fp["totalTargetsPerAccumulation"]!=40 or fp["nativeSpec"]!=GDN_FIT_NATIVE or fp["cpuSpec"]!=GDN_FIT_CPU or sha(regular(STAGES["bookfit"][1]/"build-receipt.json",ROOT))!=fp["trainReceipt"] or sha(regular(STAGES["bookfitnative"][1]/"build-receipt.json",ROOT))!=fp["nativeReceipt"] or sha(regular(STAGES["bookfitcpuprob"][1]/"build-receipt.json",ROOT))!=fp["cpuReceipt"] or len(groups)!=3:raise ValueError("only fixed source distinction loss")
        for r,f,g,t,(indices,weights),p0 in zip(rows,ds,group,targets,spec,fp["rows"]):
            k=sig(f["input_ids"],f["labels"])
            if p0!=dict(id=r["id"],signature=k,sourceGroup=g,targetLength=len(t),keyIndices=indices,rawWeights=list(weights)) or not indices or len(t)-1 in indices or sum(weights[j]for j in indices)*2!=sum(weights):raise ValueError("registered source positions mismatch")
            focus_weights[k]=weights
        if len(focus_weights)!=4:raise ValueError("missing distinct actual weights")
    if memft:
        p=regular(BOOK_DIR/GDN_FIT_MEMFT_FILE,ROOT);mp=json.loads(p.read_bytes());ev=STAGES["bookfitfocuseval3"][1]
        target_lengths=[sum(v!=-100 for v in f["labels"])for f in ds]
        if sha(p)!=GDN_FIT_MEMFT or mp["fitSpec"]!=GDN_FIT or mp["fitStatic"]!=GDN_FIT_STATIC or mp["sourceData"]!=sha(raw) or mp["rowOrder"]!=fitpin["nativeOrder"] or mp["totalTargetsPerAccumulation"]!=sum(target_lengths) or sum(target_lengths)!=40 or mp["focusSpec"]!=GDN_FIT_FOCUS or mp["focusEvalSpec"]!=GDN_FIT_FOCUS_EVAL3 or sha(regular(STAGES["bookfit"][1]/"build-receipt.json",ROOT))!=mp["fitReceipt"] or sha(regular(STAGES["bookfitfocus"][1]/"build-receipt.json",ROOT))!=mp["focusReceipt"] or sha(regular(ev/"build-receipt.json",ROOT))!=mp["focusEvalReceipt"] or sha(regular(ev/"public-observations.jsonl",ROOT))!=mp["focusEvalObservations"]:raise ValueError("only fixed MemFT-OT diagnosis")
        if mp["rows"]!=[dict(id=r["id"],signature=sig(f["input_ids"],f["labels"]),targetLength=n)for r,f,n in zip(rows,ds,target_lengths)] or mp["method"]!="only_threshold" or mp["threshold"]!=.5 or mp["positionWeight"] is not False or mp["maskDetached"] is not True or mp["zeroDelta"] is not True or mp["noExtraForward"] is not True:raise ValueError("MemFT-OT registered consumer mismatch")
    if course_memft:
        p=regular(BOOK_DIR/GDN_COURSE_MEMFT_FILE,ROOT);cm=json.loads(p.read_bytes());prev=STAGES["bookfitpublic"][1];before_course=STAGES["booktraincourse"][1]/"build-receipt.json"
        if sha(p)!=GDN_COURSE_MEMFT or cm["courseSpec"]!=GDN_COURSE or cm["courseStatic"]!=pin["staticValidation"] or cm["sourceData"]!=sha(raw) or cm["kindCounts"]!=pin["kindCounts"] or cm["sourceCounts"]!=pin["sourceCounts"] or sha(regular(before_course,ROOT))!=cm["originalCourseReceipt"] or sha(regular(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json",ROOT))!=cm["originalCourseArtifactProof"] or cm["originalCourseArtifactProof"]!=GDN_COURSE_PROOF or cm["previousMemFTSpec"]!=GDN_FIT_MEMFT or cm["previousPublicSpec"]!=GDN_FIT_PUBLIC or sha(regular(prev/"build-receipt.json",ROOT))!=cm["previousPublicReceipt"] or sha(regular(prev/"public-observations.jsonl",ROOT))!=cm["previousPublicObservations"]:raise ValueError("full course only frozen comparison")
        cm_order=[k for epoch in cm["nativeOrders"]for k in epoch];cm_lengths=[sum(v!=-100 for v in f["labels"])for f in ds]
        if cm["plannedSteps"]!=32 or cm["minimumDurableSteps"]!=16 or cm["allowStep16Stop"] is not True or cm["plannedConsumptions"]!=128 or cm["plannedEpochs"]!=2 or cm["method"]!="only_threshold" or cm["threshold"]!=.5 or cm["maskDetached"]is not True or cm["positionWeight"]is not False or cm["noExtraForward"]is not True or cm["rowTargetLengths"]!=cm_lengths or cm["nativeOrders"][0]!=pin["nativeOrder"] or cm["dataIndexOrders"][0]!=pin["dataIndexOrder"] or any(len(x)!=64 or set(x)!=set(range(64))for x in cm["dataIndexOrders"]) or len(cm_order)!=128 or any(set(ep)!=signatures or len(ep)!=64 for ep in cm["nativeOrders"]) or cm["nativeOrders"]!=[[sig(ds[i]["input_ids"],ds[i]["labels"])for i in ep]for ep in cm["dataIndexOrders"]] or cm["accumulationDenominators"]!=[sum(cm_lengths[j]for j in [i for ep in cm["dataIndexOrders"]for i in ep][k:k+4])for k in range(0,128,4)]:raise ValueError("native full course order and denominator")
        if cm["estimatedFullSeconds"]>=cm["workerActivityPlanningCeil"] or cm["workerActivityPlanningCeil"]>=1800 or cm["saveAndReadbackAllowance"]!=120:raise ValueError("full course planned activity")
    if explicit_course:
        cm=ex;cm_order=[k for ep in cm["nativeOrders"]for k in ep];cm_lengths=[sum(v!=-100 for v in f["labels"])for f in ds]
        if cm["method"]!="native ordinary equal-weight completion-only CE" or cm["noCPT"]is not True or cm["noExtraForward"]is not True or cm["plannedSteps"]!=32 or cm["minimumDurableSteps"]!=16 or cm["allowStep16Stop"]is not True or cm["plannedEpochs"]!=2 or cm["plannedConsumptions"]!=128 or cm["uniqueRows"]!=64 or cm["rowTargetLengths"]!=cm_lengths or cm["dataIndexOrders"][0]!=pin["dataIndexOrder"] or any(len(x)!=64 or set(x)!=set(range(64))for x in cm["dataIndexOrders"]) or len(cm_order)!=128 or any(len(e)!=64 or set(e)!=signatures for e in cm["nativeOrders"]) or cm["nativeOrders"]!=[[sig(ds[i]["input_ids"],ds[i]["labels"])for i in e]for e in cm["dataIndexOrders"]] or cm["accumulationDenominators"]!=[sum(cm_lengths[j]for j in [i for e in cm["dataIndexOrders"]for i in e][k:k+4])for k in range(0,128,4)] or cm["estimatedFullSeconds"]>=cm["workerActivityPlanningCeil"] or cm["workerActivityPlanningCeil"]>=1800 or cm["saveAndReadbackAllowance"]!=120:raise ValueError("explicit native order, counts or planned time")
    if bidirectional:
        cm=bid;cm_lengths=[sum(v!=-100 for v in f["labels"])for f in ds];cm_order=cm["nativeOrder"];order=cm["dataIndexOrder"]
        if cm_lengths!=cm["rowTargetLengths"] or len(order)!=64 or set(order)!=set(range(64)) or cm_order!=[sig(ds[i]["input_ids"],ds[i]["labels"])for i in order] or set(cm_order)!=signatures or cm["accumulationDenominators"]!=[sum(cm_lengths[j]for j in order[i:i+4])for i in range(0,64,4)]:raise ValueError("bidirectional native order and denominator")
    if contrast:
        cm_lengths=[sum(v!=-100 for v in f["labels"])for f in ds];cm_order=contrast_plan["nativeOrders"][contrast_epoch]
        cm=dict(accumulationDenominators=contrast_plan["accumulationDenominators"][contrast_epoch])
        if len(ds)!=64 or cm_lengths!=contrast_plan["rowTargetLengths"] or cm_order!=[sig(ds[i]["input_ids"],ds[i]["labels"])for i in contrast_plan["dataIndexOrders"][contrast_epoch]] or set(cm_order)!=signatures or cm["accumulationDenominators"]!=[sum(cm_lengths[j]for j in contrast_plan["dataIndexOrders"][contrast_epoch][i:i+4])for i in range(0,64,4)] or [sig(f["input_ids"],f["labels"])for f in ds]!=[r["signature"]for r in contrast_static["rows"][:64]]:raise ValueError("contrast frozen actual consumer and order")
        if single_fact_resume:
            offset=execution["first"]%16;cm_order=cm_order[4*offset:];cm["accumulationDenominators"]=cm["accumulationDenominators"][offset:]
        if contrast_mid:cm_order=cm_order[48 if contrast_last else 16:];cm["accumulationDenominators"]=cm["accumulationDenominators"][12 if contrast_last else 4:]
    competition_by_sig={}
    if contrast_competition:
        by={r["id"]:(i,r)for i,r in enumerate(rows)}
        for e in execution["pairedRows"]:
            i,r=by[e["id"]];feature=ds[i];key=sig(feature["input_ids"],feature["labels"]);target=[x for x in feature["labels"]if x!=-100]
            if key!=e["signature"] or len(target)!=e["targetLength"] or target[-1]!=248046 or key in competition_by_sig or not e["positions"]:raise ValueError("actual original paired target identity")
            for x in e["positions"]:
                k=x["index"];neg=x["negative"]
                if not 0<=k<len(target)-1 or target[k]!=x["positive"] or sorted(set(neg))!=neg or target[k]in neg or 248046 in neg or [o["token"]for o in x["sources"]]!=neg:raise ValueError("frozen candidate first divergence or duplicates")
                if contrast_semantic:
                    a=r["expected"]
                    if a.count(x["source"])!=1:raise ValueError("ambiguous semantic replacement")
                    rejected=a.replace(x["source"],x["replacement"],1);counter=codec["final_only"](tok,enc,r["messages"]+[{"role":"assistant","content":rejected}]);neg_target=[t for t in counter["labels"]if t!=-100]
                    if counter["input_ids"][:counter["first"]]!=feature["input_ids"][:next(j for j,v in enumerate(feature["labels"])if v!=-100)] or neg_target[:k]!=target[:k] or len(neg_target)<=k or neg_target[k]!=neg[0] or neg_target[-1]!=248046:raise ValueError("same prompt and true causal prefix with exactly one frozen relation replaced")
            competition_by_sig[key]=e
        counts=(len(competition_by_sig),sum(len(x["positions"])for x in competition_by_sig.values()),sum(len(p["negative"])for e in competition_by_sig.values()for p in e["positions"]))
        if counts!=((6,26,26)if contrast_semantic else (16,22,26)):raise ValueError("exact original matched only")
    if reform and not alignment and (signatures!=set(reform["newSignaturesInActualHistorical16StepOrder"]) or
                   [reform["oldNativeRowSigByNewNativeRowSig"][k] for k in reform["newSignaturesInActualHistorical16StepOrder"]]!=json.loads(prior16.read_bytes())["consumedTrainingRows"]):
        raise ValueError("actual training signatures or prior order changed")
    if micro and signatures!={e["signature"] for e in micro["rows"]}:raise ValueError("four-cell complete inputs")
    if alignment and not micro and (signatures!=set(alignment["order"]) or len(alignment["order"])!=64):raise ValueError("changed aligned training schedule")
    FastLanguageModel.for_training(model)
    for p in train.values():
        if p.dtype!=torch.float32:p.data=p.detach().to(dtype=torch.float32)
    if {id(p) for p in model.parameters() if p.requires_grad}!={id(p) for p in train.values()} or not all(p.dtype==torch.float32 for p in train.values()):raise ValueError("FP32 adapter optimizer only")
    prior=[];resume=None;prestep=0;finish=4 if role=="v4" else (8 if micro else 32 if role in ("v5second","booktrain2","bookcoursememft","bookcourseexplicit") else 16)
    if single_fact_resume:
        prestep=execution["first"];finish=execution["plannedStop"];source=STAGES[execution["previousRole"]][1];old=json.loads(regular(source/"build-receipt.json",ROOT).read_bytes());resume=regular(source/("checkpoint-"+str(prestep)),ROOT);prior=old["consumedTrainingRows"]
        if prior!=[x for e in contrast_plan["nativeOrders"]for x in e][:prestep*4] or execution["priorCheckpointSHA"]!=old["checkpointSHA256"]:raise ValueError("exact fixed single fact native resumed cursor")
    elif contrast_resume:
        prestep=80 if contrast_sixth else 64 if contrast_fifth else 48 if contrast_fourth else 44 if contrast_last else 36 if contrast_mid else 32 if contrast_third else 16;finish=execution["plannedStop"]
        source=STAGES["bookcontrast139fifth" if contrast_sixth else "bookcontrast139fourth" if contrast_fifth else "bookcontrast139last" if contrast_fourth else "bookcontrast139mid" if contrast_last else "bookcontrast139third" if contrast_mid else "bookcontrast139continue" if contrast_third else "bookcontrast139train"][1];old=json.loads(regular(source/"build-receipt.json",ROOT).read_bytes());resume=regular(source/("checkpoint-"+str(prestep)),ROOT);prior=old["consumedTrainingRows"]
        if prior!=([k for ep in contrast_plan["nativeOrders"][:contrast_epoch]for k in ep]+(contrast_plan["nativeOrders"][contrast_epoch][:48 if contrast_last else 16] if contrast_mid else [])) or len(prior)!=4*prestep or any(len(set(prior[i:i+64]))!=len(prior[i:i+64]) or not set(prior[i:i+64])<=(set(contrast_plan["nativeOrders"][0])if contrast_cross else signatures) for i in range(0,len(prior),64)) or execution["priorCheckpointSHA" if contrast_mid or contrast_fourth else "secondCheckpointSHA" if contrast_third else "firstCheckpointSHA"]!=old["checkpointSHA256"]:raise ValueError("exact resumed contrast cursor")
    elif role=="v5":
        d=STAGES["v4"][1];old=json.loads(regular(d/"build-receipt.json",ROOT).read_bytes())
        resume=regular(d/"checkpoint-4",ROOT);prior=old["consumedTrainingRows"];prestep=4
        if len(prior)!=16 or old["effectiveSteps"]!=4 or not old["firstUpdateChangedB"] or any(sha(regular(resume/n,ROOT))!=h for n,h in old["checkpointSHA256"].items()):raise ValueError("resume files or training cursor changed")
    elif role=="v5second":
        pin=regular(ROOT/"reports/ML02/D4/同配方第17至32步单次授权与对照.json",ROOT)
        if sha(pin)!=SECOND:raise ValueError("second-epoch approval identity")
        permit=json.loads(pin.read_bytes());d=STAGES["v5"][1];f=regular(d/"build-receipt.json",ROOT)
        if sha(f)!=permit["priorStep16Receipt"]:raise ValueError("wrong predecessor")
        old=json.loads(f.read_bytes());resume=regular(d/"checkpoint-16",ROOT);prior=old["consumedTrainingRows"];prestep=16
        if len(prior)!=64 or set(prior)!=signatures or old["effectiveSteps"]!=16 or old["checkpointSHA256"]["adapter_model.safetensors"]!=permit["priorAdapter"] or any(sha(regular(resume/n,ROOT))!=h for n,h in old["checkpointSHA256"].items()):raise ValueError("wrong step16 identity or cursor")
    elif role=="booktrain2":
        d=STAGES["booktrain"][1];f=regular(d/"build-receipt.json",ROOT)
        old=json.loads(f.read_bytes());resume=regular(d/"checkpoint-16",ROOT);prior=old["consumedTrainingRows"];prestep=16
        if sha(f)!=book_second["oldReceipt"] or old["checkpointSHA256"]!=book_second["oldCheckpoint"] or old["bookTrainingSpec"]!=BOOK_TRAIN or old["effectiveSteps"]!=16 or prior!=book_second["priorOrd"] or set(prior)!=signatures or set(book_second["secondNativeOrd"])!=signatures or len(book_second["secondNativeOrd"])!=64 or len(prior)!=64 or book_second["secondNativeOrd"]==prior or any(sha(regular(resume/n,ROOT))!=h for n,h in old["checkpointSHA256"].items()):raise ValueError("wrong frozen notebook step16/cursor")
    elif role=="v5reformresume":
        pref=regular(ROOT/"reports/ML02/D4/关系加代号第12步中断与原生恢复绑定.json",ROOT)
        if sha(pref)!=REFORM_RESUME:raise ValueError("recovery binding mismatch")
        gap=json.loads(pref.read_bytes());prestep=12;d=STAGES["v5reform"][1];resume=regular(d/"checkpoint-12",ROOT)
        if (d/"checkpoint-16").exists() or (d/"build-receipt.json").exists() or not reform or gap["matchedProtocol"]!=EXPLORATORY or gap["durableGlobalStep"]!=prestep or any(sha(regular(resume/n,ROOT))!=h for n,h in gap["checkpointSHA256"].items()):raise ValueError("unexpected predecessor")
        oldstate=json.loads((resume/"trainer_state.json").read_bytes())
        if oldstate["global_step"]!=prestep or [j["step"] for j in oldstate["log_history"] if "loss" in j]!=list(range(1,13)):raise ValueError("missing durable native steps")
        # Before the unclean stop the frozen consumer checked the actual row hash before every original loss.
        prior=reform["newSignaturesInActualHistorical16StepOrder"][:prestep*4]
    elif any(bool(torch.count_nonzero(p).item()) for n,p in train.items() if ".lora_B." in n):raise ValueError("adapter not initialized to zero delta")
    used=[];facts={};losses=[];updates=[];save_times=[]
    def snapshot_ab():return {n:p.detach().cpu().clone() for n,p in train.items()}
    before={}; expected_ids={id(p) for p in train.values()}
    shared_names=set()
    if use_shared139:
        relative={r["target"].split("layers.",1)[1].removesuffix(".weight")for r in new139["rows"]}
        shared_names={n for n in train if any(n.endswith("layers."+z+".lora_"+side+".default.weight")for z in relative for side in ("A","B"))}
        if len(shared_names)!=18 or len(train)!=278 or sum(train[n].numel()for n in shared_names)!=368640:raise ValueError("only nine extra trainable modules")
    shared_grad_seen=set();shared_initial={}

    class Watch(TrainerCallback):
        def on_train_begin(self,args,state,control,optimizer=None,lr_scheduler=None,**kw):
            if state.global_step!=prestep or optimizer is None or {id(p) for g in optimizer.param_groups for p in g["params"]}!=expected_ids:raise ValueError("optimizer includes non-adapter or wrong cursor")
            if prestep and (not optimizer.state or lr_scheduler is None or lr_scheduler.last_epoch!=prestep):raise ValueError("optimizer/scheduler not restored")
            if prestep:
                prior_opt={int(v["step"].item()) if hasattr(v["step"],"item") else int(v["step"]) for v in optimizer.state.values() if "step" in v}
                if prior_opt!={prestep}:raise ValueError("optimizer counters not resumed")
                facts["restoredOptimizerAndSchedulerAt"]=prestep
                if contrast_resume:
                    # Native Trainer has loaded the actual prior state; read each exact saved moment in-place/mmap.
                    # The full base is never duplicated, and no optimizer step is taken for this check.
                    saved=torch.load(resume/"optimizer.pt",weights_only=True,map_location="cpu",mmap=True);live=optimizer.state_dict()
                    if len(saved["state"])!=278 or set(saved["state"])!=set(live["state"]) or saved["param_groups"]!=live["param_groups"]:raise ValueError("restored contrast Adam parameter map")
                    for k,v in saved["state"].items():
                        w=live["state"][k]
                        if set(v)!=set(w) or set(v)!={"step","exp_avg","exp_avg_sq"} or any(not torch.is_tensor(w[n]) or w[n].dtype!=v[n].dtype or not torch.equal(w[n].detach().cpu(),v[n])for n in v):raise ValueError("restored contrast actual Adam moments")
                    sched=torch.load(resume/"scheduler.pt",weights_only=True,map_location="cpu")
                    if sched!=lr_scheduler.state_dict() or any(g["lr"]!=rate for g in optimizer.param_groups):raise ValueError("restored contrast scheduler values")
                    facts.update(contrastResumeOptimizerReadback=278,contrastResumeSchedulerReadback=True)
                    del live,saved,sched
                print("ML02 original Trainer restored Adam and scheduler at step",prestep,flush=True)
            if (role in ("booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139') or contrast and not prestep) and (optimizer.state or lr_scheduler is None or lr_scheduler.last_epoch!=0 or args.learning_rate!=rate or any(g["lr"]!=rate for g in optimizer.param_groups)):raise ValueError("LR intervention not a new constant-rate optimizer")
            if contrast_mid or contrast_fourth:save_times.append(time.monotonic())
            before.update(snapshot_ab())
            if use_shared139:shared_initial.update({n:before[n].clone()for n in shared_names})
        def on_pre_optimizer_step(self,args,state,control,optimizer=None,**kw):
            if any(p.grad is not None for p in model.parameters() if id(p) not in expected_ids):raise ValueError("gradient off whitelist")
            if (contrast or role in ("booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139') ) and any(g["lr"]!=rate for g in optimizer.param_groups):raise ValueError("actual optimizer rate changed")
            if len(used)!=(state.global_step+1-prestep)*4:raise ValueError("training cursor or accumulation")
            gs=[p.grad for p in train.values() if p.grad is not None]
            if not gs or not all(bool(torch.isfinite(g).all()) for g in gs):raise ValueError("invalid adapter gradient")
            if use_shared139:
                shared_grad_seen.update(n for n in shared_names if train[n].grad is not None and torch.count_nonzero(train[n].grad).item()>0)
            if expanded_book and state.global_step==(prestep if contrast_resume else 0):
                family={k:0 for k in ("self_attn","in_proj_qkv","in_proj_z","out_proj")+(("shared_expert",)if use_shared139 else ())}
                for n,p in train.items():
                    if ".lora_B." not in n:continue
                    category=next(k for k in family if "."+k+"." in n)
                    if p.grad is not None and torch.count_nonzero(p.grad).item()>0:family[category]+=1
                if not all(family.values()):raise ValueError("missing actual 130 role gradient family")
                facts["firstActualBGradientByFamily"]=family
        def on_step_end(self,args,state,control,**kw):
            if state.global_step==prestep+1:
                changed=[n for n,p in train.items() if not torch.equal(p.detach().cpu(),before[n])]
                if not any(".lora_B." in n for n in changed):raise ValueError("no effective first optimizer B update")
                facts["firstUpdateChangedB"]=True;facts["initialUpdatedTensors"]=len(changed);before.clear()
                if expanded_book:
                    family={k:0 for k in ("self_attn","in_proj_qkv","in_proj_z","out_proj")+(("shared_expert",)if use_shared139 else ())}
                    for n in changed:
                        if ".lora_B." in n:family[next(k for k in family if "."+k+"." in n)]+=1
                    if not all(family.values()):raise ValueError("missing actual 130 role optimizer family")
                    facts["firstActualBUpdateByFamily"]=family
            updates.append(state.global_step)
            if state.global_step%4==0:print("ML02 synthetic optimizer committed in memory:",state.global_step,flush=True)
            if state.global_step==finish:control.should_save=True;control.should_training_stop=True
            return control
        def on_save(self,args,state,control,optimizer=None,lr_scheduler=None,**kw):
            nonlocal finish
            if contrast:
                step=state.global_step
                if step not in range(prestep+4,execution["plannedStop"]+1,4) or len(used)!=(step-prestep)*4 or used!=cm_order[:len(used)] or optimizer is None or len(optimizer.state)!=278 or {int(v["step"].item())for v in optimizer.state.values()}!={step} or lr_scheduler is None or lr_scheduler.last_epoch!=step or any(g["lr"]!=rate for g in optimizer.param_groups):raise ValueError("contrast true native checkpoint cursor")
                cp=regular(out/("checkpoint-"+str(step)),ROOT);required=("rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json")
                if json.loads(regular(cp/"trainer_state.json",ROOT).read_bytes())["global_step"]!=step:raise ValueError("contrast actual durable step")
                expected={n.replace(".default.weight",".weight"):w for n,w in train.items()}
                with safe_open(str(regular(cp/"adapter_model.safetensors",ROOT)),framework="pt",device="cpu")as blob:
                    if len(expected)!=278 or set(blob.keys())!=set(expected) or any(not torch.equal(blob.get_tensor(n),w.detach().cpu()) for n,w in expected.items()):raise ValueError("contrast native saved factors")
                hs={n:sha(regular(cp/n,ROOT))for n in required};save_times.append(time.monotonic());elapsed=time.time()-regular(out/"build-status.txt",ROOT).stat().st_birthtime
                facts.setdefault("contrastCheckpoints",[]).append(dict(step=step,sixStateSHA=hs,consumedRows=len(used),elapsed=elapsed,**(dict(actualActiveBlockSeconds=save_times[-1]-save_times[-2])if contrast_mid or contrast_fourth else {})))
                if step<execution["plannedStop"]:
                    intervals=[save_times[j]-save_times[j-1]for j in range(1,len(save_times))] or [elapsed]
                    if contrast_fourth:
                        selected,steady=contrast_fourth_intervals(intervals,facts.get(contrast_bucket_field,[]),execution["plannedNativeBuckets"],execution["estimateBlockSeconds"])
                        facts["contrastCheckpoints"][-1].update(actualIntervals=intervals,steadyAfterRealInitial=steady,chosenIntervals=selected,allRemainingNativeShapesCovered=set(execution["plannedNativeBuckets"][len(used):])<=set(facts.get(contrast_bucket_field,[])[:16]))
                        intervals=selected
                    go=contrast_next_checkpoint_fits(elapsed,intervals,execution["estimateBlockSeconds"],execution["activity"],execution["saveAllowance"],execution["conservativeFactor"])
                    facts["contrastCheckpoints"][-1]["nextBlockFits"]=go
                    if not go:finish=step;control.should_training_stop=True
                return control
            if not course_two:return control
            if state.global_step%4 or state.global_step not in range(4,33,4):raise ValueError("unexpected course save step")
            save_times.append(time.monotonic())
            if state.global_step==16:
                # Preserve the original native durable step before deciding whether another epoch fits.
                first=regular(out/"checkpoint-16",ROOT)
                required=("rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json")
                if json.loads(regular(first/"trainer_state.json",ROOT).read_bytes())["global_step"]!=16 or len(save_times)!=4 or optimizer is None or len(optimizer.state)!=260 or {int(x["step"].item())for x in optimizer.state.values()}!={16} or lr_scheduler is None or lr_scheduler.last_epoch!=16:raise ValueError("actual step16 checkpoint")
                with safe_open(str(regular(first/"adapter_model.safetensors",ROOT)),framework="pt",device="cpu")as s:
                    expected={n.replace(".default.weight",".weight"):w for n,w in train.items()}
                    if set(s.keys())!=set(expected) or any(not torch.equal(s.get_tensor(n),w.detach().cpu())for n,w in expected.items()):raise ValueError("step16 saved values")
                facts["epoch1CheckpointSHA"]={n:sha(regular(first/n,ROOT))for n in required}
                elapsed=time.time()-regular(out/"build-status.txt",ROOT).stat().st_birthtime
                intervals=[b-a for a,b in zip(save_times,save_times[1:])]
                go=course_second_epoch_fits(elapsed,intervals,cm["workerActivityPlanningCeil"],cm["saveAndReadbackAllowance"],cm["conservativeSecondEpochFactor"])
                facts["secondEpochTimeDecision"]=dict(elapsed=elapsed,intervals=intervals,allowed=go)
                if not go:finish=16;control.should_training_stop=True
            return control
    class CheckedTrainer(Trainer):
        def _load_rng_state(self,checkpoint):
            result=super()._load_rng_state(checkpoint)
            if checkpoint is None:return result
            import random,numpy as np
            from transformers.trainer import safe_globals
            if (role not in ("v5","v5second","v5reformresume","booktrain2") and not contrast) or resume is None or Path(checkpoint).resolve()!=resume:raise ValueError("unexpected RNG checkpoint")
            with safe_globals():state=torch.load(resume/"rng_state.pth",weights_only=True,map_location="cpu")
            a=np.random.get_state();b=state["numpy"]
            if random.getstate()!=state["python"] or a[0]!=b[0] or not np.array_equal(a[1],b[1]) or a[2:]!=b[2:] or not torch.equal(torch.random.get_rng_state(),state["cpu"]):raise ValueError("native random state mismatch")
            if torch.cuda.is_available():
                saved=state.get("cuda");live=torch.cuda.get_rng_state_all()
                saved=saved if isinstance(saved,(tuple,list)) else [saved]
                if len(saved)!=len(live) or not all(isinstance(x,torch.Tensor) and torch.equal(x,y.cpu()) for x,y in zip(saved,live)):raise ValueError("native device random state mismatch")
            facts["nativeRNGReadback"]=True
            return result
        def _load_from_checkpoint(self,resume_from_checkpoint,model=None):
            if (role not in ("v5","v5second","v5reformresume","booktrain2") and not contrast) or resume is None or Path(resume_from_checkpoint).resolve()!=resume or (model is not None and model is not self.model):
                raise ValueError("unexpected checkpoint/model identity")
            from unsloth_zoo.block_swap import deferred_swapped_state_dict
            refs={k:id(w) for k,w in train.items()}
            print("ML02 restoring pinned native PEFT weights with deferred frozen base keys",flush=True)
            # PEFT enumerates model.state_dict() just to remap adapter keys. Let the installed
            # swapper represent evicted frozen values by metadata during this original call.
            with deferred_swapped_state_dict(): result=super()._load_from_checkpoint(resume_from_checkpoint,model)
            live={k.replace(".default.weight",".weight"):w for k,w in self.model.named_parameters() if w.requires_grad}
            with safe_open(str(resume/"adapter_model.safetensors"),framework="pt",device="cpu") as st:
                if len(live)!=(278 if contrast else 80) or set(live)!=set(st.keys()) or any(id(w)!=refs.get(k.removesuffix(".weight")+".default.weight") for k,w in live.items()):raise ValueError("adapter map changed on reload")
                if any(w.dtype!=torch.float32 or not torch.equal(w.detach().cpu(),st.get_tensor(k)) for k,w in live.items()):raise ValueError("reloaded adapter values differ")
            facts["restoredAdapterValuesChecked"]=len(live)
            print("ML02 original native restore verified:",len(live),"trainable tensors, exact saved values and parameter identities",flush=True)
            return result
        def _move_model_to_device(self,placed,device):
            # Native GGUF already placed this exact model and owns its block swap.
            # Keep stock, portable TrainingArguments in the actual HF checkpoint.
            if placed is not model:raise ValueError("unexpected model placement")
            self.place_model_on_device=False
        def compute_loss(self,model,inputs,return_outputs=False,num_items_in_batch=None):
            from unsloth.models._block_compile import graph_bucket_length
            import torch
            if prestep and not used and not facts.get("nativeRNGReadback"):raise ValueError("native RNG restore was not observed before resumed input")
            tensors=[inputs.get(k) for k in ("input_ids","labels","attention_mask")]
            if not all(isinstance(v,torch.Tensor) and v.ndim==2 and v.shape[0]==1 and not v.is_floating_point() for v in tensors):raise ValueError("single integer physical row required")
            ids,labels,mask=[v[0].detach().cpu().tolist() for v in tensors]
            p=getattr(getattr(model,"config",None),"pad_token_id",None);pad=p if isinstance(p,int) and p>=0 else 0
            try:key,tail=frozen_row_key(ids,labels,mask,signatures,pad,graph_bucket_length)
            except ValueError:
                print("ML02 rejected physical row: consumed, length, active mask, supervised, exact ID rows =",len(used),len(ids),sum(mask),sum(k!=-100 for k in labels),sum(r["input_ids"]==ids[:sum(mask)] for r in ds),flush=True)
                raise
            if contrast_fourth:
                bucket=graph_bucket_length(len(ids)-tail)
                if bucket!=execution["plannedNativeBuckets"][len(used)]:raise ValueError("actual frozen graph-bucket sequence")
                facts.setdefault(contrast_bucket_field,[]).append(bucket)
            if course_two:
                if len(used)>=len(cm_order) or key!=cm_order[len(used)] or key in used[(len(used)//64)*64:]:raise ValueError("unexpected repeated or reordered course row")
            elif balanced:
                if len(used)>=len(cm_order) or key!=cm_order[len(used)]:raise ValueError("only exact frozen re-exposure")
            elif (key in used[-(len(used)%4):] if ((micro or fit) and len(used)%4) else (False if (micro or fit) else key in used)) or (role not in (*SINGLE_FACT_RESUME_ROLES,"v5second","booktrain2","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross") and key in prior):raise ValueError("sample revisits consumed training cursor")
            if bare and key!=micro["rows"][micro["referenceOrder"][len(used)]]["signature"]:raise ValueError("different paired training sample order")
            if notebook and not course_two and key!=(book_second["secondNativeOrd"] if book_second else notebook["nativeSignaturesInConsumptionOrder"])[len(used)]:raise ValueError("frozen notebook native row order")
            if reform and not micro and (key!=(alignment["order"] if alignment else reform["newSignaturesInActualHistorical16StepOrder"])[len(prior)+len(used)] or sum(k!=-100 for k in labels)!=9):
                raise ValueError("only supervised expression may differ from original 16-step row order")
            if not used:
                print("ML02 verified physical row: length, logical, ignored suffix =",len(ids),len(ids)-tail,tail,flush=True)
                facts["firstRowLayout"]=dict(physical=len(ids),logical=len(ids)-tail,ignoredRightPad=tail)
            loss,outputs=super().compute_loss(model,inputs,return_outputs=True,num_items_in_batch=num_items_in_batch)
            if not bool(torch.isfinite(loss)):raise ValueError("nonfinite true training loss")
            if role=="v5microfocus":
                native=loss
                if not used:facts["originalFirstConsumer"]=consumer_positions(native,outputs.logits,tensors[1],(1,1,1))
                loss=positional_bare_loss(native,outputs.logits,tensors[1],num_items_in_batch)
                facts.setdefault("unweightedNativeLoss",[]).append(float(native.detach().cpu()))
            if focus:
                weights=focus_weights[key];native=loss
                if not used:facts["originalFirstConsumer"]=consumer_positions(native,outputs.logits,tensors[1],(1,)*len(weights),40)
                loss=positional_bare_loss(native,outputs.logits,tensors[1],num_items_in_batch,weights,expected_count=40)
                facts.setdefault("unweightedNativeLoss",[]).append(float(native.detach().cpu()))
                coefs=[w*len(weights)/sum(weights)for w in weights]
                if not used:facts["firstConsumer"]=consumer_positions(loss,outputs.logits,tensors[1],coefs,40)
            elif memft:
                native=loss;n=int((tensors[1][0]!=-100).sum())
                if not used:facts["originalFirstConsumer"]=consumer_positions(native,outputs.logits,tensors[1],(1,)*n,40)
                loss,coefs,mark=positional_bare_loss(native,outputs.logits,tensors[1],num_items_in_batch,"memft_ot",expected_count=40)
                facts.setdefault("unweightedNativeLoss",[]).append(float(native.detach().cpu()))
                facts.setdefault("memftOTRows",[]).append(mark)
                if not used:facts["firstConsumer"]=consumer_positions(loss,outputs.logits,tensors[1],coefs,40,allow_masked=True)
            elif course_memft:
                native=loss;n=int((tensors[1][0]!=-100).sum());den=cm["accumulationDenominators"][len(used)//4]
                if not used:facts["originalFirstConsumer"]=consumer_positions(native,outputs.logits,tensors[1],(1,)*n,den)
                loss,coefs,mark=positional_bare_loss(native,outputs.logits,tensors[1],num_items_in_batch,"memft_ot_course",expected_count=den)
                facts.setdefault("unweightedNativeLoss",[]).append(float(native.detach().cpu()))
                facts.setdefault("memftOTRows",[]).append(dict(**mark,denominator=den))
                if not used:facts["firstConsumer"]=consumer_positions(loss,outputs.logits,tensors[1],coefs,den,allow_masked=True)
            elif explicit_course or bidirectional or contrast:
                n=int((tensors[1][0]!=-100).sum());den=cm["accumulationDenominators"][len(used)//4]
                if num_items_in_batch is None or int(num_items_in_batch)!=den:raise ValueError("actual native equal-weight accumulation denominator")
                facts.setdefault("nativeCEBatches",[]).append(dict(targets=n,denominator=den))
                if not used:facts["firstConsumer"]=consumer_positions(loss,outputs.logits,tensors[1],(1,)*n,den)
                if contrast_competition:
                    e=competition_by_sig.get(key);entries=e["positions"]if e else [];native=loss
                    loss,mark=contrast_competition_loss(native,outputs.logits,tensors[1],num_items_in_batch,entries,expected_count=den,audit=not used,mass=e["mass"]if contrast_semantic and e else None)
                    if not entries and loss is not native:raise ValueError("unpaired native CE not unchanged")
                    facts.setdefault("competitionRows",[]).append(dict(signature=key,id=rows[contrast_plan["dataIndexOrders"][5][len(used)]]["id"],nativeLoss=float(native.detach().cpu()),**mark))
            elif not used:facts["firstConsumer"]=consumer_positions(loss,outputs.logits,tensors[1],(1.5,.75,.75) if role=="v5microfocus" else None)
            if not used:print("ML02 actual loss positions verified:",facts["firstConsumer"]["source"],facts["firstConsumer"]["targetTokenCount"],flush=True)
            used.append(key);losses.append(float(loss.detach().cpu()))
            return (loss,outputs) if return_outputs else loss
    args=TrainingArguments(output_dir=str(out),per_device_train_batch_size=1,gradient_accumulation_steps=4,max_steps=execution["plannedStop"] if contrast else 8 if micro else 32 if role in ("v5second","booktrain2","bookcoursememft","bookcourseexplicit") else 16,learning_rate=rate,lr_scheduler_type="constant",warmup_steps=0,weight_decay=0,adam_beta1=.9,adam_beta2=.999,adam_epsilon=1e-8,max_grad_norm=1,optim="adamw_torch",seed=42,data_seed=42,bf16=True,fp16=False,save_strategy="steps",save_steps=4,logging_steps=1,save_only_model=False,save_total_limit=None,report_to="none",push_to_hub=False,remove_unused_columns=False,dataloader_num_workers=0,dataloader_pin_memory=False,skip_memory_metrics=True,disable_tqdm=True)
    trainer=CheckedTrainer(model=model,args=args,train_dataset=ds,data_collator=default_data_collator,callbacks=[Watch()])
    if trainer.place_model_on_device:raise ValueError("native model placement not retained")
    trainer.accelerator.device_placement=False
    if resume and not all((resume/n).is_file() for n in ("rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json")):raise ValueError("incomplete prior checkpoint")
    def measure_seen(arm):
        # Use exactly the native training consumer, but not CheckedTrainer.compute_loss: these
        # are no-grad measurements, not optimizer samples and must never advance the cursor.
        import numpy as np
        if any(p.grad is not None for p in train.values()):raise ValueError("measure not at a clean optimizer boundary")
        dest=out/"known-causal.jsonl"
        with dest.open("x" if arm=="before" else "a",encoding="utf8") as sink:
            for n,r in enumerate(rows):
                e=r["microCell"];labs=e["choiceOrder"]
                m=[dict(role="system",content=alignment["sharedSystem"].format(first=labs[0],second=labs[1]))]+r["messages"]
                prefix=codec["inference_ids"](tok,enc,m)
                if hashlib.sha256(json.dumps(prefix,separators=(",",":")).encode()).hexdigest()!=e["prefixSHA256"]:raise ValueError("four-cell measurement prefix")
                for form,opts,idx in (("natural",reform["outputs"],5),("bare",["槐印","榆签"],0)):
                    for j,txt in enumerate(opts):
                        feat=codec["train_features"](tok,enc,m+[dict(role="assistant",content=txt)])
                        if form==("bare" if bare else "natural") and j==r["condition"] and feat!=ds[n]:raise ValueError("measure not same training row")
                        batch=trainer._prepare_inputs(trainer.data_collator([feat]));tar=batch["labels"][0];w=(tar!=-100).nonzero(as_tuple=False).flatten()
                        target=tar[w].detach().cpu().tolist()
                        if target!=micro["nativeTargets"][form+str(j)] or target[-1]!=248046 or batch["input_ids"][0,:int(w[0])].tolist()!=prefix:raise ValueError("physical measurement differs")
                        with torch.no_grad(),trainer.compute_loss_context_manager(),torch.autocast(device_type="cuda",dtype=torch.bfloat16):
                            loss,outputs=Trainer.compute_loss(trainer,model,batch,return_outputs=True)
                        logits=outputs.logits
                        if logits.ndim!=3 or logits.shape[:2]!=batch["labels"].shape or not torch.isfinite(loss):raise ValueError("native measurement logits")
                        x=logits[0,w-1,:].detach().float().cpu().numpy().astype(np.float64)
                        nll=-(np.array(x[range(len(w)),target])-x.max(1)-np.log(np.exp(x-x.max(1)[:,None]).sum(1)))
                        gap=abs(float(nll.mean())-float(loss)); alt=micro["nativeTargets"][form+str(1-j)][idx]
                        if not np.isfinite(nll).all() or not np.isfinite(gap) or gap>.15:raise ValueError("true loss mismatch")
                        row=dict(arm=arm,cell=n,condition=r["condition"],form=form,candidate=j,count=len(target),total=-float(nll.sum()),body=-float(nll[:-1].sum()),codeFirstRank=1+int(np.count_nonzero(x[idx]>x[idx,target[idx]])),codeLocalMargin=float(x[idx,target[idx]]-x[idx,alt]),lossGap=gap)
                        sink.write(json.dumps(row,separators=(",",":"))+"\n");sink.flush();os.fsync(sink.fileno())
                        del loss,outputs,logits,batch,x,w
        if any(p.grad is not None for p in train.values()):raise ValueError("read-only probe changed gradients")
    if micro:measure_seen("before")
    trainer.train(resume_from_checkpoint=str(resume) if resume else None)
    if trainer.state.global_step!=finish or updates!=list(range(prestep+1,finish+1)) or len(used)!=4*(finish-prestep):raise ValueError("wrong ultimate step")
    complete=prior+used
    if role in ("v5second","booktrain2"):
        if len(used)!=64 or set(used)!=signatures or len(complete)!=128:raise ValueError("second epoch incomplete or duplicate")
    elif micro:
        if len(used)!=32 or any(set(used[i:i+4])!=signatures for i in range(0,32,4)):raise ValueError("four-cell consumption")
    elif course_two:
        if finish not in (16,32) or len(used)!=finish*4 or used!=cm_order[:len(used)] or any(len(set(used[i:i+64]))!=64 for i in range(0,len(used),64)) or facts["secondEpochTimeDecision"]["allowed"]!=(finish==32):raise ValueError("course epoch consumption")
    elif fit:
        if len(used)!=64 or len(set(used))!=4 or any(used.count(k)!=16 for k in signatures) or any(set(used[i:i+4])!=signatures for i in range(0,64,4)) or used!=fitpin["nativeOrder"]:raise ValueError("intentional four unique x16 exposure not exact")
    elif single_fact_resume:
        if used!=cm_order[:len(used)] or (not balanced and len(set(used))!=len(used)) or complete!=[x for e in contrast_plan["nativeOrders"]for x in e][:finish*4]:raise ValueError("exact fixed course continuing exposures")
    elif contrast_resume:
        if used!=cm_order[:len(used)] or len(set(used))!=len(used) or complete!=[k for ep in contrast_plan["nativeOrders"][:contrast_epoch]for k in ep]+(contrast_plan["nativeOrders"][contrast_epoch][:48 if contrast_last else 16]if contrast_mid else [])+cm_order[:len(used)] or len(complete)!=4*finish:raise ValueError("approved second exposure only")
    elif len(set(complete))!=len(complete) or (finish==16 and set(complete)!=signatures):raise ValueError("training examples skipped/replayed")
    cp=regular(out/("checkpoint-"+str(finish)),ROOT); required=("rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json")
    hashes={n:sha(regular(cp/n,ROOT)) for n in required}
    if json.loads((cp/"trainer_state.json").read_bytes())["global_step"]!=finish:raise ValueError("non-durable step")
    cfg2=json.loads((cp/"adapter_config.json").read_bytes())
    if cfg2["r"]!=16 or cfg2["lora_alpha"]!=16 or cfg2.get("use_rslora") or cfg2.get("use_dora") or cfg2["bias"]!="none":raise ValueError("saved adapter configuration changed")
    with safe_open(str(cp/"adapter_model.safetensors"),framework="pt",device="cpu") as st:
        expected={n.replace(".default.weight",".weight"):p for n,p in train.items()}
        if set(st.keys())!=set(expected) or any(not torch.equal(st.get_tensor(n),p.detach().cpu()) or st.get_tensor(n).dtype!=p.dtype for n,p in expected.items()):raise ValueError("serialized adapter differs")
    if not all(x.dtype==torch.float32 and torch.isfinite(x).all().item() for v in trainer.optimizer.state.values() for k,x in v.items() if k in ("exp_avg","exp_avg_sq")):raise ValueError("optimizer precision")
    if notebook:facts.update(bookTrainingSpec=SINGLE_FACT_TRAIN if single_fact else CONTRAST_CROSS if contrast_cross else CONTRAST_FIRST if contrast else GDN_BID if bidirectional else GDN_EXPLICIT_COURSE if explicit_course else GDN_FIT if fit else GDN_COURSE if course else BOOK_TRAIN,bookTrainingSHA=sha(raw),bookOriginalOrderVerified=(used==(cm_order[:len(used)] if course_two or contrast else book_second["secondNativeOrd"] if book_second else notebook["nativeSignaturesInConsumptionOrder"])),plainCompletionOnly=True,approvedMemoryProfile=ALIGNED_LOW,nativeHostPoolGiB=2,realFreeResponses=0)
    if expanded_book:
        state=trainer.optimizer.state.values()
        if len(state)!=(278 if use_shared139 else 260) or {int(x["step"].item()) for x in state}!={finish if course_two or contrast else 16}:raise ValueError("130 actual optimizer state completeness")
        facts.update(book130Spec=expanded_hash,expandedLocations=139 if use_shared139 else 130,original130ZeroDelta=not contrast_resume,optimizerStateMatrices=278 if use_shared139 else 260,reference40Receipt=expanded_book["oldG1Receipt"],newCorpus=bool(contrast_cross or (contrast and not contrast_resume) or bidirectional or (course and not course_two)),closedProbe=BOOK_SPEC)
    if role=="booktrain130lr":
        actual_lr=[v["learning_rate"] for v in json.loads((cp/"trainer_state.json").read_bytes())["log_history"] if "learning_rate" in v]
        if actual_lr!=[rate]*16 or trainer.lr_scheduler.last_epoch!=16 or any(g["lr"]!=rate for g in trainer.optimizer.param_groups):raise ValueError("durable constant LR changed")
        facts.update(nativeLROnly=True,actualLearningRate=rate,actualLearningRateEachStep=actual_lr,baseline130Spec=GDN_TRAIN,baseline130Receipt=expanded_book["baseline130Receipt"])
    if course and not course_two:
        actual_lr=[v["learning_rate"] for v in json.loads((cp/"trainer_state.json").read_bytes())["log_history"] if "learning_rate" in v]
        if actual_lr!=[rate]*16 or trainer.lr_scheduler.last_epoch!=16 or any(g["lr"]!=rate for g in trainer.optimizer.param_groups):raise ValueError("course durable constant LR")
        facts.update(courseStructureOnly=True,courseStaticSHA=pin["staticValidation"],courseDataset=pin["trainingSHA"],actualLearningRate=rate,actualLearningRateEachStep=actual_lr,baselineCourse=GDN_LR_TRAIN)
    if fit:
        actual_lr=[v["learning_rate"]for v in json.loads((cp/"trainer_state.json").read_bytes())["log_history"]if "learning_rate"in v]
        if actual_lr!=[rate]*16 or trainer.lr_scheduler.last_epoch!=16 or any(g["lr"]!=rate for g in trainer.optimizer.param_groups):raise ValueError("fit constant LR")
        facts.update(intentionalOverfitOnly=True,uniqueTrainingRows=4,eachTrainingExposures=16,fitStatic=GDN_FIT_STATIC,fitSourceCourse=GDN_COURSE,actualLearningRate=rate,actualLearningRateEachStep=actual_lr,noGeneralizationClaim=True)
    if focus:
        if len(facts["unweightedNativeLoss"])!=64 or used!=fp["rowOrder"] or len(focus_weights)!=4:raise ValueError("exact focused loss consumptions")
        facts.update(fitFocusSpec=GDN_FIT_FOCUS,sourceDiscriminationWeightedOnly=True,sourceWeightRows=fp["rows"],weightedAccumulationTargets=40,sourceDistinctionGroupCount=3,originalFitReceipt=fp["trainReceipt"],noExtraForward=True)
    if memft:
        if len(facts["unweightedNativeLoss"])!=64 or len(facts["memftOTRows"])!=64 or used!=mp["rowOrder"] or sum(r["targets"] for r in facts["memftOTRows"])!=640:raise ValueError("exact MemFT-OT consumptions")
        facts.update(memftOTSpec=GDN_FIT_MEMFT,memftOTOnly=True,memftThreshold=.5,weightedAccumulationTargets=40,originalFitReceipt=mp["fitReceipt"],noExtraForward=True,memftFallbackRows=sum(r["fallback"] for r in facts["memftOTRows"]),memftSelectedPositions=sum(r["selected"] for r in facts["memftOTRows"]))
    if course_memft:
        actual_lr=[v["learning_rate"]for v in json.loads((cp/"trainer_state.json").read_bytes())["log_history"]if "learning_rate"in v]
        marks=facts["memftOTRows"];first=regular(out/"checkpoint-16",ROOT)
        if actual_lr!=[rate]*finish or trainer.lr_scheduler.last_epoch!=finish or any(g["lr"]!=rate for g in trainer.optimizer.param_groups) or len(marks)!=finish*4 or len(facts["unweightedNativeLoss"])!=len(marks) or any(sha(regular(first/n,ROOT))!=h for n,h in facts["epoch1CheckpointSHA"].items()) or any(sum(m["targets"]for m in marks[j:j+4])!=cm["accumulationDenominators"][j//4] or any(m["denominator"]!=cm["accumulationDenominators"][j//4]for m in marks[j:j+4])for j in range(0,len(marks),4)):raise ValueError("full course durable loss and accumulation contract")
        facts.update(memftCourseSpec=GDN_COURSE_MEMFT,memftOTOnly=True,memftThreshold=.5,courseStaticSHA=cm["courseStatic"],courseDataset=cm["sourceData"],actualLearningRate=rate,actualLearningRateEachStep=actual_lr,uniqueTrainingRows=64,eachTrainingExposures=finish//16,completedEpochs=finish//16,plannedSteps=32,memftFallbackRows=sum(m["fallback"]for m in marks),memftSelectedPositions=sum(m["selected"]for m in marks),noExtraForward=True,originalCourseReceipt=cm["originalCourseReceipt"],noGeneralizationClaim=True)
    if explicit_course:
        actual_lr=[v["learning_rate"]for v in json.loads((cp/"trainer_state.json").read_bytes())["log_history"]if "learning_rate"in v];marks=facts["nativeCEBatches"];first=regular(out/"checkpoint-16",ROOT)
        if actual_lr!=[rate]*finish or trainer.lr_scheduler.last_epoch!=finish or any(g["lr"]!=rate for g in trainer.optimizer.param_groups) or len(marks)!=finish*4 or any(sha(regular(first/n,ROOT))!=h for n,h in facts["epoch1CheckpointSHA"].items()) or any(sum(m["targets"]for m in marks[j:j+4])!=cm["accumulationDenominators"][j//4] or any(m["denominator"]!=cm["accumulationDenominators"][j//4]for m in marks[j:j+4])for j in range(0,len(marks),4)):raise ValueError("explicit course native CE durable counts")
        facts.update(explicitFactSpec=GDN_EXPLICIT_COURSE,explicitFactSFTOnly=True,equalWeightNativeCE=True,changedSourceOnlyRows=28,unchangedVisibleRows=36,originalInputIdenticalRows=64,courseDataset=cm["trainingSHA"],originalCourseReceipt=cm["oldCourseReceipt"],actualLearningRate=rate,actualLearningRateEachStep=actual_lr,uniqueTrainingRows=64,eachTrainingExposures=finish//16,completedEpochs=finish//16,plannedSteps=32,noExtraForward=True,noCPT=True,noGeneralizationClaim=True)
    if bidirectional:
        actual_lr=[v["learning_rate"]for v in json.loads((cp/"trainer_state.json").read_bytes())["log_history"]if "learning_rate"in v];marks=facts["nativeCEBatches"]
        if finish!=16 or actual_lr!=[rate]*16 or trainer.lr_scheduler.last_epoch!=16 or any(g["lr"]!=rate for g in trainer.optimizer.param_groups) or used!=bid["nativeOrder"] or len(marks)!=64 or any(sum(m["targets"]for m in marks[j:j+4])!=bid["accumulationDenominators"][j//4] or any(m["denominator"]!=bid["accumulationDenominators"][j//4]for m in marks[j:j+4])for j in range(0,64,4)):raise ValueError("bidirectional durable native loss/order")
        facts.update(bidirectionalSpec=GDN_BID,equalWeightNativeCE=True,courseDataset=bid["trainingSHA"],courseStaticSHA=bid["staticValidation"],eventFactsSHA=bid["factSpec"],actualLearningRate=rate,actualLearningRateEachStep=actual_lr,uniqueTrainingRows=64,eachTrainingExposures=1,completedEpochs=1,plannedSteps=16,noExtraForward=True,noCPT=True,noGeneralizationClaim=True)
    if contrast:
        actual_lr=[v["learning_rate"]for v in json.loads((cp/"trainer_state.json").read_bytes())["log_history"]if "learning_rate"in v];marks=facts["nativeCEBatches"];durable=facts.get("contrastCheckpoints",[])
        if finish not in range(prestep+4,execution["plannedStop"]+1,4) or actual_lr!=[rate]*finish or trainer.lr_scheduler.last_epoch!=finish or used!=cm_order[:(finish-prestep)*4] or len(marks)!=len(used) or any(sum(m["targets"]for m in marks[j:j+4])!=cm["accumulationDenominators"][j//4] or any(m["denominator"]!=cm["accumulationDenominators"][j//4]for m in marks[j:j+4])for j in range(0,len(marks),4)) or [x["step"]for x in durable]!=list(range(prestep+4,finish+1,4)) or durable[-1]["sixStateSHA"]!=hashes:raise ValueError("contrast actual durable sequence, checkpoint, and native CE")
        facts.update(contrastFirstSpec=SINGLE_FACT_TRAIN if single_fact else CONTRAST_FIRST,courseDataset=contrast_plan["trainingSHA"],courseStaticSHA=contrast_plan["staticSHA"],preparedSHA=SINGLE_FACT_STATIC if single_fact else CONTRAST_PREP,actualLearningRate=rate,actualLearningRateEachStep=actual_lr,equalWeightNativeCE=not contrast_competition,uniqueTrainingRows=64,completedEpochs=finish//16,plannedSteps=execution["plannedStop"],noCPT=True,noExtraForward=True,noGeneralizationClaim=True)
    if single_fact:facts.update(singleFactSpec=single_fact_identity(role),singleFactDiagnosticOnly=True,**(dict(fixed80Plan=SINGLE_FACT_FIXED80,priorNativeSpec=single_fact_identity(execution["previousRole"]))if single_fact_resume else {}))
    if balanced:
        v,_,_,_=single_fact_balance_plan();offset=4*(prestep-80);actual=v["projectedSourceIndexOrder"][offset:offset+len(used)];cumulative=v["projectedSourceIndexOrder"][:offset+len(used)];original_rows=json.loads(raw.read_bytes())
        facts.update(balancedExposurePlan=SINGLE_FACT_BALANCE_PLAN,original64RowsUnchanged=True,uniqueTrainingRows=len(set(used)),actualExposureCounts={k:sum(original_rows[i]["kind"]==k for i in actual)for k in ("positive","unseen","review")},intentionalRepeatedExposure=len(used)-len(set(used)),actualExposureSourceIndices=actual,actualBalancedTotalExposureCounts={k:sum(original_rows[i]["kind"]==k for i in cumulative)for k in ("positive","unseen","review")},actualBalancedTotalUnique=len(set(cumulative)))
    if single_fact_resume:facts.update(restoredExisting139=True,secondExposureNotNewData=True)
    elif contrast_resume:facts.update(contrastSecondSpec=CONTRAST_SECOND,restoredExisting139=True,secondExposureNotNewData=not contrast_cross)
    if contrast_third:facts.update(contrastThirdSpec=CONTRAST_THIRD,thirdExposureNotNewData=True,sourceArtifactProof=CONTRAST_SECOND_PROOF,sourceEvaluationProof=CONTRAST_EVAL2_PROOF)
    if contrast_mid and not contrast_last:facts.update(contrastMidSpec=CONTRAST_MID,priorStep36Receipt=execution["priorReceipt"],actualRemainingThirdEpoch=True)
    if contrast_last:facts.update(contrastMidSpec=CONTRAST_MID,contrastLastSpec=CONTRAST_LAST,priorStep44Receipt=execution["priorReceipt"],actualRemainingThirdEpoch=True,finalRemainingRows=16)
    if contrast_fourth and not contrast_fifth:facts.update(contrastFourthSpec=CONTRAST_FOURTH,fourthExposureNotNewData=True,priorStep48Receipt=execution["priorReceipt"],sourceArtifactProof=CONTRAST_SECOND_PROOF,sourceEvaluationProof=CONTRAST_EVAL2_PROOF)
    if contrast_fifth and not contrast_sixth:facts.update(contrastFourthSpec=CONTRAST_FOURTH,contrastFifthSpec=CONTRAST_FIFTH,fifthExposureNotNewData=True,priorStep64Receipt=execution["priorReceipt"],sourceArtifactProof=CONTRAST_SECOND_PROOF,sourceEvaluationProof=CONTRAST_EVAL2_PROOF)
    if contrast_sixth and not contrast_competition:
        facts.update(contrastFourthSpec=CONTRAST_FOURTH,contrastFifthSpec=CONTRAST_FIFTH,sixthExposureNotNewData=not contrast_cross,priorStep80Receipt=execution["priorReceipt"],sourceArtifactProof=CONTRAST_SECOND_PROOF,sourceEvaluationProof=CONTRAST_EVAL2_PROOF)
        if contrast_cross:facts.update(contrastCrossSpec=CONTRAST_CROSS,referenceSixthSpec=CONTRAST_SIXTH,priorOriginalTrainingSHA=execution["priorOriginalTrainingSHA"],historicalOriginalEpochs=5,historicalOriginalRows=320,newCourseCompletedRows=len(used),newCourseCompletedEpochs=(finish-80)//16,independentAudit=execution["independentAudit"],noTeacherCache=True,noPreferenceTraining=True)
        else:facts["contrastSixthSpec"]=CONTRAST_SIXTH
    if contrast_competition:
        marks=facts.get("competitionRows",[]);expected=execution["selectedActualIDs"][:len(used)];paired={e["id"]:e for e in execution["pairedRows"]}
        if len(marks)!=len(used) or [m["id"]for m in marks]!=expected or [m["signature"]for m in marks]!=used or not marks[0]["witness"] or any(m["targets"]!=r["targets"] or m["denominator"]!=r["denominator"] for m,r in zip(marks,facts["nativeCEBatches"])) or any(m["positions"]!=len(paired[m["id"]]["positions"]) or m["negativeTerms"]!=sum(len(p["negative"])for p in paired[m["id"]]["positions"]) or not m["addedLoss"]>0 if m["id"]in paired else m["positions"]!=0 or m["negativeTerms"]!=0 or m["addedLoss"]!=0 for m in marks):raise ValueError("actual competition only on original paired rows")
        facts.update(contrastFourthSpec=CONTRAST_FOURTH,contrastFifthSpec=CONTRAST_FIFTH,contrastCompetitionSpec=competition_spec,referenceSixthSpec=CONTRAST_SIXTH,sixthExposureNotNewData=True,priorStep80Receipt=execution["priorReceipt"],sourceArtifactProof=CONTRAST_SECOND_PROOF,sourceEvaluationProof=CONTRAST_EVAL2_PROOF,nativeEqualWeightCEComponentPreserved=True,explicitCompetitionOnly=True,competitionPairedRows=sum(m["positions"]>0 for m in marks),competitionPositions=sum(m["positions"]for m in marks),competitionNegativeTerms=sum(m["negativeTerms"]for m in marks),competitionDiagnosticProof=CONTRAST_PAIR_RESULT,competitionWeight=1.0,minimumCoverageReached=finish==88)
        if contrast_semantic:facts.update(semanticFieldCompetition=True,semanticPriorFailure=CONTRAST_COMP_FAILURE,semanticActualMass=sum(paired[m["id"]]["mass"]for m in marks if m["id"]in paired),semanticActualFields={k:sum(x["field"]==k for m in marks if m["id"]in paired for x in paired[m["id"]]["positions"])for k in execution["semanticFieldCoverage"]},semanticUnknownU03NativeCEOnly=True)
    if use_shared139:
        changed={n for n in shared_names if not torch.equal(train[n].detach().cpu(),shared_initial[n])}
        if shared_grad_seen!=shared_names or changed!=shared_names:raise ValueError("nine new shared modules need both A/B gradients and actual updates")
        facts.update(shared139Spec=SHARED139,originalBidirectionalCourse=GDN_BID if not contrast else None,sharedEffectiveGradA=sum(".lora_A."in n for n in shared_grad_seen),sharedEffectiveGradB=sum(".lora_B."in n for n in shared_grad_seen),sharedUpdatedA=sum(".lora_A."in n for n in changed),sharedUpdatedB=sum(".lora_B."in n for n in changed),sharedAddedLocations=9,sharedAllOtherParametersFrozen=True)
    if book_second:facts.update(bookSecondSpec=BOOK_SECOND,bookFirstReceipt=book_second["oldReceipt"],secondExposureNotNewData=True,bookEpoch2OrderVerified=(used==book_second["secondNativeOrd"]))
    if alignment:facts.update(approvedMemoryProfile=ALIGNED_LOW,nativeHostPoolGiB=2)
    if reform and not micro:facts.update(matchedOriginalRowOrder=True,supervisionOnly=not bool(alignment),taskInstructionOnly=bool(alignment),alignedProtocolSHA=ALIGN_RULE if alignment else None,reference16Receipt=reform["referenceCompleted16Receipt"],nativeTargetsPerAnswer=9)
    if micro:
        measure_seen("after")
        trace=regular(out/"known-causal.jsonl",ROOT);points=[json.loads(line) for line in trace.read_text("utf8").splitlines()]
        if len({(x["arm"],x["cell"],x["form"],x["candidate"]) for x in points})!=len(points) or len(points)!=32:raise ValueError("four-cell causal trace")
        facts.update(knownCells=4,passesOverSameRows=8,causalForwards=32,freeResponses=0,blindCalls=0,probeSHA256=sha(trace),specSHA256=MICRO_SPECS[role][0],nativeTargetsPerAnswer=3 if bare else 9)
    return dict(**facts,syntheticOnly=True,checked40QSA=True,baseOptimizerParameters=0,baseFileLocksHeld=True,effectiveSteps=finish,previousStep=prestep,updatedSteps=updates,consumedTrainingRows=complete,finiteMicrobatchLosses=losses,checkpointSHA256=hashes,checkpointRef=str(cp.relative_to(ROOT)),adapterTrainableTensors=len(train),optimizer="AdamW FP32 moments",noHoldoutRead=True,anyLearningEffectVerified=False,formalTraining=False)

def stdio_first(proc,ids,deadline,out):
    """One original native READY -> GEN -> DONE -> QUIT, no API listener, replay or cache handoff."""
    import queue
    q=queue.Queue(); sent=False; tokens=[]; done=None; started=time.monotonic()
    def read():
        try:
            with (out/"engine-stdout.txt").open("xb") as f:
                for line in proc.stdout:
                    f.write(line);f.flush();q.put(line)
        finally:q.put(None)
    reader=threading.Thread(target=read,daemon=True);reader.start()
    try:
        while done is None:
            left=deadline-time.monotonic()
            if left<=0:raise TimeoutError("bounded native first response")
            try:line=q.get(timeout=left)
            except queue.Empty:raise TimeoutError("bounded native first response") from None
            if line is None:raise ValueError("native closed before DONE")
            parts=line.decode("ascii","replace").strip().split()
            if not parts:continue
            if parts[0]=="READY":
                if sent or len(parts)<2 or int(parts[1])!=512:raise ValueError("unexpected native READY")
                wire=("GEN 64 "+",".join(map(str,ids))+"\n").encode("ascii")
                with (out/"request-stdin.bin").open("xb") as archive:archive.write(wire)
                count=proc.stdin.write(wire);proc.stdin.flush();sent=True
                if count!=len(wire):raise ValueError("short native request write")
            elif parts[0]=="T":
                if not sent or len(parts)!=2 or not parts[1].isdigit() or len(tokens)>=64:raise ValueError("invalid token frame")
                tokens.append(int(parts[1]))
            elif parts[0]=="ERR":raise ValueError("native refused request")
            elif parts[0]=="DONE":
                if not sent or len(parts)<18:raise ValueError("unbound DONE")
                if not (int(parts[1])==len(tokens) and 1<=len(tokens)<=64 and int(parts[2])==len(ids)
                        and float(parts[3])>0 and float(parts[4])>0 and parts[5] in ("stop","length")
                        and [int(v) for v in parts[6:9]]==[0,0,0] and int(parts[16])>0):raise ValueError("native DONE counts")
                done=dict(generated=len(tokens),promptTokens=len(ids),promptMs=float(parts[3]),decodeMs=float(parts[4]),
                          finish=parts[5],draftAccepted=0,draftOffered=0,reused=0,decodeWindows=int(parts[16]))
        return tokens,done
    finally:
        if proc.poll() is None:
            try:proc.stdin.write(b"QUIT\n");proc.stdin.flush()
            except (OSError,ValueError):pass
        proc.stdin.close()
        # Our ML01 Job owns this only engine; never act on any other process or live service.
        try:rc=proc.wait(timeout=8)
        except subprocess.TimeoutExpired:raise RuntimeError("native did not close after QUIT") from None
        reader.join(2)
        if done is not None and (rc!=0 or reader.is_alive()):raise RuntimeError("native shutdown not verified")

def n0_row_reference(raw,k):
    import numpy as np
    bits=np.frombuffer(raw,dtype="<u2").astype("<u4")<<16
    val=bits.view("<f4").reshape(-1,k)
    if not np.isfinite(val).all():raise ValueError("nonfinite BF16 source")
    scale=np.max(np.abs(val),axis=1)/np.float32(127.0)
    q=np.rint(val/np.where(scale==0,np.float32(1),scale)[:,None]).clip(-127,127).astype("i1")
    return q.tobytes(),scale.astype("<f4").tobytes()

def zero_adapter_rows(model,meta,mf,out):
    """N0 is built without an adapter. Compare its actual row codes/scales against the fixed HF BF16 checkpoint."""
    if sha(regular(META,ROOT))!="d98cf833e6f1df0dc5c404398b474c0e7daf63def04eff10b0906bb4d460be33":raise ValueError("source manifest binding")
    rows=json.loads(regular(ROOT/"reports/ML02/D2/续研20261223/静态核验.json",ROOT).read_bytes())["mappings"]
    i8=meta["dense_i8"]; keys={x["source"] for x in rows};desc=i8["tensors"]
    if len(rows)!=40 or len(keys)!=40 or keys&set(meta["tensors"]) or not keys<=set(desc):raise ValueError("ambiguous N0 projection copy")
    ix=[line.split() for line in mf.read("dense.index").decode("ascii").splitlines() if line and not line.startswith("#")]
    stubs=[r for r in ix if r[0] in keys]
    if len(stubs)!=40 or {r[0] for r in stubs}!=keys or any(int(r[4])!=0 or int(r[6])!=0 for r in stubs):raise ValueError("shadow payload in dense pool")
    section_path,offset,section_bytes=mf.at("dense_i8")
    if Path(section_path).resolve()!=model.resolve() or section_bytes!=i8["bytes"]:raise ValueError("N0 section identity")
    expected=next(t for t in json.loads(regular(META,ROOT).read_bytes())["repos"] if t["repo"]=="RadixArk/Qwen4-35B-A3B-NVFP4")["files"]
    counts=0;check=[];matrows=0
    with model.open("rb") as pack:
        for leaf in sorted({r["hfFile"] for r in rows}):
            with locked(regular(M/leaf,ROOT)) as src:
                if hashlib.file_digest(src,"sha256").hexdigest()!=expected[leaf]["sha256"]:raise ValueError("N0 source identity")
                src.seek(0);hlen=int.from_bytes(src.read(8),"little");header=json.loads(src.read(hlen));base=8+hlen
                for r in (r for r in rows if r["hfFile"]==leaf):
                    idx=desc[r["source"]];ent=header[r["target"]];n,k=r["hfShape"];start,end=ent["data_offsets"]
                    if not(ent["dtype"]=="BF16" and ent["shape"]==[n,k] and end-start==2*n*k and [idx["out"],idx["in"]]==[n,k]
                           and 0<=idx["offset"]<=idx["offset"]+n*k<=idx["scales_offset"]<=idx["scales_offset"]+4*n<=section_bytes):raise ValueError("N0 independent layout")
                    h=hashlib.sha256()
                    for row in range(0,n,128):
                        count=min(n-row,128);src.seek(base+start+2*row*k)
                        raw=src.read(count*k*2)
                        want_codes,want_scales=n0_row_reference(raw,k)
                        pack.seek(offset+idx["offset"]+row*k);codes=pack.read(count*k)
                        pack.seek(offset+idx["scales_offset"]+4*row);scales=pack.read(4*count)
                        if codes!=want_codes or scales!=want_scales:raise ValueError("N0 inconsistent with no adapter")
                        h.update(codes);h.update(scales);counts+=count*k;matrows+=count
                    check.append(dict(target=r["source"],shape=[n,k],chunk128CodeScaleSHA256=h.hexdigest()))
    assert len(check)==40 and counts==272629760
    path=out/"N0-no-adapter-int8.json"
    witness=dict(targets=40,rows=matrows,elements=counts,exactAllRowCodesAndFP32Scales=True,noGGUFShadow=True,zeroBytesIn40DensePoolStubs=True,
                 ref="Independent reconstruction from authenticated BF16 bytes; this is not engine-path attestation or proof of N1.",checks=check)
    with path.open("x",encoding="utf8") as f:json.dump(witness,f,ensure_ascii=False,indent=2)
    return sha(path)
def native_baseline(identity,out,role):
    import contextlib,runpy
    policy=REPORT/"V3原生单次标准输入绑定.json"
    if sha(regular(policy,ROOT))!="cba77972156a10285b158d007cb18626022b5a4bee118a62a77c876692527dd3":raise ValueError("fixed protocol")
    info=json.loads((ROOT/"reports/ML02/D2/续研20261223/技术预验证/原包O只读身份.json").read_bytes())
    engine=regular(ROOT/"runtime/basalt/rtx40-v0.3.14/basalt-rtx40-v0.3.14-windows-x64/bin/basalt.exe",ROOT)
    if not info["originalConfigurationIdentified"]:raise ValueError("original identity")
    candidate=role in ("oh","hr","hc1r");index=1
    if candidate:
        gate=regular(REPORT/"V3同源超连接单变量绑定.json",ROOT)
        if sha(gate)!=HC_POLICY:raise ValueError("new comparison binding")
        index=json.loads(gate.read_bytes())["newDevIndex"]
    if role in ("os","oh"):
        if role=="os" and sha(regular(REPORT/"V3原包O一次现场授权20261223T152314.json",ROOT))!=O_ONCE:raise ValueError("unbound owner decision")
        model=Path(info["package"]);size=info["bytes"];pin=info["fullSHA256"]
    else:
        if role not in ("n0r","hr","hc1r"):raise ValueError("baseline role")
        arm="hc1" if role=="hc1r" else ("hc" if candidate else "n0");sc,folder,_=STAGES[arm]
        rr=json.loads(regular(folder/"build-receipt.json",ROOT).read_bytes())
        model=regular(one_copy_path(rr["identity"][2]),LOCAL) if role=="hc1r" else regular(folder/"N0.basalt",ROOT)
        if role=="hc1r" and not(rr.get("onlyVendorOneCopy") and rr["all40TargetsAndScalesUnchanged"] and rr["headPayloadUnchanged"] and rr["physicalHcOverlaps"]==0 and rr["actualHcTensors"]==168 and rr["temporaryPack"]==str(model)):raise ValueError("unverified one-copy artifact")
        if rr["inputs"]!=BIND or not rr["requiredSectionsVerified"] or rr["scope"]!=sc:raise ValueError("wrong N0")
        if role=="hr" and not(rr.get("onlyAddedOwnHcFp8") and rr.get("all40TargetsAndScalesUnchanged") and rr.get("unchangedSections")==17):raise ValueError("unverified HC build")
        size=rr["packBytes"];pin=rr["packSHA256"]
    t=runpy.run_path(str(ROOT/"workers/ml02_text.py"));tok,enc=t["native"]()
    dev=ROOT/"reports/ML02/D2/续研20261223/技术预验证/development.json"
    manifest=json.loads((dev.parent/"开发分区清单.json").read_bytes());assert sha(regular(dev,ROOT))==manifest["dataDigests"]["development"]
    rows=json.loads(dev.read_bytes());row=rows[index];ids=t["inference_ids"](tok,enc,row["messages"]);assert 1<len(ids)<=448
    if candidate and any(t["inference_ids"](tok,enc,old["messages"])==ids for old in rows[:index]):raise ValueError("not a new development input")
    gen=json.loads((M/"generation_config.json").read_bytes());eos=gen["eos_token_id"];assert set(eos)=={248046,248044}
    args=[str(engine),"--serve","--model",str(model),"--max-context","512","--seed","42","--greedy","--spec","0","--prefill","64","--vram-reserve-mib","2048","--stop-eos","--eos-ids",",".join(map(str,eos))]
    with contextlib.ExitStack() as stack:
        for which,expected,n in ((engine,info["engineSHA256"],engine.stat().st_size),(model,pin,size)):
            f=stack.enter_context(locked(which))
            if os.fstat(f.fileno()).st_size!=n or hashlib.file_digest(f,"sha256").hexdigest()!=expected:raise ValueError("disk identity")
        # v0.3.14 walks absolute child PATH entries for exactly the two required cuBLAS names.
        # Reuse signed libraries already in the private training wheel. Original/system environment is untouched.
        libdir=regular(LOCAL/"venv/Lib/site-packages/torch/lib",LOCAL)
        deps={"cublasLt64_13.dll":"e1c26671801ecd435baf97c6e9cfe28196cf55005c2039356b48030b09ce5dd5","cublas64_13.dll":"5d083083cdd613577496791dd96d00fe3a78c955684b53ca46a8ffa3e0b1e170"}
        env=dict(os.environ);ahead=[engine.parent,*[Path(x) for x in env["PATH"].split(os.pathsep) if x]]
        for name,expected in deps.items():
            if any((d/name).exists() for d in ahead):raise ValueError("ambiguous native dependency")
            f=stack.enter_context(locked(regular(libdir/name,LOCAL)))
            if hashlib.file_digest(f,"sha256").hexdigest()!=expected:raise ValueError("native library mismatch")
        env["PATH"]+=os.pathsep+str(libdir)
        zero_proof=None
        if role in ("n0r","hr","hc1r"):
            tool_check();sys.path.insert(0,str(SOURCE/"tools"));from model_file import ModelFile
            mf=ModelFile(str(model),one_file=True);meta=json.loads(mf.read("meta"));i8=meta["dense_i8"]
            keys={f"blk.{i}.{name}.weight" for i in range(3,40,4) for name in ("attn_q","attn_k","attn_v","attn_output")}
            if not(i8["section"]=="dense_i8" and i8["scale"]=="fp32" and i8["only_copy"] and len(keys)==40 and keys<=set(i8["tensors"])):raise ValueError("N0 active index")
            # Reuse the full independent CPU comparison for this exact already rehashed N0, not an engine claim.
            witness=regular(REPORT/"N0-static-readback-20261223/N0-no-adapter-int8.json",ROOT)
            zero_proof=sha(witness)
            if (not candidate and pin!="d22ee3055641d50e3b7cb8809dcc416ae39247e96a0a0ee887f63e2fe5bf8e00") or zero_proof!="88ad22d77d74a3156342e29e6409252d27c33d563603cc3ecb1a956639cb7d78":raise ValueError("N0 numeric identity")
        with (out/"engine-stderr.txt").open("xb") as err:
            tic=time.monotonic();proc=subprocess.Popen(args,cwd=str(engine.parent.parent),env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
            output,stats=stdio_first(proc,ids,tic+60,out);elapsed=time.monotonic()-tic
    wire=(out/"request-stdin.bin").read_bytes();assert wire==("GEN 64 "+",".join(map(str,ids))+"\n").encode("ascii")
    if role in ("n0r","hr","hc1r"):
        prior=json.loads(regular(STAGES["oh" if candidate else "os"][1]/"technical-first-answer.json",ROOT).read_bytes())
        if prior["inputIDs"]!=ids or prior["probe"]!=row["id"]:raise ValueError("unmatched O/N0 prompt")
    answer=tok.decode(output,skip_special_tokens=True)
    (out/"technical-first-answer.json").write_text(json.dumps(dict(probe=row["id"],inputIDs=ids,outputIDs=output,answer=answer,stop=stats["finish"]),ensure_ascii=False),encoding="utf8")
    return dict(calls=1,successful=1,answerSaved=True,inputWireSHA256=hashlib.sha256(wire).hexdigest(),actualPromptCountVerified=True,modelSHA=pin,engineSHA=info["engineSHA256"],seconds=elapsed,stats=stats,stdoutPipeOnly=True,existingServiceUsed=False,modelServingSocket=False,normalQUIT=True,childOnlyCuBLAS=deps,zeroAdapterWitness=zero_proof)

def reply(v):print(json.dumps(v,separators=(",",":")),flush=True)
def job_env(role,tmp):
    keep=("SYSTEMROOT","WINDIR","COMSPEC","PATH","PATHEXT","PROGRAMDATA","PROGRAMFILES","PROGRAMFILES(X86)","SYSTEMDRIVE","USERPROFILE","LOCALAPPDATA","APPDATA","NUMBER_OF_PROCESSORS","PROCESSOR_ARCHITECTURE")
    env={k:os.environ[k] for k in keep if k in os.environ}
    win=Path(os.environ["SystemRoot"]);home=known_folder(0x28)
    env.update(USERPROFILE=str(home),LOCALAPPDATA=str(LOCAL.parent),APPDATA=str(known_folder(0x1a)),
               WINDIR=str(win),SystemRoot=str(win),SYSTEMDRIVE=win.drive,COMSPEC=str(win/"System32/cmd.exe"),
               PATH=os.pathsep.join(map(str,[PY.parent,win/"System32",win])),PATHEXT=".COM;.EXE;.BAT;.CMD",
               PROCESSOR_ARCHITECTURE="AMD64")
    env.update(CUDA_VISIBLE_DEVICES="-1" if role in ("n0","hc","hc1","env","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","gsuperbase","gbrief","gtask","gmap","gunit","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob") else "0",HF_HUB_OFFLINE="1",HF_DATASETS_OFFLINE="1",TRANSFORMERS_OFFLINE="1",DO_NOT_TRACK="1",HF_HUB_DISABLE_TELEMETRY="1",UNSLOTH_DISABLE_STATISTICS="1",WANDB_MODE="disabled",HF_HOME=str(tmp/"hf"),TORCHINDUCTOR_CACHE_DIR=str(tmp/"inductor"),TRITON_CACHE_DIR=str(tmp/"triton"),UNSLOTH_COMPILE_LOCATION=str(tmp/"unsloth"),UNSLOTH_OFFLOAD_DISK_DIR=str(tmp/"spill"),OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",TEMP=str(tmp),TMP=str(tmp))
    if role in ("v2p","v2s","v2w","v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel"):env.update(ACCELERATE_INIT_INCLUDE_BUFFERS="1",UNSLOTH_DISABLE_CPU_FALLBACK="1")
    if role in ("v2s","v2w","v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel"):env.update(UNSLOTH_OFFLOAD_HOST_LIMIT="2GiB" if role in ("v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","v2probe130",'v2shared14',*MICRO_SPECS,*AA_ROLES) else "4GiB",UNSLOTH_OFFLOAD_DISK_INPLACE="0")
    if role in ("v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel"):env.update(UNSLOTH_RETURN_LOGITS="1",TRITON_CACHE_DIR="triton")  # same consumer for every training batch; audited on the first real batch
    if role in ("g0eager","g1eager","g0panel"):env["UNSLOTH_COMPILE_DISABLE"]="1"
    return env

def protocol():
    if sys.flags.optimize:raise RuntimeError("assertions")
    kid=None;end=time.monotonic()+4.;wall=time.time()+4.;last=time.monotonic()
    def watchdog():
        while True:
            if time.monotonic()>=end or time.time()>=wall or time.monotonic()-last>5:os._exit(9)
            time.sleep(.1)
    root=Path.cwd();threading.Thread(target=watchdog,daemon=True).start()
    with (root/"worker.lock").open("a+b") as lease:
        msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
        m=json.loads(sys.stdin.buffer.readline(2048));ident=m["identity"]
        matches=[k for k,v in STAGES.items() if k!="v2" and v[0]==m.get("scope")]
        if len(matches)!=1:return
        role=matches[0];scope,out,_=STAGES[role]
        if not (len(ident)==4 and ident[2]==root.name and in_job(ident[2]) and m["command"]=="bind" and m["scope"]==scope and m["inputs"]==BIND and m["margin"]==600):return
        end=min(time.monotonic()+m["budget"],time.monotonic()+m["until"]-time.time());wall=m["until"]
        reply({"ready":ident})
        while True:
            m=json.loads(sys.stdin.buffer.readline(2048));last=time.monotonic()
            if m.get("identity")!=ident or m.get("command")=="exit":return
            if m.get("command")=="start" and kid is None:
                if end-last<=600:raise ValueError("margin")
                regular(out.parent,ROOT);out.mkdir(exist_ok=False); tmp=LOCAL/("scratch-"+ident[2]);tmp.mkdir(mode=0o700,exist_ok=False)
                if role in ("v2s","v2w","v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel"):(tmp/"spill").mkdir(exist_ok=False)
                env=job_env(role,tmp)
                with (out/"build-status.txt").open("xb") as log:
                    kid=subprocess.Popen([str(PY),"-I","-B",str(Path(__file__).resolve()),"--inside-job",role,json.dumps(ident,separators=(",",":"))],cwd=str(tmp if role in ("v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel") else out),env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
                reply({"started":ident});continue
            if m.get("command")!="poll" or kid is None:return
            rc=kid.poll();o={"identity":ident,"state":"busy" if rc is None else "ready" if rc==0 else "error"}
            if rc not in (None,0):o["exitCode"]=int(rc)
            if rc==0:o["receipt"]=sha(out/"build-receipt.json")
            reply(o)
if __name__=="__main__":
    if sys.argv[1:2]==["--inside-job"]:
        role=sys.argv[2];ident=json.loads(sys.argv[3]);scope,out,_=STAGES[role]
        owned_cwd=regular(LOCAL/("scratch-"+ident[2]),LOCAL) if role in ("v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel") else out
        if sys.flags.optimize or not in_job(ident[2]) or Path(sys.executable).resolve()!=PY.resolve() or Path.cwd()!=owned_cwd:raise RuntimeError("bound helper")
        if role in ("n0","hc","hc1"):build(ident,role)
        else:
            if role in ("g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","gsuperbase","gbrief","gtask","gmap","gunit","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob"):
                if os.environ.get("CUDA_VISIBLE_DEVICES")!="-1":raise ValueError("not CPU only")
                data=portable_cpu_reference(ident,out,role)
            elif role=="env":
                if os.environ.get("CUDA_VISIBLE_DEVICES")!="-1" or not in_job(ident[2]):raise ValueError("CPU-only controlled environment")
                import torch,transformers,peft,gguf,triton,accelerate
                if torch.cuda.is_initialized():raise ValueError("CUDA initialized by CPU probe")
                v=torch.tensor([2.0],requires_grad=True);(v*v).sum().backward()
                if v.grad.item()!=4.0:raise ValueError("CPU autograd")
                data=dict(realChildInterpreter=sys.version.split()[0],sameJobAndEnvironment=True,cudaInitialized=False,
                          CPUOnly=True,weightsRead=False,modelLoads=0,promptCalls=0,optimizerSteps=0,
                          torch=torch.__version__,transformers=transformers.__version__,peft=peft.__version__,triton=triton.__version__)
            elif role in ("v2p","v2s","v2w","v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel"):
                if role in ("v2s","v2w","v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel"):
                    if role in ("v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","v2probe130",'v2shared14',*MICRO_SPECS,*AA_ROLES) and sha(regular(ROOT/"reports/ML02/D4/同说明16步低内存入场_固定方案.json",ROOT))!=ALIGNED_LOW:raise ValueError("unbound 2GiB host profile")
                    control=REPORT/"V2独立SSD补验绑定.json"
                    if sha(regular(control,ROOT))!="0786f9ed84322a74c819ba5b04e492b57501844e3e147a4c8f185135ac9d97fe" or os.environ.get("UNSLOTH_OFFLOAD_HOST_LIMIT")!=("2GiB" if role in ("v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","v2probe130",'v2shared14',*MICRO_SPECS,*AA_ROLES) else "4GiB") or os.environ.get("UNSLOTH_OFFLOAD_DISK_INPLACE")!="0":
                        raise ValueError("SSD policy not bound")
                    regular(Path(os.environ["UNSLOTH_OFFLOAD_DISK_DIR"]),LOCAL/("scratch-"+ident[2]))
                ceiling=None
                if role in ("v2w","v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel"):
                    capfile=REPORT/"V2单进程工作集补验绑定.json"
                    if sha(regular(capfile,ROOT))!="672f106aa90def9a656f3e9debd628e9a11a6f2d81deb43521d8512e12988f79":raise ValueError("resident policy pin")
                    ceiling=limit_own_resident_pages(json.loads(capfile.read_bytes())["currentChildOnlyWorkingSetBytes"])
                    print("ML02 child hard RSS limit read back:",ceiling,flush=True)
                if role in ("v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel") and sha(regular(REPORT/"V2精确适配位置绑定.json",ROOT))!="2d51d895fcc3af8d0597c7812e7f30632bd805b5f1ffea1246b5a523f46be403":raise ValueError("QSA selector policy")
                if role in ("v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel") and sha(regular(REPORT/"V2原生检查点与模块驻留绑定.json",ROOT))!="96e2acce03912f89e36ef6d12ea49e07c7c6b0f55de755b1a15b65b448bf9769":raise ValueError("checkpoint/residency policy")
                data=active_mapping(ident,out,exact_lora=role in ("v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel"),checkpointed=role in ("v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel"),training_role=role if role in ("v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel") else None,probe130=role=="v2probe130",probeShared=role=="v2shared14")
                if ceiling:data["ownHardRSSLimitReadbackBytes"]=ceiling
            elif role in ("os","n0r","oh","hr","hc1r"):data=native_baseline(ident,out,role)
            else:raise ValueError("archived role")
            data.update(identity=ident,scope=scope,inputs=BIND)
            (out/"build-receipt.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    elif len(sys.argv)==1:protocol()
    else:raise SystemExit(2)
