# ChÆ°Æ¡ng 4. Káº¿t luáº­n vÃ  kiáº¿n nghá»‹

## 4.1. Káº¿t quáº£ Ä‘áº¡t Ä‘Æ°á»£c

So vá»›i 6 má»¥c tiÃªu Ä‘á» ra á»Ÿ ChÆ°Æ¡ng 1 (má»¥c 1.3.2), 5/6 má»¥c tiÃªu Ä‘Ã£ hoÃ n thÃ nh
Ä‘áº§y Ä‘á»§:

1. **MITRE ATT&CK vÃ  cÃ¡c sá»± kiá»‡n log cá»§a 8 ká»¹ thuáº­t** â€” hoÃ n thÃ nh (ChÆ°Æ¡ng
   2, má»¥c 2.1â€“2.2).
2. **Bá»™ dá»¯ liá»‡u log táº¥n cÃ´ng cÃ³ nhÃ£n vÃ  log bÃ¬nh thÆ°á»ng** â€” hoÃ n thÃ nh
   (ChÆ°Æ¡ng 2, má»¥c 2.6), Ä‘Ã£ khÃ³a cáº¥u hÃ¬nh vÃ  Ä‘o chÃ­nh thá»©c á»Ÿ tuáº§n 8.
3. **Tá»± viáº¿t agent báº±ng Python, khÃ´ng dÃ¹ng framework dá»±ng sáºµn** â€” hoÃ n
   thÃ nh: toÃ n bá»™ 6 bÆ°á»›c (ChÆ°Æ¡ng 2, má»¥c 2.5) Ä‘á»u tá»± viáº¿t, gá»i tháº³ng Ollama.
4. **BÆ°á»›c kiá»ƒm chá»©ng báº¯t buá»™c báº±ng dáº¥u váº¿t log** â€” hoÃ n thÃ nh: káº¿t luáº­n sai
   mÃ£ ká»¹ thuáº­t = 0 á»Ÿ má»i cháº¿ Ä‘á»™ Ä‘o trÃªn bá»™ thá»­ chÃ­nh thá»©c (má»¥c 4.2).
5. **Ná»‘i cÃ¡c phÃ¡t hiá»‡n rá»i ráº¡c thÃ nh chuá»—i táº¥n cÃ´ng** â€” má»›i á»Ÿ má»©c thá»­
   nghiá»‡m bÆ°á»›c Ä‘áº§u (`src/chuoi_tan_cong.py`), káº¿t quáº£ Ä‘á»‹nh lÆ°á»£ng á»Ÿ ChÆ°Æ¡ng 3.
6. **So sÃ¡nh 4 mÃ´ hÃ¬nh nhá», trÆ°á»›c/sau fine-tune** â€” hoÃ n thÃ nh: tuáº§n 6 Ä‘Ã£
   so sÃ¡nh Ä‘á»§ 4 mÃ´ hÃ¬nh trÃªn bá»™ thá»­, khÃ´ng mÃ´ hÃ¬nh nÃ o phÃ¡t hiá»‡n nhiá»u hÆ¡n
   cháº¿ Ä‘á»™ khÃ´ng SLM (khÃ´ng SLM 7/29, phi4-mini 6/29, qwen3 7/29, llama3.2
   6/29, gemma3 6/29); so sÃ¡nh trÆ°á»›c/sau fine-tune má»›i lÃ m trÃªn phi4-mini.

## 4.2. Tráº£ lá»i cÃ¢u há»i nghiÃªn cá»©u cá»‘t lÃµi

CÃ¢u há»i cá»‘t lÃµi (hÃ¬nh thÃ nh tá»« gÃ³p Ã½ cá»§a giáº£ng viÃªn hÆ°á»›ng dáº«n qua GitHub
sau tuáº§n 4, khi nhÃ³m bá» hÆ°á»›ng táº§ng rá»™ng 144 ká»¹ thuáº­t Ä‘á»ƒ táº­p trung lÃ m sÃ¢u 8
ká»¹ thuáº­t â€” ChÆ°Æ¡ng 2, má»¥c 2.5.6): **SLM cÃ³ giÃºp agent phÃ¡t hiá»‡n tá»‘t hÆ¡n so
vá»›i chá»‰ dÃ¹ng luáº­t + dáº¥u váº¿t báº¯t buá»™c (khÃ´ng cÃ³ SLM) hay khÃ´ng?**

Sá»‘ liá»‡u Ä‘o cuá»‘i trÃªn bá»™ thá»­ cá»‘ Ä‘á»‹nh, cáº¥u hÃ¬nh Ä‘Ã£ khÃ³a, Ä‘o Ä‘Ãºng má»™t láº§n á»Ÿ
tuáº§n 8 (`docs/ket-qua/tuan8-do-cuoi.md`):

