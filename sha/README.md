# SHA-512 Interactive Lab: Message থেকে প্রথম block-এর প্রথম round পর্যন্ত

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ahsanulhoqueabir/crypto/blob/main/sha/sha512_interactive.ipynb)

> **Files**
> - `sha512_interactive.ipynb`: Google Colab-compatible interactive notebook
> - `test_sha512_notebook.py`: automated test script (notebook-এর code সরাসরি load করে test করে)
> - `README.md`: এই guide

---

## 1. Project Overview

এই project একটি **interactive SHA-512 learning notebook**। এটা শুধু hash বের করে দেয় না, বরং SHA-512-এর ভেতরে একটা message ধাপে ধাপে কীভাবে বদলায় সেটা নিজের চোখে দেখার সুযোগ দেয়। Notebook-টা message input থেকে শুরু করে **80টি compression round শুরু হওয়ার ঠিক আগের মুহূর্ত** পর্যন্ত, অর্থাৎ working variables `a … h` initialize হওয়া পর্যন্ত পুরো workflow দেখায়।

প্রতিটা ধাপের intermediate value (bytes, bits, padding, blocks, words, σ0/σ1-এর প্রতিটা ROTR/SHR, modulo addition-এর carry) আলাদা করে inspect করা যায়। পুরো implementation FIPS 180-4 specification অনুযায়ী pure Python-এ লেখা। কোনো intermediate value বের করতে `hashlib` ব্যবহার করা হয়নি।

## 2. Learning Objectives

Notebook আর এই guide শেষ করার পর একজন student যা পারবে:

- **Character, byte আর bit**-এর পার্থক্য পরিষ্কারভাবে বুঝবে, বিশেষ করে UTF-8-এ বাংলা character কেন 3 byte নেয়।
- SHA-512 **padding** নিজে হাতে হিসাব করতে পারবে, আর 111/112/113-byte boundary case ব্যাখ্যা করতে পারবে।
- Padded message-কে **1024-bit block** আর **16 × 64-bit word**-এ ভাগ করতে পারবে (big-endian)।
- **Message Schedule** দিয়ে 16টা word থেকে 80টা word কীভাবে তৈরি হয় সেটা ধাপে ধাপে derive করতে পারবে।
- **ROTR (rotation)** আর **SHR (shift)**-এর পার্থক্য বুঝবে।
- **H0–H7** constant কোথা থেকে আসে আর working variable `a–h` কীভাবে initialize হয় সেটা বুঝবে।
- Compression round-এর diagram পড়তে পারবে এবং তার ভুল label শনাক্ত করতে পারবে।

## 3. What is SHA-512?

SHA-512 হলো **SHA-2 family**-এর একটি **cryptographic hash function** (NIST FIPS 180-4)। যেকোনো length-এর input (সর্বোচ্চ 2¹²⁸ − 1 bits) নিয়ে এটা সবসময় একটা **512-bit (64-byte) digest** দেয়।

গুরুত্বপূর্ণ বৈশিষ্ট্য:

| Property | অর্থ |
|---|---|
| Deterministic | একই input থেকে সবসময় একই digest আসে |
| Pre-image resistance | Digest থেকে মূল message বের করা computationally infeasible |
| Collision resistance | একই digest দেয় এমন দুটো ভিন্ন message খুঁজে পাওয়া কার্যত অসম্ভব |
| Avalanche effect | Input-এ 1 bit বদলালে digest-এর প্রায় অর্ধেক bit বদলে যায় |

SHA-512 পুরোপুরি **64-bit word** ব্যবহার করে (SHA-256 ব্যবহার করে 32-bit word)। তাই 64-bit CPU-তে এটা প্রায়ই দ্রুত চলে। এর design **Merkle–Damgård construction** মেনে চলে: message-কে fixed-size block-এ ভাগ করে প্রতিটা block একটা compression function দিয়ে process করা হয়।

## 4. Complete SHA-512 Workflow

```
Message (text)
   │  UTF-8 encoding
   ▼
Bytes ──► Padding (1 + K zeros + 128-bit length)
   │
   ▼
n × 1024-bit blocks
   │  প্রতিটা block
   ▼
16 × 64-bit words  M[0..15]
   │  Message Schedule (σ0, σ1)
   ▼
80 words  W[0..79]
   │
   ▼
H0–H7 ──► a, b, c, d, e, f, g, h           ◄── এই notebook এখানে থামে
   │
   ▼
80 compression rounds (K[t], W[t])         (scope-এর বাইরে)
   │
   ▼
Hᵢ = Hᵢ₋₁ + (a..h)  →  শেষ block-এর পর 512-bit digest
```

