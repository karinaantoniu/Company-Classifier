import pandas as pd
import random
import re

synonyms = {
    "company": ["firm", "business", "enterprise", "organization", "corporation", "establishment"],
    "located": ["situated", "based", "positioned", "found", "stationed"],
    "based": ["located", "rooted", "established", "headquartered"],
    "produces": ["manufactures", "creates", "makes", "fabricates", "generates"],
    "products": ["goods", "items", "merchandise", "wares", "offerings", "commodities"],
    "product": ["item", "good", "commodity", "offering"],
    "including": ["comprising", "encompassing", "involving", "containing", "such as"],
    "made": ["constructed", "created", "built", "formed", "produced"],
    "aims": ["strives", "intends", "plans", "aspires", "seeks"],
    "promote": ["encourage", "foster", "advance", "support", "boost"],
    "using": ["utilizing", "employing", "applying", "making use of"],
    "gentle": ["mild", "soft", "tender", "delicate"],
    "farming": ["agriculture", "cultivation", "husbandry"],
    "without": ["lacking", "minus", "void of", "sans"],
    "traditional": ["conventional", "classic", "customary", "long-standing"],
    "methods": ["techniques", "approaches", "procedures", "ways"],
    "natural": ["organic", "pure", "unprocessed", "raw"],
    "resources": ["assets", "reserves", "supplies", "materials"],
    "high": ["superior", "elevated", "great", "top"],
    "value": ["worth", "merit", "importance", "significance"],
    "good": ["beneficial", "excellent", "fine", "positive", "favorable"],
    "popular": ["well-liked", "favored", "common", "prevalent", "trendy"],
    "choice": ["option", "selection", "preference", "alternative"],
    "seeking": ["looking for", "searching for", "pursuing", "hunting for"],
    "options": ["alternatives", "choices", "possibilities", "selections"],
    "specializes": ["focuses", "concentrates", "centers"],
    "purchase": ["buy", "acquisition", "procurement", "buying"],
    "offer": ["provide", "present", "give", "supply", "extend"],
    "offers": ["provides", "presents", "gives", "supplies", "extends"],
    "free": ["complimentary", "no-cost", "gratis"],
    "service": ["assistance", "support", "help", "solution"],
    "services": ["solutions", "offerings", "amenities", "facilities"],
    "disposal": ["removal", "discarding", "dumping", "clearance"],
    "various": ["diverse", "different", "assorted", "sundry", "varied"],
    "items": ["objects", "articles", "things", "pieces"],
    "old": ["vintage", "antique", "aged", "used", "pre-owned"],
    "clean": ["tidy", "pure", "spotless", "sanitized"],
    "processing": ["handling", "treatment", "management"],
    "shipping": ["transport", "freight", "hauling", "delivery"],
    "contractor": ["builder", "freelancer", "supplier"],
    "function": ["role", "purpose", "job", "task"],
    "clients": ["customers", "patrons", "buyers", "consumers"],
    "provide": ["deliver", "offer", "supply", "give"],
    "provides": ["delivers", "offers", "supplies", "gives"],
    "main": ["primary", "principal", "chief", "major"],
    "grading": ["leveling", "smoothing", "evaluating"],
    "industry": ["sector", "field", "market", "trade"],
    "equipment": ["gear", "machinery", "apparatus", "tools", "hardware"],
    "design": ["plan", "create", "conceive", "layout", "blueprint"],
    "wide": ["broad", "extensive", "vast", "large"],
    "range": ["variety", "selection", "array", "spectrum", "scope"],
    "quality": ["standard", "grade", "caliber", "class"],
    "customers": ["clients", "patrons", "shoppers", "users"],
    "manufacturing": ["production", "fabrication", "assembly", "construction"],
    "help": ["assist", "aid", "support", "facilitate"],
    "community": ["society", "public", "neighborhood", "local area"],
    "support": ["backing", "aid", "help", "assistance"],
    "organizations": ["groups", "bodies", "institutions", "entities"],
    "projects": ["ventures", "undertakings", "tasks", "campaigns"],
    "activities": ["actions", "events", "operations", "pursuits"],
    "professional": ["expert", "qualified", "competent", "skilled"],
    "advice": ["guidance", "counsel", "recommendations", "suggestions"],
    "effect": ["impact", "result", "outcome", "consequence"],
    "financial": ["monetary", "fiscal", "economic", "money"],
    "situations": ["circumstances", "conditions", "scenarios", "cases"],
    "spot": ["stain", "blemish", "mark", "location"],
    "guarantee": ["promise", "assure", "warrant", "pledge"],
    "look": ["appear", "seem", "view"],
    "new": ["fresh", "novel", "modern", "recent"],
    "appointment": ["reservation", "booking", "meeting", "session"],
    "home": ["residence", "house", "dwelling", "abode"],
    "worst": ["poorest", "badest", "lowest"],
    "entire": ["whole", "complete", "total", "full"],
    "room": ["space", "chamber", "area"],
    "cost": ["price", "charge", "expense", "fee"],
    "solid": ["firm", "hard", "strong", "sturdy"],
    "thick": ["dense", "heavy", "broad"],
    "moisture": ["dampness", "wetness", "humidity"],
    "winter": ["cold season"],
    "summer": ["hot season"],
    "goals": ["objectives", "targets", "aims", "ambitions"],
    "soil": ["earth", "dirt", "ground", "land"],
    "skin": ["complexion", "derma", "surface"],
    "methods": ["ways", "techniques", "systems"],
    "seasonal": ["periodic", "timely"],
    "body": ["physique", "frame", "form"],
    "also": ["additionally", "moreover", "furthermore", "too"],
    "part": ["component", "segment", "piece", "section"],
    "used": ["utilized", "employed", "applied"],
    "like": ["similar to", "resembling"],
    "many": ["numerous", "countless", "various", "multiple"],
    "most": ["the majority of", "nearly all"],
    "some": ["certain", "a few", "several"],
    "about": ["regarding", "concerning", "approximately", "roughly"],
    "time": ["period", "duration", "interval"],
    "years": ["annums"],
    "work": ["labor", "job", "task", "assignment"],
    "people": ["individuals", "persons", "folks"],
    "family": ["household", "kin", "relatives"],
    "area": ["region", "zone", "sector", "territory"],
    "city": ["town", "metropolis", "municipality"],
    "state": ["province", "region"],
    "country": ["nation", "land", "sovereign state"],
    "world": ["globe", "earth", "planet"],
    "business": ["commerce", "trade", "industry"],
    "group": ["team", "cluster", "band", "collection"],
    "system": ["method", "structure", "framework", "scheme"],
    "program": ["schedule", "plan", "curriculum"],
    "information": ["data", "details", "facts", "knowledge"],
    "site": ["location", "place", "spot", "venue"],
    "money": ["cash", "funds", "capital", "currency"],
    "job": ["occupation", "profession", "career", "role"],
    "end": ["conclusion", "finish", "termination"],
    "name": ["title", "label", "designation"],
    "car": ["vehicle", "automobile", "motorcar"],
    "road": ["street", "avenue", "path", "route"],
    "place": ["location", "spot", "position"],
    "number": ["quantity", "figure", "count"],
    "school": ["institution", "academy", "college"],
    "student": ["pupil", "learner", "scholar"],
    "house": ["home", "dwelling", "residence"],
    "care": ["attention", "concern", "maintenance"],
    "health": ["well-being", "fitness", "wellness"],
    "medical": ["clinical", "healthcare"],
    "treatment": ["therapy", "remedy", "cure"],
    "staff": ["employees", "personnel", "workforce", "team"],
    "team": ["group", "squad", "crew", "unit"],
    "experience": ["expertise", "know-how", "background"],
    "expert": ["specialist", "professional", "authority"],
    "skills": ["abilities", "talents", "competencies"],
    "training": ["education", "instruction", "coaching"],
    "solutions": ["answers", "resolutions", "fixes"],
    "development": ["growth", "evolution", "progress", "expansion"],
    "research": ["study", "investigation", "exploration"],
    "technology": ["tech", "engineering", "innovation"],
    "process": ["procedure", "operation", "workflow"],
    "management": ["administration", "supervision", "direction"],
    "marketing": ["promotion", "advertising", "publicity"],
    "sales": ["vending", "deals", "selling"],
    "global": ["worldwide", "international", "universal"],
    "local": ["regional", "community", "neighborhood"],
    "public": ["general", "communal", "civic"],
    "private": ["personal", "exclusive", "confidential"],
    "commercial": ["business", "mercantile", "corporate"],
    "residential": ["domestic", "housing", "living"],
    "industrial": ["manufacturing", "factory"],
    "environmental": ["ecological", "green"],
    "sustainable": ["eco-friendly", "renewable", "lasting"],
    "energy": ["power", "vitality"],
    "construction": ["building", "erection", "assembly"],
    "building": ["edifice", "structure", "facility"],
    "transportation": ["transport", "transit", "logistics"],
    "vehicle": ["auto", "car", "machine"],
    "food": ["nourishment", "cuisine", "meals"],
    "shop": ["store", "boutique", "outlet"],
    "store": ["shop", "market", "retailer"],
    "online": ["internet", "web-based", "virtual"],
    "website": ["site", "web page", "portal"],
    "digital": ["electronic", "computerized"],
    "software": ["application", "program", "app"],
    "network": ["web", "system", "grid"],
    "data": ["information", "statistics", "records"],
    "security": ["safety", "protection", "defense"],
    "legal": ["lawful", "judicial", "legitimate"],
    "law": ["legislation", "regulation", "statute"],
    "insurance": ["assurance", "coverage", "protection"],
    "investment": ["funding", "capital", "financing"],
    "bank": ["financial institution", "lender"],
    "available": ["accessible", "obtainable", "on hand"],
    "start": ["begin", "commence", "initiate"],
    "create": ["make", "generate", "produce"],
    "build": ["construct", "erect", "assemble"],
    "grow": ["expand", "develop", "increase"],
    "change": ["alter", "modify", "transform"],
    "improve": ["enhance", "better", "upgrade"],
    "increase": ["boost", "raise", "augment"],
    "reduce": ["decrease", "lower", "diminish"],
    "big": ["large", "huge", "massive"],
    "small": ["little", "tiny", "compact"],
    "great": ["excellent", "wonderful", "fantastic"],
    "best": ["finest", "optimal", "top"],
    "top": ["leading", "peak", "highest"],
    "leading": ["top", "premier", "foremost"],
    "first": ["initial", "primary", "original"],
    "important": ["crucial", "significant", "vital"],
    "major": ["significant", "main", "key"],
    "key": ["critical", "vital", "essential"],
    "unique": ["distinct", "one-of-a-kind", "exclusive"],
    "special": ["particular", "specific", "distinctive"],
    "general": ["common", "broad", "universal"],
    "simple": ["easy", "plain", "straightforward"],
    "fast": ["quick", "rapid", "swift"],
    "safe": ["secure", "protected", "harmless"],
    "strong": ["powerful", "robust", "solid"],
    "friendly": ["amiable", "welcoming", "genial"],
    "efficient": ["effective", "productive", "streamlined"],
    "reliable": ["dependable", "trustworthy", "consistent"],
    "innovative": ["creative", "inventive", "pioneering"],
    "modern": ["contemporary", "new", "current"],
    "dedicated": ["committed", "devoted", "loyal"],
    "serving": ["catering to", "assisting", "aiding"],
    "operating": ["running", "functioning", "working"],
    "established": ["founded", "set up", "instituted"],
    "founded": ["established", "started", "launched"],
    "owned": ["possessed", "held", "operated"],
    "managed": ["run", "directed", "overseen"]
}

