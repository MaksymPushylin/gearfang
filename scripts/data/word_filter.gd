## Rude-word filter for text players write: guild names, notices, chat.
## A word is compared after folding: lower case, ё -> е, Latin look-alikes and
## digits -> Cyrillic, repeated letters once, marks inside a word dropped
## ("х.у.й", "Xyй", "сууука"). Roots from ROOTS_START must open the word after
## an optional prefix ("на", "по", "за"...), so "страхуй", "небо" and "хлебать"
## pass; ROOTS_ANY may sit anywhere in a word; WORDS must be the whole word.
## Pure data and functions; the server applies it, the client only shows.
extends RefCounted

const ROOTS_START := ["хуй", "хуе", "хуя", "хуи", "хул", "еб", "бля", "сук", "суч", "муда", "муди", "мудо", "дроч",
	"шлюх", "херн"]
const ROOTS_ANY := ["пизд", "бляд", "блят", "залуп", "пидор", "пидар", "пидр", "гандон", "долбоеб", "еблан",
	"курв", "fuck", "shit", "cunt", "bitch", "nigger", "nigga", "whore", "asshole", "motherf"]
const WORDS := ["хер", "нахер", "похер", "манда", "манду", "манды", "dick", "cock", "fag", "faggot", "slut"]
## Prefixes a ROOTS_START root may follow (longest first). No bare "с" or
## "не": "себе", "небо".
const PREFIXES := ["пере", "недо", "разъ", "подъ", "отъ", "объ", "въ", "съ", "изъ", "раз", "рас", "под", "при", "про",
	"на", "по", "за", "от", "вы", "до", "из", "об", "о", "у"]
## Innocent words (and their stems) that a root would catch.
const ALLOW := ["хула", "хулиган", "хулить", "сукно", "суккуб", "сукровиц", "сучок", "сучья", "сучки", "сучку",
	"сучков", "сучковат", "бляха", "бляшк", "бляхи", "ебонит", "shiitak",
]
## Latin letters and digits that look like Cyrillic ones.
const LOOK := {"a": "а", "b": "в", "c": "с", "e": "е", "h": "н", "k": "к", "m": "м", "o": "о", "p": "р",
	"t": "т", "x": "х", "y": "у", "u": "у", "i": "и", "1": "и", "0": "о", "3": "з", "@": "а", "6": "б", "4": "ч"}


## The word as compared: lower case, no marks, repeats once; `look`: Latin
## look-alikes turned into Cyrillic.
static func fold(word: String, look: bool) -> String:
	var out := ""
	for ch in word.to_lower():
		var c := ch
		if c == "ё":
			c = "е"
		if look and LOOK.has(c):
			c = LOOK[c]
		if c.to_upper() == c.to_lower() and not c.is_valid_int():
			continue                     # dots, stars, dashes inside a word
		if out.ends_with(c):
			continue
		out += c
	return out


static func _collapse(s: String) -> String:
	var out := ""
	for ch in s:
		if not out.ends_with(ch):
			out += ch
	return out


## True when one word (no spaces) is rude.
static func is_rude_word(word: String) -> bool:
	var forms := [fold(word, false), fold(word, true)]   # as written; "xyй", "п1зда"
	for w in forms:
		if w == "" or _allowed(w):
			continue
		for r in WORDS:
			if w == _collapse(r):
				return true
		for r in ROOTS_ANY:
			if w.contains(_collapse(r)):
				return true
		var stems := [w]
		for p in PREFIXES:
			if w.begins_with(p) and w.length() > p.length() + 1:
				stems.append(w.substr(p.length()))
		for s in stems:
			if _allowed(s):
				continue
			for r in ROOTS_START:
				if s.begins_with(_collapse(r)):
					return true
	return false


## The word starts with an innocent word from ALLOW ("хулиганы", "сукном").
static func _allowed(w: String) -> bool:
	for a in ALLOW:
		if w.begins_with(_collapse(a)):
			return true
	return false


## The text with every rude word replaced by stars of its length.
static func mask(text: String) -> String:
	var parts := text.split(" ")
	for i in parts.size():
		if is_rude_word(parts[i]):
			parts[i] = "*".repeat(parts[i].length())
	return " ".join(parts)


static func is_rude(text: String) -> bool:
	for w in text.split(" ", false):
		if is_rude_word(w):
			return true
	return false