Notebook-এর Module 1–7 ঠিক এই ক্রমে সাজানো।

## 5. UTF-8 Encoding and Character-to-Byte Conversion

Hash function **byte** নিয়ে কাজ করে, character নিয়ে নয়। তাই প্রথম ধাপে text-কে bytes-এ রূপান্তর করতে হয়। এই notebook-এ default encoding **UTF-8**।

UTF-8 একটা **variable-length encoding**। প্রতিটা Unicode **code point** 1 থেকে 4 byte নেয়:

| Code point range | Bytes | Bit pattern | উদাহরণ |
|---|---|---|---|
| U+0000 – U+007F | 1 | `0xxxxxxx` | `a` → `61` |
| U+0080 – U+07FF | 2 | `110xxxxx 10xxxxxx` | `é` → `C3 A9` |
| U+0800 – U+FFFF | 3 | `1110xxxx 10xxxxxx 10xxxxxx` | `আ` (U+0986) → `E0 A6 86` |
| U+10000 – U+10FFFF | 4 | `11110xxx 10xxxxxx ×3` | `🔐` → `F0 9F 94 90` |

**বাংলা উদাহরণ:** `"আমি"` দেখতে 2টা অক্ষর মনে হলেও আসলে এতে 3টা code point আছে: `আ` (U+0986), `ম` (U+09AE), আর vowel sign `ি` (U+09BF)। প্রতিটা 3 byte নেয়:

```
আ → E0 A6 86     ম → E0 A6 AE     ি → E0 A6 BF
```

তাহলে 3 code point হলো 9 bytes, আর `L = 72 bits`। Notebook-এর table-এ প্রতিটা code point-এর সবগুলো byte আলাদা sub-row-এ দেখানো হয়। Combining mark (যেমন `ি`) একটা dotted circle `◌` দিয়ে দেখানো হয়, যাতে বোঝা যায় এটা আলাদা code point।

> ⚠️ **Character count ≠ byte count ≠ bit count.** Padding-এ সবসময় **bit count `L`** লাগে, যেখানে `L = 8 × (byte count)`।

Notebook-এ **Hex bytes** mode-ও আছে। এই mode-এ raw byte সরাসরি hex আকারে দেওয়া যায় (যেমন `61 62 63`)।

## 6. Message Padding

### কেন padding দরকার?

Compression function শুধু ঠিক **1024-bit** block নিতে পারে। তাই message-এর length-কে 1024-এর গুণিতক বানাতে হয়। Padding-এর মধ্যে message-এর **মূল length**-ও রাখা হয়, যাতে আলাদা length-এর দুটো message pad করার পর একই রকম দেখাতে না পারে (এটাকে Merkle–Damgård strengthening বলে)।

### তিনটা ধাপ

1. Message-এর শেষে একটা **`1` bit** যোগ করো।
2. তারপর **K সংখ্যক `0` bit** যোগ করো।
3. শেষে মূল length `L`-কে **128-bit big-endian integer** হিসেবে যোগ করো।

### Padding equation

```
L + 1 + K + 128 = 1024 × n
K = (896 − (L + 1)) mod 1024        (0 ≤ K ≤ 1023, smallest non-negative)
```

- `L` = original message length (bits)
- `K` = zero bit-এর সংখ্যা
- `n` = মোট 1024-bit block সংখ্যা

896 সংখ্যাটা কোথা থেকে এলো? প্রতিটা block 1024 bit, আর তার মধ্যে শেষ 128 bit length field-এর জন্য রাখা থাকে, তাই 1024 − 128 = 896।

### Byte-level দৃষ্টিতে

আমাদের input সবসময় পূর্ণ byte, তাই `L` 8-এর গুণিতক। এজন্য `1` bit আর তার পরের 7টা zero bit মিলে একটা byte `0x80` (= `10000000`) তৈরি হয়। ফলে K সবসময় `7 + 8 × (zero bytes)`।

### Boundary cases (খুব গুরুত্বপূর্ণ)