def match_case(word, replacement):
    if word.isupper():
        return replacement.upper()
    elif word.istitle():
        return replacement.title()
    else:
        return replacement.lower()

def rephrase_sentence(text, target_percent=0.3):
    words = text.split()
    total_words = len(words)
    target_changes = int(total_words * target_percent)

    # find idx of words that have synonyms in my list
    replaceable_indices = []
    for i, word in enumerate(words):
        # remove punctuation
        clean_word = re.sub(r'[^\w\s]', '', word).lower()
        if clean_word in synonyms:
            replaceable_indices.append((i, clean_word))

    # random selection of words to be replaced and words that will replace
    num_to_replace = min(target_changes, len(replaceable_indices))
    to_replace = random.sample(replaceable_indices, num_to_replace)

    replacements = {}
    for idx, clean_word in to_replace:
        syn_list = synonyms[clean_word]
        replacement_word = random.choice(syn_list)

        original_word = words[idx]

        prefix = ""
        suffix = ""
        match = re.match(r'^([^\w]*)(.*?)([^\w]*)$', original_word)
        if match:
            prefix, core, suffix = match.groups()
            new_core = match_case(core, replacement_word)
            replacements[idx] = prefix + new_core + suffix
        else:
            replacements[idx] = match_case(original_word, replacement_word)

    # reconstruct the text
    new_words = []
    for i in range(total_words):
        if i in replacements:
            new_words.append(replacements[i])
        else:
            new_words.append(words[i])

    return " ".join(new_words)

if __name__ == "__main__":
	df = pd.read_csv('testing.csv')
	df['description'] = df['description'].apply(lambda x: rephrase_sentence(x, 0.3))

	output_filename = 'similar.csv'
	df.to_csv(output_filename, index=False)
