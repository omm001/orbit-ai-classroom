"""Turn Hindi lesson text into readable Roman Hindi with English subject terms.

This is a deterministic, offline postprocessor. It expects Hindi input and
leaves already-written Latin words, quantities, and mathematical notation alone.
"""
import re
import unicodedata


# Prefer a complete term to a word-by-word substitution (e.g. "water vapor").
# Keeping Hindi postpositions outside these spans preserves the sentence order.
_TERMS = {
    "प्रकाश संश्लेषण": "photosynthesis", "प्रकाशसंश्लेषण": "photosynthesis",
    "प्रकाश संश्‍लेषण": "photosynthesis", "प्रकाश संश्लेषण की प्रक्रिया": "photosynthesis ki process",
    "कार्बन डाइऑक्साइड": "carbon dioxide", "कार्बन डाईऑक्साइड": "carbon dioxide",
    "कार्बन डाइऑक्साइड गैस": "carbon dioxide gas", "कार्बन डाइआक्साइड": "carbon dioxide",
    "सूर्य के प्रकाश": "sunlight", "सूरज की रोशनी": "sunlight", "सूर्य का प्रकाश": "sunlight",
    "सूरज की किरणें": "sun rays", "ऑक्सीजन": "oxygen", "आक्सीजन": "oxygen",
    "हाइड्रोजन": "hydrogen", "नाइट्रोजन": "nitrogen", "कार्बन": "carbon",
    "ऑक्सीजन जारी": "oxygen release", "ऑक्सीजन छोड़ते": "oxygen chhodte",
    "पौधे": "plants", "पौधों": "plants", "पौधा": "plant", "वनस्पति": "vegetation",
    "पत्तियों": "leaves", "पत्तियाँ": "leaves", "पत्तियां": "leaves", "पत्ती": "leaf",
    "बीज": "seed", "क्लोरोफिल": "chlorophyll", "हरितलवक": "chloroplast",
    "ग्लूकोज": "glucose", "ग्लूकोज़": "glucose", "प्रोटीन": "protein", "एंजाइम": "enzyme",
    "भोजन": "food", "भोजन बनाने": "food banane", "भोजन का निर्माण": "food banaane ka kaam",
    "से भोजन करने": "se food banane", "भोजन करने": "khaana khaane",
    "भोजन बनाते": "food banaate", "अपना भोजन": "apna food",
    "कोशिका झिल्ली": "cell membrane", "कोशिका की झिल्ली": "cell membrane",
    "कोशिका भित्ति": "cell wall", "सेल झिल्ली": "cell membrane", "झिल्ली": "membrane",
    "कोशिका": "cell", "कोशिकाओं": "cells", "कोशिकाएं": "cells", "कोशिकाएँ": "cells",
    "सेल": "cell", "मांसपेशियों": "muscles", "मांसपेशी": "muscle",
    "लिपिड बायलेयर": "lipid bilayer", "लिपिड": "lipid", "ट्रांसपोर्टर": "transporter",
    "परिवहन प्रोटीन": "transport protein", "सरल प्रसार": "simple diffusion",
    "विसरण": "diffusion", "ध्रुवीय": "polar", "नाभिक": "nucleus", "केंद्रक": "nucleus",
    "डीएनए": "DNA", "आरएनए": "RNA", "माइटोकॉन्ड्रिया": "mitochondria",
    "अणु": "molecule", "अणुओं": "molecules", "परमाणु": "atom", "परमाणुओं": "atoms",
    "कण": "particle", "कणों": "particles", "तत्व": "element", "तत्त्व": "element",
    "पदार्थ": "matter", "रासायनिक प्रतिक्रिया": "chemical reaction",
    "रासायनिक अभिक्रिया": "chemical reaction", "रसायन विज्ञान": "chemistry",
    "भौतिक विज्ञान": "physics", "भौतिकी": "physics", "जीव विज्ञान": "biology",
    "जल चक्र": "water cycle", "जल वाष्प": "water vapor", "जलवाष्प": "water vapor",
    "वाष्पीकरण": "evaporation", "वाष्पन": "evaporation", "वाष्पित": "evaporate",
    "वाष्प": "vapor", "संघनन": "condensation", "संघननन": "condensation",
    "वर्षा": "rainfall", "वाष्पोत्सर्जन": "transpiration", "अपवाह": "runoff",
    "पानी": "paani", "जल": "paani", "बर्फ": "ice", "ठोस": "solid", "तरल": "liquid",
    "द्रव": "liquid", "गैस": "gas", "भाप": "steam", "बूंदों": "droplets",
    "बूंदें": "droplets", "बूँदें": "droplets", "बूंद": "drop", "बादलों": "clouds",
    "बादल": "clouds", "वायुमंडल": "atmosphere", "वातावरण": "environment",
    "तापमान": "temperature", "ऊष्मा": "heat", "ऊर्जा": "energy",
    "गतिज ऊर्जा": "kinetic energy", "स्थितिज ऊर्जा": "potential energy",
    "सौर ऊर्जा": "solar energy", "विद्युत ऊर्जा": "electrical energy",
    "गुरुत्वाकर्षण की शक्ति": "gravity ki force", "गुरुत्वाकर्षण बल": "gravitational force",
    "गुरुत्वाकर्षण": "gravity", "गुरुत्व": "gravity", "द्रव्यमान": "mass", "भार": "weight",
    "बल": "force", "त्वरण": "acceleration", "वेग": "velocity", "गति": "speed",
    "चाल": "speed", "दिशा": "direction", "दूरी": "distance", "समय": "time",
    "वस्तु": "object", "वस्तुएं": "objects", "वस्तुएँ": "objects", "वस्तुओं": "objects",
    "ऑब्जेक्ट्स": "objects", "चलती वस्तु": "moving object", "दबाव": "pressure",
    "आवृत्ति": "frequency", "आयाम": "amplitude", "तरंगदैर्ध्य": "wavelength",
    "तरंग दैर्ध्य": "wavelength", "तरंग": "wave", "तरंगों": "waves", "तरंगें": "waves",
    "ध्वनि": "sound", "प्रकाश": "light", "प्रकाश की गति": "speed of light",
    "सीधी रेखाओं": "straight lines", "सीधे लाइनों": "straight lines", "कंपन": "vibration",
    "विद्युत धारा": "electric current", "प्रतिरोध": "resistance", "विद्युत": "electricity",
    "सौर मंडल": "solar system", "सौरमंडल": "solar system", "परिक्रमा": "orbit",
    "घूर्णन": "rotation", "ग्रह": "planet", "ग्रहों": "planets", "पृथ्वी": "Earth",
    "सूर्य": "Suraj", "सूरज": "Suraj", "चंद्रमा": "Moon", "मंगल ग्रह": "Mars",
    "गणित": "maths", "त्रिभुज": "triangle", "वृत्त": "circle", "वर्गमूल": "square root",
    "त्रिज्या": "radius", "व्यास": "diameter", "कोण": "angle", "क्षेत्रफल": "area",
    "परिधि": "circumference", "समीकरण": "equation", "सूत्र": "formula", "संख्या": "number",
    "गुणा": "multiply", "जोड़ें": "add karo", "चर": "variable", "अनुपात": "ratio",
    "उदाहरण के लिए": "example ke liye", "उदाहरण": "example", "परिभाषा": "definition",
    "नियम": "rule", "विज्ञान": "science", "सिद्धांत": "principle", "अवधारणा": "concept",
    "प्रक्रिया": "process", "प्रयोग": "experiment", "परिणाम": "result",
    "प्रश्न": "question", "उत्तर": "answer", "सवाल": "sawaal", "जवाब": "jawaab",
    "अध्याय": "chapter", "पाठ": "lesson", "विषय": "topic", "विकल्प": "option",
    "सही उत्तर": "sahi answer", "स्पष्टीकरण": "explanation", "परिवर्तन": "change",
    "परिवर्तित": "convert", "आकर्षित": "attract", "अवशोषित": "absorb",
    "अवशोषण": "absorption", "यात्रा": "travel", "उपयोग": "use", "इस्तेमाल": "use",
    "निर्भर": "depend", "मदद": "madad", "आवश्यकता": "zaroorat", "जरूरत": "zaroorat",
    "ज़रूरत": "zaroorat", "आवश्यक": "zaroori", "महत्वपूर्ण": "important",
    "प्रवेश करने": "enter karne", "के माध्यम से": "ke through", "के दौरान": "ke dauraan",
    "ग्लूकोज सेल में प्रवेश करने": "glucose ko cell mein enter karne",
    "ग्लूकोज़ सेल में प्रवेश करने": "glucose ko cell mein enter karne",
    "में पानी में परिवर्तन होता है": "mein paani badalta hai",
    "सीधे लाइनों में यात्रा करता है": "straight lines mein travel karti hai",
    "तरल बूंद हो जाता है": "liquid droplets mein badal jaata hai",
    "एक दूसरे": "ek doosre", "के लिए": "ke liye", "की ओर": "ki taraf",
    "इसलिए": "isliye", "क्योंकि": "kyunki", "क्यों": "kyun", "कैसे": "kaise",
    "क्या": "kya", "कौन": "kaun", "कौनसा": "kaunsa", "कहाँ": "kahaan",
    "और": "aur", "अथवा": "ya", "या": "ya", "लेकिन": "lekin", "यदि": "agar",
    "अगर": "agar", "तब": "tab", "जब": "jab", "जैसे": "jaise", "उदाहरणार्थ": "jaise",
    "कर": "kar", "करें": "karein", "करे": "kare", "करने": "karne", "करना": "karna",
    "किया": "kiya", "किए": "kiye", "करते": "karte", "करता": "karta", "करती": "karti",
    "हो": "ho", "है": "hai", "हैं": "hain", "हूँ": "hoon", "होता": "hota",
    "होती": "hoti", "होते": "hote", "होने": "hone", "हुआ": "hua", "हुई": "hui",
    "था": "tha", "थे": "the", "थी": "thi", "होगा": "hoga", "होगी": "hogi",
    "जाता": "jaata", "जाती": "jaati", "जाते": "jaate", "जाना": "jaana", "जाए": "jaaye",
    "हमें": "humein", "हम": "hum", "मैं": "main", "आप": "aap", "वे": "woh",
    "यह": "yeh", "ये": "ye", "वह": "woh", "जो": "jo", "उस": "us", "इस": "is",
    "इसके": "iske", "इसमें": "ismein", "इन": "in", "का": "ka", "की": "ki",
    "के": "ke", "को": "ko", "में": "mein", "से": "se", "तक": "tak", "पर": "par",
    "तो": "toh", "भी": "bhi", "ही": "hi", "नहीं": "nahi", "बिना": "bina",
    "अपने": "apne", "लिए": "liye", "बहुत": "bahut", "अधिक": "zyada", "एक": "ek",
    "दो": "do", "तीन": "teen", "पहले": "pehle", "बाद": "baad", "दूसरी": "doosri",
    "बड़ा": "bada", "छोटा": "chhota", "छोटे": "chhote", "बाहर": "baahar",
    "अंदर": "andar", "गर्म": "garam", "ठंडा": "thanda", "ठंडी": "thandi",
    "देखिए": "dekhiye", "समझें": "samjhein", "ध्यान दें": "dhyaan dein",
    "ठीक": "theek", "कि": "ki", "इसे": "ise", "अलग": "alag", "साथ": "saath",
}

