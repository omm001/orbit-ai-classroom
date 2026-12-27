"""Private, local English/Hindi translation for lessons and tutor turns."""
from functools import lru_cache
from pathlib import Path
import re

from hinglish import to_hinglish

ROOT = Path(__file__).resolve().parent / "models"
MAIN = ("English", "Hindi", "Hinglish")
DEVANAGARI = re.compile(r"[\u0900-\u097f]")
OTHER = ("Spanish", "French", "German", "Portuguese", "Chinese", "Arabic", "Japanese",
         "Korean", "Bengali", "Tamil", "Telugu", "Marathi", "Urdu", "Italian", "Indonesian",
         "Punjabi", "Gujarati", "Kannada", "Malayalam", "Odia", "Assamese", "Nepali")


def preference(data):
    value = data.get("language")
    return value if value in MAIN + OTHER else "auto"


@lru_cache(maxsize=2)
def _pack(pair):
    directory = ROOT / pair
    try:
        import ctranslate2
        import sentencepiece
    except ImportError as exc:
        raise ValueError("Install the language dependencies in requirements.txt first.") from exc
    if not (directory / "model/model.bin").is_file():
        raise ValueError("Install the Hindi language packs with python get_model.py first.")
    sp = sentencepiece.SentencePieceProcessor(model_file=str(directory / "sentencepiece.model"))
    translator = ctranslate2.Translator(str(directory / "model"), device="cpu", compute_type="int8",
                                        inter_threads=1, intra_threads=2)
    return sp, translator


def translate(lines, target):
    """Translate whole sentences in batches. Cache the models only, never student data."""
    if target not in MAIN:
        return lines
    pair = "hi_en" if target == "English" else "en_hi"
    fragments, jobs, addresses = [], [], []
    for idx, line in enumerate(lines):
        segments = re.split(r"(\n+|(?<=[.?!।]) +)", line)
        fragments.append(segments)
        for j, part in enumerate(segments):
            if not part.strip():
                continue
            devanagari = bool(DEVANAGARI.search(part))
            if pair == "hi_en" and not devanagari:
                continue
            if pair == "en_hi" and (devanagari or not re.search("[a-zA-Z]", part)):
                continue
            if len(part) <= 16 and re.fullmatch(r"[A-Z0-9_\-+.=/ °]+", part):
                continue
            sp, translator = _pack(pair)
            tokens = sp.encode(part, out_type=str)
            if not tokens:
                continue
            segments[j] = []
            for k in range(0, len(tokens), 160):
                jobs.append(tokens[k:k+160])
                addresses.append((idx, j))
    if jobs:
        batch = translator.translate_batch(jobs, beam_size=3, max_batch_size=12,
                                            max_decoding_length=320, repetition_penalty=1.05)
        for source, result, (i, j) in zip(jobs, batch, addresses):
            word = sp.decode(result.hypotheses[0]).strip()
            if not word:
                raise ValueError("A translation was empty. Try a shorter passage.")
            if pair == "en_hi":
                original = sp.decode(source).casefold()
                # Disambiguate production from eating in photosynthesis lessons.
                if re.search(r"\b(?:make|making|produce|producing) (?:their |its |own )*food\b", original):
                    word = word.replace("भोजन करने", "भोजन बनाने")
                if "condensation" in original:
                    word = word.replace("संघननन", "संघनन")
                if "oxygen" in original and "release" in original:
                    word = word.replace("ऑक्सीजन जारी करते", "ऑक्सीजन छोड़ते")
                if "gravity" in original:
                    word = word.replace("गुरुत्वाकर्षण की शक्ति", "गुरुत्वाकर्षण बल")
            fragments[i][j].append(word)
    out = ["".join(" ".join(v) if isinstance(v, list) else v for v in row) for row in fragments]
    if target == "Hinglish":
        return [to_hinglish(x) for x in out]
    return out


def english_prompt(data, keys):
    """Use the strongest working language for reasoning, preserving original evidence."""
    cleaned = dict(data)
    names = [k for k in keys if isinstance(data.get(k), str) and DEVANAGARI.search(data[k])]
    if names:
        cleaned.update(zip(names, translate([data[k][:5500] for k in names], "English")))
    cleaned["language"] = "English"
    return cleaned


def translated_slide(data):
    """Keep field ordering stable so a language switch can never change a quiz score."""
    lang = preference(data)
    fields = data.get("fields")
    if (lang not in MAIN or not isinstance(fields, list) or not 1 <= len(fields) <= 20
            or not all(isinstance(x, str) for x in fields) or sum(map(len, fields)) > 6000):
        raise ValueError("Choose a supported language and a shorter passage.")
    result = translate(fields, lang)
    return {"fields": result}
