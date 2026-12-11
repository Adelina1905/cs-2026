(* Laboratory work no. 6 - Hash functions and digital signatures                  *)
(* Student no. k = 28 in the group list -> i = (28 mod 24) + 1 = 5                   *)
(*   Task 2: RSA signature,     hash function no. 5 of list 1 = MD6-256              *)
(*   Task 3: ElGamal signature, hash function no. 5 of list 2 = MD6-128              *)
(* Part A of every task generates new random values; part B fixes the values         *)
(* that appear in the report so that every result can be checked again.             *)

(* ---------- Message m from laboratory work no. 2 ---------- *)
(* m is the whole plaintext decrypted in laboratory work no. 2 (variant V5),     *)
(* exactly as it appears in that report (also stored in message_lab2.txt).      *)
msg = "Riverbank Publication No. 22, written in 1920 when Friedman was28, must be regarded as the most important single publication incryptology. It took the science into a new world. Entitled The Index ofCoincidence and Its Applications in Cryptography, it described thesolution of two complicated cipher systems. Friedman, however, was lessinterested in proving their vulnerability than he was in using them as avehicle for new methods of cryptanalysis.In it, Friedman devised two new techniques. One was brilliant. Itpermitted him to reconstruct a primary cipher alphabet without havingto guess at a single plaintext letter. But the other was profound. For thefirst time in cryptology, Friedman treated a frequency distribution as anentity, as a curve whose several points were causally related, not as justa collection of individual letters that happen to stand in a certain orderfor noncausal (historical) reasons, and to this curve he applied statisticalconcepts. The results can only be described as Promethean, forFriedman's stroke of genius inspired the numerous, varied, and vitalstatistical tools that are indispensable to the cryptology of today.Before Friedman, cryptology eked out an existence as a study untoitself, as an isolated phenomenon, neither borrowing from norcontributing to other bodies of knowledge. Frequency counts, linguisticcharacteristics, Kasiski examinations—all were peculiar and particular tocryptology. It dwelt a recluse in the world of science. Friedman ledcryptology out of this lonely wilderness and into the broad rich domain ofstatistics. He connected cryptology to mathematics. The sense ofexpanding horizons must have resembled that felt by chemists whenFriedrich Wohler synthesized urea, demonstrating that life processesoperate under well-known chemical laws and are therefore subject toexperimentation and control, and leading to today's vast strides inbiochemistry. When Friedman subsumed cryptanalysis under statistics, he likewise flung wide the door to anarmamentarium to which cryptology had never before had access. Itsweapons—measures of central tendency and dispersion, of fit andskewness, of probability and sampling and significance—were ideallyfashioned to deal with the statistical behavior of letters and words.Cryptanalysts, seizing them with alacrity, have wielded them withnotable success ever since.This is why Friedman has said, in looking back over his career, thatThe Index of Coincidence was his greatest single creation. It alone wouldhave won him his reputation. But in fact it was only the beginning. He and Mrs. Friedman quit Riverbank near the end of 1920. Thesituation had become intolerable. Fabyan had lured him back after thewar with raises and promises of absolute freedom to prove or disprovethe existence of ciphers in Shakespeare. But he had squelched everyattempt to do so and had embarrassed Friedman into apparentlyacquiescent silence at lantern-slide lectures on the subject. On January1, 1921, Friedman began a six-month contract with the Signal Corps todevise cryptosystems. When it expired, he was taken on the civil-servicepayroll of the War Department at $4,500 a year.One of his first assignments was to teach a course in military codesand ciphers at the Signal School, then at Camp Alfred Vail, New Jersey.For this he wrote a textbook that, for the first time, imposed order uponthe chaos of cipher systems and their terminology. These had sproutedin a bewildering variety, and writers treated each as individual andspecial cases. Friedman sorted them out on the basis of structureinstead of aspect, and so logical and useful was this classification that ithas become standard. He modeled his nomenclature on his categories, sothat the names he minted have the great merit of making the relationsbetween the various genera of ciphers evident on sight. An example is thecomplementary pair \"mono-alphabet\" and \"polyalphabet\"; the Frenchwere still calling polyalphabetic systems by the almost obfuscatory\"double substitution,\" which tells absolutely nothing at all about thesystem. Friedman's most important coinage was the word\"cryptanalysis,\" which he devised in 1920 to clear up a chronic source ofconfusion in cryptology—the ambiguity of the verb \"decipher,\" then usedto mean both authorized and unauthorized reductions of a cryptogram to plaintext.He titled his book Elements of Cryptanalysis, and the term has soprospered that today it circulates in general conversation and print.";
StringLength[msg]                        (* 4470 characters *)
Length[ToCharacterCode[msg, "UTF-8"]]    (* 4478 bytes, the 4 dashes take 3 bytes each *)