| Cháº¿ Ä‘á»™ | ÄÃºng/29 | Sai mÃ£ | BÃ¡o nháº§m/3.290 | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| KhÃ´ng SLM (luáº­t + dáº¥u váº¿t) | 7 | 0 | 0,55% (18) | 0,280 | 0,241 | 0,259 |
| VÃ²ng láº·p, phi4-mini gá»‘c | 7 | 0 | 0,49% (16) | 0,304 | 0,241 | 0,269 |
| VÃ²ng láº·p, fine-tune (D1) | 6 | 0 | 0,15% (5) | 0,545 | 0,207 | 0,300 |
| Sigma (Hayabusa) | 15 | 1 | 4,53% (149) | 0,091 | 0,517 | 0,155 |

Tráº£ lá»i: **khÃ´ng.** Cáº£ SLM gá»‘c láº«n SLM sau fine-tune phÃ¡t hiá»‡n Ä‘Ãºng sá»‘
phiÃªn báº±ng hoáº·c Ã­t hÆ¡n (7/29, 6/29) so vá»›i chá»‰ dÃ¹ng luáº­t + dáº¥u váº¿t (7/29).
F1 tÄƒng dáº§n (0,259 â†’ 0,269 â†’ 0,300) nhÆ°ng **khÃ´ng pháº£i vÃ¬ SLM phÃ¡t hiá»‡n
thÃªm hay nháº­n ra hoáº¡t Ä‘á»™ng bÃ¬nh thÆ°á»ng** â€” toÃ n bá»™ chÃªnh lá»‡ch Ä‘áº¿n tá»« bÃ¡o
nháº§m giáº£m, vÃ  bÃ¡o nháº§m giáº£m lÃ  vÃ¬ SLM chá»n má»™t á»©ng viÃªn **thiáº¿u dáº¥u váº¿t báº¯t
buá»™c**, bá»‹ bÆ°á»›c kiá»ƒm chá»©ng tá»« chá»‘i liÃªn tá»¥c tá»›i háº¿t 6 lÆ°á»£t, phiÃªn thÃ nh
"chÆ°a xÃ¡c nháº­n" thay vÃ¬ "káº¿t luáº­n" â€” khÃ´ng láº§n nÃ o SLM tá»± tráº£ lá»i
BÃŒNH_THÆ¯á»œNG. CÆ¡ cháº¿ nÃ y cÃ²n lÃ m fine-tune máº¥t má»™t phiÃªn táº¥n cÃ´ng tháº­t tá»«ng
phÃ¡t hiá»‡n Ä‘Ãºng (`babyshark_mimikatz_powershell`): SLM chá»n á»©ng viÃªn Ä‘iá»ƒm
khá»›p chuá»—i cao nháº¥t T1053.005 (**thiáº¿u dáº¥u váº¿t**) thay vÃ¬ á»©ng viÃªn Ä‘Ãºng,
**Ä‘á»§ dáº¥u váº¿t**, T1003.001.

Äiá»ƒm máº¡nh duy nháº¥t Ä‘Æ°á»£c xÃ¡c nháº­n: bÆ°á»›c kiá»ƒm chá»©ng lÃ m Ä‘Ãºng viá»‡c cá»§a nÃ³ â€”
**káº¿t luáº­n sai mÃ£ ká»¹ thuáº­t = 0 á»Ÿ cáº£ ba cháº¿ Ä‘á»™**. TrÃªn log mÃ¡y láº¡ thá»© hai
(`docs/ket-qua/tuan8-k6-may-la-thu-hai.md`, 1.332 phiÃªn, 8 ngÃ y, chÆ°a ai
xem trÆ°á»›c), bÃ¡o nháº§m cÅ©ng giáº£m dáº§n (5 â†’ 3 â†’ 2) báº±ng Ä‘Ãºng cÆ¡ cháº¿ trÃªn, khÃ´ng
pháº£i SLM nháº­n ra bÃ¬nh thÆ°á»ng â€” báº±ng chá»©ng: ba phiÃªn cÃ¹ng má»™t lá»‡nh
PowerShell nhÆ°ng SLM káº¿t luáº­n khÃ¡c nhau.

