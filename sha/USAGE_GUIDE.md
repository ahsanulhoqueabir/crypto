# SHA-512 Interactive Lab: Usage Guide

এই guide-এ `sha512_interactive.ipynb`-এর প্রতিটা control (button, dropdown, slider, checkbox) কী করে, আর প্রতিটা option বেছে নিলে notebook-এ **কী বদলায়**, সেটা দেখানো হয়েছে।

> **কীভাবে পড়বে:** প্রতিটা option একটা ভাঁজ করা অংশে (▸) আছে। কোনো option-এর নামে click করলে সেটা খুলে যাবে এবং দেখাবে সেই option বেছে নিলে কী বদলায়। সব উদাহরণ notebook-এর আসল output থেকে নেওয়া। Default message হলো **`CSEJNU`**, যদি না অন্য কিছু বলা থাকে।

---

## Quick reference

| Control | কোথায় | কাজ |
|---|---|---|
| [Example list](#1-example-list) | Module 1 | তৈরি করা message বেছে নেওয়া, সাথে সাথে process হয় |
| [Message box + Process](#2-message-box--process) | Module 1 | নিজের message দিয়ে সব module আবার হিসাব করা |
| [Reset](#3-reset) | Module 1 | সব control শুরুর মানে ফিরিয়ে আনা |
| [Bit inspector buttons + Start bit slider](#4-bit-inspector-buttons--start-bit-slider) | Module 2 | Padded message-এর কোন 256 bit দেখা যাবে সেটা ঠিক করা |
| [Show binary](#5-show-binary-module-3) | Module 3 | Block 0-এর hex-এর নিচে binary দেখানো |
| [Inspect word + Show binary](#6-inspect-word--show-binary-module-4) | Module 4 | W[0]–W[15]-এর একটা word bit ধরে দেখা |
| [W[t] slider, Prev, Next](#7-wt-slider-prev-next-module-5) | Module 5 | কোন expanded word W[16]–W[79] derive হবে সেটা বেছে নেওয়া |
| [Schedule step buttons](#8-schedule-step-buttons-module-5) | Module 5 | Derivation-এর একটা অংশ আলাদা করে দেখা |
| [Binary checkboxes](#9-binary-checkboxes-module-5) | Module 5 | Component table আর 80-word table-এ binary column |
| [Round 1 step buttons](#10-round-1-step-buttons-module-8) | Module 8 | Round 1-এর হিসাব এক ধাপ করে দেখা |
| [Code functions (fallback)](#11-code-functions-widgets-ছাড়া) | যেকোনো code cell | Widget ছাড়া code দিয়ে একই কাজ |

**শুরু করতে:** Colab-এ notebook খুলে **Runtime → Run all** চালাও। সব module `CSEJNU` দিয়ে ভরে যাবে।

Notebook-এর প্রতিটা module-এর উপরে একটা progress bar (`1 Input · 2 Padding · … · Round 1`) আর একটা হলুদ badge **`Block 0 (first block) of n`** থাকে। কোনো control বদলালে শুধু তার সাথে সম্পর্কিত module update হয়।

---

## 1. Example list

**কোথায়:** Module 1, message box-এর উপরে **Example** dropdown।
**কাজ:** একটা তৈরি করা message message box-এ বসিয়ে দেয় এবং **সাথে সাথে process করে**। Process click করতে হয় না।

<details>
<summary><b>Option: CSEJNU</b></summary>

| কী বদলায় | মান |
|---|---|
| Letters → bytes | C S E J N U → `02 12 04 09 0d 14` |
| L / K / blocks | 48 bits / 847 / 1 block |
| W[0] (Module 4) | `021204090d148000` |
| Status line | `Processed “CSEJNU” · 6 bytes · L = 48 bits · 1 block(s) · showing Block 0` |

</details>

<details>
<summary><b>Option: AHSANULHOQUEABIR</b></summary>

| কী বদলায় | মান |
|---|---|
| Letters → bytes | `00 07 12 00 0d 14 0b 07 0e 10 14 04 00 01 08 11` |
| L / K / blocks | 128 bits / 767 / 1 block |
| W[0] | `000712000d140b07` |

16টা letter = 16 bytes = ঠিক 2টা word, তাই W[0] আর W[1] পুরোটা message দিয়ে ভরা, padding-এর `80` শুরু হয় W[2]-তে।

</details>

<details>
<summary><b>Option: JAGANNATHUNIVERSITY</b></summary>

| কী বদলায় | মান |
|---|---|
| Letters → bytes | `09 00 06 00 0d 0d 00 13 07 14 0d 08 15 04 11 12 08 13 18` |
| L / K / blocks | 152 bits / 743 / 1 block |
| W[0] | `090006000d0d0013` |

</details>

<details>
<summary><b>Option: csejnu (lower case = same values)</b></summary>

Bytes, L, K, W[0] আর **সব module-এর সব মান** `CSEJNU`-এর মতোই থাকে (`02 12 04 09 0d 14`)। শুধু Module 1-এর "Character" column-এ ছোট হাতের অক্ষর দেখায়। এটা দেখায় যে mapping case-insensitive।

</details>

<details>
<summary><b>Option: 111 letters → 1 block (tight fit)</b></summary>

| কী বদলায় | মান |
|---|---|
| L / K / blocks | 888 bits / **7** / 1 block |
| Module 2 equation | `888 + 1 + 7 + 128 = 1024 = 1024 × 1` |
| `1` bit position | 888 |

K = 7 হলো সম্ভাব্য সবচেয়ে কম zero, কারণ `1` bit-এর পরের 7টা zero মিলে `0x80` byte হয়।

</details>

<details>
<summary><b>Option: 112 letters → 2 blocks (extra block)</b></summary>

| কী বদলায় | মান |
|---|---|
| L / K / blocks | 896 bits / **1023** / **2 blocks** |
| Module 2 | হলুদ note: *"L mod 1024 = 896 ≥ 896 → … an extra block is added."* |
| Module 2 per-block bar | Block 0 = message 896 + `1` bit + 127 zeros; Block 1 = 896 zeros + 128-bit length |
| Module 3 | মোট 2টা block; Block 1-এর পাশে "not shown" |
| হলুদ badge | `Block 0 (first block) of 2` |

</details>

<details>
<summary><b>Option: 113 letters → 2 blocks</b></summary>

L = 904, K = 1015, 2 blocks। `1` bit position 904, length field শুরু 1920-এ।

</details>

<details>
<summary><b>Option: 304 letters → 3 blocks</b></summary>

`JAGANNATHUNIVERSITY` × 16। L = 2432, K = 511, **3 blocks**। Module 3-এ তিনটা block-এর তালিকা দেখায়; Modules 4–8 শুধু Block 0 ব্যবহার করে।

</details>

<details>
<summary><b>Option: Empty message</b></summary>

L = 0, K = 895, 1 block। Module 1-এ note: *"Empty message: 0 letters, 0 bytes, L = 0 bits. Padding still produces one full block."* W[0] = `8000000000000000` (শুধু padding-এর `1` bit)।

</details>

---

## 2. Message box + Process

**কোথায়:** Module 1।
**কাজ:** Box-এ letter (A–Z, a–z) লিখে **Process** click করলে Module 1–8 সব নতুন message দিয়ে আবার হিসাব হয়। Mapping: `A/a = 0 … Z/z = 25`।

<details>
<summary><b>Box-এ লেখা বদলালে (Process click করার আগে)</b></summary>

Box-এর নিচে কমলা রঙে লেখা আসে: *"Input changed — click **Process** to update every module."* Module-গুলো তখনও **পুরোনো** message দেখায়। Process click না করা পর্যন্ত কিছু বদলায় না।

</details>

<details>
<summary><b>Valid message দিয়ে Process (যেমন <code>CSEJNU</code> → <code>AHSANULHOQUEABIR</code>)</b></summary>

| Module | কী বদলায় |
|---|---|
| Status line | সবুজ: `Processed “AHSANULHOQUEABIR” · 16 bytes · L = 128 bits · 1 block(s) · showing Block 0` |
| 1 | Character table-এ 16টা row, byte stream `00 07 12 00 …` |
| 2 | L 48 → 128, K 847 → 767; bit inspector আবার bit 0-এ |
| 3–4 | Block 0-এর hex, W[0] `021204090d148000` → `000712000d140b07` |
| 5 | পুরো 80-word schedule নতুন করে |
| 6 | **বদলায় না** (H0–H7 constant) |
| 7 | **বদলায় না** (a–h = H0–H7) |
| 8 | W[0] বদলায়, তাই T1, new a, new e বদলায়; Σ1, Ch, Σ0, Maj, T2 **বদলায় না** (এগুলো শুধু H0–H7-এর উপর নির্ভর করে) |

</details>

<details>
<summary><b>Invalid message দিয়ে Process (যেমন <code>CSE JNU</code>)</b></summary>

লাল error: *"Error: Position 3: ' ' is not a letter A–Z / a–z (alphabet mapping accepts letters only)."*
কোনো module বদলায় না, আগের message-ই থাকে। Space, digit (`A1`), যতিচিহ্ন (`-`), `Ä` বা বাংলা অক্ষর সবই একইভাবে reject হয়।

</details>

---

## 3. Reset

**কোথায়:** Module 1, Process-এর পাশে।
**কাজ:** সব control শুরুর মানে ফিরিয়ে আনে এবং `CSEJNU` আবার process করে।

<details>
<summary><b>Reset click করলে কী কী ফিরে আসে</b></summary>

| Setting | Reset-এর পরে |
|---|---|
| Message box | `CSEJNU` |
| Example list | `— choose an example —` |
| Bit inspector (Module 2) | bit 0 থেকে |
| Show binary (Module 3, 4) | বন্ধ |
| Inspect word (Module 4) | W[0] |
| W[t] slider (Module 5) | 16 |
| Schedule step buttons | All steps |
| Binary in component table | চালু |
| Show binary column (80-word table) | বন্ধ |
| Round 1 step buttons | All steps |

</details>

---

## 4. Bit inspector buttons + Start bit slider

**কোথায়:** Module 2, "Bit inspector" অংশের উপরে।
**কাজ:** Padded message-এর একবারে 256 bit (4 row × 64 bit) দেখায়। প্রতিটা bit রং দিয়ে চেনা যায়: **নীল** = message, **লাল** = `1` bit, **হলুদ** = zero padding, **সবুজ** = 128-bit length। Bit-এর উপর mouse রাখলে তার position দেখায়।

`CSEJNU`-এর জন্য মোট 1024 bit: message 0–47, `1` bit 48, zeros 49–895, length field 896–1023।

<details>
<summary><b>Button: Start</b></summary>

Window → bits **0–255**। দেখা যায়: নীল message bits 0–47, লাল `1` bit (48), তারপর হলুদ zeros।

</details>

<details>
<summary><b>Button: Next 256 bits</b></summary>

Window 256 bit সামনে যায়: 0–255 → **256–511**। `CSEJNU`-এর জন্য এখানে শুধু হলুদ zero padding।
শেষ প্রান্তে পৌঁছালে window শেষ 64-bit row-এর বেশি যায় না।

</details>

<details>
<summary><b>Button: Prev 256 bits</b></summary>

Window 256 bit পিছিয়ে যায় (যেমন 256–511 → 0–255)। Bit 0-এর আগে যায় না।

</details>

<details>
<summary><b>Button: Go to '1' bit</b></summary>

Window সরাসরি সেই 64-bit row-এ যায় যেখানে padding-এর `1` bit আছে।

| Message | `1` bit | Window |
|---|---|---|
| `CSEJNU` | 48 | 0–255 |
| 112 letters | 896 | 896–1151 (Block 0-এর শেষ আর Block 1-এর শুরু একসাথে দেখা যায়) |

</details>

<details>
<summary><b>Button: Go to length field</b></summary>

Window 128-bit length field-এর শুরুতে যায়।

| Message | Length field | Window | সবুজ অংশের মান |
|---|---|---|---|
| `CSEJNU` | 896–1023 | 896–1023 (শেষ 2 row) | …`00110000` = 48 |
| 112 letters | 1920–2047 | 1920–2047 | …`1110000000` = 896 |

</details>

<details>
<summary><b>Start bit slider</b></summary>

Slider 64 bit করে সরে (একটা row)। যেকোনো মানে টেনে ছেড়ে দিলে window সেখান থেকে শুরু হয়। উপরের button-গুলোও এই slider-কেই সরায়, তাই slider সবসময় বর্তমান অবস্থান দেখায়।

</details>

---

## 5. Show binary (Module 3)

**কোথায়:** Module 3-এর উপরে checkbox।

<details>
<summary><b>বন্ধ (default)</b></summary>

শুধু Block 0-এর hexadecimal: 8 লাইন, প্রতি লাইনে 2টা word (16 byte)। `CSEJNU`-এর প্রথম লাইন: `021204090d148000 0000000000000000`।

</details>

<details>
<summary><b>চালু</b></summary>

Hex-এর নিচে **"Block 0 · binary (one 64-bit word per line)"** অংশ যোগ হয়: 16 লাইন, প্রতিটা 64 bit, একই রঙে। প্রথম লাইন:
`00000010 00010010 00000100 00001001 00001101 00010100 10000000 00000000`
(প্রথম 6 byte নীল message, `10000000`-এর প্রথম bit লাল `1` bit, বাকিটা হলুদ)।

</details>

---

## 6. Inspect word + Show binary (Module 4)

**কোথায়:** Module 4-এর উপরে **Inspect word** dropdown আর **Show binary** checkbox।

<details>
<summary><b>Inspect word: W[0]</b></summary>

Word table-এ W[0]-এর row হলুদ হয়, আর নিচের **Word inspector**-এ W[0]-এর 64টা bit 8টা byte-এ ভাগ করে দেখায় (bits 63…56 থেকে 7…0)।
`CSEJNU`: W[0] = `021204090d148000`। Byte `02 12 04 09 0d 14` নীল (message), `80` লাল (`1` bit + 7 zero), `00` হলুদ।

</details>

<details>
<summary><b>Inspect word: W[1] … W[13]</b></summary>

`CSEJNU`-এর জন্য এগুলো সব `0000000000000000`, পুরো হলুদ (zero padding)।

</details>

<details>
<summary><b>Inspect word: W[14] আর W[15]</b></summary>

এই দুটো word মিলে 128-bit length field, তাই সবুজ।
W[14] = `0000000000000000` (length-এর উপরের 64 bit), W[15] = `0000000000000030` = 48 = L।

</details>

<details>
<summary><b>Show binary: চালু / বন্ধ</b></summary>

বন্ধ থাকলে word table-এর Binary column-এ শুধু `…` দেখায়। চালু করলে প্রতিটা word-এর 64-bit binary রঙসহ দেখায়। Word inspector সবসময় binary দেখায়, এই checkbox-এর উপর নির্ভর করে না।

</details>

---

## 7. W[t] slider, Prev, Next (Module 5)

**কোথায়:** Module 5-এর উপরে।
**কাজ:** কোন expanded word W[t] (16 ≤ t ≤ 79) derive হবে সেটা ঠিক করে। Formula: `W[t] = σ1(W[t−2]) + W[t−7] + σ0(W[t−15]) + W[t−16]  (mod 2^64)`।

t বদলালে বদলায়: শিরোনাম, formula-র index, **dependency map**-এর রং (হলুদ = target, নীলচে = চারটা input), সব table, আর 80-word table-এ হলুদ row।

<details>
<summary><b>t = 16 (শুরুর মান)</b></summary>

Inputs: σ1(W[14]), W[9], σ0(W[1]), W[0]। `CSEJNU`-এ প্রথম তিনটা 0, তাই W[16] = W[0] = `021204090d148000`।

</details>

<details>
<summary><b>Next → t = 17</b></summary>

Inputs সরে যায়: σ1(W[15]), W[10], σ0(W[2]), W[1]।
σ1(W[15]) = σ1(`0x30`) = `0006000000000180`, বাকি তিনটা 0, তাই W[17] = `0006000000000180`।

</details>

<details>
<summary><b>Next → t = 18</b></summary>

Inputs: σ1(W[16]), W[11], σ0(W[3]), W[2]। এই প্রথম একটা **expanded word (W[16])** input হিসেবে আসে।
W[18] = `8098681a0c1173a2`।

</details>

<details>
<summary><b>Slider → t = 40</b></summary>

Inputs: σ1(W[38]), W[33], σ0(W[25]), W[24]। এখানে চারটা input-ই অশূন্য, আর দ্বিতীয় যোগে **carry 1** হয় (Step 3 table-এ দেখা যায়)। W[40] = `d4e24fd742d5d517`।

</details>

<details>
<summary><b>Slider → t = 79 (শেষ word)</b></summary>

Inputs: σ1(W[77]), W[72], σ0(W[64]), W[63]। প্রথম যোগেই carry 1। W[79] = `b33deb97beabebef`।
এখানে Next চাপলে কিছু বদলায় না (79-এর পরে যায় না); Prev চাপলে t = 78।

</details>

---

## 8. Schedule step buttons (Module 5)

**কোথায়:** Module 5, slider-এর নিচে পাঁচটা button।
**কাজ:** পুরো derivation একসাথে না দেখিয়ে একটা অংশ দেখায়। উপরের header আর dependency map সবসময় থাকে।

নিচের উদাহরণ `CSEJNU`, t = 18 (W[18] = σ1(W[16]) + W[11] + σ0(W[3]) + W[2])।

<details>
<summary><b>Option: All steps</b></summary>

দেখায়: Components → Step 1 · σ1 → Step 2 · σ0 → Step 3 · Addition → Step 4 · Result, সবগুলো পরপর।

</details>

<details>
<summary><b>Option: 1 · σ1</b></summary>

দেখায়: **Components** + **Step 1 · σ1(W[16])**।

| Step | Hex |
|---|---|
| x = W[16] | `021204090d148000` |
| ROTR¹⁹(x) | `90000042408121a2` |
| ROTR⁶¹(x) | `1090204868a40000` |
| SHR⁶(x) | `0008481024345200` |
| σ1(x) | `8098681a0c1173a2` |

Binary column-এ ROTR-এ ঘুরে আসা bit হলুদ, SHR-এ ঢোকানো zero ধূসর।

</details>

<details>
<summary><b>Option: 2 · σ0</b></summary>

দেখায়: **Components** + **Step 2 · σ0(W[3])**। `CSEJNU`-এ W[3] = 0, তাই ROTR¹, ROTR⁸, SHR⁷ আর σ0 সব `0000000000000000`। (অশূন্য σ0 দেখতে t = 40 নাও: σ0(W[25]) = `a8aae1c10bac2979`।)

</details>

<details>
<summary><b>Option: 3 · Addition</b></summary>

দেখায়: **Components** + **Step 3 · Addition modulo 2^64**। প্রতিটা যোগের পর raw sum, carry out (যেটা বাদ যায়), আর running result।
t = 40-এর উদাহরণে carry দেখা যায়:

| Operation | Carry out |
|---|---|
| σ1(W[38]) + W[33] | 0 |
| + σ0(W[25]) | **1** (discarded) |
| + W[24] | 0 |

Result W[40] = `d4e24fd742d5d517`।

</details>

<details>
<summary><b>Option: 4 · Result</b></summary>

শুধু **Step 4 · Result**: W[t]-এর hex, decimal, binary, আর 80-word table-এর সাথে মিলিয়ে `OK`। Components table **লুকানো** থাকে।

</details>

---

## 9. Binary checkboxes (Module 5)

**কোথায়:** Module 5-এ দুটো checkbox।

<details>
<summary><b>Binary in component table: চালু (default) / বন্ধ</b></summary>

চালু থাকলে Components table-এ চারটা input-এর 64-bit binary column থাকে। বন্ধ করলে column সরে যায়, table ছোট হয় (mobile-এ সুবিধাজনক)। σ1/σ0 step table-গুলো সবসময় binary দেখায়।

</details>

<details>
<summary><b>Show binary column (80-word table): বন্ধ (default) / চালু</b></summary>

চালু করলে 80-word schedule table-এ প্রতিটা W[0]–W[79]-এর binary column যোগ হয়। Table-এ block থেকে আসা word (W[0]–W[15]) নীল, expanded word (W[16]–W[79]) বেগুনি।

</details>

---

## 10. Round 1 step buttons (Module 8)

**কোথায়:** Module 8-এর উপরে নয়টা button।
**কাজ:** প্রথম block-এর প্রথম round (t = 0)-এর হিসাব এক ধাপ করে দেখায়। উপরের diagram আর **Inputs** table (a–h = H0–H7, W[0], K[0]) সবসময় থাকে।

নিচের মান `CSEJNU`-এর জন্য (W[0] = `021204090d148000`, K[0] = `428a2f98d728ae22`)।

<details>
<summary><b>Option: All steps</b></summary>

Step 1 থেকে Step 8 সব পরপর দেখায়।

</details>

<details>
<summary><b>Option: 1 · Σ1(e)</b></summary>

`Σ1(e) = ROTR14(e) ⊕ ROTR18(e) ⊕ ROTR41(e)`, e = `510e527fade682d1`

| Step | Hex |
|---|---|
| ROTR¹⁴(e) | `0b45443949feb79a` |
| ROTR¹⁸(e) | `a0b45443949feb79` |
| ROTR⁴¹(e) | `3fd6f34168a88729` |
| ROTR¹⁴ ⊕ ROTR¹⁸ | `abf1107add615ce3` |
| **Σ1(e)** | **`9427e33bb5c9dbca`** |

</details>

<details>
<summary><b>Option: 2 · Ch(e,f,g)</b></summary>

`Ch(e,f,g) = (e AND f) ⊕ (NOT e AND g)`: e-এর bit 1 হলে f-এর bit, 0 হলে g-এর bit।

| Step | Hex |
|---|---|
| e AND f | `1104400c29260011` |
| NOT e | `aef1ad8052197d2e` |
| NOT e AND g | `0e81898052013d2a` |
| **Ch(e,f,g)** | **`1f85c98c7b273d3b`** |

</details>

<details>
<summary><b>Option: 3 · T1</b></summary>

`T1 = h + Σ1(e) + Ch(e,f,g) + K[0] + W[0]  (mod 2^64)`

| Operation | Raw sum (hex) | Carry | Running result |
|---|---|---|---|
| h | | | `5be0cd19137e2179` |
| + Σ1(e) | `f008b054c947fd43` | 0 | `f008b054c947fd43` |
| + Ch(e,f,g) | `10f8e79e1446f3a7e` | **1** | `0f8e79e1446f3a7e` |
| + K[0] | `5218a97a1b97e8a0` | 0 | `5218a97a1b97e8a0` |
| + W[0] | `542aad8328ac68a0` | 0 | **`542aad8328ac68a0`** |

</details>

<details>
<summary><b>Option: 4 · Σ0(a)</b></summary>

`Σ0(a) = ROTR28(a) ⊕ ROTR34(a) ⊕ ROTR39(a)`, a = `6a09e667f3bcc908`

| Step | Hex |
|---|---|
| ROTR²⁸(a) | `3bcc9086a09e667f` |
| ROTR³⁴(a) | `fcef32421a827999` |
| ROTR³⁹(a) | `cfe7799210d413cc` |
| ROTR²⁸ ⊕ ROTR³⁴ | `c723a2c4ba1c1fe6` |
| **Σ0(a)** | **`08c4db56aac80c2a`** |

</details>

<details>
<summary><b>Option: 5 · Maj(a,b,c)</b></summary>

`Maj(a,b,c) = (a AND b) ⊕ (a AND c) ⊕ (b AND c)`: প্রতিটা position-এ তিনটা bit-এর সংখ্যাগরিষ্ঠ মান।

| Step | Hex |
|---|---|
| a AND b | `2a01a60580888108` |
| a AND c | `2808e262f294c808` |
| b AND c | `3866a2008480a02b` |
| **Maj(a,b,c)** | **`3a6fe667f69ce92b`** |

</details>

<details>
<summary><b>Option: 6 · T2</b></summary>

`T2 = Σ0(a) + Maj(a,b,c)` = `08c4db56aac80c2a` + `3a6fe667f69ce92b` = **`4334c1bea164f555`** (carry 0)।

</details>

<details>
<summary><b>Option: 7 · New a, e</b></summary>

| হিসাব | ফল |
|---|---|
| new a = T1 + T2 | **`975f6f41ca115df5`** (carry 0) |
| new e = d + T1 = `a54ff53a5f1d36f1` + T1 | **`f97aa2bd87c99f91`** (carry 0) |

</details>

<details>
<summary><b>Option: 8 · Updated a–h</b></summary>

| Variable | Before round 1 | Rule | After round 1 |
|---|---|---|---|
| a | `6a09e667f3bcc908` | T1 + T2 | `975f6f41ca115df5` |
| b | `bb67ae8584caa73b` | old a | `6a09e667f3bcc908` |
| c | `3c6ef372fe94f82b` | old b | `bb67ae8584caa73b` |
| d | `a54ff53a5f1d36f1` | old c | `3c6ef372fe94f82b` |
| e | `510e527fade682d1` | d + T1 | `f97aa2bd87c99f91` |
| f | `9b05688c2b3e6c1f` | old e | `510e527fade682d1` |
| g | `1f83d9abfb41bd6b` | old f | `9b05688c2b3e6c1f` |
| h | `5be0cd19137e2179` | old g | `1f83d9abfb41bd6b` |

শুধু a আর e নতুন মান পায়; বাকি ছয়টা এক ঘর নিচে সরে যায়।

</details>

> **একটা পরীক্ষা করে দেখো:** Module 1-এ message বদলে Process click করো, তারপর Step 1, 2, 4, 5, 6 দেখো। Σ1, Ch, Σ0, Maj আর T2 **একই থাকে**, কারণ round 1-এ এগুলো শুধু H0–H7-এর উপর নির্ভর করে। Message-এর প্রভাব আসে **W[0]** দিয়ে, তাই শুধু T1, new a আর new e বদলায়।

---

## 11. Code functions (widgets ছাড়া)

Widget load না হলে (বা code দিয়ে কাজ করতে চাইলে) যেকোনো code cell-এ এগুলো চালানো যায়:

<details>
<summary><b><code>configure(...)</code>: state বদলানো</b></summary>

```python
configure(message="AHSANULHOQUEABIR", t=40, step="add", round_step="t1")
```

| Parameter | মান | Widget-এর সমান |
|---|---|---|
| `message` | letters only | Message box + Process |
| `word` | 0–15 | Inspect word |
| `t` | 16–79 | W[t] slider |
| `step` | `"all"`, `"s1"`, `"s0"`, `"add"`, `"res"` | Schedule step buttons |
| `round_step` | `"all"`, `"s1"`, `"ch"`, `"t1"`, `"s0"`, `"maj"`, `"t2"`, `"new"`, `"state"` | Round 1 step buttons |

Widget চালু থাকলে widget-গুলোও সাথে সাথে বদলায়। Widget না থাকলে বদলানোর পরে module cell আবার চালাও (যেমন `show("schedule")`)।

</details>

<details>
<summary><b><code>print_summary(t=16)</code>: plain-text report</b></summary>

বর্তমান message-এর bytes, padding equation, length field, Block 0-এর 16টা word, W[t]-এর derivation আর round 1-এর ফল plain text-এ print করে। `print_summary(message="CSEJNU", t=17)` দিলে অন্য message-এর report দেয়, notebook-এর state না বদলিয়ে।

</details>

<details>
<summary><b><code>show("…")</code>: একটা module দেখানো</b></summary>

`"input"`, `"padding"`, `"blocks"`, `"words"`, `"schedule"`, `"schedule_table"`, `"initial_hash"`, `"working_vars"`, `"round1"`, `"figure_check"`।
Widget থাকলে interactive panel, না থাকলে static HTML দেখায়।

</details>

---

আরও বিস্তারিত ধারণার জন্য [README.md](README.md) দেখো।