| Message | L (bits) | K | Total | Blocks | মন্তব্য |
|---|---|---|---|---|---|
| Empty `""` | 0 | 895 | 1024 | 1 | ফাঁকা message-ও এক block হয় |
| `"abc"` | 24 | 871 | 1024 | 1 | |
| 111 bytes | 888 | 7 | 1024 | 1 | একদম tight fit: 888+1+7+128 = 1024 |
| **112 bytes** | **896** | **1023** | **2048** | **2** | `1` bit + 128-bit length জায়গা পায় না, তাই **extra block** লাগে |
| 113 bytes | 904 | 1015 | 2048 | 2 | |
| 300 bytes | 2400 | 543 | 3072 | 3 | multi-block |

**112-byte case:** L = 896 হলে `1` bit যোগ করার পর length 897 হয়ে যায়, তখন এই block-এ 128-bit length field-এর জায়গা থাকে না। তাই K = 1023 zero দিয়ে পরের block পর্যন্ত যেতে হয়। এখানে খেয়াল রাখতে হবে যে K = 1023 মানে প্রায় পুরো একটা নতুন block শুধু padding দিয়ে ভরা।

### Worked example: `"abc"`

```
61 62 63 | 80        | 00 × 108  | 00…0018 (16 bytes)
 message  | '1' + 7   | zeros     | L = 24 = 0x18
 24 bits  | zeros     | 864 bits  | 128 bits        → 24 + 8 + 864 + 128 = 1024 bits
                       K = 7 + 864 = 871
```

Notebook-এর **Bit inspector**-এ প্রতিটা bit-এর position (hover করলে) আর রং দেখা যায়: নীল = message, লাল = `1` bit, হলুদ = zero padding, সবুজ = length field। **"Go to '1' bit"** আর **"Go to length field"** button দিয়ে সরাসরি সেই জায়গায় যাওয়া যায়।

## 7. 1024-bit Block Division

Padded message-কে বাঁ দিক থেকে পরপর **1024-bit (128-byte)** টুকরোয় কাটা হয়: `Block 0, Block 1, …, Block n−1`। প্রতিটা block আলাদাভাবে compression function-এ যায়, আর আগের block-এর output (intermediate hash) পরের block-এর input হয়।

Notebook-এর Module 3-এ:

- মোট block সংখ্যা, আর প্রতিটা block-এর index, bit range (যেমন Block 1 → bits 1024–2047) ও composition (কতগুলো bit message, `1` bit, zero padding, আর length field থেকে এসেছে)
- **প্রথম block (Block 0)**-এর পুরো hexadecimal (প্রতি লাইনে 2টা word, অর্থাৎ 16 bytes)
- **Show binary** চালু করলে Block 0-এর পুরো 1024 bit

Block বেছে নেওয়ার কোনো option নেই। Module 4, 5, 7 আর শেষ section সবসময় **প্রথম block (Block 0)** নিয়ে কাজ করে।

## 8. 16 × 64-bit Word Extraction

প্রতিটা 1024-bit block-কে **16টা 64-bit word**-এ ভাগ করা হয়:

```
M[j] = block-এর byte (8j) থেকে (8j+7), big-endian হিসেবে পড়া,   j = 0 … 15
W[j] = M[j]                                                     (0 ≤ j ≤ 15)
```

**Big-endian** মানে প্রথম byte হলো সবচেয়ে significant byte। যেমন `"abc"`-এর Block 0:

```
W[0]  = 6162638000000000     ('a' 'b' 'c' 0x80 00 00 00 00)
W[1..14] = 0000000000000000
W[15] = 0000000000000018     (length field-এর নিচের 64 bit = 24)
```

Module 4-এর **Word inspector**-এ যেকোনো word-এর 64টা bit MSB (bit 63) থেকে LSB (bit 0) পর্যন্ত, byte-wise ভাগ করে দেখা যায়। প্রতিটা bit message-এর কোন global position থেকে এসেছে সেটাও tooltip-এ দেখা যায়।

## 9. Message Schedule Expansion

Compression-এর প্রতিটা round-এ একটা করে word লাগে, আর round আছে **80টা**। কিন্তু block থেকে পাওয়া যায় মাত্র 16টা word। তাই বাকি 64টা word আগের word থেকে তৈরি করা হয়। এতে message-এর প্রতিটা bit অনেকগুলো round-কে প্রভাবিত করে (diffusion বাড়ে)।