# Match whole words, trying longer phrases first. Do not span a newline.
_WORD = r"[\u0900-\u0963\u0971-\u097f][\u0900-\u0963\u0971-\u097f\u200c\u200d]*"
_TERMS = {unicodedata.normalize("NFC", k): v for k, v in _TERMS.items()}
_PHRASES = [re.escape(k).replace(r"\ ", r"[ \t]+")
            for k in sorted(_TERMS, key=len, reverse=True) if " " in k]
_TOKEN = re.compile("(?:" + "|".join(_PHRASES) + r")(?![\u0900-\u0963\u0971-\u097f])|" + _WORD)

_CONSONANTS = dict(zip("कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
    "k kh g gh ng ch chh j jh ny t th d dh n t th d dh n p ph b bh m y r l v sh sh s h l".split()))
_NUKTA = {"क":"q", "ख":"kh", "ग":"gh", "ज":"z", "ड":"d", "ढ":"dh", "फ":"f", "य":"y"}
_VOWELS = dict(zip("अआइईउऊऋएऐओऔऑऍ", "a aa i ee u oo ri e ai o au o e".split()))
_MATRAS = dict(zip("ािीुूृेैोौॉॅ", "aa i ee u oo ri e ai o au o e".split()))


def _roman(word: str) -> str:
    # Each unit stores its onset, vowel and whether the vowel was implicit.
    units = []
    for ch in word:
        if ch in _CONSONANTS:
            units.append([_CONSONANTS[ch], "a", True, ch])
        elif ch in _VOWELS:
            units.append(["", _VOWELS[ch], False, ch])
        elif ch == "़" and units:
            units[-1][0] = _NUKTA.get(units[-1][3], units[-1][0])
        elif ch in _MATRAS and units:
            units[-1][1:3] = [_MATRAS[ch], False]
        elif ch == "्" and units:
            units[-1][1:3] = ["", False]
        elif ch in "ंँः" and units:
            units[-1][1] += "h" if ch == "ः" else "n"
            units[-1][2] = False
        elif ch == "ॐ":
            units.append(["", "om", False, ch])
    if not units:
        return ""
    last = units[-1]
    if last[2] and any(u[1] for u in units[:-1]):
        last[1] = "a" if last[0] == "y" and not units[-2][1] else ""
    elif last[1] in ("aa", "ee", "oo"):
        last[1] = {"aa":"a", "ee":"i", "oo":"u"}[last[1]]
    # Right-to-left schwa deletion between two pronounced syllables.
    for i in range(len(units) - 2, 0, -1):
        if units[i][2] and units[i-1][1] and units[i+1][0] and units[i+1][1]:
            units[i][1] = ""
    return "".join(u[0] + u[1] for u in units)


def to_hinglish(text: str) -> str:
    """Render a Hindi sentence or lesson in Roman-script Hinglish."""
    def replace(match):
        token = unicodedata.normalize("NFC", " ".join(match.group().split()))
        word = _TERMS.get(token) or _roman(token)
        before = text[:match.start()].rstrip(' \t"“(‘')
        if not before or before[-1] in ".?!।॥\n":
            word = word[:1].upper() + word[1:]
        return word

    return _TOKEN.sub(replace, text).translate(str.maketrans("।॥०१२३४५६७८९", "..0123456789"))
