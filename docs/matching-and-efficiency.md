# Eşleşme Kuralı ve Hızlı Sürüm — Detaylı Açıklama

> **Amaç:** Bu belge, projenin iki can alıcı kısmını — **(A) matching rule (word-set
> Jaccard)** ve **(B) iki sürüm + efficient sürümün püf noktası** — sunum / Q&A için
> herkesin açıklayabileceği derinlikte anlatır. Terimler English, açıklamalar Türkçe.
> Sayılar örnek set üzerinde **hesaplanmıştır** (uydurma değil).

---

## A. Matching Rule — word-set Jaccard

### A.1 "word-set" ne demek (tokenization)

Bir cümleyi karşılaştırmadan önce bir **kelime kümesine (set)** çeviriyoruz:
1. küçük harfe çevir,
2. harf/rakam olmayan her karakteri ayraç yap,
3. kelimelere böl,
4. **sırala + tekrarları at** → benzersiz kelimeler kümesi.

Örnek: `"The cat sat on the mat."` → `{cat, mat, on, sat, the}`
(5 kelime; "the" bir kez, sıra yok.)

Burada iki şey kaybolur: **kelime sırası** ve **tekrarlar**. Dayanıklılığın (ve tek
zayıflığın) kaynağı budur.

### A.2 Jaccard formülü ve sezgisi

İki küme A ve B için:

```
Jaccard(A, B) = |A ∩ B| / |A ∪ B| = (ortak kelime) / (toplam farklı kelime)
```

Venn diyagramı gibi: iki dairenin örtüşen kısmı, kapladıkları toplam alana bölünür.
Sonuç **0** (hiç ortak yok) ile **1** (birebir aynı küme) arası. Eşleşme kuralı:
**Jaccard ≥ THRESHOLD** ise iki cümle "eşleşir".

### A.3 Gerçek örnekler (örnek setten, hesaplanmış)

| Durum | \|A\| | \|B\| | ∩ | ∪ | **Jaccard** |
|---|---|---|---|---|---|
| Birebir kopya | 27 | 27 | 27 | 27 | **1.0000** |
| `by` silinmiş | 25 | 26 | 25 | 26 | **0.9615** |
| `significant↔important` + `a liberal↔liberal a` swap | 18 | 18 | 17 | 19 | **0.8947** |
| `careful attention` swap + `should→must` | 16 | 16 | 15 | 17 | **0.8824** |
| `should→must` + `also` eklenmiş | 15 | 14 | 13 | 16 | **0.8125** |
| **Alakasız** iki cümle | 21 | 23 | 3 | 41 | **0.0732** |

Tüm gerçek kopyalar **0.81 ve üstü**, alakasız cümle **0.07**. Aradaki büyük boşluk,
ayrımı bu kadar kolay yapabilmemizin sebebidir.

### A.4 Neden küçük düzenlemelere dayanıklı?

Dört düzenleme tipi ve Jaccard'a etkisi:

- **SWAP (komşu kelime takası):** küme sırasız → **hiç etki yok** (`careful attention`
  ↔ `attention careful` aynı kümedir).
- **REPLACE (1 kelime değiştir):** kesişimden 1 azalır, birleşime 1 eklenir → N
  kelimelik cümlede skor ≈ `(N−1)/(N+1)`.
- **INSERT / DELETE (1 kelime ekle/çıkar):** kesişim aynı, birleşim +1 → en az
  etkileyen düzenleme (`by` silinince 25/26 = 0.96).

**Sezgi:** cümle ne kadar uzunsa her düzenlemenin oransal etkisi o kadar küçük. 20
kelimelik cümlede 1 değişim ≈ `19/21 ≈ 0.90` — hâlâ çok yüksek. Kopyalanan cümleler
genelde uzun olduğu için Jaccard bunları rahat yakalar.

### A.5 Threshold (eşik) — neden 0.5?

Eşik, "bu kadar benzerse kopya say" çizgisidir.
- **Çok düşük** → alakasız cümleler de eşleşir (false positive).
- **Çok yüksek** → düzenlenmiş kopyalar kaçar (false negative).