```
W[t] = M[t]                                                   0 ≤ t ≤ 15
W[t] = ( σ1(W[t−2]) + W[t−7] + σ0(W[t−15]) + W[t−16] ) mod 2⁶⁴   16 ≤ t ≤ 79
```

- `+` মানে **addition modulo 2⁶⁴**: যোগফল 64 bit ছাড়িয়ে গেলে উপরের carry বাদ দেওয়া হয়।
- প্রতিটা নতুন word তৈরি হয় চারটা আগের word থেকে: **t−2, t−7, t−15, t−16**।

### Notebook-এ derivation কীভাবে দেখায়

যেকোনো `W[16] … W[79]` বেছে নিলে notebook দেখায়:

1. **Component table**: চারটা input (hex, 64-bit binary, decimal) আর তাদের source word
2. **Step 1 · σ1(W[t−2])**: ROTR¹⁹, ROTR⁶¹, SHR⁶-এর প্রতিটা output, তারপর XOR
3. **Step 2 · σ0(W[t−15])**: ROTR¹, ROTR⁸, SHR⁷, তারপর XOR
4. **Step 3 · Addition**: প্রতিটা যোগের পর raw sum, carry out (যেটা বাদ যায়), আর running result mod 2⁶⁴
5. **Step 4 · Result**: চূড়ান্ত W[t], আর schedule table-এর সাথে মিলিয়ে `OK` check

একটা **dependency map**-এ W[0..79]-এর মধ্যে target word আর তার চারটা input রং দিয়ে আলাদা করে দেখানো হয়।

### Worked example: `"abc"`-এর W[17]

```
W[17] = σ1(W[15]) + W[10] + σ0(W[2]) + W[1]
      = σ1(0x18)  +   0   +    0     +   0
σ1(0x18) = ROTR¹⁹(0x18) ⊕ ROTR⁶¹(0x18) ⊕ SHR⁶(0x18)
         = 0003000000000000 ⊕ 00000000000000c0 ⊕ 0000000000000000
         = 00030000000000c0
```

এখানে rotation আর shift-এর পার্থক্য পরিষ্কার দেখা যায়। `0x18` = `11000` (binary)। **ROTR¹⁹**-এ নিচের দুটো `1` bit ডান দিক দিয়ে বেরিয়ে **বাঁ দিকে ফিরে আসে** (bit 48, 49-এ বসে)। কিন্তু **SHR⁶**-এ ওই bit দুটো **হারিয়ে যায়**, তাই ফল 0।

শেষে একটা **80-word table** আছে (Index, Source, Hex, Decimal, ঐচ্ছিকভাবে Binary)। এখানে block থেকে আসা word নীল আর expanded word বেগুনি রঙে দেখানো হয়।

## 10. Small Sigma Functions

```
σ0(x) = ROTR¹(x)  ⊕ ROTR⁸(x)  ⊕ SHR⁷(x)
σ1(x) = ROTR¹⁹(x) ⊕ ROTR⁶¹(x) ⊕ SHR⁶(x)
```

| Operation | সংজ্ঞা | Bit-এর কী হয় |
|---|---|---|
| `ROTR^n(x)` | `(x >> n) \| (x << (64−n))` mod 2⁶⁴ | ডান দিক দিয়ে বেরোনো n bit **বাঁ দিকে ফিরে আসে**। কোনো bit হারায় না |
| `SHR^n(x)` | `x >> n` | ডান দিকের n bit **হারিয়ে যায়**, বাঁ দিকে n টা `0` ঢোকে |
| `⊕` | bitwise XOR | দুটো bit আলাদা হলে 1, একই হলে 0 |

**কেন SHR রাখা হয়েছে?** শুধু rotation আর XOR দিয়ে বানানো function সবসময় invert করা যায় এবং তার কিছু symmetry থাকে। SHR কিছু information ফেলে দেয়, ফলে function-টা non-invertible হয় আর সেই symmetry ভেঙে যায়।

Notebook-এ ROTR-এর output-এ **wrap হয়ে আসা bit-গুলো হলুদ**, আর SHR-এর output-এ **ঢোকানো zero-গুলো ধূসর** রঙে দেখানো হয়। সবগুলো row একই monospace column-এ থাকে, তাই XOR column ধরে মিলিয়ে দেখা যায়।

