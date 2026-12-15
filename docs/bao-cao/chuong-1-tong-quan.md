# ChÆ°Æ¡ng 1. Tá»•ng quan

## 1.1. Giá»›i thiá»‡u Ä‘á» tÃ i

### 1.1.1. Bá»‘i cáº£nh

Trong váº­n hÃ nh thá»±c táº¿, káº» táº¥n cÃ´ng ngÃ y cÃ ng Ã­t dÃ¹ng mÃ£ Ä‘á»™c tá»± viáº¿t mÃ  táº­n
dá»¥ng chÃ­nh cÃ¡c cÃ´ng cá»¥ sáºµn cÃ³ cá»§a há»‡ Ä‘iá»u hÃ nh Windows â€” `schtasks`,
PowerShell, hay Ä‘Æ¡n giáº£n lÃ  má»™t tÃ i khoáº£n há»£p lá»‡ Ä‘Ã£ bá»‹ lá»™ máº­t kháº©u â€” Ä‘á»ƒ
thá»±c hiá»‡n hÃ nh vi xÃ¢m nháº­p, duy trÃ¬ quyá»n truy cáº­p vÃ  di chuyá»ƒn trong máº¡ng.
CÃ¡ch lÃ m nÃ y Ä‘Æ°á»£c cá»™ng Ä‘á»“ng an ninh máº¡ng gá»i lÃ  "sá»‘ng nhá» vÃ o cÃ´ng cá»¥ sáºµn
cÃ³" (living-off-the-land); dá»± Ã¡n LOLBAS tá»•ng há»£p má»™t danh sÃ¡ch cÃ´ng khai
cÃ¡c tiáº¿n trÃ¬nh, script vÃ  thÆ° viá»‡n há»£p lá»‡ cá»§a Windows cÃ³ thá»ƒ bá»‹ lá»£i dá»¥ng
theo cÃ¡ch nÃ y ([6]). Do thao tÃ¡c nhÃ¬n giá»‘ng hoáº¡t
Ä‘á»™ng quáº£n trá»‹ bÃ¬nh thÆ°á»ng, cÃ¡c há»‡ thá»‘ng cáº£nh bÃ¡o dá»±a trÃªn luáº­t cá»‘ Ä‘á»‹nh â€”
vá»‘n so khá»›p theo máº«u Ä‘Ã£ biáº¿t trÆ°á»›c â€” thÆ°á»ng bá» sÃ³t. Trong pháº¡m vi 8 ká»¹
thuáº­t cá»§a Ä‘á» tÃ i (má»¥c 1.3.3), nhiá»u hÃ nh vi cÅ©ng dÃ¹ng tiáº¿n trÃ¬nh há»‡ thá»‘ng
há»£p lá»‡ theo Ä‘Ãºng tinh tháº§n living-off-the-land â€” vÃ­ dá»¥ `certutil.exe` hay
`bitsadmin.exe` Ä‘á»ƒ táº£i cÃ´ng cá»¥ (T1105), `schtasks.exe` Ä‘á»ƒ táº¡o tÃ¡c vá»¥ háº¹n
giá» (T1053.005) â€” Ä‘á»u lÃ  cÃ¡c tiáº¿n trÃ¬nh cÃ³ tÃªn trong danh sÃ¡ch LOLBAS
([6]).