So vá»›i Sigma/Hayabusa: Sigma báº¯t nhiá»u ká»¹ thuáº­t hÆ¡n (15/29 so vá»›i 7/29)
nhÆ°ng bÃ¡o nháº§m nhiá»u hÆ¡n háº³n (149 so vá»›i 18/16/5), nÃªn F1 agent (0,259â€“
0,300) váº«n cao hÆ¡n Sigma (0,155). Sigma vÆ°á»£t trá»™i á»Ÿ T1547.001 vÃ  T1105:
agent bá»‹ cháº·n ngay á»Ÿ bÆ°á»›c so khá»›p chuá»—i vÃ¬ máº«u chuá»—i chÆ°a khá»›p biáº¿n thá»ƒ
trong bá»™ thá»­, chÆ°a tá»›i Ä‘Æ°á»£c bÆ°á»›c kiá»ƒm dáº¥u váº¿t (dÃ¹ Ä‘Ã£ cÃ³ luáº­t dáº¥u váº¿t cho cáº£
hai â€” riÃªng T1547.001 Ä‘Æ°á»£c sá»­a láº¡i á»Ÿ K5) â€” háº¡n cháº¿ cá»§a thiáº¿t káº¿ "máº«u chuá»—i
trÆ°á»›c, dáº¥u váº¿t sau", khÃ´ng pháº£i do thiáº¿u dáº¥u váº¿t.

## 4.3. Háº¡n cháº¿

- **Äiá»ƒm ngháº½n lÃ  bÆ°á»›c so khá»›p chuá»—i, khÃ´ng pháº£i SLM:** 17/22 phiÃªn bá» sÃ³t
  trÃªn bá»™ thá»­ dá»«ng ngay á»Ÿ bÆ°á»›c 2 vÃ¬ khÃ´ng á»©ng viÃªn nÃ o Ä‘áº¡t ngÆ°á»¡ng 0,5 â€”
  máº¥t tráº¯ng T1021.001, T1136.001, T1547.001 (vÃ  3/4 phiÃªn T1105). SLM chá»‰
  Ä‘Æ°á»£c gá»i sau bÆ°á»›c 3 nÃªn khÃ´ng cá»©u Ä‘Æ°á»£c phiÃªn nÃ o trong sá»‘ nÃ y, vÃ¬ máº«u
  chuá»—i há»c tá»« ráº¥t Ã­t dá»¯ liá»‡u (vÃ­ dá»¥ T1136.001 chá»‰ 3 chuá»—i tá»« 1 file).
- **Dáº¥u váº¿t T1059.001 (PowerShell) quÃ¡ rá»™ng:** chá»‰ cáº§n `-NoProfile`/`-nop`
  lÃ  khá»›p, dÃ¹ dÃ²ng lá»‡nh tháº­t chá»‰ truy váº¥n thÃ´ng tin mÃ¡y (báº£n quyá»n Windows,
  RAM qua WMI/CIM) â€” nguá»“n gÃ¢y toÃ n bá»™ 5 phiÃªn bÃ¡o nháº§m trÃªn mÃ¡y láº¡ thá»© hai.
- **Bá»™ thá»­ khÃ´ng hoÃ n toÃ n "chÆ°a tháº¥y":** Ä‘Ã£ Ä‘o á»Ÿ tuáº§n 5â€“6 vá»›i cáº¥u hÃ¬nh cÅ©,
  nÃªn nhÃ³m biáº¿t trÆ°á»›c nhiá»u phiÃªn bá» sÃ³t/bÃ¡o nháº§m trÆ°á»›c khi khÃ³a cáº¥u hÃ¬nh;
  dá»¯ liá»‡u tháº­t sá»± chÆ°a ai xem trÆ°á»›c khi Ä‘o chá»‰ cÃ³ log mÃ¡y láº¡ thá»© hai.
- **Máº«u thá»­ nhá»:** chá»‰ 29 phiÃªn táº¥n cÃ´ng tá»« 19 file, nÃªn khoáº£ng tin cáº­y 95%
  cÃ²n rá»™ng (recall 7/29: 12â€“42%), chÃªnh lá»‡ch 1â€“2 phiÃªn giá»¯a cÃ¡c cháº¿ Ä‘á»™
  chÆ°a cÃ³ nhiá»u Ã½ nghÄ©a thá»‘ng kÃª.
- **Chi phÃ­ lá»›n so vá»›i má»©c cáº£i thiá»‡n:** má»—i phiÃªn há»i SLM tá»‘n 2â€“2,7 phÃºt
  trÃªn CPU so vá»›i 0,35 giÃ¢y/phiÃªn khi khÃ´ng dÃ¹ng SLM.