> ⚠️ **σ (small sigma)** আর **Σ (capital sigma)** আলাদা জিনিস। σ0/σ1 ব্যবহার হয় message schedule-এ (ROTR + SHR)। Σ0/Σ1 ব্যবহার হয় compression round-এ (শুধু ROTR): `Σ0(a) = ROTR²⁸ ⊕ ROTR³⁴ ⊕ ROTR³⁹`, `Σ1(e) = ROTR¹⁴ ⊕ ROTR¹⁸ ⊕ ROTR⁴¹`।

## 11. Initial Hash Values (H0–H7)

প্রথম block process করার আগে hash state-এর একটা নির্দিষ্ট শুরুর মান দরকার। SHA-512-এ এই 8টা 64-bit constant হলো **প্রথম 8টা prime (2, 3, 5, 7, 11, 13, 17, 19)-এর square root-এর fractional part-এর প্রথম 64 bit**:

```
Hᵢ = ⌊ frac(√pᵢ) × 2⁶⁴ ⌋
```

| Name | Prime | Hex |
|---|---|---|
| H0 | 2 | `6a09e667f3bcc908` |
| H1 | 3 | `bb67ae8584caa73b` |
| H2 | 5 | `3c6ef372fe94f82b` |
| H3 | 7 | `a54ff53a5f1d36f1` |
| H4 | 11 | `510e527fade682d1` |
| H5 | 13 | `9b05688c2b3e6c1f` |
| H6 | 17 | `1f83d9abfb41bd6b` |
| H7 | 19 | `5be0cd19137e2179` |

এগুলোকে **"nothing-up-my-sleeve numbers"** বলা হয়। এগুলো এমন একটা সহজ, সবার জানা সূত্র থেকে আসে যে designer গোপনে কোনো backdoor বসিয়েছে এমন সন্দেহের সুযোগ থাকে না। Notebook প্রতিটা constant `math.isqrt(p << 128) mod 2⁶⁴` দিয়ে **exact integer arithmetic**-এ আবার হিসাব করে মিলিয়ে দেখায় (`Re-derived` column-এ `OK`)।

## 12. Working Variable Initialization

Compression শুরু হওয়ার আগে আটটা working variable-এ hash state কপি করা হয়:

```
a = H0   b = H1   c = H2   d = H3
e = H4   f = H5   g = H6   h = H7
```

80টা round-এ শুধু `a … h` বদলায়। Round শেষে নতুন hash হয় `Hᵢ = Hᵢ₋₁ + (a..h)` (প্রতিটা word আলাদাভাবে mod 2⁶⁴ যোগ, এটাকে feed-forward বলে)।

> ⚠️ **Multi-block message-এর ক্ষেত্রে:** শুধু **Block 0**-এর জন্য `a–h = H0–H7` (initial constants)। Block i (i > 0)-এর জন্য `a–h` আসে **intermediate hash H⁽ⁱ⁾** থেকে, যেটা পাওয়া যায় আগের সব block compress করার পর। এই notebook compression চালায় না, তাই শুধু প্রথম block (Block 0) দেখায়, যেখানে `a–h = H0–H7`।

Module 7-এর শেষে দেখায়:

> **SHA-512 Preprocessing and Message Schedule Completed. Ready for 80 Compression Rounds.**

## 13. Compression Round Figure Overview

Task-এর সাথে দেওয়া figure-টা ("Figure 3: Structure of each round in SHA-512") খুঁটিয়ে বিশ্লেষণ করে official algorithm-এর সাথে মেলানো হয়েছে। এক round-এর official রূপ:

```
T1 = h + Σ1(e) + Ch(e,f,g) + K[t] + W[t]
T2 = Σ0(a) + Maj(a,b,c)
h = g; g = f; f = e; e = d + T1; d = c; c = b; b = a; a = T1 + T2      (সব যোগ mod 2⁶⁴)
```

