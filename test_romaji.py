"""Offline Japanese input checks. Run with python3 -m unittest test_romaji."""

import unittest

import ime
import languages


def japanese():
    comp = ime.Composer("ja")
    comp.romaji = languages.Romaji()
    return comp


class RomajiTests(unittest.TestCase):
    def test_combinations_in_the_word_bar_and_on_commit(self):
        # Spaces separate spellings for readability. No separator is typed.
        cases = {
            "zya zyi zyu zye zyo": "じゃじぃじゅじぇじょ",
            "dya dyi dyu dye dyo": "ぢゃぢぃぢゅぢぇぢょ",
            "cya cyi cyu cye cyo": "ちゃちぃちゅちぇちょ",
            "kyi kye syi sye tyi tye nyi nye": "きぃきぇしぃしぇちぃちぇにぃにぇ",
            "hyi hye myi mye ryi rye gyi gye": "ひぃひぇみぃみぇりぃりぇぎぃぎぇ",
            "jyi jye byi bye pyi pye": "じぃじぇびぃびぇぴぃぴぇ",
            "tsa tsi tsu tse tso": "つぁつぃつつぇつぉ",
            "tha thi thu the tho": "てゃてぃてゅてぇてょ",
            "dha dhi dhu dhe dho": "でゃでぃでゅでぇでょ",
            "fya fyi fyu fye fyo": "ふゃふぃふゅふぇふょ",
            "vya vyi vyu vye vyo": "ゔゃゔぃゔゅゔぇゔょ",
            "wa wi we wo wha whi whe who": "わうぃうぇをうぁうぃうぇうぉ",
            "kwa kwi kwe kwo gwa gwi gwe gwo": "くぁくぃくぇくぉぐぁぐぃぐぇぐぉ",
            "swa swi swe swo twa twi twe two": "すぁすぃすぇすぉとぁとぃとぇとぉ",
            "dwa dwi dwe dwo hwa hwi hwe hwo": "どぁどぃどぇどぉふぁふぃふぇふぉ",
            "xyi xye lya lyi lyu lye lyo": "ぃぇゃぃゅぇょ",
            "xwa lwa xka lka xke lke ltsu ltu": "ゎゎヵヵヶヶっっ",
            "kya sha sya cha tya jya jyo zyo": "きゃしゃしゃちゃちゃじゃじょじょ",
            "zzyo nzyo nnyu n'yo tcha": "っじょんじょんにゅんよっちゃ",
        }
        for spellings, expected in cases.items():
            with self.subTest(spellings=spellings):
                comp = japanese()
                for key in spellings.replace(" ", ""):
                    self.assertTrue(comp.add(key))
                self.assertEqual(comp.text(), expected)
                self.assertEqual(comp.raw(), expected)
                self.assertTrue(comp.empty())

    def test_pending_prefix_can_be_edited(self):
        comp = japanese()
        comp.add("z")
        self.assertEqual(comp.text(), "z")
        comp.add("y")
        self.assertEqual(comp.text(), "zy")
        self.assertEqual(comp.buf(), "zy")
        self.assertTrue(comp.back())
        self.assertEqual(comp.text(), "z")
        for key in "yon":
            comp.add(key)
        self.assertEqual(comp.text(), "じょn")
        self.assertEqual(comp.raw(), "じょん")

    def test_unfinished_spelling_survives_commit_or_punctuation(self):
        for pending, expected in (("zy", "zy"), ("lts", "lts"), ("ky", "ky"), ("n", "ん"), ("nn", "ん")):
            for punctuation in ("", "。"):
                with self.subTest(pending=pending, punctuation=punctuation):
                    comp = japanese()
                    for key in "ka" + pending:
                        comp.add(key)
                    self.assertEqual(comp.text(), "か" + pending)
                    if punctuation:
                        comp.add(punctuation)
                    self.assertEqual(comp.raw(), "か" + expected + punctuation)
                    self.assertEqual(comp.raw(), "")

    def test_direct_typing_replaces_the_whole_spelling(self):
        for spelling, kana in languages._KANA.items():
            with self.subTest(spelling=spelling):
                romaji = languages.Romaji()
                for key in spelling[:-1]:
                    self.assertIsNone(romaji.feed(key))
                self.assertEqual(romaji.feed(spelling[-1]), (len(spelling), kana))
                self.assertIsNone(romaji.flush())