Äá»ƒ phÃ¡t hiá»‡n, chuyÃªn viÃªn cá»§a Trung tÃ¢m Ä‘iá»u hÃ nh an ninh (Security
Operations Center â€” SOC) cáº§n má»™t khung tham chiáº¿u chung Ä‘á»ƒ Ä‘áº·t giáº£ thuyáº¿t
vá» hÃ nh vi táº¥n cÃ´ng. MITRE ATT&CK lÃ  khung tri thá»©c cÃ´ng khai, mÃ´ táº£ cÃ¡c
chiáº¿n thuáº­t (tactic, tá»©c giai Ä‘oáº¡n táº¥n cÃ´ng) vÃ  ká»¹ thuáº­t (technique, cÃ¡ch
thá»±c hiá»‡n cá»¥ thá»ƒ) mÃ  káº» táº¥n cÃ´ng thÆ°á»ng dÃ¹ng, Ä‘Æ°á»£c xÃ¢y dá»±ng tá»« quan sÃ¡t cÃ¡c
cuá»™c táº¥n cÃ´ng tháº­t ([8]). Theo nhÃ³m phÃ¡t triá»ƒn khung nÃ y,
ATT&CK ra Ä‘á»i nháº±m táº¡o má»™t ngÃ´n ngá»¯ chung, cá»¥ thá»ƒ á»Ÿ má»©c hÃ nh vi quan sÃ¡t
Ä‘Æ°á»£c, Ä‘á»ƒ cÃ¡c Ä‘á»™i phÃ²ng thá»§ cÃ³ thá»ƒ trao Ä‘á»•i vÃ  so sÃ¡nh kháº£ nÄƒng phÃ¡t hiá»‡n
vá»›i nhau ([14]). Vá»›i má»™t há»‡ thá»‘ng cáº£nh bÃ¡o thÃ´ng thÆ°á»ng,
chuyÃªn viÃªn SOC pháº£i tá»± chá»n ká»¹ thuáº­t trong ATT&CK phÃ¹ há»£p vá»›i dáº¥u hiá»‡u
Ä‘ang tháº¥y, rá»“i thá»§ cÃ´ng lá»c log Ä‘á»ƒ kiá»ƒm tra giáº£ thuyáº¿t Ä‘Ã³ cÃ³ Ä‘Ãºng khÃ´ng.
Quy trÃ¬nh nÃ y tá»‘n nhiá»u thá»i gian vÃ  Ä‘Ã²i há»i ngÆ°á»i thá»±c hiá»‡n cÃ³ kinh nghiá»‡m
phÃ¢n tÃ­ch log.

### 1.1.2. Ã tÆ°á»Ÿng cá»§a Ä‘á» tÃ i

NhÃ³m Ä‘áº·t váº¥n Ä‘á» xÃ¢y dá»±ng má»™t AI Agent há»— trá»£ con ngÆ°á»i thá»±c hiá»‡n cÃ¡c bÆ°á»›c
trÃªn. Trong thiáº¿t káº¿ cá»§a nhÃ³m, cÃ¡c ká»¹ thuáº­t ATT&CK nghi ngá» (á»©ng viÃªn) khÃ´ng
do mÃ´ hÃ¬nh ngÃ´n ngá»¯ tá»± nghÄ© ra, mÃ  do chÆ°Æ¡ng trÃ¬nh Python tÃ­nh toÃ¡n trá»±c
tiáº¿p: so khá»›p chuá»—i hÃ nh vi cá»§a má»™t phiÃªn lÃ m viá»‡c vá»›i cÃ¡c máº«u Ä‘Ã£ há»c tá»« log
táº¥n cÃ´ng, rá»“i tra cá»©u dáº¥u váº¿t báº¯t buá»™c trong log báº±ng DuckDB. MÃ´ hÃ¬nh ngÃ´n
ngá»¯ nhá» (Small Language Model â€” SLM, khoáº£ng 3â€“4 tá»· tham sá»‘) chá»‰ tham gia á»Ÿ
bÆ°á»›c Ä‘iá»u tra sÃ¢u hÆ¡n: chá»n cÃ´ng cá»¥ tra cá»©u thÃªm thÃ´ng tin xung quanh á»©ng
viÃªn mÃ  chÆ°Æ¡ng trÃ¬nh Ä‘Ã£ xÃ¡c Ä‘á»‹nh, Ä‘á»ƒ tÄƒng hoáº·c giáº£m Ä‘á»™ tin cáº­y trÆ°á»›c khi Ä‘i
Ä‘áº¿n káº¿t luáº­n. VÃ¬ SLM cÃ³ thá»ƒ cháº¡y trá»±c tiáº¿p trÃªn mÃ¡y thÃ´ng qua Ollama ([9]) mÃ  khÃ´ng cáº§n GPU rá»i, agent cÃ³ thá»ƒ hoáº¡t Ä‘á»™ng cá»¥c bá»™, log
khÃ´ng pháº£i gá»­i ra dá»‹ch vá»¥ bÃªn ngoÃ i â€” má»™t yÃªu cáº§u quan trá»ng khi lÃ m viá»‡c
vá»›i dá»¯ liá»‡u nháº¡y cáº£m nhÆ° log há»‡ thá»‘ng. Tuy nhiÃªn mÃ´ hÃ¬nh ngÃ´n ngá»¯ nhá» dá»… suy
luáº­n sai hoáº·c "áº£o giÃ¡c" (hallucination) hÆ¡n mÃ´ hÃ¬nh lá»›n, nÃªn nhÃ³m khÃ´ng láº¥y
tháº³ng káº¿t luáº­n cá»§a mÃ´ hÃ¬nh mÃ  báº¯t buá»™c chÆ°Æ¡ng trÃ¬nh (khÃ´ng pháº£i mÃ´ hÃ¬nh)
pháº£i kiá»ƒm tra láº¡i báº±ng chá»©ng trong log trÆ°á»›c khi cháº¥p nháº­n báº¥t ká»³ káº¿t luáº­n
nÃ o.