| Figure element | Standard meaning | Verdict |
|---|---|---|
| Top panel: A→B, B→C, C→D, E→F, F→G, G→H; X→A, Y→E | Register shift | ✓ সঠিক |
| Majority(A,B,C) = (x∧y)⊕(y∧z)⊕(z∧x) | `Maj` | ✓ সঠিক (FIPS-এর `(x∧y)⊕(x∧z)⊕(y∧z)`-এর সমান) |
| Conditional(E,F,G) = (x∧y)⊕(¬x∧z) | `Ch` | ✓ সঠিক |
| Rotate(A) = RotR28 ⊕ RotR34 ⊕ RotR39 | `Σ0(a)` | ✓ সঠিক |
| **Rotate(E)** | `Σ1(e) = ROTR14 ⊕ ROTR18 ⊕ ROTR41` | ⚠️ **Misleading**: দুটো box-এর নামই "Rotate", আর legend-এ শুধু 28/34/39 দেওয়া। কিন্তু E-এর জন্য rotation amount **14/18/41** |
| Mixer 1 output | `T2 = Σ0(a) + Maj` | ✓ সঠিক (label নেই) |
| Mixer 2: H + Conditional + Rotate(E) + Wᵢ + Kᵢ | `T1` | ✓ সঠিক (label নেই) |
| X = Mixer1 + Mixer2 → A | `a = T1 + T2` | ✓ সঠিক |
| Y = Mixer2 + D → E | `e = d + T1` | ✓ সঠিক |
| Wᵢ | Message schedule word W[t] (Module 5) | ✓ এখানে i মানে **round index t (0–79)**, block index নয় |
| Kᵢ | 80টা round constant (প্রথম 80টা prime-এর cube root-এর fractional part) | ⚠️ উৎস দেখানো নেই |
| "Rotate" নাম | Σ-তে শুধু ROTR থাকে, σ-তে SHR-ও থাকে | ⚠️ σ আর Σ গুলিয়ে ফেলার ঝুঁকি আছে |
| Final feed-forward `Hᵢ = Hᵢ₋₁ + (a..h)` | Round 79-এর পরে হয় | ⚠️ Figure-এ নেই (এটা per-round figure হওয়ায় স্বাভাবিক, তবে উল্লেখ করা দরকার) |

**উপসংহার:** Figure-এর data flow সঠিক। মূল সমস্যা হলো **Rotate(E)-এর জন্য ভুল বা অসম্পূর্ণ legend**। Notebook-এর শেষ section-এ একটা **corrected SVG redraw** আছে, যেখানে Σ0/Σ1 আলাদা করে লেখা। সেখানে **প্রথম block-এর প্রথম round (Round 1, t = 0, Block 0)**-এর input দেখানো হয়: `a–h` (= H0–H7), `W[0]` আর round constant `K[0] = 428a2f98d728ae22`। Round নিজে execute করা হয় না।

## 14. Notebook Features

- **Message input** (Text/UTF-8 অথবা Hex bytes) আর **example dropdown** (empty, ABC, Hello World, বাংলা, 1–4 byte UTF-8 mix, 111/112/113 bytes, multi-block)
- **Process** আর **Reset** button। Input বদলালে "Input changed — click Process" সতর্কবার্তা দেখায়
- **Character encoding table**: code point, Unicode name, প্রতিটা UTF-8 byte (decimal/hex/binary), byte offset
- **Padding visualizer**: equation, proportional color bar, per-block bar, 128-bit length field, **bit inspector** (navigation button সহ)
- **Block viewer**: সব block-এর index ও composition, আর প্রথম block (Block 0)-এর hex/binary (block select করার option নেই)
- **Word table + word inspector** (64-bit grid)
- **Message schedule derivation viewer**: slider, Prev/Next, step toggle (All / σ1 / σ0 / Addition / Result), dependency map
- **80-word schedule table** (selected word highlight করা)
- **H0–H7 table**: square root আর exact re-derivation সহ
- **Working variables a–h**, H→a–h mapping, completion banner
- **Corrected compression-round diagram** আর figure analysis table
- **Automated validation** (70+ check) আর hashlib reference digest
- **Fallback mode**: widget না চললেও `configure(...)`, `show(...)`, `print_summary()` দিয়ে কাজ করা যায়
- **No emoji or icon** notebook-এ: সব label শুধু text (OK / FAIL / Issue)
- **Responsive design**: desktop আর mobile দুই জায়গাতেই পড়া যায়, বড় table horizontally scroll হয়

## 15. Google Colab Setup and Execution

1. উপরের **Open in Colab** badge-এ click করো, অথবা সরাসরি এই link খোলো:
   `https://colab.research.google.com/github/ahsanulhoqueabir/crypto/blob/main/sha/sha512_interactive.ipynb`
   > এই link `main` branch থেকে file খোঁজে। File এখনো অন্য branch-এ থাকলে Colab-এ **File → Open notebook → GitHub** tab-এ `ahsanulhoqueabir/crypto` লিখে সঠিক branch বেছে নাও। অথবা repo থেকে `.ipynb` download করে **File → Upload notebook** দিয়ে upload করো।