- **CÃ¡c háº¡n cháº¿ khÃ¡c:** kÃ½ hiá»‡u hÃ nh vi chÆ°a phÃ¢n biá»‡t thao tÃ¡c ghi/xÃ³a
  registry; vÃ²ng láº·p Ä‘iá»u tra má»—i phiÃªn chá»‰ káº¿t luáº­n má»™t ká»¹ thuáº­t dÃ¹ phiÃªn
  cÃ³ thá»ƒ chá»©a nhiá»u ká»¹ thuáº­t ná»‘i tiáº¿p, vÃ  cÃ¢u giáº£i thÃ­ch cáº£nh bÃ¡o do SLM
  viáº¿t Ä‘Ã´i khi cÃ²n sai chi tiáº¿t nhá»; dá»¯ liá»‡u fine-tune khÃ´ng cÃ³ máº«u
  BÃŒNH_THÆ¯á»œNG nÃªn mÃ´ hÃ¬nh cÃ³ xu hÆ°á»›ng chá»n má»™t ká»¹ thuáº­t thay vÃ¬ nháº­n ra
  hoáº¡t Ä‘á»™ng bÃ¬nh thÆ°á»ng; T1070.001 vÃ  T1136.001 cÃ³ ráº¥t Ã­t dá»¯ liá»‡u huáº¥n
  luyá»‡n; Event ID 4104 chÆ°a Ä‘Æ°á»£c dÃ¹ng lÃ m dáº¥u váº¿t báº¯t buá»™c cho ká»¹ thuáº­t
  nÃ o; Ä‘á» tÃ i chá»‰ dá»«ng á»Ÿ 8 ká»¹ thuáº­t táº§ng sÃ¢u, chÆ°a bao quÃ¡t cÃ¡c ká»¹ thuáº­t
  Windows khÃ¡c.

## 4.4. HÆ°á»›ng phÃ¡t triá»ƒn

- Giáº£m phá»¥ thuá»™c cá»©ng vÃ o ngÆ°á»¡ng Ä‘iá»ƒm á»Ÿ bÆ°á»›c 2: cho phÃ©p phiÃªn Ä‘iá»ƒm tháº¥p
  nhÆ°ng Ä‘Ã£ Ä‘á»§ dáº¥u váº¿t váº«n Ä‘i tiáº¿p tá»›i bÆ°á»›c 3â€“4, nháº¯m Ä‘Ãºng Ä‘iá»ƒm ngháº½n á»Ÿ má»¥c
  4.3 (17/22 phiÃªn bá» sÃ³t).
- Thu háº¹p dáº¥u váº¿t T1059.001 (chá»‰ tÃ­nh khi kÃ¨m mÃ£ hÃ³a, táº£i mÃ£ hoáº·c bypass
  chÃ­nh sÃ¡ch, khÃ´ng chá»‰ `-NoProfile`) vÃ  dÃ¹ng thÃªm Event ID 4104 lÃ m má»™t
  pháº§n dáº¥u váº¿t thay vÃ¬ chá»‰ dá»±a vÃ o Event ID 1.
- ÄÆ°a Ä‘iá»u kiá»‡n dáº¥u váº¿t vÃ o ngay khuÃ´n JSON cá»§a bÆ°á»›c 4 (`ket_luan` chá»‰ cho
  chá»n á»©ng viÃªn Ä‘Ã£ Ä‘á»§ dáº¥u váº¿t), nháº¯m vÃ o lá»—i chÃ­nh á»Ÿ má»¥c 4.2 vÃ  giáº£m lÆ°á»£t
  bá»‹ phÃ­; cáº§n Ä‘o láº¡i trÃªn bá»™ phÃ¡t triá»ƒn trÆ°á»›c khi dÃ¹ng, chÆ°a Ä‘Æ°a vÃ o cáº¥u
  hÃ¬nh Ä‘Ã£ khÃ³a.
- Äá»•i kÃ½ hiá»‡u hÃ nh vi Ä‘á»ƒ phÃ¢n biá»‡t ghi/xÃ³a registry; cho phÃ©p má»™t phiÃªn káº¿t
  luáº­n nhiá»u ká»¹ thuáº­t ná»‘i tiáº¿p thay vÃ¬ chá»‰ má»™t.
- Thu thÃªm dá»¯ liá»‡u cho T1070.001, T1136.001 vÃ  máº«u BÃŒNH_THÆ¯á»œNG cho
  fine-tune; fine-tune ná»‘t 3 mÃ´ hÃ¬nh cÃ²n láº¡i Ä‘á»ƒ so sÃ¡nh Ä‘á»§ cáº£ 4 há».
- Thu thÃªm log bÃ¬nh thÆ°á»ng tá»« nhiá»u ngÆ°á»i dÃ¹ng khÃ¡c; náº¿u cÃ²n thá»i gian, má»Ÿ
  rá»™ng sang cÃ¡c ká»¹ thuáº­t ATT&CK khÃ¡c ngoÃ i 8 ká»¹ thuáº­t hiá»‡n táº¡i.