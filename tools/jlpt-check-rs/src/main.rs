// jlpt-check — port Rust dari scripts/metrik.py (skill jlpt v2.0.1).
//
// Metode: rust-anything — output Python direkam sebagai golden file pada
// vektor uji (tools/jlpt-check-rs/tests/golden/), lalu port sedikit demi
// sedikit dengan kunci diff output Rust vs golden file (baris pertama
// header dikecualikan — nama alatnya beda, isinya sama).
//
// Ringan: std-only, tanpa dependensi, tanpa jaringan, tanpa AI/LLM/API.
// Biner release kecil, jalan di laptop tua (butuh libc saja).
// Logika dan daftar pola disalin 1:1 dari metrik.py — termasuk guard
// positif-palsu dan penempatan level bundle (Bunpro sebagai penentu;
// per-sumber: jlpt/data/level-per-source.csv).

use std::env;
use std::fs;
use std::io::{self, Read};
use std::process::exit;

const VERSION: &str = "2.0.3";

// ---------------------------------------------------------------------------
// Guard: mengembalikan true artinya LEWATI temuan ini (positif palsu).
// text adalah teks tanpa spasi (text_flat); start/end indeks karakter.
// ---------------------------------------------------------------------------

#[derive(Clone, Copy, PartialEq)]
enum Guard {
    None,
    Tara,         // "はたらく" mengandung "たら"
    Temo,         // "とても" mengandung "ても"
    Nara,         // "習う"/"並ぶ" mengandung "なら"; "ならない/ならず/ならぬ/ならん" juga
    Rashii,       // "新しい" mengandung "らしい"
    Hazu,         // "はずす"/"はずれる" mengandung "はず"
    Youda,        // "不要" mengandung "ようだ"
    YasuiNikui,   // "安い"/"憎い" sama persis dengan sufiks
    YouNiNaru,    // "必要になる" mengandung "ようになる"
    Monono,       // "買い物/飲み物/食べ物" + の mengandung "ものの"
    Nari,         // kata kerja なる + "かなり"/"いきなり"/"となり"
    Zaru,         // "ざるを得ない" bukan "ざる" telanjang
    Maji,         // "真面目"/"まじない" mengandung "まじ"
    Beshi,        // artefak "すべしっぱい" mengandung "べし"
    Sae,          // "さえ" polos bukan "さえ〜ば"
    Koso,         // "こちらこそ" frasa sapaan; "てこそ"/"こそすれ" entri sendiri
    Monoda,       // "本物だ" mengandung "ものだ"
    Monda,        // "問題" (もんだい) mengandung "もんだ"
    Nd,           // bentuk lampau む/ぶ/ぬ (読んだ) bukan 〜んだ penjelas
    Naide,        // "ないでください" (N5) bukan 〜ないで (N4)
    Bakarida,     // Verb-て + ばかり dalam bentuk apa pun (v2.0.1); たばかり/Nばかり tidak
    TeShikataGa,  // batang "てしかたが/てしょうが" hanya untuk ありません/なかった
}

fn prev(text: &[char], start: usize, n: usize) -> String {
    if start < n {
        return String::new();
    }
    text[start - n..start].iter().collect()
}

fn next_str(text: &[char], end: usize, n: usize) -> String {
    let upto = (end + n).min(text.len());
    text[end..upto].iter().collect()
}

fn guard_check(text: &[char], start: usize, end: usize, g: Guard) -> bool {
    let prev1 = if start >= 1 { Some(text[start - 1]) } else { None };
    let next1 = text.get(end).copied();
    match g {
        Guard::None => false,
        Guard::Tara => start == 0 || matches!(prev1, Some('は') | Some('あ')) || (prev1 == Some('で') && next1 == Some('め')),
        Guard::Temo => prev1 == Some('と'),
        Guard::Nara => matches!(next1, Some('う') | Some('ぶ') | Some('な')
            | Some('ず') | Some('ぬ') | Some('ん')),
        Guard::Rashii => prev(text, start, 2) == "あた",
        Guard::Hazu => next1 == Some('す') || next1 == Some('れ'),
        Guard::Youda => prev1 == Some('ふ'),
        Guard::YasuiNikui => {
            if start == 0 {
                return true;
            }
            matches!(prev1, Some('は') | Some('が') | Some('も') | Some('の') | Some('、') | Some('。') | Some(' ') | Some('\n'))
        }
        Guard::YouNiNaru => prev1 == Some('つ'),
        Guard::Monono => matches!(prev(text, start, 2).as_str(), "買い" | "飲み" | "食べ"),
        Guard::Nari => {
            if matches!(prev1, Some('か') | Some('き') | Some('と')) {
                return true;
            }
            if matches!(next1, Some('ま') | Some('ら') | Some('れ') | Some('ろ')) {
                return true;
            }
            if prev1 == Some('に') {
                return true;
            }
            if prev(text, start, 2) == "なく" {
                return true;
            }
            // Renyoukei なる setelah i-adjective: 〜くなる (v2.0.3
            // §2.2). Batasan: 〜なり asli setelah kata kerja-く
            // (書くなり, 聞くなり) ikut tidak ditandai — trade-off
            // yang diterima karena なる jauh lebih sering muncul di
            // teks N4 daripada 〜なり.
            if prev1 == Some('く') {
                return true;
            }
            false
        }
        Guard::Zaru => {
            let nxt = next_str(text, end, 3);
            nxt.starts_with("を得") || nxt.starts_with("をえ")
        }
        Guard::Maji => next1 == Some('め') || next1 == Some('な'),
        Guard::Beshi => next1 == Some('っ'),
        Guard::Sae => {
            // "〜さえ〜ば": さえ + 1-12 hiragana + ば (sama seperti regex
            // Python r"さえ[ぁ-ん]{1,12}ば"; loop k menggantikan backtracking).
            for k in 1..=12usize {
                if end + k >= text.len() {
                    break;
                }
                let ok = text[end..end + k]
                    .iter()
                    .all(|&c| ('\u{3041}'..='\u{3096}').contains(&c));
                if ok && text[end + k] == 'ば' {
                    return true;
                }
            }
            false
        }
        Guard::Koso => {
            if prev(text, start, 2) == "ちら" {
                return true;
            }
            if prev1 == Some('て') {
                return true;
            }
            next_str(text, end, 2) == "すれ"
        }
        Guard::Monoda => prev(text, start, 2) == "ほん",
        Guard::Monda => next1 == Some('い'),
        Guard::Nd => {
            // 〜んだ penjelas menempel pada bentuk dasar (う/く/ぐ/す/つ/
            // ぬ/ぶ/む/る), kata sifat-i (い), な, atau bentuk lampau
            // (た). Bentuk lampau む/ぶ/ぬ (読んだ...) huruf sebelumnya
            // adalah batang kata kerja — lewati. Batasan: batang yang
            // ditulis hiragana dan berakhiran す/つ/う (すんだ, すすんだ,
            // つつんだ, うんだ) masih lolos. Bentuk berkanji (住んだ,
            // 済んだ, 産んだ) TIDAK ditandai — huruf sebelumnya kanji,
            // di luar himpunan guard. "なんだ" ambigu antara 何だ
            // (seruan, mis. 「なんだと!?」) dan な-adj + んだ penjelas.
            if start == 0 {
                return true;
            }
            !matches!(prev1, Some('う') | Some('く') | Some('ぐ')
                | Some('す') | Some('つ') | Some('ぬ') | Some('ぶ')
                | Some('む') | Some('る') | Some('い') | Some('な')
                | Some('た'))
        }
        Guard::Naide => {
            next_str(text, end, 4) == "ください" || next_str(text, end, 3) == "下さい"
        }
        Guard::Bakarida => {
            // Verb-て + ばかり dalam bentuk apa pun (てばかりだ/てばかりいる/
            // います/いた/いました/いて/いない/いれば/てばかりで) yang N3 (v2.0.1).
            // 〜たばかり dan Nばかり
            // (雨ばかりだ) tidak ditandai; bentuk kamus + ばかりだ
            // (増えるばかりだ) juga tidak terdeteksi.
            prev1 != Some('て')
        }
        Guard::TeShikataGa => {
            // Batang "てしかたが/てしょうが" hanya untuk bentuk sopan dan
            // lampau (てしかたがありません/なかった): lewati bila diikuti
            // "ない" — bentuk polos sudah dihitung entri penuhnya.
            next_str(text, end, 2) == "ない"
        }
    }
}

// ---------------------------------------------------------------------------
// Daftar pola: (pola, catatan, guard).
// Putusan bundle level sudah diterapkan di sini, 1:1 dengan
// scripts/metrik.py. Level tiap pola ada di catatan entrinya; tabel
// per-sumber di ../jlpt/references/level-per-source.md. Jangan
// pindahkan sepihak.
// ---------------------------------------------------------------------------

struct Pattern {
    pat: &'static str,
    note: &'static str,
    guard: Guard,
}

const fn p(pat: &'static str, note: &'static str, guard: Guard) -> Pattern {
    Pattern { pat, note, guard }
}