## 1.2. TÃ¬nh hÃ¬nh nghiÃªn cá»©u vÃ  cÃ´ng cá»¥ liÃªn quan

### 1.2.1. PhÃ¡t hiá»‡n dá»±a trÃªn luáº­t vÃ  SIEM

Há»‡ thá»‘ng quáº£n lÃ½ thÃ´ng tin vÃ  sá»± kiá»‡n an ninh (Security Information and
Event Management â€” SIEM) lÃ  cÃ´ng cá»¥ phá»• biáº¿n nháº¥t hiá»‡n nay Ä‘á»ƒ gom log tá»«
nhiá»u nguá»“n vÃ  cáº£nh bÃ¡o theo luáº­t. Háº¡n cháº¿ chung cá»§a cÃ¡ch tiáº¿p cáº­n nÃ y lÃ 
luáº­t tÄ©nh: má»™t luáº­t chá»‰ báº¯t Ä‘Æ°á»£c hÃ nh vi Ä‘Ãºng nhÆ° nÃ³ Ä‘Æ°á»£c viáº¿t ra, nÃªn vá»«a
dá»… bá» sÃ³t biáº¿n thá»ƒ má»›i, vá»«a dá»… bÃ¡o nháº§m khi hÃ nh vi há»£p lá»‡ trÃ¹ng máº«u. Viá»‡c
viáº¿t vÃ  báº£o trÃ¬ luáº­t cÅ©ng cáº§n chuyÃªn gia cÃ³ kinh nghiá»‡m, vÃ  má»—i SIEM thÆ°á»ng
cÃ³ cÃº phÃ¡p truy váº¥n riÃªng, khiáº¿n luáº­t viáº¿t cho há»‡ thá»‘ng nÃ y khÃ³ mang sang
há»‡ thá»‘ng khÃ¡c.

Má»™t hÆ°á»›ng chuáº©n hÃ³a luáº­t Ä‘Æ°á»£c cá»™ng Ä‘á»“ng an ninh máº¡ng dÃ¹ng rá»™ng rÃ£i lÃ  Sigma
â€” má»™t Ä‘á»‹nh dáº¡ng luáº­t phÃ¡t hiá»‡n tá»•ng quÃ¡t, viáº¿t dÆ°á»›i dáº¡ng YAML, khÃ´ng gáº¯n
vá»›i riÃªng má»™t SIEM nÃ o mÃ  cÃ³ thá»ƒ chuyá»ƒn Ä‘á»•i sang cÃº phÃ¡p truy váº¥n cá»§a nhiá»u
há»‡ thá»‘ng khÃ¡c nhau ([11]). Hayabusa lÃ  cÃ´ng cá»¥ mÃ£ nguá»“n má»Ÿ
cá»§a Yamato Security, cháº¡y cÃ¡c luáº­t Sigma trá»±c tiáº¿p trÃªn file log Windows
(.evtx) Ä‘á»ƒ dá»±ng dÃ²ng thá»i gian sá»± kiá»‡n vÃ  cáº£nh bÃ¡o, khÃ´ng cáº§n triá»ƒn khai
SIEM Ä‘áº§y Ä‘á»§ ([15]). NhÃ³m dÃ¹ng Hayabusa cháº¡y bá»™
luáº­t Sigma lÃ m Ä‘Æ°á»ng ná»n (baseline) Ä‘á»ƒ so sÃ¡nh vá»›i agent cá»§a mÃ¬nh á»Ÿ ChÆ°Æ¡ng
3, vÃ¬ Ä‘Ã¢y lÃ  cÃ¡ch phÃ¡t hiá»‡n dá»±a trÃªn luáº­t tiÃªu biá»ƒu vÃ  sáºµn cÃ³ nháº¥t cho log
Windows.

### 1.2.2. MÃ´ hÃ¬nh ngÃ´n ngá»¯ trong váº­n hÃ nh an ninh

