# ChÆ°Æ¡ng 2. CÆ¡ sá»Ÿ lÃ½ thuyáº¿t

## 2.1. Sysmon vÃ  cÃ¡c sá»± kiá»‡n log sá»­ dá»¥ng

### 2.1.1. CÃ¡c trÆ°á»ng dá»¯ liá»‡u chung vÃ  Event ID sá»­ dá»¥ng

Sysmon (System Monitor) lÃ  má»™t dá»‹ch vá»¥ há»‡ thá»‘ng cá»§a Microsoft, ghi láº¡i chi
tiáº¿t cÃ¡c hoáº¡t Ä‘á»™ng trÃªn Windows (táº¡o tiáº¿n trÃ¬nh, káº¿t ná»‘i máº¡ng, thay Ä‘á»•i
registry, táº¡o file...) vÃ o kÃªnh log Microsoft-Windows-Sysmon/Operational,
chi tiáº¿t hÆ¡n nhiá»u so vá»›i Event Viewer máº·c Ä‘á»‹nh ([7]).
Má»—i sá»± kiá»‡n Sysmon mang theo má»™t sá»‘ trÆ°á»ng chung quan trá»ng cho viá»‡c dá»±ng
láº¡i hÃ nh vi: `ProcessGuid`/`ParentProcessGuid` (Ä‘á»‹nh danh duy nháº¥t cá»§a tiáº¿n
trÃ¬nh vÃ  tiáº¿n trÃ¬nh cha, dÃ¹ng Ä‘á»ƒ dá»±ng cÃ¢y tiáº¿n trÃ¬nh), `LogonId` (Ä‘á»‹nh danh
phiÃªn Ä‘Äƒng nháº­p, dÃ¹ng Ä‘á»ƒ gom sá»± kiá»‡n theo phiÃªn â€” má»¥c 2.5.1), `Image` (Ä‘Æ°á»ng
dáº«n file thá»±c thi), `CommandLine` (dÃ²ng lá»‡nh Ä‘áº§y Ä‘á»§), vÃ  vá»›i riÃªng Event ID
10, `GrantedAccess` (mÃ£ quyá»n truy cáº­p Ä‘Æ°á»£c cáº¥p khi má»™t tiáº¿n trÃ¬nh má»Ÿ tiáº¿n
trÃ¬nh khÃ¡c, vÃ­ dá»¥ `0x1010` á»©ng vá»›i quyá»n Ä‘á»c bá»™ nhá»› â€” dÃ¹ng Ä‘á»ƒ phÃ¢n biá»‡t má»Ÿ
tiáº¿n trÃ¬nh Ä‘á»ƒ Ä‘á»c bá»™ nhá»› vá»›i cÃ¡c má»¥c Ä‘Ã­ch khÃ¡c Ã­t nguy hiá»ƒm hÆ¡n).

Sysmon cÃ³ thá»ƒ ghi hÆ¡n 20 loáº¡i sá»± kiá»‡n khÃ¡c nhau (vÃ­ dá»¥ Event ID 7 â€” náº¡p
thÆ° viá»‡n DLL, Event ID 22 â€” truy váº¥n DNS), nhÆ°ng Ä‘á» tÃ i chá»‰ dÃ¹ng 7 loáº¡i
liá»‡t kÃª á»Ÿ báº£ng dÆ°á»›i vÃ¬ Ä‘Ã¢y lÃ  cÃ¡c loáº¡i Ä‘á»§ Ä‘á»ƒ nháº­n diá»‡n dáº¥u váº¿t cá»§a 8 ká»¹
thuáº­t trong pháº¡m vi (ChÆ°Æ¡ng 1, má»¥c 1.3.3); cÃ¡c loáº¡i sá»± kiá»‡n khÃ¡c cÃ³ thá»ƒ
há»¯u Ã­ch náº¿u Ä‘á» tÃ i má»Ÿ rá»™ng thÃªm ká»¹ thuáº­t á»Ÿ hÆ°á»›ng phÃ¡t triá»ƒn (ChÆ°Æ¡ng 4, má»¥c
4.4). Má»—i loáº¡i hoáº¡t Ä‘á»™ng á»©ng vá»›i má»™t Event ID riÃªng (sau khi Ä‘Ã£ loáº¡i bá»›t
má»™t sá»‘ loáº¡i Ã­t liÃªn quan Ä‘áº¿n 8 ká»¹ thuáº­t, xem `src/ky_hieu.py`):

| Event ID | TÃªn sá»± kiá»‡n | DÃ¹ng Ä‘á»ƒ phÃ¡t hiá»‡n ká»¹ thuáº­t nÃ o |
|---|---|---|
| 1 | Táº¡o tiáº¿n trÃ¬nh (Process Create) | T1105, T1059.001, T1053.005, T1136.001, T1070.001 (qua dÃ²ng lá»‡nh); T1021.001 (cháº¡y `mstsc.exe`) |
| 3 | Káº¿t ná»‘i máº¡ng (Network Connection) | T1021.001 (káº¿t ná»‘i cá»•ng 3389) |
| 10 | Truy cáº­p tiáº¿n trÃ¬nh (Process Access) | T1003.001 (má»Ÿ bá»™ nhá»› `lsass.exe`) |
| 11 | Táº¡o file (File Create) | T1547.001 (file trong thÆ° má»¥c Startup); T1021.001 (file `.rdp`, cache Terminal Server Client) |
| 12 | Táº¡o/xÃ³a khÃ³a registry (Registry Object Create/Delete) | T1021.001 (khÃ³a Terminal Server) |
| 13 | Ghi giÃ¡ trá»‹ registry (Registry Value Set) | T1547.001 (khÃ³a Run/RunOnce/RunOnceEx/RunServices/RunServicesOnce); T1021.001 (khÃ³a Terminal Server) |
| 14 | Äá»•i tÃªn khÃ³a registry (Registry Object Rename) | T1021.001 (khÃ³a Terminal Server) |

NgoÃ i Sysmon, Ä‘á» tÃ i cÃ²n dÃ¹ng log PowerShell Script Block Logging, Event ID
4104, ghi láº¡i ná»™i dung Ä‘áº§y Ä‘á»§ cá»§a script/lá»‡nh PowerShell Ä‘Ã£ cháº¡y, ká»ƒ cáº£ khi
lá»‡nh bá»‹ mÃ£ hÃ³a base64 hoáº·c viáº¿t rÃºt gá»n. Event ID 4104 **khÃ´ng** náº±m trong
dáº¥u váº¿t báº¯t buá»™c cá»§a ká»¹ thuáº­t nÃ o â€” dáº¥u váº¿t cá»§a T1059.001 chá»‰ dá»±a vÃ o dÃ²ng
lá»‡nh trong Event ID 1 cá»§a Sysmon (xem má»¥c 2.1.2). Event ID 4104 chá»‰ Ä‘Æ°á»£c
agent láº¥y thÃªm lÃ m ngá»¯ cáº£nh khi Ä‘iá»u tra (cÃ´ng cá»¥ `lay_log_quanh`, má»¥c 2.5.2
dÆ°á»›i Ä‘Ã¢y), giÃºp SLM Ä‘á»c Ä‘Æ°á»£c ná»™i dung script Ä‘áº§y Ä‘á»§ quanh thá»i Ä‘iá»ƒm nghi
váº¥n, khÃ´ng pháº£i lÃ  má»™t trong cÃ¡c Ä‘iá»u kiá»‡n káº¿t luáº­n.

### 2.1.2. Dáº¥u váº¿t báº¯t buá»™c cá»§a tá»«ng ká»¹ thuáº­t

Dáº¥u váº¿t báº¯t buá»™c cá»§a tá»«ng ká»¹ thuáº­t (chi tiáº¿t trong `src/dau_vet.py`):

- **T1105 (Ingress Tool Transfer):** Event 1 vá»›i dÃ²ng lá»‡nh táº£i file tá»« xa â€”
  `certutil` kÃ¨m `urlcache`/`verifyctl`, `bitsadmin` kÃ¨m `/transfer`, `curl`,
  `wget`, `Invoke-WebRequest` (hoáº·c viáº¿t táº¯t `iwr`), `DownloadFile`,
  `Start-BitsTransfer`.
- **T1059.001 (PowerShell):** Event 1, tiáº¿n trÃ¬nh lÃ  `powershell.exe` hoáº·c
  `pwsh.exe`, dÃ²ng lá»‡nh cÃ³ tham sá»‘ áº©n/mÃ£ hÃ³a/bá» qua chÃ­nh sÃ¡ch hoáº·c táº£i vÃ 
  cháº¡y mÃ£: `-enc`/`-encodedcommand`, `-nop`, `-windowstyle hidden`,
  `bypass`, `Invoke-Expression` (`iex`), `DownloadString`,
  `FromBase64String`, `Net.WebClient`.
- **T1053.005 (Scheduled Task):** Event 1, dÃ²ng lá»‡nh `schtasks` kÃ¨m
  `/create`, hoáº·c `Register-ScheduledTask`/`New-ScheduledTask`.
- **T1547.001 (Registry Run Keys):** Event 13 ghi giÃ¡ trá»‹ vÃ o Ä‘Ãºng má»™t
  trong cÃ¡c khÃ³a `Run`, `RunOnce`, `RunOnceEx`, `RunServices`,
  `RunServicesOnce`, hoáº·c Event 11 táº¡o file má»›i trong thÆ° má»¥c Startup. Chá»‰
  tÃ­nh thao tÃ¡c **ghi** giÃ¡ trá»‹ â€” thao tÃ¡c **xÃ³a** giÃ¡ trá»‹ (Event 12) khÃ´ng
  tÃ­nh lÃ  dáº¥u váº¿t, vÃ¬ cÃ³ thá»ƒ lÃ  gá»¡ pháº§n má»m há»£p lá»‡ (sá»­a tuáº§n 8, K5).
- **T1136.001 (Create Account):** Event 1, dÃ²ng lá»‡nh `net user ... /add`
  hoáº·c `New-LocalUser`.
- **T1003.001 (LSASS Memory):** Event 10, Ä‘á»‘i tÆ°á»£ng bá»‹ truy cáº­p lÃ 
  `lsass.exe`, quyá»n truy cáº­p Ä‘Æ°á»£c cáº¥p bao gá»“m quyá»n Ä‘á»c bá»™ nhá»›, trá»« khi
  tiáº¿n trÃ¬nh gá»i lÃ  tiáº¿n trÃ¬nh há»‡ thá»‘ng lÃºc khá»Ÿi Ä‘á»™ng (`wininit.exe`,
  `csrss.exe`) â€” hai tiáº¿n trÃ¬nh nÃ y má»Ÿ `lsass.exe` lÃºc khá»Ÿi Ä‘á»™ng Windows
  nhÆ° má»™t pháº§n hoáº¡t Ä‘á»™ng bÃ¬nh thÆ°á»ng.
- **T1021.001 (Remote Desktop):** tá»•ng há»£p tá»« nhiá»u loáº¡i sá»± kiá»‡n â€” Event 3
  káº¿t ná»‘i tá»›i cá»•ng 3389, hoáº·c Event 1 cháº¡y `mstsc.exe`, hoáº·c Event 12/13/14
  thao tÃ¡c khÃ³a registry Terminal Server, hoáº·c Event 11 táº¡o file `.rdp`
  hoáº·c file trong cache Terminal Server Client.
- **T1070.001 (Clear Event Logs):** Event 1, dÃ²ng lá»‡nh `wevtutil` kÃ¨m `cl`
  (hoáº·c `clear-log`), `Clear-EventLog`, `Remove-EventLog`.