(* ---------- Hash values ---------- *)
(* Wolfram's Hash[] has no MD6, so the digests were computed with md6.py           *)
(* (python3 md6.py message_lab2.txt) and converted here from hex to decimal.       *)
hHex1 = "a1e44357e10a2d7f8a4bcbffe40211547944c6e91baa02bc0adf4ccfecaa95e9";        (* MD6-256 *)
hHex2 = "17a986823af1a21f540fcdc25b302897";                                        (* MD6-128 *)
h1 = FromDigits[hHex1, 16]       (* 73225674538895407664743194008651793940502966371337766622845562961230274663913 *)
h2 = FromDigits[hHex2, 16]       (* 31452470232935714417651629401608038551 *)

(* modified message m' : "No. 22" -> "No. 23" (one bit changed), hashed with md6.py *)
msgFake = StringReplace[msg, "No. 22" -> "No. 23", 1];
hFake1 = FromDigits["04fb2719a6bf90fdfbacc66707502fc58b44eb6ce0765dc7e13d20b3b3d53343", 16];   (* MD6-256(m') *)
hFake2 = FromDigits["d9d32d69dac0d7938608cb0341eeb2fd", 16];                                   (* MD6-128(m') *)

(* ---------- Task 2. RSA signature, n of 3072 bits, MD6-256 ---------- *)
(* A. generation *)
(* p = RandomPrime[{2^1535, 2^1536}]; q = RandomPrime[{2^1535, 2^1536}]; *)
(* B. values used in the report *)
p = 1416311099902311708537545879766880184249536884061363370100651970925724185169386807683487767787066665035419309432947395162789555793846468498421923412358928788952951831695857933207500621474341785034053241038022905434407707604197021053876519743736219571535458534283807311751501290164460471549299163404626271661304313849395474098387450121114923630505056682370383773803794261386670907915730098217167627814823629869369237663964221490415045041909874359842687029239804263;
q = 2390241634475442620960500671057347106987850171842311523693314848921140700835680075480198650483832647083427631909075621662793359597504887667542403861140606776999743358798761110316029391139211623215551831312431804510684978631461606998221701642080207616311495359869849419742187390076353322660815058078283064614474037907841559979652945522734717338690328394413639340192969764829362637475577907964350840227323466302150794667423868249446025029945116719317494326050833061;
{PrimeQ[p], PrimeQ[q]}                (* {True, True} *)
n = p q;
IntegerLength[n, 2]                     (* 3072 bits *)
phi = (p - 1) (q - 1);
e = 65537;
GCD[e, phi]                             (* 1 *)
d = PowerMod[e, -1, phi];
Mod[e d, phi]                           (* 1 *)
s = PowerMod[h1, d, n];                 (* signature of Alice: s = h^d mod n *)
(* verification by Bob with the public key (e, n) *)
hVer = PowerMod[s, e, n];
hVer == h1                              (* True -> the signature is valid *)
(* the modified message m' has another hash, the check fails *)
PowerMod[s, e, n] == hFake1             (* False *)

(* ---------- Task 3. ElGamal signature, MD6-128 ---------- *)
P = 32317006071311007300153513477825163362488057133489075174588434139269806834136210002792056362640164685458556357935330816928829023080573472625273554742461245741026202527916572972862706300325263428213145766931414223654220941111348629991657478268034230553086349050635557712219187890332729569696129743856241741236237225197346402691855797767976823014625397933058015226858730761197532436467475855460715043896844940366130497697812854295958659597567051283852132784468522925504568272879113720098931873959143374175837826000278034973198552060607533234122603254684088120031105907484281003994966956119696956248629032338072839127039;
g = 2;
{PrimeQ[P], IntegerLength[P, 2]}       (* {True, 2048} *)
(* A. generation: x = RandomInteger[{2, P - 2}];                                *)
(*    k = RandomInteger[{2, P - 2}] repeated until GCD[k, P - 1] == 1              *)
(* B. values used in the report *)
x = 25685434239576350501100504198485252838179200650933141881788531516917462992918038623073244982152978539052619984129031864938776920445307816384023253576105436200024880384729155508449138722362159694626726371347053474046130400308479963910374271059936588712843493457341542534761193272824813449067283753472568318087250066699808102252834391464269807848360748426244628606277925422344242422215857306978878172246027636052948410183269340326238552637563099550670011037418065477306242690795660672491507738642825178492175088137635827063579286194482313831567679504294237428768836748891575144046782232872874137057789035697699949368868;
y = PowerMod[g, x, P];                  (* public key of Alice *)
k = 21127984278025521364506058162893939854895616436921264883352776996560748339288522157283086766594707253604484896263529821661855572121689806211467113136108681584711538556098510390427671872492962733173020930783841833490072842625389847233066898426916039593975381971115149865617980318106575682445058585852224621491155790782391303054628589071998791237318319607487033854199047530877009312685722360940962856879064238861984564714051252410689427728161699814300898667538899591953069277424517908769284288666369743253516853550525252515472293281601381119367953181477338793802442719390902098216966558234745333618926741520053499580333;
GCD[k, P - 1]                           (* 1 *)
r = PowerMod[g, k, P];
kInv = PowerMod[k, -1, P - 1];
Mod[k kInv, P - 1]                      (* 1 *)
s2 = Mod[(h2 - x r) kInv, P - 1];       (* signature (r, s2) *)
(* verification by Bob: g^h = y^r r^s (mod p) *)
left = PowerMod[g, h2, P];
right = Mod[PowerMod[y, r, P] PowerMod[r, s2, P], P];
left == right                           (* True -> the signature is valid *)
PowerMod[g, hFake2, P] == right         (* False *)