Má»™t kháº£o sÃ¡t gáº§n Ä‘Ã¢y vá» á»©ng dá»¥ng mÃ´ hÃ¬nh ngÃ´n ngá»¯ lá»›n trong SOC ghi nháº­n
cÃ¡c mÃ´ hÃ¬nh nÃ y Ä‘ang Ä‘Æ°á»£c dÃ¹ng há»— trá»£ phÃ¢n tÃ­ch log, phÃ¡t hiá»‡n báº¥t thÆ°á»ng
vÃ  phÃ¢n loáº¡i cáº£nh bÃ¡o; trong Ä‘Ã³ hai há» mÃ´ hÃ¬nh Ä‘Æ°á»£c dÃ¹ng nhiá»u nháº¥t lÃ  BERT
vÃ  GPT â€” BERT nhá» kháº£ nÄƒng phÃ¢n loáº¡i dá»±a trÃªn hiá»ƒu ngá»¯ cáº£nh hai chiá»u, cÃ²n
GPT (pháº§n lá»›n chá»‰ truy cáº­p Ä‘Æ°á»£c qua API tráº£ phÃ­ cá»§a nhÃ  cung cáº¥p Ä‘Ã¡m mÃ¢y)
nhá» kháº£ nÄƒng há»c trong ngá»¯ cáº£nh (in-context learning) vÃ  dá»… káº¿t há»£p vá»›i ká»¹
thuáº­t truy xuáº¥t tÄƒng cÆ°á»ng (RAG) hay agent. Kháº£o sÃ¡t nÃ y cÅ©ng xem hiá»‡n
tÆ°á»£ng mÃ´ hÃ¬nh tráº£ lá»i sai nhÆ°ng nghe há»£p lÃ½ (hallucination) lÃ  má»™t háº¡n cháº¿
Ä‘Ã£ biáº¿t, vÃ  RAG lÃ  má»™t hÆ°á»›ng giáº£m thiá»ƒu Ä‘ang Ä‘Æ°á»£c nghiÃªn cá»©u ([4]). Má»™t nghiÃªn cá»©u thá»±c nghiá»‡m khÃ¡c, theo dÃµi 3.090 cÃ¢u há»i cá»§a
45 chuyÃªn viÃªn táº¡i má»™t cÃ´ng ty giÃ¡m sÃ¡t an ninh thuÃª ngoÃ i gá»­i cho má»™t mÃ´
hÃ¬nh GPT-4 ná»™i bá»™ trong 10 thÃ¡ng, ghi nháº­n mÃ´ hÃ¬nh Ä‘Æ°á»£c dÃ¹ng nhÆ° cÃ´ng cá»¥ há»—
trá»£ suy nghÄ© cho cÃ¡c viá»‡c á»Ÿ má»©c tháº¥p (tra cá»©u lá»‡nh, viáº¿t láº¡i vÄƒn báº£n),
chuyÃªn viÃªn luÃ´n tá»± giá»¯ quyáº¿t Ä‘á»‹nh cuá»‘i cÃ¹ng; nhÃ³m nghiÃªn cá»©u tá»± nháº­n á»Ÿ
pháº§n háº¡n cháº¿ lÃ  khÃ´ng cÃ³ sá»‘ Ä‘o khÃ¡ch quan vá» hiá»‡u nÄƒng, trong Ä‘Ã³ cÃ³ Ä‘á»™
chÃ­nh xÃ¡c cÃ¢u tráº£ lá»i cá»§a mÃ´ hÃ¬nh ([12]).

Hai nghiÃªn cá»©u trÃªn cho tháº¥y má»™t khoáº£ng trá»‘ng: pháº§n lá»›n cÃ¡ch dÃ¹ng mÃ´ hÃ¬nh
ngÃ´n ngá»¯ trong SOC hiá»‡n nay lÃ  há»— trá»£ con ngÆ°á»i qua mÃ´ hÃ¬nh lá»›n cháº¡y trÃªn
Ä‘Ã¡m mÃ¢y, vÃ  viá»‡c kiá»ƒm tra láº¡i cÃ¢u tráº£ lá»i cá»§a mÃ´ hÃ¬nh (náº¿u cÃ³) váº«n do con
ngÆ°á»i thá»±c hiá»‡n thá»§ cÃ´ng, chÆ°a cÃ³ cÆ¡ cháº¿ báº¯t buá»™c, tá»± Ä‘á»™ng. Äá» tÃ i cá»§a nhÃ³m
thá»­ má»™t hÆ°á»›ng khÃ¡c: dÃ¹ng mÃ´ hÃ¬nh **nhá»**, cháº¡y cá»¥c bá»™, vÃ  báº¯t buá»™c má»i káº¿t
luáº­n cá»§a mÃ´ hÃ¬nh pháº£i qua bÆ°á»›c kiá»ƒm chá»©ng tá»± Ä‘á»™ng báº±ng dáº¥u váº¿t log, do code
thá»±c hiá»‡n Ä‘á»™c láº­p vá»›i mÃ´ hÃ¬nh chá»© khÃ´ng pháº£i con ngÆ°á»i tá»± xem láº¡i.