Dáº¥u váº¿t báº¯t buá»™c lÃ  Ä‘iá»u kiá»‡n Cáº¦N, khÃ´ng pháº£i Ä‘iá»u kiá»‡n Äá»¦: vÃ­ dá»¥ quáº£n trá»‹
viÃªn táº¡o má»™t tÃ¡c vá»¥ háº¹n giá» há»£p lá»‡ váº«n sinh ra Ä‘á»§ dáº¥u váº¿t cá»§a T1053.005.
TÆ°Æ¡ng tá»±, má»™t pháº§n má»m diá»‡t virus há»£p lá»‡ tá»± thÃªm chÆ°Æ¡ng trÃ¬nh vÃ o khÃ³a Run
khi cÃ i Ä‘áº·t cÅ©ng sinh ra dáº¥u váº¿t giá»‘ng há»‡t T1547.001; Ä‘Ã¢y lÃ  lÃ½ do bÆ°á»›c so
khá»›p chuá»—i (má»¥c 2.5.2) cáº§n má»™t lá»›p "bÃ¬nh thÆ°á»ng" há»c tá»« log tháº­t, khÃ´ng chá»‰
dá»±a vÃ o báº£ng dáº¥u váº¿t nÃ y. Viá»‡c phÃ¢n biá»‡t hÃ nh vi táº¥n cÃ´ng vá»›i hoáº¡t Ä‘á»™ng
quáº£n trá»‹ há»£p lá»‡ lÃ  viá»‡c cá»§a bÆ°á»›c so khá»›p chuá»—i (má»¥c 2.5.2, bÆ°á»›c 2, nhá» lá»›p
"bÃ¬nh thÆ°á»ng" trong máº«u chuá»—i) vÃ  cá»§a SLM á»Ÿ bÆ°á»›c 4 (cÃ³ thá»ƒ káº¿t luáº­n
BINH_THUONG), khÃ´ng pháº£i cá»§a báº£ng dáº¥u váº¿t nÃ y. BÆ°á»›c 5 kiá»ƒm chá»©ng chá»‰ báº£o
Ä‘áº£m má»™t káº¿t luáº­n cÃ³ Ä‘á»§ dáº¥u váº¿t vÃ  cÃ³ dÃ²ng báº±ng chá»©ng tháº­t; nÃ³ khÃ´ng phÃ¢n
biá»‡t Ä‘Æ°á»£c táº¥n cÃ´ng vá»›i quáº£n trá»‹ há»£p lá»‡ khi cáº£ hai Ä‘á»ƒ láº¡i cÃ¹ng má»™t dáº¥u váº¿t.

### 2.1.3. VÃ­ dá»¥ má»™t sá»± kiá»‡n Sysmon thá»±c táº¿

Äá»ƒ minh há»a cá»¥ thá»ƒ hÆ¡n báº£ng Event ID vÃ  dáº¥u váº¿t á»Ÿ trÃªn, dÆ°á»›i Ä‘Ã¢y lÃ  má»™t sá»±
kiá»‡n Event ID 1 tháº­t, láº¥y tá»« log trÃªn mÃ¡y áº£o DACN-LAB khi cháº¡y thá»­ ká»¹ thuáº­t
T1105 (Ä‘Ã£ bá» bá»›t má»™t sá»‘ trÆ°á»ng Ã­t liÃªn quan, cÃ¡c GUID Ä‘Æ°á»£c thay báº±ng giÃ¡
trá»‹ rá»—ng Ä‘á»ƒ rÃºt gá»n):

```
Event ID: 1 (Process Create)
UtcTime: 2026-11-30 14:22:07.418
Computer: DACN-LAB
Image: C:\Windows\System32\certutil.exe
CommandLine: certutil.exe -urlcache -split -f http://10.0.0.5/payload.exe payload.exe
ParentImage: C:\Windows\System32\cmd.exe
LogonId: 0x3e7
```

Theo báº£ng dáº¥u váº¿t T1105 á»Ÿ má»¥c 2.1.2, sá»± kiá»‡n nÃ y Ä‘á»§ Ä‘iá»u kiá»‡n lÃ m dáº¥u váº¿t
vÃ¬ `Image` lÃ  `certutil.exe` vÃ  `CommandLine` chá»©a cáº£ `urlcache` láº«n tham
sá»‘ `-f` kÃ¨m Ä‘á»‹a chá»‰ táº£i vá» â€” Ä‘Ãºng máº«u mÃ  `src/dau_vet.py` tÃ¬m kiáº¿m. TrÆ°á»ng
`LogonId` (á»Ÿ Ä‘Ã¢y lÃ  `0x3e7`, mÃ£ phiÃªn há»‡ thá»‘ng) Ä‘Æ°á»£c agent dÃ¹ng á»Ÿ bÆ°á»›c 1 Ä‘á»ƒ
gom sá»± kiá»‡n nÃ y vÃ o Ä‘Ãºng phiÃªn (má»¥c 2.5.1), cÃ²n `ParentImage` cho biáº¿t
`certutil.exe` Ä‘Æ°á»£c gá»i tá»« `cmd.exe` chá»© khÃ´ng pháº£i do ngÆ°á»i dÃ¹ng gÃµ trá»±c
tiáº¿p vÃ o trÃ¬nh `certutil.exe`.

## 2.2. Khung MITRE ATT&CK

### 2.2.1. KhÃ¡i niá»‡m chiáº¿n thuáº­t vÃ  ká»¹ thuáº­t