2. **Runtime → Run all** (অথবা `Ctrl+F9`) চালাও।
3. কোনো `pip install` লাগে না। Colab-এ Python standard library আর `ipywidgets` আগে থেকেই থাকে।
4. Setup cell-এ `ipywidgets` version আর lab cell-এ `Interactive widgets: enabled` দেখা গেলে সব ঠিক আছে।
5. Setup, renderer আর lab cell-গুলো Colab-এ **form view**-তে (code লুকানো অবস্থায়) খোলে। Code দেখতে চাইলে cell-এ double-click করো। Engine cell-এর code ইচ্ছা করে খোলা রাখা হয়েছে, যাতে পড়া যায়।

**Local Jupyter-এ চালাতে:**

```bash
git clone https://github.com/ahsanulhoqueabir/crypto.git
cd crypto/sha
pip install jupyterlab ipywidgets
jupyter lab sha512_interactive.ipynb
```

## 16. How to Use Interactive Controls

| Control | কোথায় | কাজ |
|---|---|---|
| Input mode | Module 1 | Text (UTF-8) অথবা Hex bytes |
| Example | Module 1 | তৈরি করা test message বেছে নেওয়া (সাথে সাথে process হয়) |
| Message box + **Process** | Module 1 | নতুন message দিয়ে সব module update করা |
| **Reset** | Module 1 | Default অবস্থায় (`"abc"`, W[16], All steps) ফিরে যাওয়া |
| Navigation buttons + Start bit slider | Module 2 | Padded message-এর যেকোনো 256-bit অংশ দেখা |
| Show binary | Module 3 / 4 | Binary representation দেখানো বা লুকানো |
| Inspect word | Module 4 | W[0..15]-এর যেকোনোটার 64-bit grid |
| **W[t] slider**, Prev / Next | Module 5 | W[16]–W[79]-এর যেকোনোটা বেছে নেওয়া |
| Step toggle | Module 5 | All / σ1 / σ0 / Addition / Result: এক এক ধাপ করে দেখা |
| Binary checkboxes | Module 5 | Component table / 80-word table-এ binary column |

প্রতিটা module-এর উপরে হলুদ badge-এ লেখা থাকে যে **প্রথম block (Block 0)** দেখানো হচ্ছে। Module 5-এ বেছে নেওয়া word-ও badge-এ দেখায়।

**Fallback (widget না চললে):**

```python
configure(message="Hello World", t=20, step="all")            # state বদলাও
show("schedule")                                              # module আবার দেখাও (static HTML)
print_summary(t=20)                                           # plain-text report
```

Lab cell-এ `FORCE_STATIC = True` দিলে fallback mode নিজে থেকেই test করা যায়।

## 17. Technical Implementation Details

- **Pure Python, no dependency**: শুধু `math`, `unicodedata`, `html`, `decimal` আর UI-এর জন্য `ipywidgets`।
- **64-bit unsigned semantics**: Python `int`-এর size সীমাহীন, তাই প্রতিটা operation-এর পর `& MASK64` (`2⁶⁴ − 1`) দিয়ে মান 64-bit-এ নামানো হয়। Signed overflow হওয়ার কোনো সুযোগ নেই।
  ```python
  def rotr64(x, n): return ((x >> n) | (x << (64 - n))) & MASK64
  def shr64(x, n):  return (x & MASK64) >> n
  def add64(*v):    return sum(v) & MASK64
  ```
- **Big-endian**: `int.from_bytes(..., "big")` আর `L.to_bytes(16, "big")`।
- **Padding**: `K = (896 − (L+1)) mod 1024`। Byte হিসেবে `0x80 + 0x00×((K−7)/8) + L(128-bit)`। একটা আলাদা bit-string implementation (`pad_bitstring`) দিয়ে cross-check করা হয়।
- **Derivation engine**: `derive_word(W, t)` প্রতিটা σ step, প্রতিটা addition-এর raw sum, carry আর result return করে, এবং `assert` দিয়ে নিশ্চিত করে যে ফল schedule-এর `W[t]`-এর সাথে মেলে।
- **hashlib policy**: `hashlib.sha512()` **শুধু** validation cell-এ reference digest দেখানোর জন্য ব্যবহার হয়। কোনো intermediate value তৈরিতে ব্যবহার হয় না।
- **Colab rendering**: Colab প্রতিটা cell-এর output আলাদা iframe-এ দেখায়, তাই প্রতিটা HTML block-এ নিজস্ব CSS থাকে। UI-তে শুধু core widget (`HTML`, `Dropdown`, `IntSlider`, `ToggleButtons`, `Checkbox`, `Button`, `Textarea`) ব্যবহার হয়েছে, যেগুলো ipywidgets 7 (Colab) আর 8 দুটোতেই চলে।
- **Architecture**: Engine (pure functions) → Renderers (state → HTML) → `Sha512Lab` controller (widgets + events)। প্রতিটা module cell শুধু `show("<module>")` call করে।