### 1.2.3. Agent gá»i cÃ´ng cá»¥ vÃ  háº¡n cháº¿ dá»¯ liá»‡u cÃ´ng khai

Theo kháº£o sÃ¡t cá»§a Habibzadeh vÃ  cá»™ng sá»± [4], trong ngá»¯ cáº£nh SOC, má»™t
"agent" Ä‘Æ°á»£c hiá»ƒu lÃ  mÃ´ hÃ¬nh ngÃ´n ngá»¯ Ä‘Æ°á»£c trang bá»‹ thÃªm cÃ´ng cá»¥ bÃªn ngoÃ i
Ä‘á»ƒ thá»±c hiá»‡n cÃ¡c tÃ¡c vá»¥ phá»©c táº¡p, Ä‘Ã³ng vai trÃ² Ä‘iá»u phá»‘i nhiá»u bÆ°á»›c thay vÃ¬
chá»‰ tráº£ lá»i má»™t cÃ¢u há»i Ä‘Æ¡n láº»; kháº£o sÃ¡t cÅ©ng ghi nháº­n cÃ¡c mÃ´ hÃ¬nh há» GPT
Ä‘Æ°á»£c dÃ¹ng nhiá»u má»™t pháº§n nhá» kháº£ nÄƒng káº¿t há»£p tá»‘t vá»›i agent, ká»¹ thuáº­t truy
xuáº¥t tÄƒng cÆ°á»ng (RAG) vÃ  há»‡ nhiá»u agent. CÃ¹ng kháº£o sÃ¡t nÃ y cÅ©ng chá»‰ ra má»™t
trá»Ÿ ngáº¡i áº£nh hÆ°á»Ÿng trá»±c tiáº¿p tá»›i Ä‘á» tÃ i: do lo ngáº¡i vá» báº£o máº­t vÃ  tÃ­nh nháº¡y
cáº£m cá»§a dá»¯ liá»‡u an ninh, nhiá»u tá»• chá»©c khÃ´ng cÃ´ng bá»‘ dá»¯ liá»‡u log hay sá»± cá»‘
tháº­t cá»§a mÃ¬nh, khiáº¿n nguá»“n dá»¯ liá»‡u cÃ´ng khai cho lÄ©nh vá»±c nÃ y cÃ²n khan
hiáº¿m. ÄÃ¢y lÃ  má»™t pháº§n lÃ½ do Ä‘á» tÃ i pháº£i tá»± thu tháº­p vÃ  gÃ¡n nhÃ£n dá»¯ liá»‡u
huáº¥n luyá»‡n thay vÃ¬ dÃ¹ng má»™t bá»™ dá»¯ liá»‡u cÃ´ng khai cÃ³ sáºµn (ChÆ°Æ¡ng 2, má»¥c
2.6), vÃ  cÅ©ng lÃ  má»™t lÃ½ do Ä‘á»ƒ chá»n agent cháº¡y cá»¥c bá»™ báº±ng SLM qua Ollama
thay vÃ¬ gá»­i log ra má»™t dá»‹ch vá»¥ mÃ´ hÃ¬nh lá»›n bÃªn ngoÃ i (má»¥c 1.1.2).

## 1.3. Nhiá»‡m vá»¥ Ä‘á»“ Ã¡n

### 1.3.1. TÃ­nh cáº¥p thiáº¿t

Má»¥c 1.1 vÃ  1.2 cho tháº¥y hai hÆ°á»›ng Ä‘ang tá»“n táº¡i song song nhÆ°ng chÆ°a káº¿t
há»£p: phÃ¡t hiá»‡n dá»±a trÃªn luáº­t (nhÆ° Sigma/Hayabusa) minh báº¡ch, cháº¡y nhanh,
nhÆ°ng cá»©ng nháº¯c vÃ  cáº§n chuyÃªn gia duy trÃ¬; phÃ¡t hiá»‡n dá»±a trÃªn mÃ´ hÃ¬nh ngÃ´n
ngá»¯ linh hoáº¡t hÆ¡n nhÆ°ng pháº§n lá»›n dÃ¹ng mÃ´ hÃ¬nh lá»›n qua Ä‘Ã¡m mÃ¢y vÃ  thiáº¿u bÆ°á»›c
kiá»ƒm chá»©ng tá»± Ä‘á»™ng. Vá»›i má»™t nhÃ³m nhá» khÃ´ng cÃ³ ngÃ¢n sÃ¡ch triá»ƒn khai SIEM
thÆ°Æ¡ng máº¡i hay gá»i API mÃ´ hÃ¬nh lá»›n liÃªn tá»¥c, vÃ  vá»›i yÃªu cáº§u khÃ´ng gá»­i log
ra ngoÃ i, cáº§n má»™t cÃ¡ch tiáº¿p cáº­n vá»«a táº­n dá»¥ng Ä‘Æ°á»£c kháº£ nÄƒng suy luáº­n theo
ngá»¯ cáº£nh cá»§a mÃ´ hÃ¬nh ngÃ´n ngá»¯, vá»«a giá»¯ Ä‘Æ°á»£c tÃ­nh minh báº¡ch, cÃ³ thá»ƒ kiá»ƒm
chá»©ng cá»§a phÃ¡t hiá»‡n dá»±a trÃªn luáº­t. ÄÃ¢y lÃ  lÃ½ do nhÃ³m chá»n xÃ¢y dá»±ng agent
dÃ¹ng SLM cháº¡y cá»¥c bá»™, káº¿t há»£p bÆ°á»›c kiá»ƒm chá»©ng báº±ng dáº¥u váº¿t báº¯t buá»™c.