// Pola N4 (ditandai saat target N5).
const N4_PATTERNS: &[Pattern] = &[
    // 〜なければならない adalah N5 (Minna I Bab 17 "bentuk harus";
    // jpnotes pelajaran 06; JLPTsensei N5; mayoritas 6 vs 2) — putusan
    // bundle v2.0.1 fix2, membatalkan perubahan Workstream A. Karena N5,
    // pola ini TIDAK ada di daftar N4 ini — entri dihapus di fix2.
    // Putusan final: 〜てはいけない adalah N5 (Bunpro 67; jpnotes
    // pelajaran 05) — DIHAPUS dari daftar ini. 〜なくてもいい adalah N4
    // (Bunpro 171; putusan tim: ikut Bunpro).
    p("なくてもいい", "N4: 〜なくてもいい -> 〜なくてもいいです (Bunpro N4; jpnotes pelajaran 06 menaruhnya di N5 — putusan: ikut Bunpro)", Guard::None),
    p("てしまう", "N4: 〜てしまう -> 〜ました + とても", Guard::None),
    p("ておく", "N4: 〜ておく -> (hapus, tulis ulang N5)", Guard::None),
    p("てみる", "N4: 〜てみる -> 〜てください", Guard::None),
    p("てもらう", "N4: 〜てもらう -> 〜てください", Guard::None),
    p("てあげる", "N4: 〜てあげる -> 〜てください", Guard::None),
    p("てくれる", "N4: 〜てくれる -> 〜てください", Guard::None),
    p("かもしれない", "N4: 〜かもしれない -> 〜と思います", Guard::None),
    p("はず", "N4: 〜はず -> 〜と思います / 〜でしょう", Guard::Hazu),
    p("ようだ", "N4: 〜ようだ -> 〜と思います / 〜でしょう", Guard::Youda),
    p("らしい", "N4: 〜らしい -> 〜そうです / 〜と思います", Guard::Rashii),
    p("たら", "N4: 〜たら -> 〜とき / 〜てから", Guard::Tara),
    p("ても", "N4: 〜ても -> 〜けど / 〜が", Guard::Temo),
    p("なら", "N4: 〜なら -> 〜とき / 〜は", Guard::Nara),
    p("かどうか", "N4: 〜かどうか -> 〜か", Guard::None),
    p("という", "N4: 〜という -> 〜と", Guard::None),
    p("んだ", "N4: 〜んだ -> 〜です", Guard::Nd),
    p("のです", "N4: 〜のです -> 〜です", Guard::None),
    p("すぎる", "N4: 〜すぎる -> とても〜", Guard::None),
    p("やすい", "N4: 〜やすい -> 〜がかんたんです", Guard::YasuiNikui),
    p("にくい", "N4: 〜にくい -> 〜がむずかしいです", Guard::YasuiNikui),
    p("つもり", "N4: 〜つもり -> 〜たいです / 〜ます", Guard::None),
    p("ことにする", "N4: 〜ことにする -> 〜ます", Guard::None),
    p("ことになる", "N4: 〜ことになる -> 〜ました", Guard::None),
    p("ようにする", "N4: 〜ようにする -> 〜ます", Guard::None),
    p("ようと思う", "N4: 〜ようと思う -> 〜たいです / 〜と思います", Guard::None),
    p("ようになる", "N4: 〜ようになる -> 〜できます", Guard::YouNiNaru),
    p("ほうがいい", "N4: 〜ほうがいい -> 〜てください", Guard::None),
    p("たがる", "N4: 〜たがる -> 〜たいです", Guard::None),
    p("てほしい", "N4: 〜てほしい -> 〜てください", Guard::None),
    p("てある", "N4: 〜てある -> 〜ています", Guard::None),
    p("ないで", "N4: 〜ないで -> 〜ません", Guard::Naide),
    p("ところだ", "N4: 〜ところだ -> 〜している / 〜する予定", Guard::None),
    p("ばよかった", "N4: 〜ばよかった -> 〜ませんでした + ざんねんです", Guard::None),

];