**Kalibrasyon:** örnek setin doğru cevabını biliyoruz (`expected_output.txt`). Eşiği
0.01→0.99 tarayıp hangi değerlerin tam **8/5/4/2/1**'i ürettiğini bulduk:
**[0.262, 0.812]** aralığının her değeri doğru.
- Alt uç **0.812** = en düşük **gerçek** eşleşme (0.8125'lik çift).
- Üst uç **0.262** = en yüksek **yanlış** eşleşme (0.2619).
- Aradaki geniş boşluk kuralın sağlamlığının kanıtıdır.

**Neden 0.5:** gizli sette daha **kısa** düzenlenmiş cümleler olabilir (kısa cümlede
1–2 düzenleme skoru daha çok düşürür). 0.5 hem alakasızları (≤0.26) rahat eler, hem
kısa kopyalara pay bırakır — en güvenli orta nokta.

### A.6 Neden edit distance (Levenshtein) değil?

- Edit distance bir **dynamic programming (DP)** yöntemidir, **O(n·m)** (Jaccard
  **O(n+m)**'den yavaş).
- DP tekniği **Lecture 8**'de işlendi, ama **edit distance algoritmasının kendisi
  işlenmedi** (ders coin/knapsack/Warshall/Floyd üzerine).
- Edit distance **swap'ı 2 hata** sayar; Jaccard hiç saymaz (küme aynı) → bizim
  düzenleme tiplerimize Jaccard daha uygun.
- Jaccard sadece küme kesişim/birleşim → savunması çok daha kolay.

### A.7 Dürüst sınırlar (Q&A'da sorulabilir)

- **Kelime sırasını tamamen yok sayar:** `"man bites dog"` ve `"dog bites man"` aynı
  kümedir (Jaccard 1.0). Bizim işimiz kopya tespiti (anlam değil) olduğu için sorun
  değil, ama bilinmeli.
- **Çok kısa cümleler** riskli (1 düzenleme skoru çok düşürür) → `length-aware`
  opsiyonu düşünüldü (varsayılan kapalı).
- **Sadece stopword paylaşan** kısa cümleler yanlış eşleşebilir; uzun ayırt edici
  cümlelerde sorun yok (en yüksek yanlış 0.26).

### A.8 Q&A cep kartı — Matching

- **"Neden Jaccard?"** → küçük düzenlemelere dayanıklı (sıra/tekrar yok sayılır),
  sadece küme işlemi (basit, savunulabilir), ders kapsamında.
- **"Eşiği nasıl belirlediniz?"** → örnek setin ground truth'una göre kalibre;
  [0.262, 0.812] doğru, güvenlik için 0.5.
- **"Sıra önemli değil mi?"** → Jaccard sırayı yok sayar; kopyada kelimeler korunduğu
  için bu bir avantaj (swap'a dayanıklılık).
- **"Neden edit distance değil?"** → DP, O(n·m), swap'a zayıf, algoritması derste yok.

---

## B. İki Sürüm + Efficient Sürümün Püf Noktası

### B.1 Brute force (baseline, Lecture 4)

Her `main_doc` cümlesini **her** belge cümlesiyle karşılaştır → Jaccard → eşik üstüyse
kaydet. Basit ve kesin, ama `S_m × S_d` karşılaştırma → **O(S_m · S_d · L)** (S_m=ana
cümle, S_d=toplam belge cümlesi, L=cümle başına kelime). Örnek sette 30 × 2016 ≈
60.000 Jaccard.

### B.2 Fikir: inverted index (Lecture 7)

Bir **ters indeks** kur: `kelime → o kelimeyi içeren cümlelerin listesi`. Sonra bir
ana cümle için sadece **ortak kelimesi olan** belge cümlelerine bak (ortak kelimesi
olmayan zaten eşleşemez).

### B.3 Kritik keşif: naif index çalışmıyor

Index'i **her** kelimeyle kurarsan hızlanmıyor. Çünkü **`"the"` belgelerdeki cümlelerin
%91'inde geçiyor.** Bir ana cümlede "the" varsa (hep var), index belgelerin %91'ini
"aday" getiriyor → neredeyse hiçbir şey elenmiyor.
**Ölçtük: naif index brute force'un 0.95 katı iş = pratikte hızlanma yok.**

### B.4 Çözüm (a): Prefix filter — rare words first

Ana cümlenin kelimelerini **nadirden sık'a** sırala, sadece ilk
**`p = ⌊(1−THRESHOLD)·kelime_sayısı⌋ + 1`** nadir kelimeyi ara.

**Somut örnek:** 10 kelimelik cümle, eşik 0.5 → `p = ⌊0.5·10⌋ + 1 = 6` → en nadir 6
kelimeye bak.

**Neden hiçbir eşleşme kaçmaz (pigeonhole):** iki cümle gerçekten eşleşiyorsa
(Jaccard ≥ 0.5), ana cümlenin kelimelerinin **en fazla** `⌊0.5·10⌋ = 5` tanesi
ortak-olmayan olabilir. Elimizde **6** kelime var (5'ten bir fazla) → en az biri
**kesinlikle ortaktır** → o aday mutlaka bulunur.

**Kazanç:** "the/of/and" en sık kelimeler olduğu için sıralamada **sona** gider, ilk
6'ya girmez → dev listelerine hiç bakılmaz. Ölçtük: ~**8× az** karşılaştırma.

### B.5 Çözüm (b): Length filter

Uzunlukları çok farklı cümleleri **hesaplamadan** atla. 10 kelimelik ana cümle vs 4
kelimelik aday: en iyi ihtimalle Jaccard ≤ 4/10 = 0.4 < 0.5 → eşleşemez.
Kod: `lenB < THRESHOLD·lenA` → `4 < 5` → atla. (Güvenli: atılan hiçbir şey gerçek
eşleşme olamaz.)

### B.6 Sonuç ve complexity

Kalan az sayıda adaya tam Jaccard uygula. Brute force ile **birebir aynı sonuç**
(program `Identical matches: YES` ile kanıtlar), örnek sette ~**3–4× hızlı**.

- Index kurma: **O(S_d · L)**
- Arama (tipik): **~O((S_m + az_sayıda_aday) · L)**
- Worst case: **O(S_m · S_d · L)** (her cümle ortak nadir kelime paylaşırsa) — ama
  doğal metinde çok daha hızlı. Raporda garanti bir near-linear sınır **iddia
  etmiyoruz**; ölçülen tipik hızlanmayı veriyoruz.

### B.7 Ders bağlantısı (rapor için)

Efficient sürüm saf bir **space-for-time tradeoff**'tur: fazladan index belleği →
tekrarlanan karşılaştırmayı eler. Lecture 8 bile DP'yi "Lecture 7'deki gibi bir
space-for-time trade-off" diye tanımlar; yani yaklaşımımız dersin ana prensibiyle aynı
hatta.

**Not — Q&A riski:** prefix + length filter ders dışı ama **ödevce serbest** ("efficient
için ders dışı teknik kullanılabilir"). Avantajı provably-correct. Herkes
`p = (1−eşik)·|cümle|+1` pigeonhole'unu açıklayabilmeli.

### B.8 Q&A cep kartı — Efficiency

- **"Hızlı sürüm nasıl çalışıyor?"** → inverted index + sadece nadir kelimelerle aday
  seçme (prefix filter) + uzunluk elemesi; kalan adaylara Jaccard.
- **"Neden her kelimeyi index'lemiyorsunuz?"** → "the" %91 cümlede var, aday elemesi
  işe yaramaz (0.95× brute = hızlanma yok).
- **"Prefix filter eşleşme kaçırır mı?"** → Hayır; pigeonhole ile en az bir ortak
  kelime ilk p'de olmak zorunda. Program brute force'la aynı sonucu doğruluyor.
- **"Ne kadar hızlı?"** → örnek sette ~3–4×; büyüdükçe fark açılıyor (benchmark).