### 1.3.2. Má»¥c tiÃªu

Äá»“ Ã¡n hÆ°á»›ng tá»›i 6 má»¥c tiÃªu cá»¥ thá»ƒ:

1. TÃ¬m hiá»ƒu khung MITRE ATT&CK vÃ  cÃ¡c sá»± kiá»‡n log Sysmon, PowerShell liÃªn
   quan Ä‘áº¿n 8 ká»¹ thuáº­t táº¥n cÃ´ng trong pháº¡m vi Ä‘á» tÃ i.
2. XÃ¢y dá»±ng bá»™ dá»¯ liá»‡u gá»“m log táº¥n cÃ´ng Ä‘Ã£ gÃ¡n nhÃ£n vÃ  log sá»­ dá»¥ng bÃ¬nh
   thÆ°á»ng.
3. Tá»± viáº¿t agent báº±ng Python, khÃ´ng dÃ¹ng framework dá»±ng sáºµn, cÃ¹ng cÃ¡c cÃ´ng
   cá»¥ tra cá»©u log vÃ  tri thá»©c ATT&CK cáº§n thiáº¿t cho viá»‡c Ä‘iá»u tra.
4. XÃ¢y dá»±ng bÆ°á»›c kiá»ƒm chá»©ng: káº¿t luáº­n chá»‰ Ä‘Æ°á»£c cháº¥p nháº­n khi log cÃ³ dáº¥u váº¿t
   Ä‘Ãºng vá»›i ká»¹ thuáº­t Ä‘Ã³.
5. Ná»‘i cÃ¡c phÃ¡t hiá»‡n rá»i ráº¡c thÃ nh chuá»—i táº¥n cÃ´ng theo tÃ i khoáº£n, mÃ¡y, tiáº¿n
   trÃ¬nh vÃ  thá»i gian.
6. So sÃ¡nh 4 mÃ´ hÃ¬nh nhá» thuá»™c 4 há» khÃ¡c nhau, vÃ  so sÃ¡nh káº¿t quáº£ trÆ°á»›c/sau
   khi fine-tune.

### 1.3.3. Äá»‘i tÆ°á»£ng vÃ  pháº¡m vi nghiÃªn cá»©u

**Äá»‘i tÆ°á»£ng nghiÃªn cá»©u:** log Sysmon (Microsoft-Windows-Sysmon/Operational)
([7]) vÃ  log PowerShell Script Block Logging (Event ID
4104) trÃªn Windows 10/11; cÃ¡c mÃ´ hÃ¬nh ngÃ´n ngá»¯ nhá» khoáº£ng 3â€“4 tá»· tham sá»‘
cháº¡y qua Ollama ([9]).

**Pháº¡m vi nghiÃªn cá»©u:** Ä‘á» tÃ i giá»›i háº¡n á»Ÿ 8 ká»¹ thuáº­t MITRE ATT&CK, chá»n theo
cÃ¡c giai Ä‘oáº¡n cá»§a má»™t chuá»—i táº¥n cÃ´ng Ä‘iá»ƒn hÃ¬nh trÃªn Windows, tá»« lÃºc xÃ¢m
nháº­p Ä‘áº¿n lÃºc xÃ³a dáº¥u váº¿t:

| Giai Ä‘oáº¡n | Ká»¹ thuáº­t ATT&CK | HÃ nh vi |
|---|---|---|
| XÃ¢m nháº­p | T1105 Ingress Tool Transfer | Táº£i cÃ´ng cá»¥ táº¥n cÃ´ng vá» mÃ¡y |
| Thá»±c thi | T1059.001 PowerShell | Cháº¡y lá»‡nh PowerShell áº©n, mÃ£ hÃ³a |
| BÃ¡m trá»¥ | T1053.005 Scheduled Task | Táº¡o tÃ¡c vá»¥ tá»± cháº¡y chÆ°Æ¡ng trÃ¬nh |
| BÃ¡m trá»¥ | T1547.001 Registry Run Keys | ThÃªm chÆ°Æ¡ng trÃ¬nh vÃ o khÃ³a Run Ä‘á»ƒ tá»± khá»Ÿi Ä‘á»™ng |
| BÃ¡m trá»¥ | T1136.001 Create Account | Táº¡o tÃ i khoáº£n cá»¥c bá»™ má»›i |
| ÄÃ¡nh cáº¯p Ä‘Äƒng nháº­p | T1003.001 LSASS Memory | Äá»c bá»™ nhá»› LSASS Ä‘á»ƒ láº¥y thÃ´ng tin Ä‘Äƒng nháº­p |
| Lan rá»™ng | T1021.001 Remote Desktop | ÄÄƒng nháº­p sang mÃ¡y khÃ¡c qua RDP |
| XÃ³a dáº¥u váº¿t | T1070.001 Clear Event Logs | XÃ³a log Windows |

TÃ¡m ká»¹ thuáº­t nÃ y Ä‘Æ°á»£c chá»n theo thá»© tá»± thÆ°á»ng gáº·p cá»§a má»™t chuá»—i táº¥n cÃ´ng
Ä‘iá»ƒn hÃ¬nh trÃªn Windows, khÃ´ng pháº£i chá»n ngáº«u nhiÃªn trong hÆ¡n 200 ká»¹ thuáº­t
cá»§a khung ATT&CK: tá»« cÃ¡ch Ä‘Æ°a cÃ´ng cá»¥ vÃ o mÃ¡y náº¡n nhÃ¢n (T1105), cháº¡y lá»‡nh
Ä‘á»ƒ thá»±c thi mÃ£ (T1059.001), hai cÃ¡ch bÃ¡m trá»¥ phá»• biáº¿n (T1053.005,
T1547.001) vÃ  má»™t cÃ¡ch táº¡o thÃªm lá»‘i vÃ o (T1136.001), Ä‘áº¿n Ä‘Ã¡nh cáº¯p thÃ´ng tin
Ä‘Äƒng nháº­p (T1003.001), di chuyá»ƒn sang mÃ¡y khÃ¡c (T1021.001), vÃ  cuá»‘i cÃ¹ng lÃ 
xÃ³a dáº¥u váº¿t (T1070.001). Viá»‡c chá»n theo chuá»—i giai Ä‘oáº¡n nhÆ° váº­y giÃºp Ä‘á» tÃ i
cÃ³ dá»¯ liá»‡u Ä‘á»ƒ thá»­ nghiá»‡m bÆ°á»›c ná»‘i chuá»—i táº¥n cÃ´ng (má»¥c 1.3.2, má»¥c tiÃªu 5)
chá»© khÃ´ng chá»‰ phÃ¡t hiá»‡n tá»«ng sá»± kiá»‡n rá»i ráº¡c.

Äá» tÃ i chá»‰ lÃ m trÃªn log Windows (khÃ´ng lÃ m vá»›i log cloud, Linux hay lÆ°u
lÆ°á»£ng máº¡ng); agent chá»‰ Ä‘á»c log vÃ  xuáº¥t bÃ¡o cÃ¡o, khÃ´ng tá»± Ä‘á»™ng xá»­ lÃ½ hay
ngÄƒn cháº·n táº¥n cÃ´ng.

### 1.3.4. Ã nghÄ©a khoa há»c vÃ  thá»±c tiá»…n

**Vá» máº·t khoa há»c:** Ä‘á»“ Ã¡n gÃ³p pháº§n lÃ m rÃµ kháº£ nÄƒng vÃ  giá»›i háº¡n cá»§a mÃ´ hÃ¬nh
ngÃ´n ngá»¯ nhá» khi dÃ¹ng lÃ m cÃ´ng cá»¥ suy luáº­n trong má»™t vÃ²ng láº·p Ä‘iá»u tra cÃ³
kiá»ƒm chá»©ng báº±ng báº±ng chá»©ng báº¯t buá»™c, thay vÃ¬ Ä‘á»ƒ mÃ´ hÃ¬nh tá»± quyáº¿t Ä‘á»‹nh Ä‘Ãºng
sai. ÄÃ¢y lÃ  cÃ¢u há»i cá»¥ thá»ƒ mÃ  káº¿t quáº£ thá»±c nghiá»‡m á»Ÿ ChÆ°Æ¡ng 3 sáº½ tráº£ lá»i.