MITRE ATT&CK lÃ  khung tri thá»©c cÃ´ng khai mÃ´ táº£ hÃ nh vi káº» táº¥n cÃ´ng theo hai
cáº¥p: chiáº¿n thuáº­t (tactic â€” má»¥c tiÃªu giai Ä‘oáº¡n, vÃ­ dá»¥ "duy trÃ¬ quyá»n truy
cáº­p") vÃ  ká»¹ thuáº­t (technique â€” cÃ¡ch cá»¥ thá»ƒ Ä‘á»ƒ Ä‘áº¡t má»¥c tiÃªu Ä‘Ã³, vÃ­ dá»¥ "thÃªm
giÃ¡ trá»‹ vÃ o khÃ³a Run cá»§a registry"), xÃ¢y dá»±ng tá»« cÃ¡c bÃ¡o cÃ¡o táº¥n cÃ´ng tháº­t
Ä‘Ã£ cÃ´ng bá»‘ ([8]). Má»—i ká»¹ thuáº­t cÃ³ mÃ£ riÃªng (vÃ­ dá»¥
T1547.001), cÃ³ thá»ƒ cÃ³ ká»¹ thuáº­t con (sub-technique, pháº§n sau dáº¥u cháº¥m) mÃ´ táº£
cÃ¡ch thá»±c hiá»‡n cá»¥ thá»ƒ hÆ¡n trong cÃ¹ng má»™t ká»¹ thuáº­t cha â€” vÃ­ dá»¥ T1021 (Remote
Services) cÃ³ T1021.001 (Remote Desktop Protocol) lÃ  má»™t trong cÃ¡c cÃ¡ch cá»¥
thá»ƒ Ä‘á»ƒ "di chuyá»ƒn ngang" giá»¯a cÃ¡c mÃ¡y. Má»¥c tiÃªu chÃ­nh cá»§a khung nÃ y lÃ  táº¡o
má»™t ngÃ´n ngá»¯ mÃ´ táº£ hÃ nh vi chung, Ä‘á»ƒ cÃ¡c Ä‘á»™i phÃ²ng thá»§ trao Ä‘á»•i vÃ  so sÃ¡nh
kháº£ nÄƒng phÃ¡t hiá»‡n vá»›i nhau, thay vÃ¬ chá»‰ mÃ´ táº£ báº±ng tÃªn nhÃ³m táº¥n cÃ´ng hay
tÃªn mÃ£ Ä‘á»™c ([14]).

VÃ­ dá»¥, ká»¹ thuáº­t cha T1547 (Boot or Logon Autostart Execution) cÃ³ nhiá»u ká»¹
thuáº­t con khÃ¡c nhau theo cÃ¡ch cá»¥ thá»ƒ Ä‘á»ƒ tá»± khá»Ÿi Ä‘á»™ng chÆ°Æ¡ng trÃ¬nh; Ä‘á» tÃ i
chá»‰ dÃ¹ng T1547.001 (Registry Run Keys / Startup Folder), tá»©c viá»‡c thÃªm giÃ¡
trá»‹ vÃ o khÃ³a Run cá»§a registry hoáº·c Ä‘áº·t file vÃ o thÆ° má»¥c Startup â€” hai cÃ¡ch
cá»¥ thá»ƒ trong sá»‘ nhiá»u cÃ¡ch mÃ  ká»¹ thuáº­t cha T1547 bao quÃ¡t. CÃ¡ch Ä‘áº·t tÃªn cÃ³
cáº¥u trÃºc "mÃ£ cha.sá»‘ con" nÃ y giÃºp cÃ´ng cá»¥ `tra_mitre(ma)` cá»§a agent (má»¥c
2.5.2) tráº£ vá» Ä‘Ãºng má»™t mÃ´ táº£ háº¹p, thay vÃ¬ má»™t mÃ´ táº£ chung chung á»Ÿ má»©c ká»¹
thuáº­t cha.

### 2.2.2. CÃ¡ch Ä‘á» tÃ i dÃ¹ng ATT&CK

Äá» tÃ i dÃ¹ng ATT&CK theo hai cÃ¡ch: (1) lÃ m khung Ä‘áº·t tÃªn vÃ  mÃ´ táº£ cho 8 ká»¹
thuáº­t trong pháº¡m vi nghiÃªn cá»©u (Ä‘Ã£ liá»‡t kÃª á»Ÿ ChÆ°Æ¡ng 1, má»¥c 1.3.3; dáº¥u váº¿t
cá»¥ thá»ƒ cá»§a tá»«ng ká»¹ thuáº­t á»Ÿ má»¥c 2.1.2 trÃªn); (2) lÃ m ná»™i dung cho cÃ´ng cá»¥
`tra_mitre(ma)` mÃ  agent gá»i á»Ÿ bÆ°á»›c Ä‘iá»u tra (má»¥c 2.5.2 dÆ°á»›i Ä‘Ã¢y) â€” tráº£ vá»
tÃªn, mÃ´ táº£, dáº¥u váº¿t báº¯t buá»™c vÃ  hoáº¡t Ä‘á»™ng há»£p lá»‡ dá»… nháº§m cá»§a ká»¹ thuáº­t, giÃºp
SLM cÃ³ thÃªm ngá»¯ cáº£nh khi suy luáº­n mÃ  khÃ´ng cáº§n nhá»› sáºµn toÃ n bá»™ khung ATT&CK.

## 2.3. MÃ´ hÃ¬nh ngÃ´n ngá»¯ nhá» (SLM), Ollama vÃ  agent gá»i cÃ´ng cá»¥

### 2.3.1. SLM, Ollama vÃ  Ã©p Ä‘á»‹nh dáº¡ng JSON

MÃ´ hÃ¬nh ngÃ´n ngá»¯ nhá» (Small Language Model â€” SLM) lÃ  mÃ´ hÃ¬nh ngÃ´n ngá»¯ cÃ³ sá»‘
tham sá»‘ Ã­t hÆ¡n Ä‘Ã¡ng ká»ƒ so vá»›i cÃ¡c mÃ´ hÃ¬nh ngÃ´n ngá»¯ lá»›n phá»• biáº¿n hiá»‡n nay,
Ä‘Ã¡nh Ä‘á»•i má»™t pháº§n kháº£ nÄƒng suy luáº­n Ä‘á»ƒ Ä‘áº¡t tá»‘c Ä‘á»™ nhanh hÆ¡n vÃ  cÃ³ thá»ƒ cháº¡y
trÃªn pháº§n cá»©ng háº¡n cháº¿ (CPU, khÃ´ng cáº§n GPU rá»i). Äá» tÃ i dÃ¹ng SLM khoáº£ng 3â€“4
tá»· tham sá»‘, cháº¡y qua Ollama â€” cÃ´ng cá»¥ mÃ£ nguá»“n má»Ÿ cho phÃ©p táº£i vÃ  cháº¡y mÃ´
hÃ¬nh ngÃ´n ngá»¯ cá»¥c bá»™ trÃªn mÃ¡y, cung cáº¥p API cá»¥c bá»™ Ä‘á»ƒ gá»­i prompt vÃ  nháº­n
káº¿t quáº£ mÃ  khÃ´ng cáº§n gá»­i dá»¯ liá»‡u ra ngoÃ i ([9]).

**Ã‰p Ä‘á»‹nh dáº¡ng JSON:** Ä‘á»ƒ SLM tráº£ vá» Ä‘Ãºng má»™t hÃ nh Ä‘á»™ng cÃ³ thá»ƒ Ä‘á»c Ä‘Æ°á»£c
báº±ng chÆ°Æ¡ng trÃ¬nh (thay vÃ¬ vÄƒn báº£n tá»± do), nhÃ³m dÃ¹ng tham sá»‘ `format` cá»§a
API Ollama, cho phÃ©p Ã©p Ä‘áº§u ra cá»§a mÃ´ hÃ¬nh pháº£i khá»›p má»™t khuÃ´n (schema)
JSON Ä‘á»‹nh trÆ°á»›c â€” vÃ­ dá»¥ báº¯t buá»™c cÃ³ trÆ°á»ng "hanh_dong" nháº­n má»™t trong cÃ¡c
giÃ¡ trá»‹ cho phÃ©p, vÃ  cÃ¡c trÆ°á»ng tham sá»‘ tÆ°Æ¡ng á»©ng ([9]).
CÃ¡ch nÃ y khÃ´ng cáº§n mÃ´ hÃ¬nh Ä‘Ã£ Ä‘Æ°á»£c huáº¥n luyá»‡n riÃªng cho gá»i hÃ m (function
calling) kiá»ƒu má»™t sá»‘ mÃ´ hÃ¬nh thÆ°Æ¡ng máº¡i, chá»‰ cáº§n mÃ´ hÃ¬nh Ä‘á»§ kháº£ nÄƒng lÃ m
theo khuÃ´n Ä‘Æ°á»£c Ã©p á»Ÿ táº§ng suy luáº­n. VÃ­ dá»¥ má»™t khuÃ´n JSON rÃºt gá»n dÃ¹ng á»Ÿ
bÆ°á»›c káº¿t luáº­n cá»§a vÃ²ng láº·p Ä‘iá»u tra:

```json
{
  "type": "object",
  "properties": {
    "giai_thich": {"type": "string", "maxLength": 300},
    "hanh_dong": {
      "type": "string",
      "enum": ["tra_event_id", "tra_mitre", "lay_log_quanh", "kiem_dau_vet", "ket_luan"]
    },
    "tham_so": {"type": "object"}
  },
  "required": ["giai_thich", "hanh_dong", "tham_so"]
}
```

Khi gá»i API `chat` cá»§a Ollama, khuÃ´n nÃ y Ä‘Æ°á»£c truyá»n vÃ o tham sá»‘ `format`;
Ollama báº£o Ä‘áº£m JSON tráº£ vá» khá»›p Ä‘Ãºng cáº¥u trÃºc (Ä‘á»§ trÆ°á»ng, Ä‘Ãºng kiá»ƒu,
`hanh_dong` chá»‰ nháº­n má»™t trong cÃ¡c giÃ¡ trá»‹ liá»‡t kÃª), nÃªn chÆ°Æ¡ng trÃ¬nh khÃ´ng
cáº§n tá»± viáº¿t thÃªm bá»™ phÃ¢n tÃ­ch cÃº phÃ¡p Ä‘á»ƒ dÃ² lá»—i Ä‘á»‹nh dáº¡ng.

### 2.3.2. Agent gá»i cÃ´ng cá»¥ vÃ  máº«u ReAct

Thay vÃ¬ chá»‰ tráº£ lá»i báº±ng vÄƒn báº£n tá»± do, mÃ´ hÃ¬nh Ä‘Æ°á»£c yÃªu cáº§u tráº£ vá» káº¿t quáº£
theo khuÃ´n JSON á»Ÿ trÃªn, mÃ´ táº£ má»™t hÃ nh Ä‘á»™ng cáº§n thá»±c hiá»‡n trong sá»‘ cÃ¡c hÃ nh
Ä‘á»™ng cho phÃ©p; chÆ°Æ¡ng trÃ¬nh Ä‘á»c hÃ nh Ä‘á»™ng Ä‘Ã³, cháº¡y má»™t hÃ m Python tÆ°Æ¡ng á»©ng
(vÃ­ dá»¥ tra cá»©u log, kiá»ƒm tra dáº¥u váº¿t), rá»“i Ä‘Æ°a káº¿t quáº£ trá»Ÿ láº¡i cho mÃ´ hÃ¬nh
á»Ÿ lÆ°á»£t tiáº¿p theo. Láº·p láº¡i nhiá»u lÆ°á»£t nhÆ° váº­y táº¡o thÃ nh má»™t vÃ²ng láº·p Ä‘iá»u
tra. VÃ­ dá»¥ má»™t lÆ°á»£t trong vÃ²ng láº·p Ä‘iá»u tra: SLM nháº­n thÃ´ng tin á»©ng viÃªn
T1003.001 Ä‘Ã£ Ä‘á»§ dáº¥u váº¿t, tráº£ vá» `giai_thich`: "Cáº§n xem thÃªm log quanh thá»i
Ä‘iá»ƒm má»Ÿ lsass.exe Ä‘á»ƒ biáº¿t tiáº¿n trÃ¬nh gá»i cÃ³ há»£p lá»‡ khÃ´ng", `hanh_dong`:
`lay_log_quanh`, kÃ¨m tham sá»‘ thá»i Ä‘iá»ƒm vÃ  sá»‘ phÃºt; Python cháº¡y hÃ m tÆ°Æ¡ng
á»©ng, tráº£ vá» 30 dÃ²ng log má»›i, rá»“i SLM dÃ¹ng thÃ´ng tin Ä‘Ã³ cho lÆ°á»£t tiáº¿p theo.
ToÃ n bá»™ quÃ¡ trÃ¬nh nÃ y Ä‘Æ°á»£c ghi láº¡i trong file log cá»§a agent, giÃºp ngÆ°á»i Ä‘á»c
xem láº¡i Ä‘Æ°á»£c tá»«ng bÆ°á»›c suy luáº­n chá»© khÃ´ng chá»‰ káº¿t luáº­n cuá»‘i cÃ¹ng.

CÃ¡ch xen káº½ giá»¯a bÆ°á»›c mÃ´ hÃ¬nh "suy nghÄ©" (chá»n hÃ nh Ä‘á»™ng tiáº¿p theo dá»±a trÃªn
thÃ´ng tin Ä‘Ã£ cÃ³) vÃ  bÆ°á»›c "hÃ nh Ä‘á»™ng" (gá»i cÃ´ng cá»¥ láº¥y thÃªm thÃ´ng tin tháº­t
tá»« bÃªn ngoÃ i) gáº§n vá»›i máº«u ReAct, trong Ä‘Ã³ mÃ´ hÃ¬nh xen káº½ má»™t vá»‡t suy luáº­n
báº±ng ngÃ´n ngá»¯ tá»± nhiÃªn vá»›i cÃ¡c hÃ nh Ä‘á»™ng truy váº¥n nguá»“n bÃªn ngoÃ i; theo
nhÃ³m Ä‘á» xuáº¥t máº«u nÃ y, cÃ¡ch lÃ m nÃ y giÃºp mÃ´ hÃ¬nh bá»›t "áº£o giÃ¡c" hÆ¡n so vá»›i
chá»‰ suy luáº­n khÃ´ng cÃ³ thÃ´ng tin ngoÃ i (chuá»—i suy nghÄ© thuáº§n tÃºy), Ä‘á»“ng thá»i
váº«n giá»¯ Ä‘Æ°á»£c má»™t vá»‡t suy luáº­n tÆ°á»ng minh, dá»… theo dÃµi hÆ¡n so vá»›i agent chá»‰
hÃ nh Ä‘á»™ng mÃ  khÃ´ng giáº£i thÃ­ch ([16]). VÃ²ng láº·p cá»§a nhÃ³m giá»¯
Ä‘Ãºng cáº·p "suy nghÄ© â€“ hÃ nh Ä‘á»™ng" cá»§a ReAct: má»—i lÆ°á»£t, khuÃ´n JSON báº¯t buá»™c cÃ³
trÆ°á»ng `giai_thich` (tá»‘i Ä‘a 300 kÃ½ tá»±) ghi lÃ½ do, Ä‘i kÃ¨m má»™t hÃ nh Ä‘á»™ng vÃ 
tham sá»‘. KhÃ¡c ReAct báº£n gá»‘c á»Ÿ ba Ä‘iá»ƒm: hÃ nh Ä‘á»™ng chá»‰ Ä‘Æ°á»£c chá»n trong danh
sÃ¡ch cho phÃ©p vÃ  bá»‹ Ã©p á»Ÿ táº§ng sinh báº±ng khuÃ´n JSON; hÃ nh Ä‘á»™ng gá»i láº·p bá»‹
khÃ³a, hai lÆ°á»£t cuá»‘i chá»‰ cÃ²n Ä‘Æ°á»£c káº¿t luáº­n; vÃ  káº¿t luáº­n pháº£i qua bÆ°á»›c kiá»ƒm
chá»©ng Ä‘á»™c láº­p (bÆ°á»›c 5, má»¥c 2.5.2) má»›i Ä‘Æ°á»£c cháº¥p nháº­n. Nhá» váº­y vÃ²ng láº·p dá»…
kiá»ƒm soÃ¡t hÆ¡n, nhÆ°ng lá»i giáº£i thÃ­ch cá»§a mÃ´ hÃ¬nh bá»‹ giá»›i háº¡n Ä‘á»™ dÃ i.

CÃ¡ch dÃ¹ng mÃ´ hÃ¬nh ngÃ´n ngá»¯ lÃ m "bá»™ nÃ£o" chá»n hÃ nh Ä‘á»™ng trong má»™t vÃ²ng láº·p
káº¿t há»£p cÃ´ng cá»¥ bÃªn ngoÃ i lÃ  má»™t hÆ°á»›ng Ä‘ang Ä‘Æ°á»£c dÃ¹ng phá»• biáº¿n Ä‘á»ƒ má»Ÿ rá»™ng
kháº£ nÄƒng cá»§a mÃ´ hÃ¬nh ngÃ´n ngá»¯ trong váº­n hÃ nh an ninh, dÃ¹ cÃ¡c vÃ­ dá»¥ hiá»‡n cÃ³
thÆ°á»ng dÃ¹ng mÃ´ hÃ¬nh lá»›n qua API thay vÃ¬ mÃ´ hÃ¬nh nhá» cháº¡y cá»¥c bá»™ nhÆ° Ä‘á» tÃ i
([4]). Trong Ä‘á» tÃ i, nhÃ³m khÃ´ng dÃ¹ng framework dá»±ng
sáºµn (LangChain, LangGraph) mÃ  tá»± viáº¿t vÃ²ng láº·p nÃ y; danh sÃ¡ch cÃ´ng cá»¥ cá»¥
thá»ƒ trÃ¬nh bÃ y á»Ÿ má»¥c 2.5.2.

## 2.4. LÆ°á»£ng tá»­ hÃ³a mÃ´ hÃ¬nh vÃ  ká»¹ thuáº­t fine-tune LoRA, QLoRA

### 2.4.1. LÆ°á»£ng tá»­ hÃ³a vÃ  Ä‘á»‹nh dáº¡ng GGUF

**LÆ°á»£ng tá»­ hÃ³a (quantization):** lÃ  ká»¹ thuáº­t giáº£m Ä‘á»™ chÃ­nh xÃ¡c sá»‘ dÃ¹ng Ä‘á»ƒ
lÆ°u trá»ng sá»‘ mÃ´ hÃ¬nh (vÃ­ dá»¥ tá»« sá»‘ thá»±c 16-bit xuá»‘ng sá»‘ nguyÃªn 4-bit), Ä‘Ã¡nh
Ä‘á»•i má»™t pháº§n Ä‘á»™ chÃ­nh xÃ¡c Ä‘á»ƒ giáº£m máº¡nh dung lÆ°á»£ng lÆ°u trá»¯ vÃ  bá»™ nhá»› cáº§n
dÃ¹ng khi cháº¡y mÃ´ hÃ¬nh. GGUF lÃ  má»™t Ä‘á»‹nh dáº¡ng file nhá»‹ phÃ¢n do dá»± Ã¡n
llama.cpp giá»›i thiá»‡u, lÆ°u cáº£ trá»ng sá»‘ Ä‘Ã£ lÆ°á»£ng tá»­ hÃ³a láº«n thÃ´ng tin Ä‘i kÃ¨m
(tokenizer, metadata) trong má»™t file duy nháº¥t, hiá»‡n lÃ  Ä‘á»‹nh dáº¡ng phá»• biáº¿n
Ä‘á»ƒ phÃ¢n phá»‘i mÃ´ hÃ¬nh ngÃ´n ngá»¯ Ä‘Ã£ lÆ°á»£ng tá»­ hÃ³a cho viá»‡c cháº¡y cá»¥c bá»™, Ä‘Æ°á»£c
nhiá»u cÃ´ng cá»¥ há»— trá»£ trong Ä‘Ã³ cÃ³ Ollama ([3]). Äá» tÃ i
dÃ¹ng mÃ´ hÃ¬nh Ä‘Ã£ lÆ°á»£ng tá»­ hÃ³a dáº¡ng GGUF (vÃ­ dá»¥ Q4_K_M â€” lÆ°á»£ng tá»­ hÃ³a 4-bit)
Ä‘á»ƒ cháº¡y qua Ollama trÃªn CPU.

Trong cÃ¡c má»©c lÆ°á»£ng tá»­ hÃ³a GGUF phá»• biáº¿n, nhÃ³m chá»n Q4_K_M (4-bit, biáº¿n
thá»ƒ "K-quant" cá»¡ trung) thay vÃ¬ má»©c tháº¥p hÆ¡n (vÃ­ dá»¥ Q2_K) hoáº·c cao hÆ¡n
(Q8_0): má»©c 4-bit Ä‘Ã£ Ä‘Æ°á»£c nhiá»u mÃ´ hÃ¬nh phÃ¡t hÃ nh sáºµn trÃªn Ollama (bao gá»“m
phi4-mini dÃ¹ng trong Ä‘á» tÃ i) kÃ¨m theo, giáº£m Ä‘Ã¡ng ká»ƒ dung lÆ°á»£ng so vá»›i trá»ng
sá»‘ gá»‘c 16-bit mÃ  khÃ´ng cáº§n nhÃ³m tá»± lÆ°á»£ng tá»­ hÃ³a láº¡i, phÃ¹ há»£p vá»›i viá»‡c cháº¡y
trÃªn CPU khÃ´ng cÃ³ GPU rá»i.

### 2.4.2. Fine-tune: LoRA vÃ  QLoRA

**Fine-tune (tinh chá»‰nh)** lÃ  huáº¥n luyá»‡n thÃªm má»™t mÃ´ hÃ¬nh Ä‘Ã£ cÃ³ sáºµn trÃªn
má»™t táº­p dá»¯ liá»‡u nhá», háº¹p hÆ¡n, Ä‘á»ƒ mÃ´ hÃ¬nh lÃ m tá»‘t hÆ¡n má»™t viá»‡c cá»¥ thá»ƒ, mÃ 
khÃ´ng cáº§n huáº¥n luyá»‡n láº¡i tá»« Ä‘áº§u. LoRA (Low-Rank Adaptation) lÃ  má»™t ká»¹ thuáº­t
fine-tune khÃ´ng cáº­p nháº­t trá»±c tiáº¿p toÃ n bá»™ trá»ng sá»‘ gá»‘c cá»§a mÃ´ hÃ¬nh (vá»‘n
ráº¥t lá»›n), mÃ  giá»¯ nguyÃªn trá»ng sá»‘ gá»‘c vÃ  chá»‰ huáº¥n luyá»‡n thÃªm má»™t cáº·p ma tráº­n
nhá» hÆ¡n nhiá»u (háº¡ng tháº¥p â€” low-rank) Ä‘Æ°á»£c cá»™ng vÃ o má»™t sá»‘ lá»›p nháº¥t Ä‘á»‹nh cá»§a
mÃ´ hÃ¬nh; nhá» váº­y sá»‘ tham sá»‘ cáº§n huáº¥n luyá»‡n giáº£m Ä‘i ráº¥t nhiá»u so vá»›i
fine-tune toÃ n bá»™ mÃ´ hÃ¬nh, trong khi cháº¥t lÆ°á»£ng gáº§n tÆ°Æ¡ng Ä‘Æ°Æ¡ng ([5]). VÃ­ dá»¥, vá»›i má»™t lá»›p tuyáº¿n tÃ­nh cÃ³ ma tráº­n trá»ng sá»‘ kÃ­ch thÆ°á»›c
dÃ—d, fine-tune toÃ n bá»™ cáº§n huáº¥n luyá»‡n dÂ² tham sá»‘; LoRA háº¡ng r chá»‰ cáº§n huáº¥n
luyá»‡n thÃªm 2Â·dÂ·r tham sá»‘ cho cáº·p ma tráº­n háº¡ng tháº¥p, nhá» hÆ¡n ráº¥t nhiá»u khi
r â‰ª d (vÃ­ dá»¥ r = 16, trong khi d á»Ÿ má»™t mÃ´ hÃ¬nh ngÃ´n ngá»¯ cá»¡ vÃ i tá»· tham sá»‘
cÃ³ thá»ƒ lÃªn tá»›i hÃ ng nghÃ¬n). QLoRA lÃ  má»™t cáº£i tiáº¿n cá»§a LoRA, trong Ä‘Ã³ mÃ´
hÃ¬nh gá»‘c Ä‘Æ°á»£c lÆ°á»£ng tá»­ hÃ³a xuá»‘ng Ä‘á»™ chÃ­nh xÃ¡c tháº¥p hÆ¡n (vÃ­ dá»¥ 4-bit) trÆ°á»›c
khi gáº¯n thÃªm cÃ¡c ma tráº­n LoRA Ä‘á»ƒ huáº¥n luyá»‡n, giÃºp giáº£m máº¡nh dung lÆ°á»£ng bá»™
nhá»› GPU cáº§n dÃ¹ng mÃ  káº¿t quáº£ váº«n giá»¯ Ä‘Æ°á»£c gáº§n nhÆ° fine-tune á»Ÿ Ä‘á»™ chÃ­nh xÃ¡c
Ä‘áº§y Ä‘á»§ ([2]). NhÃ³m chá»n QLoRA 4-bit Ä‘á»ƒ fine-tune
Phi-4-mini-instruct trÃªn GPU Tesla T4 (15 GB VRAM) cá»§a Google Colab báº£n
miá»…n phÃ­; nhÃ³m chÆ°a thá»­ fine-tune báº±ng LoRA khÃ´ng lÆ°á»£ng tá»­ hÃ³a trÃªn cÃ¹ng
pháº§n cá»©ng nÃªn khÃ´ng so sÃ¡nh Ä‘Æ°á»£c má»©c tiáº¿t kiá»‡m bá»™ nhá»› cá»¥ thá»ƒ giá»¯a hai
cÃ¡ch. Káº¿t quáº£ fine-tune cá»¥ thá»ƒ (cáº¥u hÃ¬nh, sá»‘ liá»‡u loss, VRAM) trÃ¬nh bÃ y á»Ÿ
ChÆ°Æ¡ng 3.

## 2.5. PhÆ°Æ¡ng phÃ¡p cá»§a agent

### 2.5.1. Äá»‹nh nghÄ©a hÃ nh vi

Má»™t dÃ²ng log Sysmon chá»‰ ghi láº¡i má»™t hÃ nh Ä‘á»™ng Ä‘Æ¡n láº», vÃ­ dá»¥ "cmd.exe cháº¡y rundll32.exe". Theo gÃ³p Ã½ cá»§a giáº£ng viÃªn
hÆ°á»›ng dáº«n á»Ÿ tuáº§n 1, Ä‘á» tÃ i coi **hÃ nh vi** lÃ  má»™t chuá»—i hÃ nh Ä‘á»™ng cÃ³ thá»© tá»±. CÃ¡c hÃ nh Ä‘á»™ng trong cÃ¹ng má»™t hÃ nh vi pháº£i
thá»a Ä‘á»“ng thá»i cÃ¡c Ä‘iá»u kiá»‡n á»Ÿ báº£ng dÆ°á»›i.

*Báº£ng 2.x. Äiá»u kiá»‡n Ä‘á»ƒ cÃ¡c sá»± kiá»‡n thuá»™c cÃ¹ng má»™t hÃ nh vi*

| Äiá»u kiá»‡n | CÃ¡ch xÃ¡c Ä‘á»‹nh trong log |
|---|---|
| CÃ¹ng mÃ¡y | TrÆ°á»ng `Computer` |
| CÃ¹ng phiÃªn Ä‘Äƒng nháº­p | TrÆ°á»ng `LogonId`, láº¥y tá»« Event 1 cá»§a tiáº¿n trÃ¬nh; sá»± kiá»‡n khÃ¡c nháº­n `LogonId` theo cÃ¢y tiáº¿n trÃ¬nh |
| Hoáº·c cÃ¹ng cÃ¢y tiáº¿n trÃ¬nh | `ProcessGuid` vÃ  `ParentProcessGuid` |
| Liá»n nhau vá» thá»i gian | Hai sá»± kiá»‡n liÃªn tiáº¿p cÃ¡ch nhau khÃ´ng quÃ¡ 300 giÃ¢y |

NhÃ³m dÃ¹ng thÃªm `LogonId` chá»© khÃ´ng chá»‰ dá»±a vÃ o cÃ¢y tiáº¿n trÃ¬nh, vÃ¬ káº» táº¥n cÃ´ng cÃ³ thá»ƒ nhá» má»™t dá»‹ch vá»¥ khÃ¡c cháº¡y lá»‡nh
há»™, lÃ m Ä‘á»©t quan há»‡ cha â€“ con giá»¯a cÃ¡c tiáº¿n trÃ¬nh. NgÆ°á»¡ng 300 giÃ¢y Ä‘Æ°á»£c chá»n tá»« tuáº§n 2 vÃ  chÆ°a Ä‘Æ°á»£c thá»­ nghiá»‡m cÃ³ há»‡
thá»‘ng vá»›i cÃ¡c giÃ¡ trá»‹ khÃ¡c.

### 2.5.2. Quy trÃ¬nh 6 bÆ°á»›c

TrÆ°á»›c khi xÃ©t, log Ä‘Æ°á»£c Ä‘á»c vÃ  chuáº©n hÃ³a vá» má»™t báº£ng chung `su_kien` trong DuckDB gá»“m 14 cá»™t (`src/doc_log.py`), trong
Ä‘Ã³ cÃ³ thá»i gian, Event ID, mÃ¡y, tiáº¿n trÃ¬nh thá»±c hiá»‡n, tiáº¿n trÃ¬nh cha, dÃ²ng lá»‡nh, ngÆ°á»i dÃ¹ng, `LogonId`, Ä‘á»‘i tÆ°á»£ng bá»‹
tÃ¡c Ä‘á»™ng vÃ  quyá»n truy cáº­p. Nguá»“n log lÃ  file `.evtx` Ä‘Ã£ xuáº¥t, hoáº·c sá»± kiá»‡n má»›i Ä‘á»c tháº³ng tá»« kÃªnh nháº­t kÃ½ khi theo dÃµi
trá»±c tiáº¿p. Sau Ä‘Ã³ má»—i phiÃªn Ä‘i qua 6 bÆ°á»›c:

*Báº£ng 2.x. Quy trÃ¬nh 6 bÆ°á»›c cá»§a agent*

| BÆ°á»›c | Ná»™i dung | Ai thá»±c hiá»‡n |
|---|---|---|
| 1. Gom phiÃªn | Gom sá»± kiá»‡n theo mÃ¡y, phiÃªn Ä‘Äƒng nháº­p, cÃ¢y tiáº¿n trÃ¬nh | Python |
| 2. So khá»›p chuá»—i | Äá»•i sá»± kiá»‡n thÃ nh kÃ½ hiá»‡u hÃ nh vi, cháº¥m Ä‘iá»ƒm vá»›i máº«u chuá»—i Ä‘Ã£ há»c, láº¥y tá»‘i Ä‘a 3 ká»¹ thuáº­t á»©ng viÃªn (ngÆ°á»¡ng 0,5) | Python |
| 3. Dáº¥u váº¿t báº¯t buá»™c | Truy váº¥n DuckDB xem phiÃªn cÃ³ Ä‘á»§ dáº¥u váº¿t báº¯t buá»™c cá»§a tá»«ng á»©ng viÃªn khÃ´ng | Python + DuckDB |
| 4. VÃ²ng láº·p Ä‘iá»u tra | SLM chá»n cÃ´ng cá»¥ (tra Event ID, tra MITRE, láº¥y log quanh, kiá»ƒm dáº¥u váº¿t, káº¿t luáº­n), tá»‘i Ä‘a 6 lÆ°á»£t | SLM chá»n, Python cháº¡y |
| 5. Kiá»ƒm chá»©ng | Káº¿t luáº­n chá»‰ Ä‘Æ°á»£c nháº­n khi mÃ£ náº±m trong á»©ng viÃªn, phiÃªn Ä‘á»§ dáº¥u váº¿t, vÃ  dÃ²ng báº±ng chá»©ng cÃ³ tháº­t vÃ  Ä‘Ãºng lÃ  dÃ²ng dáº¥u váº¿t | Python |
| 6. Cáº£nh bÃ¡o | SLM viáº¿t giáº£i thÃ­ch vÃ  Ä‘á» xuáº¥t á»©ng phÃ³ tá»« cÃ¡c dÃ²ng báº±ng chá»©ng Ä‘Ã£ qua kiá»ƒm chá»©ng (chá»‰ báº­t khi demo) | SLM |

CÃ¡c ká»¹ thuáº­t nghi ngá» (á»©ng viÃªn) á»Ÿ bÆ°á»›c 2â€“3 do Python tÃ­nh ra; SLM khÃ´ng tá»± Ä‘áº·t giáº£ thuyáº¿t. SLM chá»‰ tham gia tá»« bÆ°á»›c 4
Ä‘á»ƒ Ä‘iá»u tra sÃ¢u hÆ¡n cÃ¡c á»©ng viÃªn Ä‘Ã£ cÃ³, vÃ  má»i káº¿t luáº­n cá»§a SLM Ä‘á»u pháº£i qua bÆ°á»›c 5. HÃ¬nh 3.2 vÃ  HÃ¬nh 3.3 á»Ÿ ChÆ°Æ¡ng 3 váº½
láº¡i quy trÃ¬nh nÃ y dÆ°á»›i dáº¡ng sÆ¡ Ä‘á»“ hoáº¡t Ä‘á»™ng vÃ  sÆ¡ Ä‘á»“ tuáº§n tá»±.

**BÆ°á»›c 1 â€“ Gom phiÃªn.** Agent dá»±ng cÃ¢y tiáº¿n trÃ¬nh cha â€“ con tá»« Event 1, gáº¯n `LogonId` cho má»i sá»± kiá»‡n, gom theo cáº·p
(mÃ¡y, `LogonId`), vÃ  tÃ¡ch phiÃªn khi hai sá»± kiá»‡n liÃªn tiáº¿p cÃ¡ch nhau quÃ¡ 300 giÃ¢y (`src/gom_phien.py`).

**BÆ°á»›c 2 â€“ Äá»•i sang kÃ½ hiá»‡u vÃ  so khá»›p chuá»—i.** Má»—i sá»± kiá»‡n Ä‘Æ°á»£c Ä‘á»•i thÃ nh má»™t kÃ½ hiá»‡u hÃ nh vi gá»“m loáº¡i hÃ nh Ä‘á»™ng vÃ 
Ä‘á»‘i tÆ°á»£ng (`src/ky_hieu.py`). KÃ½ hiá»‡u bá» Ä‘i nhá»¯ng chi tiáº¿t thay Ä‘á»•i giá»¯a cÃ¡c láº§n cháº¡y nhÆ° PID, GUID hay Ä‘Æ°á»ng dáº«n cá»¥
thá»ƒ. VÃ­ dá»¥: `TAO_TIEN_TRINH:certutil.exe` (táº¡o tiáº¿n trÃ¬nh certutil), `MO_BO_NHO:lsass.exe:DAY_DU` (má»Ÿ bá»™ nhá»› lsass.exe
vá»›i toÃ n quyá»n), `TAO_FILE:*.dmp`, `SUA_REGISTRY:Run`. CÃ¡c kÃ½ hiá»‡u giá»‘ng nhau Ä‘á»©ng liá»n nhau Ä‘Æ°á»£c gá»™p láº¡i. Chá»‰ giá»¯ Event
1, 3, 11, 12, 13, 14 vÃ  Event 10 nháº¯m vÃ o lsass.exe. NhÃ³m khÃ´ng dÃ¹ng trÆ°á»ng `RuleName` mÃ  cáº¥u hÃ¬nh Sysmon gáº¯n sáºµn cho sá»±
kiá»‡n: trÆ°á»ng nÃ y thÆ°á»ng Ä‘Ã£ ghi tÃªn ká»¹ thuáº­t ATT&CK, nÃªn dÃ¹ng nÃ³ cháº³ng khÃ¡c gÃ¬ nhÃ¬n Ä‘Ã¡p Ã¡n.

Máº«u chuá»—i (`models/mau_chuoi.json`) há»c tá»« chuá»—i kÃ½ hiá»‡u cá»§a log táº¥n cÃ´ng cÃ³ nhÃ£n (má»¥c 2.6.3), cá»™ng má»™t "lá»›p bÃ¬nh
thÆ°á»ng" há»c tá»« log khÃ´ng cÃ³ táº¥n cÃ´ng. Gá»i *g* lÃ  má»™t Ä‘oáº¡n gá»“m 1, 2 hoáº·c 3 kÃ½ hiá»‡u liá»n nhau. Vá»›i má»—i ká»¹ thuáº­t *k*:

f_k(g) = (sá»‘ chuá»—i huáº¥n luyá»‡n cá»§a k cÃ³ chá»©a g) / (sá»‘ chuá»—i huáº¥n luyá»‡n cá»§a k)                         (2.1)

f_bt(g) = (sá»‘ cá»­a sá»• log bÃ¬nh thÆ°á»ng cÃ³ chá»©a g + 0,5) / (sá»‘ cá»­a sá»• log bÃ¬nh thÆ°á»ng + 1)              (2.2)

s_k(g) = Ï Â· f_k(g) / (Ï Â· Î£_j f_j(g) + f_bt(g))                                                    (2.3)

Trong Ä‘Ã³ Ï = 0,01 lÃ  tá»‰ lá»‡ gá»‘c, thá»ƒ hiá»‡n giáº£ Ä‘á»‹nh ráº±ng má»™t cá»­a sá»• táº¥n cÃ´ng hiáº¿m hÆ¡n nhiá»u so vá»›i má»™t cá»­a sá»• bÃ¬nh
thÆ°á»ng. CÃ´ng thá»©c (2.3) cÃ³ dáº¡ng Ä‘á»‹nh lÃ½ Bayes: s_k(g) Æ°á»›c lÆ°á»£ng kháº£ nÄƒng Ä‘oáº¡n g thuá»™c ká»¹ thuáº­t k thay vÃ¬ thuá»™c hoáº¡t
Ä‘á»™ng bÃ¬nh thÆ°á»ng. Má»™t Ä‘oáº¡n xuáº¥t hiá»‡n nhiá»u trong log bÃ¬nh thÆ°á»ng (f_bt lá»›n) sáº½ bá»‹ kÃ©o Ä‘iá»ƒm xuá»‘ng. Hai háº±ng sá»‘ 0,5 vÃ  1
á»Ÿ (2.2) lÃ  lÃ m trÆ¡n, Ä‘á»ƒ Ä‘oáº¡n chÆ°a tá»«ng gáº·p trong log bÃ¬nh thÆ°á»ng khÃ´ng lÃ m phÃ©p chia máº¥t Ã½ nghÄ©a. Chuá»—i cá»§a má»™t phiÃªn
Ä‘Æ°á»£c cháº¥m theo cá»­a sá»• trÆ°á»£t 6 kÃ½ hiá»‡u; Ä‘iá»ƒm cá»§a phiÃªn cho ká»¹ thuáº­t k lÃ  Ä‘iá»ƒm cao nháº¥t trÃªn má»i cá»­a sá»• vÃ  má»i Ä‘oáº¡n trong
cá»­a sá»• Ä‘Ã³:

S_k = max trÃªn cÃ¡c cá»­a sá»• W, max trÃªn cÃ¡c Ä‘oáº¡n g thuá»™c W cá»§a s_k(g)                                  (2.4)

Agent láº¥y tá»‘i Ä‘a 3 ká»¹ thuáº­t cÃ³ Ä‘iá»ƒm cao nháº¥t lÃ m á»©ng viÃªn. Náº¿u Ä‘iá»ƒm cao nháº¥t nhá» hÆ¡n 0,5, phiÃªn Ä‘Æ°á»£c coi lÃ  BÃŒNH
THÆ¯á»œNG vÃ  dá»«ng á»Ÿ bÆ°á»›c 2; chá»‰ nhá»¯ng á»©ng viÃªn Ä‘áº¡t 0,5 má»›i Ä‘Æ°á»£c xÃ©t tiáº¿p. NgoÃ i Ä‘iá»ƒm sá»‘, máº«u chuá»—i cÃ²n lÆ°u báº£ng "kÃ½ hiá»‡u
nÃ o hay Ä‘á»©ng sau kÃ½ hiá»‡u nÃ o" cho tá»«ng ká»¹ thuáº­t. Khi káº¿t luáº­n á»Ÿ cháº¿ Ä‘á»™ khÃ´ng SLM, agent dÃ¹ng báº£ng nÃ y Ä‘á»ƒ gá»£i Ã½ bÆ°á»›c tiáº¿p
theo káº» táº¥n cÃ´ng hay lÃ m (vÃ­ dá»¥ sau `MO_BO_NHO:lsass.exe:DAY_DU` thÆ°á»ng lÃ  `TAO_FILE:*.dmp`). Gá»£i Ã½ nÃ y chá»‰ Ä‘á»ƒ ngÆ°á»i phÃ¢n tÃ­ch tham kháº£o,
khÃ´ng áº£nh hÆ°á»Ÿng tá»›i káº¿t luáº­n. CÃ³ thÃªm má»™t luáº­t phá»¥ cho thÆ° má»¥c Startup, nhÆ°ng luáº­t nÃ y máº·c Ä‘á»‹nh táº¯t vÃ  táº¯t trong má»i sá»‘
Ä‘o chÃ­nh thá»©c, vÃ¬ nÃ³ Ä‘Æ°á»£c thiáº¿t káº¿ sau khi Ä‘Ã£ xem bá»™ thá»­.

**BÆ°á»›c 3 â€“ Dáº¥u váº¿t báº¯t buá»™c.** Vá»›i tá»«ng á»©ng viÃªn Ä‘áº¡t ngÆ°á»¡ng, agent cháº¡y truy váº¥n SQL dáº¥u váº¿t báº¯t buá»™c (Ä‘Ã£ liá»‡t kÃª á»Ÿ má»¥c
2.1.2) trÃªn cÃ¡c sá»± kiá»‡n cá»§a phiÃªn trong DuckDB (`src/dau_vet.py`). Má»™t ká»¹ thuáº­t Ä‘Æ°á»£c coi lÃ  "Ä‘á»§ dáº¥u váº¿t" khi má»i dáº¥u váº¿t
trong danh sÃ¡ch cá»§a nÃ³ Ä‘á»u tÃ¬m tháº¥y Ã­t nháº¥t má»™t sá»± kiá»‡n; hiá»‡n má»—i ká»¹ thuáº­t cÃ³ má»™t dáº¥u váº¿t. Náº¿u khÃ´ng á»©ng viÃªn nÃ o Ä‘á»§
dáº¥u váº¿t, phiÃªn Ä‘Æ°á»£c ghi CHÆ¯A XÃC NHáº¬N Ä‘á»ƒ chá» thÃªm sá»± kiá»‡n, vÃ  SLM khÃ´ng Ä‘Æ°á»£c gá»i.

**BÆ°á»›c 4 â€“ VÃ²ng láº·p Ä‘iá»u tra.** VÃ²ng láº·p do nhÃ³m tá»± viáº¿t (`src/dieu_tra.py`), gá»i tháº³ng API cá»§a Ollama, khÃ´ng dÃ¹ng
framework. á»ž lÆ°á»£t Ä‘áº§u, SLM nháº­n danh sÃ¡ch á»©ng viÃªn, Ä‘iá»ƒm khá»›p chuá»—i vÃ  khoáº£ng 30 dÃ²ng log quanh cÃ¡c sá»± kiá»‡n nghi váº¥n.
SLM khÃ´ng Ä‘Æ°á»£c bÃ¡o trÆ°á»›c phiÃªn cÃ³ Ä‘á»§ dáº¥u váº¿t hay khÃ´ng, mÃ  pháº£i tá»± gá»i cÃ´ng cá»¥ Ä‘á»ƒ biáº¿t. Má»—i lÆ°á»£t, SLM tráº£ vá» má»™t JSON
gá»“m lá»i giáº£i thÃ­ch ngáº¯n (`giai_thich`, tá»‘i Ä‘a 300 kÃ½ tá»±), tÃªn hÃ nh Ä‘á»™ng vÃ  tham sá»‘. KhuÃ´n JSON Ä‘Æ°á»£c Ã©p báº±ng tham sá»‘
`format` cá»§a Ollama (má»¥c 2.3.1).

*Báº£ng 2.x. NÄƒm cÃ´ng cá»¥ cá»§a vÃ²ng láº·p Ä‘iá»u tra*

| CÃ´ng cá»¥ | Python lÃ m gÃ¬ |
|---|---|
| `tra_event_id(id)` | Tráº£ Ã½ nghÄ©a cá»§a Event ID tá»« báº£ng tra viáº¿t sáºµn |
| `tra_mitre(ma)` | Tráº£ tÃªn, mÃ´ táº£, dáº¥u váº¿t báº¯t buá»™c vÃ  hoáº¡t Ä‘á»™ng há»£p lá»‡ dá»… nháº§m cá»§a ká»¹ thuáº­t |
| `lay_log_quanh(thoi_diem, phut)` | Láº¥y thÃªm sá»± kiá»‡n cÃ¹ng mÃ¡y, cÃ¹ng `LogonId` trong khoáº£ng Â± phÃºt (kÃ¨m PowerShell 4104 cÃ¹ng mÃ¡y), Ä‘Ã¡nh sá»‘ dÃ²ng tiáº¿p theo |
| `kiem_dau_vet(ma)` | Cháº¡y dáº¥u váº¿t báº¯t buá»™c cá»§a ká»¹ thuáº­t trÃªn phiÃªn, cho biáº¿t dáº¥u váº¿t náº±m á»Ÿ dÃ²ng nÃ o |
| `ket_luan(ma, bang_chung)` | Káº¿t thÃºc vá»›i má»™t mÃ£ á»©ng viÃªn (hoáº·c BINH_THUONG) vÃ  1â€“3 sá»‘ dÃ²ng báº±ng chá»©ng, náº¿u qua kiá»ƒm chá»©ng |

VÃ²ng láº·p cháº¡y tá»‘i Ä‘a 6 lÆ°á»£t. CÃ¡c cÆ¡ cháº¿ tá»± cháº·n lá»—i Ä‘Æ°á»£c thÃªm sau khi cháº¡y tháº­t vá»›i phi4-mini:

- SLM gá»i láº¡i Ä‘Ãºng má»™t hÃ nh Ä‘á»™ng Ä‘Ã£ gá»i thÃ¬ hÃ nh Ä‘á»™ng Ä‘Ã³ bá»‹ khÃ³a, gá»¡ khá»i danh sÃ¡ch Ä‘Æ°á»£c phÃ©p trong khuÃ´n JSON.
- Hai lÆ°á»£t cuá»‘i chá»‰ Ä‘Æ°á»£c gá»i `ket_luan`, báº¯t buá»™c cÃ³ mÃ£ vÃ  sá»‘ dÃ²ng báº±ng chá»©ng.
- Náº¿u SLM káº¿t luáº­n BINH_THUONG trong khi DuckDB xÃ¡c nháº­n phiÃªn Ä‘á»§ dáº¥u váº¿t, agent há»i láº¡i má»™t láº§n kÃ¨m cÃ¡c dÃ²ng dáº¥u váº¿t;
  SLM pháº£i nÃªu Ä‘Æ°á»£c hoáº¡t Ä‘á»™ng há»£p lá»‡ cá»¥ thá»ƒ hoáº·c chuyá»ƒn sang káº¿t luáº­n má»™t mÃ£. Náº¿u SLM váº«n giá»¯ BINH_THUONG, phiÃªn Ä‘Æ°á»£c
  ghi CHÆ¯A XÃC NHáº¬N Ä‘á»ƒ ngÆ°á»i phÃ¢n tÃ­ch xem láº¡i, khÃ´ng bá»‹ giáº¥u Ä‘i.

Háº¿t 6 lÆ°á»£t mÃ  chÆ°a cÃ³ káº¿t luáº­n qua kiá»ƒm chá»©ng thÃ¬ phiÃªn Ä‘Æ°á»£c ghi CHÆ¯A XÃC NHáº¬N; Ollama lá»—i thÃ¬ ghi riÃªng lÃ  SLM Lá»–I. á»ž
cháº¿ Ä‘á»™ khÃ´ng SLM, bÆ°á»›c 4 Ä‘Æ°á»£c thay báº±ng quy táº¯c "chá»n á»©ng viÃªn cÃ³ Ä‘iá»ƒm cao nháº¥t trong sá»‘ cÃ¡c á»©ng viÃªn Ä‘á»§ dáº¥u váº¿t", rá»“i
váº«n Ä‘i qua bÆ°á»›c 5.

**BÆ°á»›c 5 â€“ Kiá»ƒm chá»©ng.** Má»™t káº¿t luáº­n chá»‰ Ä‘Æ°á»£c cháº¥p nháº­n khi thá»a Ä‘á»“ng thá»i ba Ä‘iá»u kiá»‡n:

1. mÃ£ ká»¹ thuáº­t náº±m trong danh sÃ¡ch á»©ng viÃªn cá»§a bÆ°á»›c 2;
2. phiÃªn Ä‘á»§ dáº¥u váº¿t báº¯t buá»™c cá»§a ká»¹ thuáº­t Ä‘Ã³ (bÆ°á»›c 3);
3. cÃ¡c dÃ²ng báº±ng chá»©ng mÃ  SLM dáº«n ra cÃ³ tháº­t trong log vÃ  Ä‘Ãºng lÃ  dÃ²ng dáº¥u váº¿t.

Náº¿u khÃ´ng Ä‘áº¡t, agent tráº£ láº¡i lÃ½ do cho SLM. TrÆ°á»ng há»£p SLM chá»n Ä‘Ãºng mÃ£ nhÆ°ng dáº«n sai dÃ²ng, agent chá»‰ ra luÃ´n cÃ¡c dÃ²ng
dáº¥u váº¿t Ä‘Ãºng. ÄÃ¢y lÃ  cÃ¡ch agent tá»± phÃ¡t hiá»‡n lá»—i cá»§a chÃ­nh nÃ³ mÃ  khÃ´ng cáº§n ngÆ°á»i can thiá»‡p, Ä‘Ãºng yÃªu cáº§u tháº§y Ä‘áº·t ra khi
duyá»‡t Ä‘á» cÆ°Æ¡ng. VÃ­ dá»¥ á»Ÿ ká»‹ch báº£n Dumpert (má»¥c 3.4.9), SLM bá»‹ tá»« chá»‘i á»Ÿ lÆ°á»£t 5 vÃ  sá»­a láº¡i Ä‘Ãºng á»Ÿ lÆ°á»£t 6.

**BÆ°á»›c 6 â€“ Cáº£nh bÃ¡o.** BÆ°á»›c nÃ y chá»‰ báº­t khi demo, cháº¡y sau khi Ä‘Ã£ cÃ³ káº¿t luáº­n. SLM Ä‘Æ°á»£c gá»i thÃªm má»™t láº§n Ä‘á»ƒ viáº¿t giáº£i
thÃ­ch vÃ  Ä‘á» xuáº¥t á»©ng phÃ³, chá»‰ dá»±a trÃªn cÃ¡c dÃ²ng báº±ng chá»©ng Ä‘Ã£ qua kiá»ƒm chá»©ng. BÆ°á»›c 6 khÃ´ng lÃ m thay Ä‘á»•i káº¿t luáº­n vÃ 
khÃ´ng báº­t khi Ä‘o chÃ­nh thá»©c.

**PhÃ¡t hiá»‡n sá»›m vÃ  ná»‘i chuá»—i táº¥n cÃ´ng.** á»ž cháº¿ Ä‘á»™ phÃ¡t láº¡i vÃ  theo dÃµi trá»±c tiáº¿p, sá»± kiá»‡n Ä‘Æ°á»£c náº¡p dáº§n theo thá»i gian.
Sau má»—i Ä‘á»£t, 6 bÆ°á»›c cháº¡y láº¡i trÃªn cÃ¡c phiÃªn vá»«a cÃ³ sá»± kiá»‡n má»›i, nÃªn agent cÃ³ thá»ƒ káº¿t luáº­n ngay khi phiÃªn má»›i cÃ³ vÃ i sá»±
kiá»‡n Ä‘áº§u. Khi má»™t phiÃªn Ä‘Ã£ cÃ³ káº¿t luáº­n, agent Ä‘áº·t má»‘c, vÃ  cÃ¡c sá»± kiá»‡n Ä‘áº¿n sau má»‘c Ä‘Æ°á»£c xÃ©t nhÆ° má»™t Ä‘oáº¡n má»›i; nhá» váº­y
má»™t phiÃªn dÃ i cÃ³ thá»ƒ cÃ³ nhiá»u káº¿t luáº­n. CÃ¡c káº¿t luáº­n trÃªn cÃ¹ng má»™t mÃ¡y, cÃ¡ch nhau khÃ´ng quÃ¡ 60 phÃºt, Ä‘Æ°á»£c ná»‘i thÃ nh
chuá»—i táº¥n cÃ´ng theo cÃ¡c giai Ä‘oáº¡n á»Ÿ má»¥c 1.3.3 (`src/chuoi_tan_cong.py`). CÃ¹ng má»™t ká»¹ thuáº­t láº·p láº¡i trong vÃ²ng 300 giÃ¢y
Ä‘Æ°á»£c gá»™p thÃ nh má»™t bÆ°á»›c; quy táº¯c gá»™p nÃ y chá»‰ áº£nh hÆ°á»Ÿng tá»›i cÃ¡ch hiá»ƒn thá»‹, khÃ´ng thÃªm hay bá»›t káº¿t luáº­n nÃ o.

### 2.5.3. CÃ¡ch Ä‘o káº¿t quáº£

Agent Ä‘Æ°á»£c Ä‘o theo Ä‘Æ¡n vá»‹ phiÃªn (`src/danh_gia.py`), vá»›i cÃ¡c Ä‘á»‹nh nghÄ©a á»Ÿ báº£ng dÆ°á»›i.

*Báº£ng 2.x. Äá»‹nh nghÄ©a cÃ¡c loáº¡i káº¿t quáº£ khi Ä‘o*

| KÃ½ hiá»‡u | Äá»‹nh nghÄ©a |
|---|---|
| TP | PhiÃªn táº¥n cÃ´ng Ä‘Æ°á»£c Káº¾T LUáº¬N Ä‘Ãºng mÃ£ ká»¹ thuáº­t |
| FN | PhiÃªn táº¥n cÃ´ng cÃ²n láº¡i: dá»«ng á»Ÿ bÆ°á»›c 2, chÆ°a xÃ¡c nháº­n, SLM lá»—i, hoáº·c káº¿t luáº­n sai mÃ£ |
| FP | PhiÃªn log bÃ¬nh thÆ°á»ng bá»‹ Káº¾T LUáº¬N, cá»™ng phiÃªn táº¥n cÃ´ng bá»‹ Káº¾T LUáº¬N sai mÃ£ |

Precision = TP / (TP + FP)                                                                           (2.5)

Recall = TP / (TP + FN)                                                                              (2.6)

F1 = 2 Â· Precision Â· Recall / (Precision + Recall)                                                   (2.7)

Tá»· lá»‡ bÃ¡o nháº§m = sá»‘ phiÃªn log bÃ¬nh thÆ°á»ng bá»‹ Káº¾T LUáº¬N / tá»•ng sá»‘ phiÃªn log bÃ¬nh thÆ°á»ng                  (2.8)

PhiÃªn trong file táº¥n cÃ´ng khÃ´ng Ä‘Æ°á»£c gÃ¡n nhÃ£n thÃ¬ khÃ´ng tÃ­nh vÃ o chá»‰ sá»‘, vÃ¬ file táº¥n cÃ´ng cÃ³ thá»ƒ láº«n hoáº¡t Ä‘á»™ng bÃ¬nh
thÆ°á»ng. NgoÃ i cÃ¡c chá»‰ sá»‘ trÃªn, agent cÃ²n Ä‘Æ°á»£c Ä‘o thá»i gian xá»­ lÃ½ trung bÃ¬nh má»—i phiÃªn vÃ  Ä‘á»™ sá»›m (sá»‘ sá»± kiá»‡n tÃ­nh tá»« Ä‘áº§u
phiÃªn Ä‘áº¿n khi Ä‘á»§ Ä‘iá»u kiá»‡n káº¿t luáº­n Ä‘Ãºng). Äá»™ sá»›m khÃ´ng Ä‘o á»Ÿ cháº¿ Ä‘á»™ vÃ²ng láº·p Ä‘iá»u tra, vÃ¬ cháº¡y láº¡i cáº£ vÃ²ng láº·p sau má»—i
sá»± kiá»‡n má»›i quÃ¡ cháº­m trÃªn CPU khi Ä‘o sá»‘ lÆ°á»£ng lá»›n. Máº«u thá»­ nhá», nÃªn káº¿t quáº£ chÃ­nh kÃ¨m khoáº£ng tin cáº­y 95% theo phÆ°Æ¡ng
phÃ¡p Wilson.

Bá»‘n cÃ¡ch Ä‘Æ°á»£c so trÃªn cÃ¹ng cÃ¡c phiÃªn: (1) Sigma/Hayabusa, dá»±a trÃªn luáº­t, khÃ´ng há»c; (2) khÃ´ng SLM, gá»“m bÆ°á»›c 2, 3 vÃ  5;
(3) vÃ²ng láº·p Ä‘iá»u tra vá»›i phi4-mini gá»‘c; (4) vÃ²ng láº·p Ä‘iá»u tra vá»›i phi4-mini sau fine-tune. NgoÃ i ra, bá»‘n SLM thuá»™c bá»‘n
há» khÃ¡c nhau Ä‘Æ°á»£c so vá»›i nhau á»Ÿ cháº¿ Ä‘á»™ há»i SLM má»™t láº§n, trÃªn cÃ¹ng bá»™ thá»­.

Quy trÃ¬nh Ä‘o Ä‘Æ°á»£c giá»¯ tÃ¡ch báº¡ch: má»i thay Ä‘á»•i chá»‰ Ä‘Æ°á»£c thá»­ trÃªn bá»™ phÃ¡t triá»ƒn. Khi Ä‘á»§ Ä‘iá»u kiá»‡n, cáº¥u hÃ¬nh Ä‘Æ°á»£c khÃ³a
báº±ng má»™t tag trong kho mÃ£ nguá»“n (`khoa-do-cuoi-tuan8`), rá»“i Ä‘o bá»™ thá»­ vÃ  log mÃ¡y láº¡ thá»© hai Ä‘Ãºng má»™t láº§n. Sau khi xem
káº¿t quáº£, nhÃ³m khÃ´ng chá»‰nh láº¡i cáº¥u hÃ¬nh. Bá»™ thá»­ tá»«ng Ä‘Æ°á»£c Ä‘o á»Ÿ tuáº§n 5â€“6 vá»›i cáº¥u hÃ¬nh cÅ©, nÃªn khÃ´ng hoÃ n toÃ n "chÆ°a
tháº¥y"; pháº§n dá»¯ liá»‡u tháº­t sá»± chÆ°a ai xem trÆ°á»›c láº§n Ä‘o cuá»‘i chá»‰ cÃ³ log mÃ¡y láº¡ thá»© hai.

### 2.5.4. So sÃ¡nh vá»›i cÃ´ng cá»¥ dá»±a trÃªn luáº­t (Sigma/Hayabusa)

Äá»ƒ cÃ³ Ä‘á»‘i chá»©ng, nhÃ³m cháº¡y Hayabusa ([15]), má»™t cÃ´ng cá»¥ Ã¡p bá»™ luáº­t Sigma ([11]) trá»±c tiáº¿p lÃªn file log Windows, trÃªn cÃ¹ng dá»¯ liá»‡u Ä‘Ã£ dÃ¹ng cho agent. Cáº£nh bÃ¡o cá»§a Hayabusa Ä‘Æ°á»£c ghÃ©p vá»›i tá»«ng
phiÃªn cá»§a agent theo bá»™ ba (tÃªn file, Event ID, thá»i Ä‘iá»ƒm `UtcTime` gá»‘c trong EventData). NhÃ³m khÃ´ng dÃ¹ng `RecordID`,
vÃ¬ hai há»‡ thá»‘ng Ä‘á»c trÆ°á»ng nÃ y tá»« hai chá»— khÃ¡c nhau trong file EVTX, cÅ©ng khÃ´ng dÃ¹ng cá»™t thá»i gian máº·c Ä‘á»‹nh cá»§a
Hayabusa, vÃ¬ cá»™t Ä‘Ã³ lÃ  thá»i Ä‘iá»ƒm ghi log chá»© khÃ´ng pháº£i `UtcTime` tháº­t cá»§a sá»± kiá»‡n. Má»™t phiÃªn chá»‰ Ä‘Æ°á»£c tÃ­nh lÃ  phÃ¡t
hiá»‡n Ä‘Ãºng khi Hayabusa cÃ³ cáº£nh bÃ¡o Ä‘Ãºng mÃ£ ká»¹ thuáº­t, so khá»›p qua nhÃ£n `MitreTags` cá»§a luáº­t, chá»© khÃ´ng chá»‰ "cÃ³ cáº£nh bÃ¡o
báº¥t ká»³". Sigma khÃ´ng Ä‘Æ°á»£c chá»‰nh theo dá»¯ liá»‡u nÃ o cá»§a nhÃ³m; vÃ¬ váº­y báº£ng chÃ­nh chá»‰ tÃ­nh cÃ¡c file chÆ°a dÃ¹ng Ä‘á»ƒ chá»‰nh agent,
Ä‘á»ƒ so sÃ¡nh cÃ´ng báº±ng giá»¯a hai bÃªn.

### 2.5.5. Fine-tune SLM

Dá»¯ liá»‡u fine-tune Ä‘Æ°á»£c sinh tá»« log huáº¥n luyá»‡n Splunk Attack Data (`src/sinh_du_lieu_finetune.py`), khÃ´ng láº¥y tá»« bá»™ phÃ¡t
triá»ƒn, bá»™ thá»­ hay log chuá»—i T1. Vá»›i má»—i file cÃ³ nhÃ£n, chÆ°Æ¡ng trÃ¬nh cháº¡y láº¡i bÆ°á»›c 1â€“3 Ä‘á»ƒ cÃ³ Ä‘Ãºng danh sÃ¡ch á»©ng viÃªn vÃ 
cÃ¡c dÃ²ng log nhÆ° khi agent cháº¡y tháº­t. Äáº§u vÃ o cá»§a má»—i máº«u lÃ  cÃ¢u há»i á»Ÿ bÆ°á»›c káº¿t luáº­n; Ä‘Ã¡p Ã¡n lÃ  má»™t JSON gá»“m mÃ£ ká»¹ thuáº­t
vÃ  sá»‘ dÃ²ng báº±ng chá»©ng. Káº¿t quáº£ thu Ä‘Æ°á»£c 60 máº«u táº¥n cÃ´ng phá»§ cáº£ 8 ká»¹ thuáº­t: T1059.001 24 máº«u, T1021.001 7, T1053.005 7,
T1547.001 7, T1105 6, T1003.001 5, T1070.001 3, T1136.001 1.

Bá»™ dá»¯ liá»‡u khÃ´ng cÃ³ máº«u BINH_THUONG. Báº£n Ä‘áº§u tá»«ng gÃ¡n BINH_THUONG cho cÃ¡c phiÃªn Ä‘á»§ dáº¥u váº¿t nhÆ°ng khÃ´ng khá»›p chuá»—i táº¥n
cÃ´ng Ä‘Ã£ biáº¿t. Khi kiá»ƒm tra láº¡i, cÃ¡c phiÃªn nÃ y láº«n cáº£ táº¥n cÃ´ng tháº­t (mimikatz Ä‘á»c lsass, cÃ i Invoke-AtomicRedTeam) vÃ 
ráº¥t nhiá»u lá»‡nh `-EncodedCommand`, nÃªn nhÃ³m bá». Log bÃ¬nh thÆ°á»ng cá»§a nhÃ³m láº¡i gáº§n nhÆ° khÃ´ng cÃ³ phiÃªn nÃ o Ä‘á»§ dáº¥u váº¿t (log
cá»§a DÅ©ng: 1/353 phiÃªn), nÃªn khÃ´ng láº¥y thÃªm Ä‘Æ°á»£c máº«u.

MÃ´ hÃ¬nh Ä‘Æ°á»£c fine-tune báº±ng QLoRA 4-bit (má»¥c 2.4.2) trÃªn Phi-4-mini-instruct, vá»›i LoRA háº¡ng r = 16, alpha = 32, gáº¯n vÃ o
cÃ¡c lá»›p `qkv_proj`, `o_proj`, `gate_up_proj`, `down_proj`; 3 epoch, learning rate 2e-4, trÃªn GPU Tesla T4 cá»§a Google
Colab. Sau khi huáº¥n luyá»‡n, adapter Ä‘Æ°á»£c gá»™p vÃ o mÃ´ hÃ¬nh gá»‘c, chuyá»ƒn sang GGUF lÆ°á»£ng tá»­ hÃ³a Q4_K_M, rá»“i náº¡p vÃ o Ollama
vá»›i tÃªn `phi4mini-tuan8`. MÃ´ hÃ¬nh Ä‘Æ°á»£c fine-tune theo Ä‘á»‹nh dáº¡ng há»i má»™t láº§n, nÃªn khi dÃ¹ng trong vÃ²ng láº·p Ä‘iá»u tra,
Ä‘á»‹nh dáº¡ng cÃ¢u há»i khÃ¡c vá»›i lÃºc huáº¥n luyá»‡n. Sá»‘ liá»‡u huáº¥n luyá»‡n (loss, thá»i gian, VRAM) trÃ¬nh bÃ y á»Ÿ má»¥c 3.4.3.

### 2.5.6. HÆ°á»›ng Ä‘Ã£ thá»­ vÃ  bá»: táº§ng rá»™ng

Báº£n thiáº¿t káº¿ tuáº§n 2 cÃ³ hai táº§ng. Táº§ng rá»™ng nháº­n diá»‡n, khÃ´ng kiá»ƒm chá»©ng, 144 ká»¹ thuáº­t Windows cÃ³ log Sysmon/PowerShell
trong Splunk Attack Data (79 ká»¹ thuáº­t cÃ³ tá»« 3 file trá»Ÿ lÃªn). Táº§ng sÃ¢u lÃ  8 ká»¹ thuáº­t cÃ³ kiá»ƒm chá»©ng dáº¥u váº¿t Ä‘áº§y Ä‘á»§. Sau
nháº­n xÃ©t cá»§a giáº£ng viÃªn hÆ°á»›ng dáº«n sau tuáº§n 4, nhÃ³m bá» táº§ng rá»™ng Ä‘á»ƒ táº­p trung vÃ o cÃ¢u há»i cá»‘t lÃµi: SLM cÃ³ giÃºp phÃ¡t hiá»‡n
tá»‘t hÆ¡n luáº­t vÃ  dáº¥u váº¿t hay khÃ´ng. Tá»« Ä‘Ã³, nhÃ³m chá»‰ lÃ m sÃ¢u vÃ  kiá»ƒm chá»©ng ká»¹ 8 ká»¹ thuáº­t.

## 2.6. Dá»¯ liá»‡u

### 2.6.1. Nguá»“n dá»¯ liá»‡u

*Báº£ng 2.x. CÃ¡c nguá»“n dá»¯ liá»‡u vÃ  má»¥c Ä‘Ã­ch sá»­ dá»¥ng*

| Nguá»“n | Ná»™i dung | DÃ¹ng Ä‘á»ƒ |
|---|---|---|
| Splunk Attack Data ([13]) | Log Sysmon/PowerShell cá»§a cÃ¡c ká»¹ thuáº­t táº¥n cÃ´ng Ä‘Ã£ mÃ´ phá»ng, cÃ³ nhÃ£n ATT&CK | Huáº¥n luyá»‡n máº«u chuá»—i; sinh dá»¯ liá»‡u fine-tune |
| EVTX-ATTACK-SAMPLES ([1]) | File `.evtx` máº«u cá»§a nhiá»u ká»¹ thuáº­t táº¥n cÃ´ng | Bá»™ thá»­ cá»‘ Ä‘á»‹nh, tÃ¡ch riÃªng khá»i huáº¥n luyá»‡n |
| Atomic Red Team ([10]) cháº¡y trÃªn mÃ¡y áº£o DACN-LAB, cá»™ng cÃ¡c lá»‡nh gÃµ tay | Táº¥n cÃ´ng do nhÃ³m tá»± táº¡o | Bá»™ phÃ¡t triá»ƒn |
| MÃ¡y cá»§a 3 thÃ nh viÃªn | Log dÃ¹ng mÃ¡y háº±ng ngÃ y, Sysmon vÃ  Script Block Logging theo cÃ¹ng má»™t cáº¥u hÃ¬nh | Há»c lá»›p bÃ¬nh thÆ°á»ng; bá»™ phÃ¡t triá»ƒn; Ä‘o bÃ¡o nháº§m |
| Laptop cá»§a má»™t ngÆ°á»i ngoÃ i nhÃ³m (mÃ¡y láº¡ thá»© hai) | 1.332 phiÃªn trong 8 ngÃ y | Chá»‰ Ä‘á»ƒ Ä‘o bÃ¡o nháº§m á»Ÿ láº§n Ä‘o cuá»‘i |
| Log chuá»—i T1 (mÃ¡y áº£o DACN-LAB) | 62 sá»± kiá»‡n theo má»™t ká»‹ch báº£n táº¥n cÃ´ng nhiá»u giai Ä‘oáº¡n | Thá»­ ná»‘i chuá»—i vÃ  demo |

Äá» cÆ°Æ¡ng dá»± kiáº¿n dÃ¹ng thÃªm OTRF Security Datasets. Thá»±c táº¿ á»Ÿ tuáº§n 2 nhÃ³m chá»‰ Ä‘á»c pháº§n metadata cá»§a kho nÃ y Ä‘á»ƒ Ä‘áº¿m Ä‘á»™
phá»§ ká»¹ thuáº­t, khÃ´ng táº£i vÃ  khÃ´ng dÃ¹ng log nÃ o cá»§a OTRF.

### 2.6.2. GÃ¡n nhÃ£n vÃ  sinh kÃ½ hiá»‡u

Má»—i sá»± kiá»‡n Sysmon hoáº·c PowerShell Ä‘Æ°á»£c Ä‘á»•i thÃ nh má»™t kÃ½ hiá»‡u ngáº¯n mang tÃªn hÃ nh Ä‘á»™ng vÃ  tÃªn tiáº¿n trÃ¬nh hoáº·c tÃ i nguyÃªn
liÃªn quan (má»¥c 2.5.2, bÆ°á»›c 2). NhÃ£n ká»¹ thuáº­t cá»§a má»™t file log Ä‘Æ°á»£c gÃ¡n theo cÃ¢y tiáº¿n trÃ¬nh: tiáº¿n trÃ¬nh gá»‘c nÃ o cÃ³ sá»±
kiá»‡n khá»›p dáº¥u hiá»‡u cá»§a má»™t ká»¹ thuáº­t thÃ¬ toÃ n bá»™ chuá»—i kÃ½ hiá»‡u cá»§a cÃ¢y Ä‘Ã³ Ä‘Æ°á»£c gÃ¡n nhÃ£n ká»¹ thuáº­t áº¥y. Danh sÃ¡ch file vÃ 
nhÃ£n lÆ°u trong `data/nhan-file.csv`. Viá»‡c gÃ¡n nhÃ£n Ä‘á»c trá»±c tiáº¿p lá»‡nh vÃ  sá»± kiá»‡n tháº­t trong tá»«ng file, khÃ´ng láº¥y tá»« káº¿t
quáº£ mÃ  agent tráº£ vá».

### 2.6.3. Dá»¯ liá»‡u huáº¥n luyá»‡n

Tá»« 64 file Splunk Attack Data cÃ³ nhÃ£n, 45 file cho ra chuá»—i dÃ¹ng Ä‘Æ°á»£c, tá»•ng cá»™ng 292 chuá»—i. Sau khi bá» cÃ¡c chuá»—i trÃ¹ng
nhau trong cÃ¹ng má»™t file cÃ²n 128 chuá»—i, phÃ¢n bá»‘ nhÆ° báº£ng dÆ°á»›i.

*Báº£ng 2.x. Dá»¯ liá»‡u huáº¥n luyá»‡n máº«u chuá»—i*

| Ká»¹ thuáº­t | Sá»‘ file | Sá»‘ chuá»—i |
|---|---|---|
| T1003.001 | 3 | 15 |
| T1021.001 | 8 | 11 |
| T1053.005 | 7 | 15 |
| T1059.001 | 16 | 54 |
| T1070.001 | 2 | 3 |
| T1105 | 5 | 14 |
| T1136.001 | 1 | 3 |
| T1547.001 | 3 | 13 |

Hai ká»¹ thuáº­t T1070.001 vÃ  T1136.001 chá»‰ cÃ³ 3 chuá»—i huáº¥n luyá»‡n, nÃªn sá»‘ Ä‘o liÃªn quan tá»›i hai ká»¹ thuáº­t nÃ y chÆ°a Ä‘Ã¡ng tin.
Lá»›p bÃ¬nh thÆ°á»ng há»c tá»« 603 phiÃªn Ä‘áº§u (60%) trong log bÃ¬nh thÆ°á»ng cá»§a mÃ¡y ThiÃªn, cáº¯t thÃ nh 6.608 cá»­a sá»•. Lá»›p nÃ y chá»‰
Ä‘áº¿m nhá»¯ng Ä‘oáº¡n kÃ½ hiá»‡u tá»«ng xuáº¥t hiá»‡n trong chuá»—i táº¥n cÃ´ng; vÃ¬ váº­y file mÃ´ hÃ¬nh Ä‘Æ°a lÃªn GitHub khÃ´ng mang tÃªn tiáº¿n
trÃ¬nh riÃªng cá»§a mÃ¡y dÃ¹ng Ä‘á»ƒ thu log.

### 2.6.4. Bá»™ phÃ¡t triá»ƒn

VÃ¬ khÃ´ng Ä‘Æ°á»£c Ä‘á»¥ng vÃ o bá»™ thá»­ khi cÃ²n Ä‘ang chá»‰nh code, nhÃ³m tá»± táº¡o dá»¯ liá»‡u táº¥n cÃ´ng trÃªn mÃ¡y áº£o DACN-LAB (Windows 11
Enterprise LTSC, Sysmon 15.22, cÃ¹ng cáº¥u hÃ¬nh Sysmon vá»›i mÃ¡y tháº­t). Bá»™ phÃ¡t triá»ƒn chÃ­nh gá»“m 21 test há»£p lá»‡ cá»§a Atomic
Red Team: T1136.001 Ã—4, T1547.001 Ã—5, T1053.005 Ã—5, T1059.001 Ã—4, T1105 Ã—3. Khi cháº¡y, cÃ³ 6/27 test bá»‹ Windows Defender
cháº·n. NhÃ³m phÃ¡t hiá»‡n cÃ´ng cá»¥ cháº¡y test tá»± sinh thÃªm tiáº¿n trÃ¬nh `hostname.exe` rá»“i `whoami.exe` á»Ÿ Ä‘áº§u má»i phiÃªn, lÃ m
Ä‘iá»ƒm so khá»›p chuá»—i cao giáº£ táº¡o, nÃªn Ä‘Ã£ lá»c bá» hai sá»± kiá»‡n nÃ y khá»i báº£n sao log dÃ¹ng Ä‘á»ƒ Ä‘o. NgoÃ i ra, nhÃ³m gÃµ tay thÃªm 14
lá»‡nh á»Ÿ tuáº§n 6 Ä‘á»ƒ so sÃ¡nh cÃ¡ch gá»i trá»±c tiáº¿p cÃ´ng cá»¥ há»‡ thá»‘ng vá»›i cÃ¡ch gá»i qua cmdlet PowerShell, vÃ  24 lá»‡nh á»Ÿ tuáº§n 7 Ä‘á»ƒ
thá»­ huáº¥n luyá»‡n láº¡i mÃ´ hÃ¬nh vá»›i cÃ¡c phiÃªn ngáº¯n.
Pháº§n log bÃ¬nh thÆ°á»ng cá»§a bá»™ phÃ¡t triá»ƒn gá»“m 3.099 phiÃªn, tá»« log cá»§a DÅ©ng (2.573 phiÃªn) vÃ  log tuáº§n 1 cá»§a ThiÃªn (526
phiÃªn). VÃ¬ Ä‘Ã£ dÃ¹ng Ä‘á»ƒ chá»‰nh agent, bá»™ phÃ¡t triá»ƒn chá»‰ dÃ¹ng Ä‘á»ƒ so sÃ¡nh cÃ¡c cÃ¡ch lÃ m vá»›i nhau, khÃ´ng dÃ¹ng Ä‘á»ƒ bÃ¡o cÃ¡o hiá»‡u
nÄƒng.

### 2.6.5. Bá»™ thá»­ cá»‘ Ä‘á»‹nh vÃ  log mÃ¡y láº¡

Bá»™ thá»­ (`data/bo-thu.csv`) láº¥y tá»« EVTX-ATTACK-SAMPLES vÃ  giá»¯ tÃ¡ch biá»‡t hoÃ n toÃ n khá»i dá»¯ liá»‡u huáº¥n luyá»‡n. Hai file tá»«ng
Ä‘Æ°á»£c dÃ¹ng trong lÃºc phÃ¡t triá»ƒn Ä‘Ã£ bá»‹ tÃ¡ch khá»i báº£ng chÃ­nh: Dumpert (dÃ¹ng cháº¡y thá»­ vÃ  sá»­a code tuáº§n 4â€“5) vÃ  SharpRDP
(dÃ¹ng khi thiáº¿t káº¿ kÃ½ hiá»‡u ngÃ y 28/10, tuáº§n 3). Sau khi tÃ¡ch, bá»™ thá»­ cÃ²n 29 phiÃªn táº¥n cÃ´ng cÃ³ nhÃ£n, thuá»™c 19 file. Pháº§n log bÃ¬nh
thÆ°á»ng cá»§a bá»™ thá»­ gá»“m 3.290 phiÃªn: ThiÃªn tuáº§n 3 (807), ThiÃªn tuáº§n 4 (1.704) vÃ  mÃ¡y KhÃ´i 7 ngÃ y (779). Log cá»§a DÅ©ng
khÃ´ng Ä‘Æ°á»£c tÃ­nh vÃ o báº£ng chÃ­nh vÃ¬ Ä‘Ã£ dÃ¹ng Ä‘á»ƒ chá»‰nh dáº¥u váº¿t báº¯t buá»™c. Má»™t sá»‘ nhÃ£n trong bá»™ thá»­ cÃ²n Ä‘Ã¡ng nghi vÃ  Ä‘Æ°á»£c ghi
chÃº riÃªng trong `data/bo-thu.csv`.

Log mÃ¡y láº¡ thá»© hai thu tá»« laptop Windows cá»§a má»™t ngÆ°á»i ngoÃ i nhÃ³m, cháº¡y Sysmon cÃ¹ng cáº¥u hÃ¬nh tá»« 25/11 Ä‘áº¿n 3/12/2026,
gá»“m 1.332 phiÃªn. Log nÃ y chá»‰ dÃ¹ng Ä‘á»ƒ Ä‘o bÃ¡o nháº§m á»Ÿ láº§n Ä‘o cuá»‘i, khÃ´ng dÃ¹ng Ä‘á»ƒ há»c hay chá»‰nh agent. Trong tÃ i liá»‡u cá»§a
nhÃ³m, mÃ¡y nÃ y chá»‰ Ä‘Æ°á»£c gá»i lÃ  "mÃ¡y láº¡ thá»© hai", khÃ´ng ghi tÃªn chá»§ mÃ¡y.