// Pola N3 ke atas (ditandai saat target N4 dan N5).
const N3PLUS_PATTERNS: &[Pattern] = &[
    // Putusan final: 〜ざるを得ない N2 (Bunpro 397); jpnotes pelajaran 44
    // menaruhnya di N3 — sumber berbeda.
    p("ざるを得ない", "N2: 〜ざるを得ない -> 〜なければならない", Guard::None),
    p("ざるを得ません", "N2: 〜ざるを得ません (bentuk sopan) -> 〜なければなりません", Guard::None),
    p("ざるをえません", "N2: 〜ざるをえません (bentuk sopan) -> 〜なければなりません", Guard::None),
    // Putusan final: 〜かねる N2 (Bunpro). Jangan dikacaukan dengan
    // 〜かねない ("bisa jadi buruk") — artinya berlawanan.
    p("かねる", "N2: 〜かねる (tidak bisa) -> 〜できない / 〜にくい", Guard::None),
    p("かねません", "N2: 〜かねません (bentuk sopan) -> 〜できません — bisa juga 〜かねない (bisa jadi buruk, N2), bedakan dari konteks", Guard::None),
    // Putusan final: 〜ものだ N3 (Bunpro 223; JLPTsensei N3). Bentuk pola:
    // ものだ / ものです / もんだ / たものだ. Nomina biasa (食べるもの)
    // TIDAK ditandai; guard mengecualikan 本物だ dan 問題 (もんだい).
    p("ものだ", "N3: 〜ものだ -> 〜のだ / kalimat biasa", Guard::Monoda),
    p("ものです", "N3: 〜ものです -> 〜のです / kalimat biasa", Guard::None),
    p("もんだ", "N3: 〜もんだ -> 〜のだ / kalimat biasa", Guard::Monda),
    p("ものではない", "N2: 〜ものではない -> 〜ないほうがいい", Guard::None),
    p("わけだ", "N3: 〜わけだ -> 〜のだ", Guard::None),
    p("おかげで", "N3: 〜おかげで -> 〜から", Guard::None),
    p("に違いない", "N3: 〜に違いない -> 〜はずだ / 〜と思う", Guard::None),
    // Putusan final: N2 (Bunpro + JLPTsensei sepakat N2; jpnotes pelajaran
    // 57 menaruhnya di N3 — sumber berbeda).
    p("てたまらない", "N2: 〜てたまらない -> とても + predikat aslinya (暑くてたまらない -> とても暑い; 会いたくてたまらない -> とても会いたい)", Guard::None),
    p("てしょうがない", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", Guard::None),
    p("てしょうが", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", Guard::TeShikataGa),
    p("てしかたがない", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", Guard::None),
    p("てしかたが", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", Guard::TeShikataGa),
    // Putusan final: N3 (Bunpro 315; jpnotes pelajaran 53). Dihapus dari
    // N1_PATTERNS — duplikasi N1 itu keliru.
    p("ずにはいられない", "N3: 〜ずにはいられない -> 〜てしまう / tulis ulang", Guard::None),
    p("ずにはいられません", "N3: 〜ずにはいられません (bentuk sopan) -> 〜てしまいます / tulis ulang", Guard::None),
    p("ないわけにはいかない", "N2: 〜ないわけにはいかない -> 〜なければならない", Guard::None),
    p("おそれがある", "N3: 〜おそれがある -> 〜かもしれない", Guard::None),
    p("つつある", "N2: 〜つつある -> 〜ている", Guard::None),
    p("がち", "N3: 〜がち -> 〜ことが多い", Guard::None),
    p("っぽい", "N3: 〜っぽい -> 〜ようだ (N4, Minna bab 47) / 〜そうだ", Guard::None),
    p("気味", "N3: 〜気味 -> ちょっと〜 / 少し〜", Guard::None),
    p("くせに", "N3: 〜くせに -> 〜のに", Guard::None),
    p("ばかりだ", "N3: 〜ばかりだ -> 〜ている", Guard::Bakarida),
    p("ばかりいる", "N3: 〜ばかりだ -> 〜ている", Guard::Bakarida),
    p("ばかりで", "N3: 〜ばかりだ -> 〜ている", Guard::Bakarida),
    p("ばかりいます", "N3: 〜ばかりだ -> 〜ている", Guard::Bakarida),
    p("ばかりいた", "N3: 〜ばかりだ -> 〜ている", Guard::Bakarida),
    p("ばかりいました", "N3: 〜ばかりだ -> 〜ている", Guard::Bakarida),
    p("ばかりいて", "N3: 〜ばかりだ -> 〜ている", Guard::Bakarida),
    p("ばかりいない", "N3: 〜ばかりだ -> 〜ている", Guard::Bakarida),
    p("ばかりいれば", "N3: 〜ばかりだ -> 〜ている", Guard::Bakarida),
    p("うちに", "N3: 〜うちに -> 〜あいだに / 〜前に", Guard::None),
    p("次第", "N2: 〜次第 -> 〜したら、すぐに〜", Guard::None),
    p("一方だ", "N2: 〜一方だ -> どんどん〜", Guard::None),
    p("かと思うと", "N2: 〜かと思うと -> 〜と、すぐに〜", Guard::None),
    p("とは限らない", "N3: 〜とは限らない -> 〜とは言えない", Guard::None),
    p("にすぎない", "N3: 〜にすぎない -> 〜だけだ", Guard::None),
    p("っぱなし", "N3: 〜っぱなし -> 〜まま / 〜たまま", Guard::None),
    p("ついでに", "N3: 〜ついでに -> 〜ときに、〜も", Guard::None),
    p("ものなら", "N2: 〜ものなら -> 〜たら / 〜れば", Guard::None),
    p("たらいいのに", "N3: 〜たらいいのに -> 〜たらよかった", Guard::None),
    p("ばいいのに", "N3: 〜ばいいのに -> 〜ばよかった", Guard::None),
    p("せいで", "N3: 〜せいで -> 〜ので / 〜から", Guard::None),
    p("かねない", "N2: 〜かねない (bisa jadi buruk) -> 〜かもしれない — lawan arti 〜かねる (tidak bisa, N2)", Guard::None),
    p("ざるをえない", "N2: 〜ざるをえない -> 〜なければならない", Guard::None),
    // Putusan final: 〜や否や N1 (Bunpro 864).
    p("や否や", "N1: 〜や否や -> 〜とすぐに", Guard::None),
    // 〜べし: N1 (edewakaru dan elon.io menaruhnya N1; Bunpro diduga N1,
    // belum terverifikasi langsung — lihat level-per-source.md).
    // Dulu di ARCHAIC_PATTERNS sebagai "kuno"; dipindah ke sini supaya
    // terdeteksi di target N4/N5. Ada juga di N2_PATTERNS (target N3)
    // dan N1_PATTERNS (target N2).
    p("べし", "N1: 〜べし -> 〜べきだ / 〜なければならない", Guard::Beshi),
    // 〜ねばならない: N2 (hanabira N2; indeks grammar baris 644) —
    // putusan V2 ronde 3: dipindah dari N1 ke N2. Ada juga di
    // N2_PATTERNS; entri di sini supaya terdeteksi di target N4/N5.
    p("ねばならない", "N2: 〜ねばならない -> 〜なければならない", Guard::None),
    // Putusan final: 〜をめぐって N2 (Bunpro 690; jpnotes pelajaran 67 N2).
    p("をめぐって", "N2: 〜をめぐって -> 〜について", Guard::None),
    p("にわたって", "N2: 〜にわたって -> 〜のあいだ", Guard::None),
    // 〜に伴って: N3 (jpnotes N3; indeks grammar baris 596). Dulu di
    // N2_PATTERNS (target N3) — dipindah ke sini supaya TIDAK lagi
    // ditandai di target N3 (di target N3 pola N3 diizinkan).
    p("に伴って", "N3: 〜に伴って -> 〜につれて", Guard::None),
    // Putusan final: さえ N3 (Bunpro). 〜さえ〜ば dicocokkan dulu lewat
    // regex_findings supaya penjelasannya benar; Guard::Sae mencegah
    // entri "さえ" polos ikut menghitung kemunculan yang sama.
    p("さえ", "N3: 〜さえ -> 〜も", Guard::Sae),
    // Putusan final: こそ N3 (Bunpro; JLPTsensei N3; jpnotes pelajaran 52).
    // Turunan: てこそ = N2, こそすれ〜ない = N1. こちらこそ frasa sapaan —
    // TIDAK ditandai (Guard::Koso).
    p("てこそ", "N2: 〜てこそ -> 〜てはじめて", Guard::None),
    p("こそすれ", "N1: 〜こそすれ〜ない -> (hapus, tulis ulang)", Guard::None),
    p("こそ", "N3: 〜こそ -> (hapus, atau 〜が)", Guard::Koso),
    p("てたまり", "N2: 〜てたまらない -> とても + predikat aslinya (暑くてたまらない -> とても暑い; 会いたくてたまらない -> とても会いたい)", Guard::None),
    // 〜べきだ: N3 — terverifikasi Bunpro N3 (pencarian web 28 Nov 2026).
    p("べき", "N3: 〜べきだ -> 〜ほうがいい / 〜なければならない", Guard::None),
    p("に決まって", "N3: 〜に決まっている -> 〜はずだ / きっと〜", Guard::None),
    // Putusan final: 〜させん adalah ん-negation = "lisan/slang, di luar
    // JLPT" (Bunpro ん Slang N0) — bukan bentuk kuno. Bentuk ぬ klasik
    // (させぬ) adalah N2. Bentuk ねえ-contraction (逃がさねえ) dicocokkan
    // lewat regex_findings.
    p("させん", "lisan/slang, di luar JLPT: 〜させん (ん-negation, mis. 逃がさん) -> 〜させない", Guard::None),
    p("させぬ", "N2: 〜させぬ (bentuk ぬ klasik) -> 〜させない", Guard::None),
    // よくも DIHAPUS dari detektor (putusan final): itu kosakata/adverbia
    // (Bunpro vocab 善くも), bukan pola tata bahasa.
    p("にあたって", "N2: 〜にあたって -> 〜ときに", Guard::None),
    p("に先立って", "N2: 〜に先立って -> 〜前に", Guard::None),
    p("にかけて", "N3: 〜にかけて -> 〜のあいだ", Guard::None),
    p("せいか", "N3: 〜せいか -> 〜からかもしれない", Guard::None),
    p("ずに", "N3: 〜ずに -> 〜ません", Guard::None),

];

// Kosakata di atas N4 (ditandai saat target N4 dan N5).
const N3PLUS_WORDS: &[Pattern] = &[
    p("曖昧", "N3: 曖昧 -> はっきりしない", Guard::None),
    p("妥協", "N3: 妥協 -> ゆずる / がまんする", Guard::None),
    p("矛盾", "N3: 矛盾 -> 合わない", Guard::None),
    p("獲得", "N3: 獲得する -> 手に入れる / もらう", Guard::None),
    p("実施", "N3: 実施する -> 行う / する", Guard::None),
    p("重要", "N3: 重要 -> 大切", Guard::None),
    p("不可欠", "N3: 不可欠 -> 大切 / 必要", Guard::None),
    p("検討", "N3: 検討する -> 考える", Guard::None),
    p("改善", "N3: 改善する -> よくする", Guard::None),
    p("非常", "N3: 非常 -> とても", Guard::None),
    p("確実", "N3: 確実 -> たしか / きっと", Guard::None),
    p("恐らく", "N3: 恐らく -> たぶん", Guard::None),
    p("既に", "N3: 既に -> もう", Guard::None),
    p("直ちに", "N3: 直ちに -> すぐに", Guard::None),
    p("徐々に", "N3: 徐々に -> 少しずつ", Guard::None),
    p("益々", "N3: 益々 -> もっと", Guard::None),
    p("依然", "N3: 依然 -> まだ", Guard::None),
    p("敢えて", "N3: 敢えて -> わざわざ", Guard::None),
    p("故に", "N3: 故に -> だから", Guard::None),
    p("因みに", "N3: 因みに -> ところで", Guard::None),
    p("殆ど", "kanji: 殆ど -> ほとんど (hiragana)", Guard::None),
    p("是非", "kanji: 是非 -> ぜひ (hiragana)", Guard::None),
    p("沢山", "kanji: 沢山 -> たくさん (hiragana)", Guard::None),
    p("勿論", "kanji: 勿論 -> もちろん (hiragana)", Guard::None),
    p("多分", "kanji: 多分 -> たぶん (hiragana)", Guard::None),
];

// Pola N2 (ditandai saat target N3).
const N2_PATTERNS: &[Pattern] = &[
    p("をきっかけに", "N2: 〜をきっかけに -> 〜から / 〜ので", Guard::None),
    // Putusan final: N2 (Bunpro 690; jpnotes pelajaran 67 N2).
    p("をめぐって", "N2: 〜をめぐって -> 〜について", Guard::None),
    p("に応じて", "N2: 〜に応じて -> 〜によって", Guard::None),
    p("に際して", "N2: 〜に際して -> 〜ときに", Guard::None),
    p("を問わず", "N2: 〜を問わず -> 〜でも", Guard::None),
    p("にもかかわらず", "N2: 〜にもかかわらず -> 〜のに / 〜けど", Guard::None),
    p("ものの", "N2: 〜ものの -> 〜けど / 〜のに", Guard::Monono),
    p("ものか", "N2: 〜ものか -> (hapus, tulis ulang)", Guard::None),
    p("わけがない", "N2: 〜わけがない -> 〜はずがない", Guard::None),
    p("はずがない", "N2: 〜はずがない -> 〜と思う", Guard::None),
    // Putusan final: N1 (Bunpro 864).
    p("や否や", "N1: 〜や否や -> 〜とすぐに", Guard::None),
    // 〜べし: N1 (lihat level-per-source.md). Ada juga di
    // N3PLUS_PATTERNS (target N4/N5) dan N1_PATTERNS (target N2).
    p("べし", "N1: 〜べし -> 〜べきだ / 〜なければならない", Guard::Beshi),
    // 〜ねばならない: N2 (hanabira N2) — ada juga di N3PLUS_PATTERNS.
    // Dipindah dari N1_PATTERNS (V2 ronde 3).
    p("ねばならない", "N2: 〜ねばならない -> 〜なければならない", Guard::None),
    // Putusan final: pola-pola N2/N1 yang juga ada di N3PLUS_PATTERNS
    // (supaya terdeteksi di target N4/N5).
    p("ざるを得ない", "N2: 〜ざるを得ない -> 〜なければならない (sumber berbeda: jpnotes pelajaran 44 menaruhnya di N3)", Guard::None),
    p("ざるを得ません", "N2: 〜ざるを得ません (bentuk sopan) -> 〜なければなりません", Guard::None),
    p("ざるをえない", "N2: 〜ざるをえない -> 〜なければならない (sumber berbeda: jpnotes pelajaran 44 menaruhnya di N3)", Guard::None),
    p("ざるをえません", "N2: 〜ざるをえません (bentuk sopan) -> 〜なければなりません", Guard::None),
    p("かねる", "N2: 〜かねる (tidak bisa) -> 〜できない / 〜にくい", Guard::None),
    p("かねません", "N2: 〜かねません (bentuk sopan) -> 〜できません — bisa juga 〜かねない (bisa jadi buruk, N2), bedakan dari konteks", Guard::None),
    p("てたまらない", "N2: 〜てたまらない -> とても + predikat aslinya (暑くてたまらない -> とても暑い; 会いたくてたまらない -> とても会いたい)", Guard::None),
    p("てたまり", "N2: 〜てたまらない -> とても + predikat aslinya (暑くてたまらない -> とても暑い; 会いたくてたまらない -> とても会いたい)", Guard::None),
    p("てしょうがない", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", Guard::None),
    p("てしょうが", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", Guard::TeShikataGa),
    p("てしかたがない", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", Guard::None),
    p("てしかたが", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", Guard::TeShikataGa),
    p("させぬ", "N2: 〜させぬ (bentuk ぬ klasik) -> 〜させない", Guard::None),
    p("てこそ", "N2: 〜てこそ -> 〜てはじめて", Guard::None),
    p("こそすれ", "N1: 〜こそすれ〜ない -> (hapus, tulis ulang)", Guard::None),
    p("にあたって", "N2: 〜にあたって -> 〜ときに", Guard::None),
    p("に先立って", "N2: 〜に先立って -> 〜前に", Guard::None),
    p("かと思うと", "N2: 〜かと思うと -> 〜と、すぐに〜", Guard::None),
    p("つつある", "N2: 〜つつある -> 〜ている", Guard::None),
    p("ないわけにはいかない", "N2: 〜ないわけにはいかない -> 〜なければならない", Guard::None),
    p("にわたって", "N2: 〜にわたって -> 〜のあいだ", Guard::None),
    p("ものではない", "N2: 〜ものではない -> 〜ないほうがいい", Guard::None),
    p("ものなら", "N2: 〜ものなら -> 〜たら / 〜れば", Guard::None),
    p("一方だ", "N2: 〜一方だ -> どんどん〜", Guard::None),
    p("次第", "N2: 〜次第 -> 〜したら、すぐに〜", Guard::None),

];

// Pola N1 (ditandai saat target N2).
const N1_PATTERNS: &[Pattern] = &[
    p("んばかり", "N1: 〜んばかり -> 〜そうだ / 〜みたいだ", Guard::None),
    p("んがため", "N1: 〜んがため -> 〜ために", Guard::None),
    p("と相まって", "N1: 〜と相まって -> 〜と一緒に / 〜も", Guard::None),
    p("をよそに", "N1: 〜をよそに -> 〜を無視して", Guard::None),
    p("ならでは", "N1: 〜ならでは -> 〜だけの", Guard::None),
    p("とはいえ", "N1: 〜とはいえ -> 〜けど / 〜のに", Guard::None),
    p("といえども", "N1: 〜といえども -> 〜ても / 〜のに", Guard::None),
    p("ないまでも", "N1: 〜ないまでも -> 〜なくても", Guard::None),
    // 〜ずにはいられない DIHAPUS dari daftar ini (putusan final: N3,
    // Bunpro 315) — hanya ada di N3PLUS_PATTERNS.
    p("まじき", "N1: 〜まじき -> 〜てはいけない", Guard::None),
    p("べからざる", "N1: 〜べからざる -> 〜てはいけない", Guard::None),
    p("んとする", "N1: 〜んとする -> 〜ようとする", Guard::None),
    p("ようがない", "N1: 〜ようがない -> 〜できない", Guard::None),
    p("べく", "N1: 〜べく -> 〜ために", Guard::None),
    p("べからず", "N1: 〜べからず -> 〜てはいけない", Guard::None),
    p("かたがた", "N1: 〜かたがた -> 〜と一緒に", Guard::None),
    p("なり", "N1: 〜なり -> 〜とすぐに", Guard::Nari),
    p("てやまない", "N1: 〜てやまない -> 〜と願っている", Guard::None),
    p("をもって", "N1: 〜をもって -> 〜で", Guard::None),
    // Putusan final: 〜や否や N1 (Bunpro 864); 〜こそすれ〜ない N1.
    p("や否や", "N1: 〜や否や -> 〜とすぐに", Guard::None),
    // 〜べし: N1 (lihat level-per-source.md). Ada juga di
    // N3PLUS_PATTERNS (target N4/N5) dan N2_PATTERNS (target N3).
    p("べし", "N1: 〜べし -> 〜べきだ / 〜なければならない", Guard::Beshi),
    p("こそすれ", "N1: 〜こそすれ〜ない -> (hapus, tulis ulang)", Guard::None),
];

// Bentuk kuno / non-JLPT (ditandai saat target N1 saja).
const ARCHAIC_PATTERNS: &[Pattern] = &[
    // Putusan final: 〜させん dan 〜さねえ adalah "lisan/slang, di luar
    // JLPT" (Bunpro ん Slang N0) — bukan kuno — tetapi tetap ditandai di
    // target N1 karena di luar JLPT.
    p("させん", "lisan/slang, di luar JLPT: 〜させん (ん-negation) -> 〜させない", Guard::None),
    p("さねえ", "lisan/slang, di luar JLPT: 〜さねえ (ねえ-contraction, mis. 逃がさねえ) -> 〜さない", Guard::None),
    p("ざる", "kuno: 〜ざる -> 〜ない", Guard::Zaru),
    p("まじ", "kuno: 〜まじ -> 〜ないだろう", Guard::Maji),
];

const FORMAL_CONNECTORS: &[&str] = &["さらに", "そのため", "したがって", "つまり", "また"];
const FINAL_PARTICLES: &[&str] = &["ね", "よ", "かな", "さ", "な"];

// Kana baris-o (untuk regex 〜ようとする): お こ そ と の ほ も よ ろ ご ぞ ど ぼ ぽ.
const O_ROW: &[char] = &['お', 'こ', 'そ', 'と', 'の', 'ほ', 'も', 'よ', 'ろ', 'ご', 'ぞ', 'ど', 'ぼ', 'ぽ'];

fn level_info(level: &str) -> (&'static str, &'static str) {
    match level {
        "N5" => ("~80", "~800"),
        "N4" => ("~245", "~1.500"),
        "N3" => ("~610", "~3.750"),
        "N2" => ("~980", "~6.000"),
        _ => ("~2.210", "~10.000"), // N1
    }
}

fn findings_header(level: &str) -> &'static str {
    match level {
        "N5" => "--- pola N4+ terdeteksi (target: 0) ---",
        "N4" => "--- pola N3+ terdeteksi (target: 0) ---",
        "N3" => "--- pola N2+ terdeteksi (target: 0) ---",
        "N2" => "--- pola N1+ terdeteksi (target: 0) ---",
        _ => "--- bentuk kuno / non-JLPT terdeteksi (target: 0) ---",
    }
}

fn is_kanji(c: char) -> bool {
    ('\u{4e00}'..='\u{9fff}').contains(&c)
}
fn is_hiragana(c: char) -> bool {
    ('\u{3040}'..='\u{309f}').contains(&c)
}
fn is_katakana(c: char) -> bool {
    ('\u{30a0}'..='\u{30ff}').contains(&c)
}

// Hitung kemunculan potongan string yang tidak tumpang tindih;
// lewati yang kena guard. (Sama seperti count_pattern() di metrik.py.)
fn count_pattern(text: &[char], pat: &[char], guard: Guard) -> usize {
    if pat.is_empty() || text.len() < pat.len() {
        return 0;
    }
    let mut n = 0;
    let mut i = 0;
    while i + pat.len() <= text.len() {
        if text[i..i + pat.len()] == *pat {
            if guard == Guard::None || !guard_check(text, i, i + pat.len(), guard) {
                n += 1;
            }
            i += pat.len();
        } else {
            i += 1;
        }
    }
    n
}

// Temuan regex: 〜ようとする, 〜さえ〜ば, 〜ねえ-contraction.
// Sama seperti N3PLUS_REGEX di metrik.py, termasuk saringan positif
// palsu "いもうと" (furigana 妹) dan "とうとう" (akhirnya).
fn regex_findings(text: &[char], level: &str) -> Vec<(usize, &'static str)> {
    // 〜ようとする / 〜さえ〜ば adalah N3 — hanya di target N5/N4.
    // 〜ねえ adalah lisan/slang — di semua target. Kecocokan "さねえ"
    // dilewati di sini karena entri literal さねえ (ARCHAIC_PATTERNS)
    // sudah menghitungnya (tanpa skip ini, さねえ terhitung 2x).
    const YOU_TO_NOTE: &str = "N3: 〜ようとする -> 〜てみる / 〜する";
    const SAE_BA_NOTE: &str = "N3: 〜さえ〜ば -> 〜も〜ば";
    const NEE_NOTE: &str = "lisan/slang, di luar JLPT: 〜ねえ (mis. 逃がさねえ) -> 〜ない";
    let mut out = Vec::new();
    if level == "N5" || level == "N4" {
    // 〜ようとする: [baris-o] + う + と, bukan diikuti 思/考 (〜ようと思う N4, 〜ようと考える).
    let mut hits = 0;
    let mut i = 0;
    while i + 2 < text.len() {
        let is_match = O_ROW.contains(&text[i])
            && text[i + 1] == 'う'
            && text[i + 2] == 'と'
            && (i + 3 >= text.len() || (text[i + 3] != '思' && text[i + 3] != '考'));
        if is_match {
            let m: String = text[i..i + 3].iter().collect();
            let skip = (m == "もうと" && i > 0 && text[i - 1] == 'い')
                || (m == "とうと" && i + 3 < text.len() && text[i + 3] == 'う');
            if !skip {
                hits += 1;
            }
            i += 3;
        } else {
            i += 1;
        }
    }
    if hits > 0 {
        out.push((hits, YOU_TO_NOTE));
    }
    // 〜さえ〜ば: さえ + 1-12 hiragana + ば (sama seperti regex Python
    // r"さえ[ぁ-ん]{1,12}ば"; loop k menggantikan backtracking).
    let mut hits = 0;
    let mut i = 0;
    while i + 1 < text.len() {
        if text[i] == 'さ' && text[i + 1] == 'え' {
            let mut matched = false;
            for k in 1..=12usize {
                if i + 2 + k >= text.len() {
                    break;
                }
                let ok = text[i + 2..i + 2 + k]
                    .iter()
                    .all(|&c| ('\u{3041}'..='\u{3096}').contains(&c));
                if ok && text[i + 2 + k] == 'ば' {
                    hits += 1;
                    i = i + 2 + k + 1;
                    matched = true;
                    break;
                }
            }
            if !matched {
                i += 2;
            }
        } else {
            i += 1;
        }
    }
    if hits > 0 {
        out.push((hits, SAE_BA_NOTE));
    }
    } // akhir blok N5/N4 (ようとする dan さえ〜ば hanya di target itu)
    // 〜ねえ contraction: akhiran batang-ない (baris-a) + ねえ.
    // Baris-a dibatasi supaya interjeksi "ねえ" tidak ikut terdeteksi.
    const NEE_STEM: &[char] = &['か', 'さ', 'た', 'な', 'は', 'ま', 'や', 'ら', 'わ', 'が', 'ざ', 'だ', 'ば', 'ぱ'];
    let mut hits = 0;
    let mut i = 0;
    while i + 2 < text.len() {
        if NEE_STEM.contains(&text[i]) && text[i + 1] == 'ね' && text[i + 2] == 'え' {
            // "さねえ" sudah dihitung entri literalnya — jangan ganda.
            if !(text[i] == 'さ') {
                hits += 1;
            }
            i += 3;
        } else {
            i += 1;
        }
    }
    if hits > 0 {
        out.push((hits, NEE_NOTE));
    }
    out
}

fn collect_from_lists(text: &[char], lists: &[&[Pattern]]) -> Vec<(usize, &'static str)> {
    let mut out = Vec::new();
    for list in lists {
        for pat in list.iter() {
            let pchars: Vec<char> = pat.pat.chars().collect();
            let n = count_pattern(text, &pchars, pat.guard);
            if n > 0 {
                out.push((n, pat.note));
            }
        }
    }
    out
}

// ---------------------------------------------------------------------------
// Routing V1 (ronde 3): SATU fungsi kumulatif, table-driven.
// Dulu collect_findings memakai cabang per-level yang hardcoded
// (N5 membaca [N4, N3PLUS, N3PLUS_WORDS], N4 membaca [N3PLUS,
// N3PLUS_WORDS], N3 membaca [N2], N2 membaca [N1], N1 membaca
// [ARCHAIC]) — akibatnya 32 pola N2/N1 yang tidak ada di N3PLUS
// tidak pernah ter-flag di N5/N4/N3 (bug A, validasi Opus ronde 3).
// Sekarang: level tiap entri dibaca dari awalan catatannya
// ("N1:".."N5:", "lisan/slang", "kuno:"), dan sebuah entri ditandai
// kalau levelnya DI ATAS target. N3PLUS_WORDS tetap hanya dibaca
// di N5/N4 (kosakata, bukan pola tata bahasa).
// ---------------------------------------------------------------------------

fn note_rank(note: &str) -> u8 {
    if note.starts_with("N1:") {
        5
    } else if note.starts_with("N2:") {
        4
    } else if note.starts_with("N3:") {
        3
    } else if note.starts_with("N4:") {
        2
    } else if note.starts_with("N5:") {
        1
    } else if note.starts_with("lisan/slang") || note.starts_with("kuno:") {
        6
    } else {
        0
    }
}

fn level_rank(level: &str) -> u8 {
    match level {
        "N5" => 1,
        "N4" => 2,
        "N3" => 3,
        "N2" => 4,
        _ => 5,
    }
}

// ---------------------------------------------------------------------------
// Deteksi kata dari data/vocab-combined-index.csv (v2.0.3, §2.1).
// Cermin _load_vocab_index() + _csv_word_findings() di metrik.py.
// Aturan masuk daftar flag: panjang >= 2; tercantum di >= 2 dari 3
// sumber level (bluskyo/elzup/kaiwa); SEMUA level yang tercantum >= N3
// (satu sumber N5/N4 = veto); tidak di daftar kurasi N3PLUS_WORDS;
// tidak sama dengan pola literal; tidak di daftar pengecualian
// substring (12 kata); tidak punya minna_lesson di bacaan mana pun
// (level dan minna digabung PER KATA lintas bacaan — satu bacaan yang
// bilang N5/N4 atau ada di Minna mem-veto seluruh kata); bukan さん.
// Hasil: 5.638 kata masuk daftar flag (diukur 29 Nov 2026; tes regresi
// v203_regression.py dan unit test di bawah mengunci angka ini).
// ---------------------------------------------------------------------------

use std::collections::{HashMap, HashSet};

// Kana baris-i/e (akhiran batang kata kerja renyoukei).
const CSV_WORD_STEM_END: &[char] = &['い', 'き', 'ぎ', 'し', 'ち', 'に', 'ひ', 'み', 'り', 'え', 'け', 'げ', 'せ', 'て', 'ね', 'へ', 'め', 'れ'];
// Yang mengikuti batang: kelanjutan infleksi + pemisah kalimat.
const CSV_WORD_STEM_NEXT: &[char] = &['ま', 'た', 'て', 'な', 'る', '、', '。', '！', '？', '」', '』', '）', '…'];
// Pemisah kalimat di dalam CSV_WORD_STEM_NEXT.
const CSV_WORD_STEM_SEPARATORS: &[char] = &['、', '。', '！', '？', '」', '』', '）', '…'];
// Kata non-verba yang diketahui: dikecualikan dari aturan pemisah SAJA
// (F-AF-1). Batasan yang diketahui: kata non-verba lain yang berakhiran
// kana baris-i/e (mis. i-adjective 悔しい。) masih ikut tertekan bila
// diikuti pemisah — butuh data POS per kata, di luar ronde ini.
const CSV_WORD_STEM_SEPARATOR_EXEMPT: &[&str] = &["ごめんなさい"];
// Kata yang sudah dikenal sebagai kata mandiri dan mengandung fragmen
// kata-flag sebagai substring permukaan (F-A-4 + F-AF-2).
const CSV_WORD_KNOWN: &[&str] = &["モンスター", "考え直す", "考え込む", "考え直し", "考え込み", "簡単に", "気持ち", "第一部"];
const CSV_WORD_SUFFIX_DENYLIST: &[&str] = &["さん"];
// Kata yang string-nya merupakan substring pola tata bahasa (atau pola
// itu sendiri): fenomena sudah dihitung detektor pola.
const CSV_WORD_SUBSTRING_DENYLIST: &[&str] = &[
    "うがい", "かもしれない", "がる", "しまう", "どうか", "きっかけ",
    "しょうがない", "たまらない", "ついで", "一方", "違い", "違いない",
];

struct VocabIndex {
    // (kata, label tersulit, "bluskyo N1, elzup N3") — diurutkan per kata.
    flag: Vec<(String, String, String)>,
    // Himpunan veto tumpang-tindih: kata flag ∪ kurasi ∪ literal pola
    // ∪ kata yang sudah dikenal.
    veto: HashSet<String>,
    // Panjang terpanjang (karakter) di himpunan veto.
    maks: usize,
}

fn csv_level_rank(lv: &str) -> Option<u8> {
    match lv {
        "N5" => Some(1),
        "N4" => Some(2),
        "N3" => Some(3),
        "N2" => Some(4),
        "N1" => Some(5),
        _ => None,
    }
}

fn csv_rank_label(rank: u8) -> &'static str {
    match rank {
        1 => "N5",
        2 => "N4",
        3 => "N3",
        4 => "N2",
        _ => "N1",
    }
}

fn pattern_literal_set() -> HashSet<&'static str> {
    let mut s = HashSet::new();
    for list in [N4_PATTERNS, N3PLUS_PATTERNS, N2_PATTERNS, N1_PATTERNS, ARCHAIC_PATTERNS] {
        for pat in list.iter() {
            s.insert(pat.pat);
        }
    }
    s
}

// Parser baris CSV minimal: koma pemisah, field "..." boleh berisi koma,
// "" di dalam field berpetik = satu ".
fn parse_csv_line(line: &str) -> Vec<String> {
    let mut fields = Vec::new();
    let mut cur = String::new();
    let mut chars = line.chars().peekable();
    let mut in_quotes = false;
    while let Some(c) = chars.next() {
        if in_quotes {
            if c == '"' {
                if chars.peek() == Some(&'"') {
                    chars.next();
                    cur.push('"');
                } else {
                    in_quotes = false;
                }
            } else {
                cur.push(c);
            }
        } else if c == '"' && cur.is_empty() {
            in_quotes = true;
        } else if c == ',' {
            fields.push(std::mem::take(&mut cur));
        } else {
            cur.push(c);
        }
    }
    fields.push(cur);
    fields
}

fn find_vocab_csv() -> Option<std::path::PathBuf> {
    // 1. Relatif terhadap executable (naik sampai 6 tingkat — biner di
    //    target/release/ butuh 4 tingkat ke root repo).
    if let Ok(exe) = env::current_exe() {
        let mut dir = exe.parent().map(|p| p.to_path_buf());
        for _ in 0..6 {
            match dir {
                Some(d) => {
                    let cand = d.join("jlpt").join("data").join("vocab-combined-index.csv");
                    if cand.is_file() {
                        return Some(cand);
                    }
                    dir = d.parent().map(|p| p.to_path_buf());
                }
                None => break,
            }
        }
    }
    // 2. Relatif terhadap direktori kerja (naik sampai 6 tingkat).
    if let Ok(cwd) = env::current_dir() {
        let mut dir = Some(cwd);
        for _ in 0..6 {
            match dir {
                Some(d) => {
                    let cand = d.join("jlpt").join("data").join("vocab-combined-index.csv");
                    if cand.is_file() {
                        return Some(cand);
                    }
                    dir = d.parent().map(|p| p.to_path_buf());
                }
                None => break,
            }
        }
    }
    None
}

fn load_vocab_index() -> VocabIndex {
    let empty = VocabIndex { flag: Vec::new(), veto: HashSet::new(), maks: 0 };
    let path = match find_vocab_csv() {
        Some(p) => p,
        None => {
            eprintln!("jlpt-check: peringatan: data/vocab-combined-index.csv tidak ditemukan — deteksi kata hanya memakai daftar kurasi.");
            return empty;
        }
    };
    let content = match fs::read_to_string(&path) {
        Ok(c) => c,
        Err(_) => {
            eprintln!("jlpt-check: peringatan: tidak bisa membaca {} — deteksi kata hanya memakai daftar kurasi.", path.display());
            return empty;
        }
    };
    let pola_literal = pattern_literal_set();
    let kurasi: HashSet<&str> = N3PLUS_WORDS.iter().map(|p| p.pat).collect();
    let mut lines = content.lines();
    let header = match lines.next() {
        Some(h) => parse_csv_line(h),
        None => return empty,
    };
    let col = |name: &str| -> Option<usize> { header.iter().position(|h| h == name) };
    let (c_expr, c_bluskyo, c_elzup, c_kaiwa, c_minna) = match (col("expression"), col("level_bluskyo"), col("level_elzup"), col("level_kaiwa"), col("minna_lesson")) {
        (Some(a), Some(b), Some(c), Some(d), Some(e)) => (a, b, c, d, e),
        _ => return empty,
    };
    let sources: [(&str, usize); 3] = [("bluskyo", c_bluskyo), ("elzup", c_elzup), ("kaiwa", c_kaiwa)];
    let mut per_kata: HashMap<String, HashMap<&'static str, HashSet<u8>>> = HashMap::new();
    let mut minna_kata: HashSet<String> = HashSet::new();
    for line in lines {
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }
        let row = parse_csv_line(line);
        let get = |i: usize| -> &str { row.get(i).map(|s| s.as_str()).unwrap_or("") };
        let expr = get(c_expr).trim().to_string();
        if expr.chars().count() < 2 {
            continue;
        }
        if kurasi.contains(expr.as_str()) || pola_literal.contains(expr.as_str()) {
            continue;
        }
        if !get(c_minna).trim().is_empty() {
            minna_kata.insert(expr);
            continue;
        }
        let levels = per_kata.entry(expr).or_insert_with(HashMap::new);
        for (src, ci) in sources.iter() {
            for lv in get(*ci).split(';') {
                let lv = lv.trim();
                if let Some(rank) = csv_level_rank(lv) {
                    levels.entry(src).or_insert_with(HashSet::new).insert(rank);
                }
            }
        }
    }
    let mut flag: Vec<(String, String, String)> = Vec::new();
    for (expr, levels) in per_kata.iter() {
        if minna_kata.contains(expr) {
            continue;
        }
        if levels.len() < 2 {
            continue;
        }
        if !levels.values().all(|lvset| lvset.iter().all(|&r| r >= 3)) {
            continue;
        }
        if CSV_WORD_SUBSTRING_DENYLIST.contains(&expr.as_str()) {
            continue;
        }
        if CSV_WORD_SUFFIX_DENYLIST.contains(&expr.as_str()) {
            continue;
        }
        let tersulit = *levels.values().flat_map(|s| s.iter()).max().unwrap();
        let mut per_sumber = String::new();
        for (src, _) in sources.iter() {
            if let Some(lvset) = levels.get(src) {
                let hardest = *lvset.iter().max().unwrap();
                if !per_sumber.is_empty() {
                    per_sumber.push_str(", ");
                }
                per_sumber.push_str(&format!("{} {}", src, csv_rank_label(hardest)));
            }
        }
        flag.push((expr.clone(), csv_rank_label(tersulit).to_string(), per_sumber));
    }
    flag.sort();
    let mut veto: HashSet<String> = HashSet::new();
    for (w, _, _) in flag.iter() {
        veto.insert(w.clone());
    }
    for w in kurasi.iter() {
        veto.insert(w.to_string());
    }
    for w in pola_literal.iter() {
        veto.insert(w.to_string());
    }
    for w in CSV_WORD_KNOWN.iter() {
        veto.insert(w.to_string());
    }
    let maks = veto.iter().map(|w| w.chars().count()).max().unwrap_or(0);
    VocabIndex { flag, veto, maks }
}

fn find_subslice(hay: &[char], needle: &[char], from: usize) -> Option<usize> {
    if needle.is_empty() || hay.len() < needle.len() || from > hay.len() - needle.len() {
        return None;
    }
    let mut i = from;
    while i + needle.len() <= hay.len() {
        if hay[i..i + needle.len()] == *needle {
            return Some(i);
        }
        i += 1;
    }
    None
}

fn csv_word_findings(text_flat: &[char], vocab: &VocabIndex) -> Vec<(usize, String)> {
    let mut out = Vec::new();
    if vocab.flag.is_empty() {
        return out;
    }
    let chars: HashSet<char> = text_flat.iter().copied().collect();
    for (word, label, per_sumber) in vocab.flag.iter() {
        let wchars: Vec<char> = word.chars().collect();
        if wchars.is_empty() || !chars.contains(&wchars[0]) {
            continue;
        }
        let mut n = 0;
        let mut start = 0;
        while let Some(i) = find_subslice(text_flat, &wchars, start) {
            start = i + 1;
            let end = i + wchars.len();
            // Penjaga tumpang-tindih: ada kata lain (flag/kurasi/pola/
            // kata yang sudah dikenal) yang bertumpang-tindih dengan
            // rentang kata ini — kata ini bukan kata yang berdiri
            // sendiri, lewati. Kata yang sama persis di rentang yang
            // tumpang-tindih tidak membatalkan dirinya sendiri.
            let mut vetoed = false;
            let j_lo = i.saturating_sub(vocab.maks.saturating_sub(1));
            'outer: for j in j_lo..end {
                let l_max = vocab.maks.min(text_flat.len() - j);
                for l in wchars.len()..=l_max {
                    if j + l > i && (j, l) != (i, wchars.len()) {
                        let cand: String = text_flat[j..j + l].iter().collect();
                        if cand != *word && vocab.veto.contains(&cand) {
                            vetoed = true;
                            break 'outer;
                        }
                    }
                }
            }
            if vetoed {
                continue;
            }
            // Batang kata kerja: kata berakhiran kana baris-i/e yang
            // langsung diikuti ま/た/て/な/る/、/。/！/？/」/』/）/…
            // adalah batang (renyoukei), bukan kata mandiri.
            // Pengecualian: kata yang diawali お (bentuk sopan nomina)
            // dan kata non-verba yang diketahui (ごめんなさい) bila
            // yang mengikutinya pemisah kalimat — kelanjutan infleksi
            // tetap menekan.
            let last = wchars[wchars.len() - 1];
            if CSV_WORD_STEM_END.contains(&last)
                && end < text_flat.len()
                && CSV_WORD_STEM_NEXT.contains(&text_flat[end])
            {
                let o_prefixed = i > 0 && text_flat[i - 1] == 'お';
                let exempt_sep = CSV_WORD_STEM_SEPARATOR_EXEMPT.contains(&word.as_str())
                    && CSV_WORD_STEM_SEPARATORS.contains(&text_flat[end]);
                if !o_prefixed && !exempt_sep {
                    continue;
                }
            }
            n += 1;
        }
        if n > 0 {
            out.push((n, format!("{}: {} [{}]", label, word, per_sumber)));
        }
    }
    out
}

// Baris furigana (artefak ekstraksi PDF): bacaan hiragana kata kanji,
// ditulis ber-spasi antar-morfem. Cermin _baris_furigana() di metrik.py.
fn is_furigana_line(line: &str) -> bool {
    let s = line.trim();
    if s.is_empty() || (!s.contains(' ') && !s.contains('\t')) {
        return false;
    }
    // Kanji / Latin / angka.
    if s.chars().any(|c| ('\u{4e00}'..='\u{9fff}').contains(&c) || c.is_ascii_alphanumeric()) {
        return false;
    }
    // Katakana (kecuali ー untuk vokal panjang).
    if s.chars().any(|c| c != '\u{30fc}' && ('\u{30a0}'..='\u{30ff}').contains(&c)) {
        return false;
    }
    // Tanda baca kalimat.
    if s.chars().any(|c| matches!(c, '。' | '！' | '？' | '、')) {
        return false;
    }
    // Harus mengandung hiragana.
    if !s.chars().any(|c| ('\u{3040}'..='\u{309f}').contains(&c)) {
        return false;
    }
    // Hanya hiragana + spasi + spasi ideografik + form feed + ー.
    if s.chars().any(|c| !(('\u{3040}'..='\u{309f}').contains(&c) || c.is_whitespace() || c == '\u{3000}' || c == '\x0c' || c == '\u{30fc}')) {
        return false;
    }
    true
}

// Buang baris furigana, lalu hapus semua spasi/baris baru.
// Cermin _ratakan_teks() di metrik.py. TANPA penanda batas (F-AF-3
// DITOLAK: penanda memperbaiki あら tapi merusak ごめんなさい dan
// 助け — jahitan あら tetap = 1).
fn ratakan_teks(text: &str) -> Vec<char> {
    let mut out = Vec::new();
    for line in text.split('\n') {
        if is_furigana_line(line) {
            continue;
        }
        out.extend(line.chars().filter(|c| !c.is_whitespace()));
    }
    out
}

fn collect_findings(text_flat: &[char], level: &str, vocab: &VocabIndex) -> Vec<(usize, String)> {
    let target = level_rank(level);
    let mut seen: Vec<&str> = Vec::new();
    let mut out: Vec<(usize, String)> = Vec::new();
    for list in [N4_PATTERNS, N3PLUS_PATTERNS, N2_PATTERNS, N1_PATTERNS, ARCHAIC_PATTERNS] {
        for pat in list.iter() {
            if seen.contains(&pat.pat) {
                continue;
            }
            seen.push(pat.pat);
            if note_rank(pat.note) > target {
                let pchars: Vec<char> = pat.pat.chars().collect();
                let n = count_pattern(text_flat, &pchars, pat.guard);
                if n > 0 {
                    out.push((n, pat.note.to_string()));
                }
            }
        }
    }
    for (n, note) in regex_findings(text_flat, level) {
        out.push((n, note.to_string()));
    }
    if level == "N5" || level == "N4" {
        for (n, note) in collect_from_lists(text_flat, &[N3PLUS_WORDS]) {
            out.push((n, note.to_string()));
        }
        out.extend(csv_word_findings(text_flat, vocab));
    }
    out
}

fn split_sentences(text: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut cur = String::new();
    for c in text.chars() {
        if c == '。' || c == '！' || c == '？' || c == '\n' {
            let t = cur.trim().to_string();
            if !t.is_empty() {
                out.push(t);
            }
            cur.clear();
        } else {
            cur.push(c);
        }
    }
    let t = cur.trim().to_string();
    if !t.is_empty() {
        out.push(t);
    }
    out
}

fn count_substr(text: &[char], pat: &str) -> usize {
    let pchars: Vec<char> = pat.chars().collect();
    count_pattern(text, &pchars, Guard::None)
}

// Hitung partikel akhir: partikel + satu karakter penutup (。！？ atau spasi).
// Sama seperti re.findall(partikel + r"[。！？\s]", text) di metrik.py.
fn count_final_particle(text: &[char], particle: &str) -> usize {
    let pchars: Vec<char> = particle.chars().collect();
    let plen = pchars.len();
    let mut n = 0;
    let mut i = 0;
    while i + plen < text.len() {
        if text[i..i + plen] == *pchars {
            let term = text[i + plen];
            if term == '。' || term == '！' || term == '？' || term.is_whitespace() {
                n += 1;
                i += plen + 1;
                continue;
            }
        }
        i += 1;
    }
    n
}

fn mean(xs: &[f64]) -> f64 {
    if xs.is_empty() {
        return 0.0;
    }
    xs.iter().sum::<f64>() / xs.len() as f64
}

fn sd(xs: &[f64]) -> f64 {
    if xs.len() < 2 {
        return 0.0;
    }
    let m = mean(xs);
    let var = xs.iter().map(|x| (x - m) * (x - m)).sum::<f64>() / xs.len() as f64;
    var.sqrt()
}

// Buang marka markdown (cermin re.sub di rhythm_sentences Python):
// blok kode ```...```, kode inline `...`, '#' di awal baris, karakter
// [*_>|]. Tanpa regex — pemindaian karakter tangan.
fn strip_markdown(text: &str) -> String {
    let chars: Vec<char> = text.chars().collect();
    let n = chars.len();
    let mut out = String::new();
    let mut i = 0;
    while i < n {
        // Blok kode ```...```
        if i + 2 < n && chars[i] == '`' && chars[i + 1] == '`' && chars[i + 2] == '`' {
            i += 3;
            while i + 2 < n && !(chars[i] == '`' && chars[i + 1] == '`' && chars[i + 2] == '`') {
                i += 1;
            }
            i = (i + 3).min(n);
            continue;
        }
        // Kode inline `...`
        if chars[i] == '`' {
            i += 1;
            while i < n && chars[i] != '`' {
                i += 1;
            }
            i = (i + 1).min(n);
            continue;
        }
        // '#' di awal baris: buang 1-6 '#' + spasi sesudahnya.
        if (i == 0 || chars[i - 1] == '\n') && chars[i] == '#' {
            let mut j = i;
            while j < n && chars[j] == '#' && j - i < 6 {
                j += 1;
            }
            while j < n && (chars[j] == ' ' || chars[j] == '\t') {
                j += 1;
            }
            i = j;
            continue;
        }
        // Marka [*_>|] dibuang.
        if matches!(chars[i], '*' | '_' | '>' | '|') {
            i += 1;
            continue;
        }
        out.push(chars[i]);
        i += 1;
    }
    out
}

// Kalimat untuk metrik ritme — CERMIN dari rhythm_sentences() di
// jlpt/scripts/metrik.py dan humanizer-jepang/scripts/metrik.py
// (algoritme yourbright). TIDAK pecah di baris baru.
fn rhythm_sentences(text: &str) -> Vec<String> {
    let clean = strip_markdown(text);
    let mut out = Vec::new();
    let mut cur = String::new();
    for c in clean.chars() {
        if c == '。' || c == '！' || c == '？' {
            cur.push(c);
            let t = cur.trim().to_string();
            if t.chars().count() >= 2 {
                out.push(t);
            }
            cur.clear();
        } else {
            cur.push(c);
        }
    }
    let t = cur.trim().to_string();
    if t.chars().count() >= 2 {
        out.push(t);
    }
    out
}

// 4 metrik yourbright — CERMIN dari rhythm_metrics() Python (kedua
// metrik.py). Hanya diagnostik, TIDAK PERNAH jadi temuan di CLI ini
// (temuan CV hanya ada di humanizer metrik.py). Di bawah 3 kalimat CV
// dilaporkan 0,00. Kembalikan (n_kalimat, cv, period_per_1k,
// comma_per_sent, hiragana_ratio).
fn rhythm_metrics(text: &str) -> (usize, f64, f64, f64, f64) {
    let ss = rhythm_sentences(text);
    let n = ss.len();
    let lengths: Vec<f64> = ss.iter().map(|s| s.chars().count() as f64).collect();
    let mean_len = mean(&lengths);
    let cv = if n >= 3 && mean_len > 0.0 {
        sd(&lengths) / mean_len
    } else {
        0.0
    };
    let nonspace = text.chars().filter(|c| !c.is_whitespace()).count().max(1) as f64;
    let period = text.chars().filter(|&c| c == '。').count() as f64 / nonspace * 1000.0;
    let comma = if n > 0 {
        text.chars().filter(|&c| c == '、').count() as f64 / n as f64
    } else {
        0.0
    };
    let chars: Vec<char> = text.chars().filter(|c| !c.is_whitespace()).collect();
    let hira = if chars.is_empty() {
        0.0
    } else {
        chars.iter().filter(|&&c| is_hiragana(c)).count() as f64 / chars.len() as f64
    };
    (n, cv, period, comma, hira)
}

fn print_usage() {
    eprintln!("jlpt-check v{} — pengukur gaya teks Jepang (port Rust dari metrik.py).", VERSION);
    eprintln!("Pakai: jlpt-check [--level N5|N4|N3|N2|N1] <berkas.txt | ->");
    eprintln!("  --level default: N4. '-' membaca dari stdin.");
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    let mut level = "N4".to_string();
    let mut path: Option<String> = None;
    let mut i = 0;
    while i < args.len() {
        let a = &args[i];
        if a == "--level" {
            if i + 1 >= args.len() {
                eprintln!("error: --level butuh nilai");
                print_usage();
                exit(2);
            }
            level = args[i + 1].clone();
            i += 2;
        } else if let Some(v) = a.strip_prefix("--level=") {
            level = v.to_string();
            i += 1;
        } else if a == "--help" || a == "-h" {
            print_usage();
            return;
        } else if a == "--version" {
            println!("jlpt-check {}", VERSION);
            return;
        } else if a.starts_with('-') && a != "-" {
            eprintln!("error: opsi tidak dikenal: {}", a);
            print_usage();
            exit(2);
        } else if path.is_none() {
            path = Some(a.clone());
            i += 1;
        } else {
            eprintln!("error: argumen berlebih: {}", a);
            print_usage();
            exit(2);
        }
    }
    if !matches!(level.as_str(), "N5" | "N4" | "N3" | "N2" | "N1") {
        eprintln!("error: --level harus N5/N4/N3/N2/N1, bukan {:?}", level);
        exit(2);
    }
    let path = match path {
        Some(p) => p,
        None => {
            eprintln!("error: berkas teks wajib diisi (atau - untuk stdin)");
            print_usage();
            exit(2);
        }
    };

    let text = if path == "-" {
        let mut buf = String::new();
        if io::stdin().read_to_string(&mut buf).is_err() {
            eprintln!("error: gagal membaca stdin");
            exit(1);
        }
        buf
    } else {
        match fs::read_to_string(&path) {
            Ok(t) => t,
            Err(e) => {
                eprintln!("error: tidak bisa membaca {}: {}", path, e);
                exit(1);
            }
        }
    };
    // Samakan dengan open() Python (universal newlines): \r\n dan \r
    // menjadi \n, supaya total karakter sama dengan metrik.py.
    let text = text.replace("\r\n", "\n").replace('\r', "\n");

    let chars: Vec<char> = text.chars().collect();
    let total_chars = chars.len();
    let kanji = chars.iter().filter(|&&c| is_kanji(c)).count();
    let hiragana = chars.iter().filter(|&&c| is_hiragana(c)).count();
    let katakana = chars.iter().filter(|&&c| is_katakana(c)).count();
    let kana_kanji = kanji + hiragana + katakana;
    let kanji_ratio = if kana_kanji > 0 {
        kanji as f64 / kana_kanji as f64 * 100.0
    } else {
        0.0
    };

    let sentences = split_sentences(&text);
    let lengths: Vec<f64> = sentences.iter().map(|s| s.chars().count() as f64).collect();
    let n_long = lengths.iter().filter(|&&l| l > 60.0).count();
    let n_short = lengths.iter().filter(|&&l| l < 15.0).count();
    let long_pct = if !sentences.is_empty() {
        n_long as f64 / sentences.len() as f64 * 100.0
    } else {
        0.0
    };
    let short_pct = if !sentences.is_empty() {
        n_short as f64 / sentences.len() as f64 * 100.0
    } else {
        0.0
    };

    let watashi = count_substr(&chars, "私は");
    let watashi_per_1000 = if total_chars > 0 {
        watashi as f64 / total_chars as f64 * 1000.0
    } else {
        0.0
    };

    let paragraphs: Vec<&str> = text.split('\n').filter(|p| !p.trim().is_empty()).collect();
    let n_para = if paragraphs.is_empty() { 1 } else { paragraphs.len() };
    let conn_total: usize = FORMAL_CONNECTORS.iter().map(|c| count_substr(&chars, c)).sum();
    let conn_per_para = conn_total as f64 / n_para as f64;

    let final_counts: Vec<usize> = FINAL_PARTICLES.iter().map(|p| count_final_particle(&chars, p)).collect();
    let final_total: usize = final_counts.iter().sum();

    // Deteksi pola memakai teks tanpa spasi/baris baru (sama seperti metrik.py):
    // _ratakan_teks juga membuang baris furigana (F-A-4).
    let vocab = load_vocab_index();
    let text_flat: Vec<char> = ratakan_teks(&text);
    let findings = collect_findings(&text_flat, &level, &vocab);
    let total_findings: usize = findings.iter().map(|(n, _)| n).sum();

    let (kanji_target, vocab_target) = level_info(&level);
    println!(
        "=== jlpt-check (Rust, port of metrik.py v2.0.1) — target: {} (kanji {}, kosakata {}) ===",
        level, kanji_target, vocab_target
    );
    println!("karakter total: {}", total_chars);
    println!("kalimat: {}", sentences.len());
    println!("panjang kalimat rata-rata: {:.1} karakter", mean(&lengths));
    println!("panjang kalimat simpangan baku: {:.1}", sd(&lengths));
    println!("kalimat panjang (>60 karakter): {} ({:.1}%)", n_long, long_pct);
    println!("kalimat pendek (<15 karakter): {} ({:.1}%)", n_short, short_pct);
    println!("rasio kanji: {:.1}% (kanji {} / kana+kanji {})", kanji_ratio, kanji, kana_kanji);
    println!("私は: {} ({:.2} per 1000 karakter)", watashi, watashi_per_1000);
    println!("penghubung formal: {} ({:.2} per paragraf)", conn_total, conn_per_para);
    println!(
        "partikel akhir kalimat (ね/よ/かな/さ/な): {} {{'ね': {}, 'よ': {}, 'かな': {}, 'さ': {}, 'な': {}}}",
        final_total, final_counts[0], final_counts[1], final_counts[2], final_counts[3], final_counts[4]
    );
    println!();
    let (rm_n, rm_cv, rm_period, rm_comma, rm_hira) = rhythm_metrics(&text);
    println!("--- metrik ritme (yourbright: 1.105 manusia vs 1.105 Claude) ---");
    println!("kalimat (untuk CV): {}", rm_n);
    println!("sent_len_cv: {:.2} (manusia 0,81 / AI 0,55; bagus >= 0,70)", rm_cv);
    println!("period_per_1k: {:.1} (manusia 12,0 / AI 19,5; bagus <= 14)", rm_period);
    println!("comma_per_sent: {:.2} (manusia 0,0 / AI 1,0; bagus = campuran, termasuk kalimat tanpa koma)", rm_comma);
    println!("hiragana_ratio: {:.2} (manusia 0,30 / AI 0,48; bagus <= 0,42)", rm_hira);
    println!();
    println!("{}", findings_header(&level));
    if findings.is_empty() {
        println!("  (tidak ada)");
    } else {
        for (n, note) in &findings {
            println!("  {}x {}", n, note);
        }
    }
    println!("total temuan di atas {}: {}", level, total_findings);
    println!();
    println!("Catatan: semua angka di atas adalah diagnostik tanpa ambang lolos/gagal.");
    println!("Keputusan akhir ada di tangan pembaca (lihat SKILL.md Langkah 5-6).");
}

#[cfg(test)]
mod tests {
    use super::*;

    // Angka daftar flag dikunci dengan metrik.py (v203_regression.py).
    #[test]
    fn csv_flag_count_locked() {
        let vocab = load_vocab_index();
        assert_eq!(vocab.flag.len(), 5638, "daftar flag CSV harus 5.638 kata");
        assert_eq!(vocab.veto.len(), 5804, "himpunan veto harus 5.804 ekspresi");
        assert_eq!(vocab.maks, 10, "panjang veto terpanjang harus 10 karakter");
        assert!(vocab.flag.iter().any(|(w, _, _)| w == "ごめんなさい"));
        assert!(vocab.flag.iter().any(|(w, _, _)| w == "悔しい"));
    }

    #[test]
    fn furigana_lines_filtered() {
        assert!(is_furigana_line("おうさま こくみん む あらわ ほうこく う"));
        assert!(!is_furigana_line("王様：「国民から現れた」と報告を受けた。"));
        assert!(!is_furigana_line("わたしはがくせいです。"));
        assert!(!is_furigana_line("わたし は がくせい です。"));
    }
}