**Vá» máº·t thá»±c tiá»…n:** Ä‘á»“ Ã¡n hÆ°á»›ng tá»›i má»™t agent cháº¡y cá»¥c bá»™, khÃ´ng cáº§n gá»­i
log ra ngoÃ i vÃ  khÃ´ng cáº§n háº¡ táº§ng GPU lá»›n, phÃ¹ há»£p vá»›i cÃ¡c tá»• chá»©c quy mÃ´
nhá» khÃ´ng Ä‘á»§ nguá»“n lá»±c triá»ƒn khai SIEM Ä‘áº§y Ä‘á»§ hoáº·c khÃ´ng muá»‘n dá»¯ liá»‡u log
rá»i khá»i máº¡ng ná»™i bá»™. Káº¿t quáº£ Ä‘o cuá»‘i á»Ÿ ChÆ°Æ¡ng 3 cho tháº¥y agent cÃ²n phÃ¡t
hiá»‡n Ä‘Æ°á»£c Ã­t ká»¹ thuáº­t hÆ¡n Sigma/Hayabusa, nÃªn Ä‘Ã³ng gÃ³p thá»±c tiá»…n hiá»‡n táº¡i
chá»§ yáº¿u náº±m á»Ÿ viá»‡c giáº£m sá»‘ láº§n bÃ¡o nháº§m vÃ  á»Ÿ cÃ¡ch tá»• chá»©c mÃ£ nguá»“n, dá»¯ liá»‡u,
quy trÃ¬nh Ä‘Ã¡nh giÃ¡ â€” cÃ³ thá»ƒ dÃ¹ng lÃ m ná»n Ä‘á»ƒ má»Ÿ rá»™ng thÃªm ká»¹ thuáº­t ATT&CK
hoáº·c thá»­ mÃ´ hÃ¬nh khÃ¡c trong tÆ°Æ¡ng lai.

## 1.4. Cáº¥u trÃºc Ä‘á»“ Ã¡n

BÃ¡o cÃ¡o gá»“m 4 chÆ°Æ¡ng. ChÆ°Æ¡ng 1 (chÆ°Æ¡ng nÃ y) giá»›i thiá»‡u Ä‘á» tÃ i, tÃ¬nh hÃ¬nh
nghiÃªn cá»©u liÃªn quan, vÃ  nhiá»‡m vá»¥ Ä‘á»“ Ã¡n. ChÆ°Æ¡ng 2 trÃ¬nh bÃ y cÆ¡ sá»Ÿ lÃ½ thuyáº¿t:
Sysmon vÃ  cÃ¡c Event ID dÃ¹ng trong Ä‘á» tÃ i, khung MITRE ATT&CK, mÃ´ hÃ¬nh ngÃ´n
ngá»¯ nhá» vÃ  Ollama, ká»¹ thuáº­t fine-tune LoRA/QLoRA, phÆ°Æ¡ng phÃ¡p 6 bÆ°á»›c cá»§a
agent, vÃ  dá»¯ liá»‡u thá»±c nghiá»‡m. ChÆ°Æ¡ng 3 trÃ¬nh bÃ y thiáº¿t káº¿ há»‡ thá»‘ng (gá»“m há»“
sÆ¡ thiáº¿t káº¿ UML), giao diá»‡n, cÃ i Ä‘áº·t, vÃ  toÃ n bá»™ káº¿t quáº£ thá»±c nghiá»‡m: so
sÃ¡nh 4 mÃ´ hÃ¬nh, káº¿t quáº£ trÆ°á»›c/sau fine-tune, káº¿t quáº£ Ä‘o cuá»‘i so vá»›i
Sigma/Hayabusa trÃªn bá»™ thá»­ khÃ³a cáº¥u hÃ¬nh, Ä‘o trÃªn mÃ¡y láº¡, vÃ  theo dÃµi trá»±c
tiáº¿p. ChÆ°Æ¡ng 4 tá»•ng káº¿t káº¿t quáº£ Ä‘áº¡t Ä‘Æ°á»£c, tráº£ lá»i cÃ¢u há»i nghiÃªn cá»©u cá»‘t lÃµi
cá»§a Ä‘á» tÃ i, nÃªu háº¡n cháº¿ vÃ  hÆ°á»›ng phÃ¡t triá»ƒn.