## 18. Validation and Testing

### Notebook-এর ভেতরে (Validation cell)

এই test message-গুলোর প্রতিটার জন্য check চালানো হয়: empty, `"ABC"`, `"Hello World"`, বাংলা (`"আমি বাংলায় গান গাই"`), 300-byte multi-block, আর 111 / 112 / 113 bytes।

- Padded length 1024 দিয়ে বিভাজ্য, `L + 1 + K + 128 = 1024n`, `0 ≤ K < 1024`
- Block সংখ্যা প্রত্যাশিত মানের সমান (111 → 1, 112 → 2, 113 → 2)
- Position L-এ `1` bit, zero bits ঠিক আছে, length field = L
- Byte-level padding = bit-level padding
- প্রতিটা block-এ 16টা word, প্রতিটা ঠিক 64 bit
- প্রতিটা block-এ 80টা schedule word, সবগুলো `< 2⁶⁴`
- `derive_word` দিয়ে W[16..79]-এর প্রতিটা আবার তৈরি করে মেলানো
- প্রতিটা বাংলা code point = 3 UTF-8 bytes
- ROTR / SHR / σ0 / σ1 একটা আলাদা string-based implementation-এর সাথে মেলে (random 64-bit সংখ্যা দিয়ে)
- H0–H7 = `⌊frac(√p)·2⁶⁴⌋`, আর working variables = H0–H7

### Repository test script

```bash
python sha/test_sha512_notebook.py        # অথবা: pytest sha/test_sha512_notebook.py
```

এই script notebook-এর code cell সরাসরি `.ipynb` থেকে load করে test চালায়, তাই students যে code চালায় ঠিক সেটাই test হয়। এতে আছে:

- **End-to-end digest check**: notebook-এর padding আর message schedule ব্যবহার করে, শুধু test-এর জন্য লেখা একটা compression function দিয়ে digest বের করা হয় এবং 13টা message-এ `hashlib.sha512()`-এর সাথে মেলানো হয়। Schedule-এ একটা bit ভুল থাকলেও এই test fail করত। (এই compression function notebook-এ **নেই**, notebook-এর scope ঠিক রাখতে।)
- Boundary table (0, 3, 111, 112, 113, 239, 240 bytes)
- Widget interaction simulation: Process, block selector না থাকা ও সব module-এ Block 0, word slider, step toggle, example dropdown, invalid hex error, Reset
- Static fallback mode

## 19. Limitations and Scope

- Notebook **80টা compression round চালায় না** এবং final digest নিজে হিসাব করে না। Digest শুধু `hashlib` reference হিসেবে দেখানো হয়।
- শুধু প্রথম block (Block 0) দেখানো হয়। Block > 0-এর working variable (intermediate hash H⁽ⁱ⁾) পেতে আগের block-গুলোর compression লাগে, যা scope-এর বাইরে।
- Input সবসময় পূর্ণ byte (text বা hex)। Spec অনুযায়ী bit-length 8-এর গুণিতক না হলেও SHA-512 চলে, কিন্তু এই notebook-এ arbitrary bit-length input নেওয়ার ব্যবস্থা নেই।
- "Character" বলতে এখানে **Unicode code point** বোঝানো হয়েছে, grapheme cluster নয়। তাই `"মি"` দুটো আলাদা row-তে দেখায়।
- খুব বড় message-এর জন্য character table প্রথম 600টা character আর byte stream প্রথম 256টা byte পর্যন্ত দেখায়। হিসাব অবশ্য পুরো message-এর উপরই হয়।
- এটা একটা **educational tool**। Production কাজে সবসময় `hashlib` বা যাচাই করা cryptographic library ব্যবহার করো।
