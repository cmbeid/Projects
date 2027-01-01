package com.godcarcass;

/** Every fixed table in the game: places, things that live there, things worth stealing. */
public final class Defs {
    private Defs() {}

    // ---- rarity
    public static final String[] RARITY = {"Common", "Uncommon", "Rare", "Epic", "Mythic", "Divine"};
    public static final int[] RARITY_RGB = {0xc9bba8, 0x7fd36a, 0x5fa8ff, 0xc276ff, 0xff8a3c, 0xffe27a};
    static final double[] RARITY_W = {60, 26, 10.5, 2.9, .55, .07};
    public static final double[] RARITY_MULT = {1, 1.6, 2.8, 5, 10, 24};
    static final double[] GEAR_MULT = {1, 1.18, 1.4, 1.7, 2.1, 2.7};

    // ---- zones
    public static final String[] ZONE = {"The Ribs", "The Lungs", "The Gut", "The Marrow", "The Heart", "The Skull"};
    public static final String[] ZONE_KEY = {"ribs", "lungs", "gut", "marrow", "heart", "skull"};
    public static final String[] ZONE_LINE = {
        "The way in was cut by the first of us. Nobody asks what with.",
        "The air in here was breathed once already. Try not to need much.",
        "It is still hungry. It has only forgotten how to swallow.",
        "Something down here kept the forges lit after the funeral.",
        "It stopped. Everyone agrees that it stopped.",
        "Walk softly. You are inside the last thing it was thinking."};
    public static final String[] MATERIAL = {"Bone", "Gold", "Flesh", "Ichor"};
    public static final int[] MATERIAL_RGB = {0xecdcb4, 0xf6c041, 0xdc6a5c, 0x79ebc0};

    // ---- monsters
    public enum Trait {
        NONE(""), SWIFT("Swift: strikes often"), ARMORED("Armored: skills hurt it more"), VENOM("Venom: wounds keep bleeding"),
        LEECH("Leech: heals as it feeds"), SCREAM("Scream: its cries raise the Wake"), THORNS("Thorns: hitting it hurts"),
        EVASIVE("Evasive: dodges some blows"), BRUTE("Brute: slow, terrible blows");
        public final String text;
        Trait(String t) { text = t; }
    }

    public record Monster(String name, double hp, double dmg, double period, Trait trait, String note) {}

    public static final Monster[][] MONSTERS = {
        {new Monster("Bone Tick", .85, .85, 1.7, Trait.THORNS, "It drank until it was mostly shell."),
         new Monster("Marrowhound", .8, .8, 1.25, Trait.SWIFT, "Good dog. Nobody's dog. Still a good dog."),
         new Monster("Rib Crawler", 1.05, .9, 1.8, Trait.VENOM, "Counts the ribs. Always gets one too many."),
         new Monster("Fallen Pilgrim", 1.1, 1.0, 2.1, Trait.SCREAM, "Came to pray at the wound. Got an answer.")},
        {new Monster("Sighmoth", .75, .85, 1.4, Trait.EVASIVE, "Hatches in the last breath of anything large."),
         new Monster("Wheeze", 1.25, .8, 2.0, Trait.SCREAM, "A piece of lung that never got the news."),
         new Monster("Cilia Stalker", .95, 1.05, 1.5, Trait.SWIFT, "Its job was to sweep out intruders. It is."),
         new Monster("Choir Husk", 1.0, 1.1, 2.2, Trait.NONE, "Holds one note. Has held it for nine hundred years.")},
        {new Monster("Bile Slug", 1.35, .85, 2.1, Trait.VENOM, "Do not step in it. Do not step on it."),
         new Monster("Tapeworm Priest", 1.0, 1.0, 1.9, Trait.LEECH, "Preaches patience, moderation and lunch."),
         new Monster("Acid Toad", .9, 1.15, 1.8, Trait.THORNS, "Licking it was somebody's idea once."),
         new Monster("Gnawer", 1.0, 1.25, 2.3, Trait.BRUTE, "All mouth. The legs were an afterthought.")},
        {new Monster("Red Smith", 1.2, 1.3, 2.5, Trait.BRUTE, "Makes blood. Takes pride in the work."),
         new Monster("Cell Knight", 1.25, .95, 1.8, Trait.ARMORED, "Sworn to repel infection. That would be you."),
         new Monster("Splinter", .8, 1.0, 1.3, Trait.SWIFT, "A fracture that learned to walk."),
         new Monster("Marrow Leech", 1.1, .95, 1.7, Trait.LEECH, "Older than the god, and better fed.")},
        {new Monster("Pulse Wraith", .85, 1.1, 1.5, Trait.EVASIVE, "The gap between two beats, standing up."),
         new Monster("Vein Serpent", 1.05, 1.0, 1.6, Trait.VENOM, "It knows every road here. It is every road here."),
         new Monster("Clot Brute", 1.5, 1.3, 2.6, Trait.BRUTE, "It stops things. That is all it does."),
         new Monster("Valve Guard", 1.25, 1.05, 1.9, Trait.ARMORED, "One way only. You are going the other way.")},
        {new Monster("Thought Eel", .9, 1.05, 1.35, Trait.SWIFT, "Swims through whatever you were about to say."),
         new Monster("Eye Acolyte", 1.05, 1.1, 1.9, Trait.SCREAM, "It saw you coming. It sees you leaving, too."),
         new Monster("Synapse Spider", 1.0, 1.1, 1.6, Trait.THORNS, "Every thread it pulls, you twitch."),
         new Monster("Dream Twin", 1.15, 1.2, 1.7, Trait.LEECH, "You, if you had stayed.")}};

    public static final Monster[] BOSSES = {
        new Monster("The Ossuary", 6.2, 1.35, 2.1, Trait.NONE, "Raises the dead around it."),
        new Monster("The Last Breath", 6.6, 1.3, 1.9, Trait.SCREAM, "Its sighs quicken the Wake."),
        new Monster("The Hunger", 7.6, 1.45, 2.2, Trait.LEECH, "Eats out of your bag."),
        new Monster("The Foundry Mother", 8.0, 1.5, 2.4, Trait.ARMORED, "Plated until you parry. Each parry keeps her open longer."),
        new Monster("The Unstopped Heart", 8.6, 1.4, 1.6, Trait.NONE, "Every third beat is a blow."),
        new Monster("The Dreaming Mind", 9.4, 1.5, 1.8, Trait.EVASIVE, "Makes you forget your skills.")};
    public static final String[] BOSS_LINE = {
        "WE WERE ALL SOMEBODY'S BONES.", "...one more. only one more...", "YOU SMELL LIKE A SECOND HELPING.",
        "Hold still. I can use you.", "I  AM  NOT  DONE.", "Oh. There you are. I was just about to wake."};
    public static final String[] LORE = {
        "Scratched inside a skull: \"It did not fall. It lay down. Ask yourself what a god has to be tired of.\"",
        "Etched on a mask: \"The final breath was a word. The choir has been holding the first letter ever since.\"",
        "Stamped on a fork: \"We ate well for a century. Then we noticed the portions were growing back.\"",
        "Hammered in iron: \"Orders from upstairs. Keep making blood. No, nobody said what for.\"",
        "Pulsing on the wall: \"Every looter who came this far took something out. Not one asked who was putting it back.\"",
        "Not written anywhere, but you know it now: \"It isn't dead and it isn't sleeping. It is dreaming of thieves, because thieves are the only ones who still visit.\""};

    // ---- treasures. shape rows run top to bottom
    public record Treasure(String key, String name, int zone, int mat, double worth, String text, String... shape) {}

    public static final Treasure[] TREASURES = {
        new Treasure("dice", "Knuckle Dice", 0, 0, 1.0, "Always roll the same number. It is never your number.", "X"),
        new Treasure("gilded_rib", "Gilded Rib", 0, 0, 5.2, "Somebody gold-plated a piece of a god and then died of it.", "X.", "X.", "XX"),
        new Treasure("candle", "Pilgrim's Candle", 0, 3, 2.1, "Burns with no wick and no heat.", "X", "X"),
        new Treasure("chalice", "Wound Chalice", 0, 1, 4.6, "Refills. You will want to stop checking.", "XX", "XX"),
        new Treasure("vertebra_crown", "Vertebra Crown", 0, 0, 2.2, "For a very small king with a very big back.", "XX"),
        new Treasure("skull", "Reliquary Skull", 0, 1, 4.9, "A saint, according to the label. The label is in crayon.", "XX", "XX"),
        new Treasure("bottled", "Bottled Sigh", 1, 3, 2.2, "Uncork near a window.", "X", "X"),
        new Treasure("pearl", "Pearl of Breath", 1, 3, 1.15, "Formed around a word it choked on.", "X"),
        new Treasure("pipes", "Trachea Organ", 1, 1, 7.4, "Plays itself when it thinks you're asleep.", "XXX", "XXX"),
        new Treasure("wing", "Folded Wing", 1, 2, 3.6, "Still warm. Still folding.", "XX", "X."),
        new Treasure("bell", "Choir Bell", 1, 1, 4.7, "Rings a half second before you strike it.", "XX", "XX"),
        new Treasure("alveoli", "Alveoli Cluster", 1, 2, 2.15, "Grapes. Tell the buyer they're grapes.", "XX"),
        new Treasure("ring", "Swallowed Ring", 2, 1, 1.2, "The engagement did not last. The ring did.", "X"),
        new Treasure("bezoar", "Amber Bezoar", 2, 3, 4.8, "Whatever is in the middle has moved since yesterday.", "XX", "XX"),
        new Treasure("key", "Etched Key", 2, 1, 2.3, "Opens one door. It has already been digested.", "X", "X"),
        new Treasure("coil", "Gilt Intestine", 2, 2, 4.9, "Four feet of it. The rest is still attached.", ".XX", "XX."),
        new Treasure("mitre", "Worm Mitre", 2, 1, 4.7, "Holiness, in an extra-narrow fit.", "XX", "XX"),
        new Treasure("stone", "Stomach Stone", 2, 2, 1.15, "Hums at mealtimes.", "X"),
        new Treasure("ingot", "Blood Ingots", 3, 1, 2.4, "Stamped PROPERTY OF THE BODY.", "XX"),
        new Treasure("jar", "Jar of Marrow", 3, 2, 2.3, "Best before the end of the world.", "X", "X"),
        new Treasure("splinter", "Ruby Fracture", 3, 3, 3.6, "It hurt something, once, to make this.", "X", "X", "X"),
        new Treasure("thumb", "Smith's Thumb", 3, 0, 1.2, "He has nine others and a grudge.", "X"),
        new Treasure("sceptre", "Femur Sceptre", 3, 0, 3.7, "Rule from the hip.", "X", "X", "X"),
        new Treasure("geode", "Cell Geode", 3, 3, 4.9, "It divides if you leave it alone too long.", "XX", "XX"),
        new Treasure("clot", "Clot Ruby", 4, 3, 1.3, "Flawless. Pulses slightly.", "X"),
        new Treasure("harp", "Arterial Harp", 4, 1, 7.8, "Seven strings, one song, no encore.", "XX", "XX", "XX"),
        new Treasure("clock", "Stopped Clock", 4, 1, 5.0, "Right twice a day. Wrong about which day.", "XX", "XX"),
        new Treasure("tapestry", "Vein Tapestry", 4, 2, 7.6, "It watches the room so you don't have to.", "XXX", "XXX"),
        new Treasure("flower", "Valve Flower", 4, 2, 5.2, "Opens. Closes. Opens. Closes.", "XXX", ".X."),
        new Treasure("nail", "God-Nail", 4, 1, 3.9, "They used nine. This is the one that worked.", "X", "X", "X"),
        new Treasure("thought", "Last Thought", 5, 3, 1.5, "It was about you. It wasn't unkind.", "X"),
        new Treasure("eyelid", "Golden Eyelid", 5, 1, 2.6, "Please put it back gently.", "XX"),
        new Treasure("prism", "Memory Prism", 5, 3, 5.2, "Light goes in. Tuesday comes out.", "XX", "XX"),
        new Treasure("molar", "Divine Molar", 5, 0, 5.1, "One small cavity. A family lives there.", "XX", "XX"),
        new Treasure("cage", "Dream Cage", 5, 1, 8.2, "Keep the door shut and the lights on.", "XX", "XX", "XX"),
        new Treasure("tongue", "Tongue of Names", 5, 2, 4.0, "Knows yours. Hasn't used it yet.", "XXX")};

    public static final String[] USE_KEY = {"poultice", "incense", "smoke"};
    public static final String[] USE_NAME = {"Poultice", "Censer", "Smoke Pot"};
    public static final String[] USE_TEXT = {"Heals 40% of your life. Tap to use.", "Soothes the god: -20 Wake. Tap to use.", "Stuns every enemy for 4 seconds. Tap to use."};

    // ---- gear
    public enum Slot { WEAPON, LANTERN, HOOD, COAT, GLOVES, CHARM }
    public static final String[] SLOT_NAME = {"Weapon", "Lantern", "Hood", "Coat", "Gloves", "Charm"};

    public record Gear(String key, String name, Slot slot, double speed, double power, int w, int h, String text) {}

    public static final Gear[] GEARS = {
        new Gear("blade", "Falchion", Slot.WEAPON, 1.10, 1.00, 1, 3, "Balanced. +10% attack speed."),
        new Gear("maul", "Maul", Slot.WEAPON, .72, 1.62, 2, 3, "Slow and heavy. Blows have a 15% chance to stun."),
        new Gear("pike", "Pike", Slot.WEAPON, .95, 1.10, 1, 3, "Reaches the enemy behind for 50% damage."),
        new Gear("sickle", "Rib Sickle", Slot.WEAPON, 1.42, .74, 2, 2, "Fast. +8% critical chance."),
        new Gear("lantern", "Lantern", Slot.LANTERN, 1, 1, 1, 2, "Better light finds better loot."),
        new Gear("hood", "Hood", Slot.HOOD, 1, 1, 2, 2, "Life and a little armor."),
        new Gear("coat", "Coat", Slot.COAT, 1, 1, 2, 3, "Armor and life."),
        new Gear("gloves", "Gloves", Slot.GLOVES, 1, 1, 2, 1, "Quick hands. Damage."),
        new Gear("charm", "Charm", Slot.CHARM, 1, 1, 1, 1, "Something small that is on your side.")};
    static final String[][] GEAR_PREFIX = {{"Scavenged", "Chipped", "Borrowed", "Damp"}, {"Anointed", "Surgeon's", "Deacon's", "Tempered"}, {"Godhewn", "Seraph's", "Unburied", "Starless"}};

    public enum Affix {
        DAMAGE("Damage", 5, 12), LIFE("Life", 5, 12), SPEED("Attack Speed", 2, 6), CRIT("Critical Chance", 1.5, 4), CRITDMG("Critical Damage", 8, 22),
        ARMOR("Armor", 6, 14), STEAL("Life Steal", .5, 1.6), LUCK("Luck", 5, 14), WORTH("Loot Value", 4, 11), XP("Experience", 5, 14), HASTE("Skill Haste", 3, 8), HUSH("Hush (less Wake)", 2, 5);
        public final String label;
        final double lo, hi;
        Affix(String l, double lo, double hi) { label = l; this.lo = lo; this.hi = hi; }
    }

    /** The one rule each Divine piece breaks. */
    public enum Power {
        TWIN("Every fifth blow lands twice."), MEND("A perfect parry heals 15% of your life."), GREED("Treasure is worth 40% more."), CALM("You begin each descent at -25 Wake."),
        EXECUTE("Enemies below 15% life die at a touch."), EMBER("Your blows also burn for 40% damage over 3 seconds."), HOARD("One extra item drops from every fight."),
        OATH("The first death each descent leaves you at half life."), TIDE("Skills strike 60% harder."), GLASS("+45% damage, -15% life.");
        public final String text;
        Power(String t) { text = t; }
    }

    // ---- skills. index 0 is always equipped
    public record Skill(String key, String name, double cd, int level, String text) {}

    public static final Skill[] SKILLS = {
        new Skill("brace", "Brace", 3.2, 1, "Blocks 80% of damage for a second. Raise it just before a heavy blow lands to parry: no damage, a stun, and a counter for 250%."),
        new Skill("cleave", "Cleave", 6, 1, "Strikes every enemy for 180% damage."),
        new Skill("bloodlet", "Bloodlet", 14, 3, "Hits for 120% damage and heals 22% of your life."),
        new Skill("flare", "Lantern Flare", 13, 6, "Blinds and burns all enemies: 130% damage and a 2.5 second stun."),
        new Skill("frenzy", "Frenzy", 18, 10, "Doubles your attack speed for 5 seconds."),
        new Skill("marrowspike", "Marrowspike", 16, 15, "Bones burst from below: 420% damage to the front enemy, certain to crit.")};

    // ---- camp upgrades, paid for in gold
    public record Upgrade(String key, String name, String icon, int max, double cost, double growth, String text) {}
    public static final int U_DMG = 0, U_HP = 1, U_SPD = 2, U_WORTH = 3, U_LUCK = 4, U_HUSH = 5, U_REST = 6, U_COLS = 7, U_ROWS = 8, U_SAFE = 9, U_AUTO = 10, U_INSURE = 11, U_SUPPLY = 12, U_CREW = 13, U_NIGHT = 14;
    public static final Upgrade[] UPGRADES = {
        new Upgrade("dmg", "Whetstone", "sword", 999, 40, 1.27, "+8% damage"),
        new Upgrade("hp", "Stitched Hide", "heart", 999, 40, 1.27, "+8% life"),
        new Upgrade("spd", "Footwork", "speed", 25, 120, 1.42, "+2% attack speed"),
        new Upgrade("worth", "Appraiser", "gold", 999, 90, 1.33, "+6% treasure value"),
        new Upgrade("luck", "Divining Rod", "luck", 60, 110, 1.36, "+5% luck"),
        new Upgrade("hush", "Felt Soles", "wake", 15, 220, 1.62, "-2.5% Wake gained"),
        new Upgrade("rest", "Bandage Roll", "rest", 20, 100, 1.5, "+1% life restored after each chamber"),
        new Upgrade("cols", "Wider Bag", "bag", 3, 250, 9, "+1 bag column"),
        new Upgrade("rows", "Deeper Bag", "bag", 2, 900, 26, "+1 bag row"),
        new Upgrade("safe", "Reliquary Lining", "lock", 4, 300, 8, "More gold-lined cells. What fits inside survives your death"),
        new Upgrade("auto", "Muscle Memory", "gear", 1, 1200, 1, "Unlocks AUTO: uses skills and poultices for you"),
        new Upgrade("insure", "Grave Insurance", "cache", 8, 260, 1.9, "-5% chance to lose each item on death"),
        new Upgrade("supply", "Packed Lunch", "merchant", 3, 500, 7, "+1 poultice or censer at the start of each descent"),
        new Upgrade("crew", "Bunkhouse", "crew", 5, 600, 6.5, "+1 place for a hired looter"),
        new Upgrade("night", "Night Shift", "lantern", 8, 800, 2.4, "+1 hour of offline crew work")};

    // ---- talents: three branches of five, the last one a capstone
    public record Talent(String name, int branch, int max, String icon, String text) {}
    public static final String[] BRANCH = {"Blade", "Shell", "Shadow"};
    public static final int[] BRANCH_RGB = {0xf06426, 0x8aa3ab, 0x955fc0};
    public static final int T_EDGE = 0, T_ANAT = 1, T_EXSAN = 2, T_MOMENT = 3, T_DISSECT = 4, T_SCAR = 5, T_PLATE = 6, T_INST = 7, T_WIND = 8, T_REFUSE = 9, T_STICKY = 10, T_EYE = 11, T_HUSH = 12, T_SCAV = 13, T_KEY = 14;
    public static final Talent[] TALENTS = {
        new Talent("Keen Edge", 0, 10, "sword", "+5% damage"), new Talent("Anatomy", 0, 6, "crit", "+2% critical chance"), new Talent("Exsanguinate", 0, 5, "sk_bloodlet", "+0.8% life steal"),
        new Talent("Momentum", 0, 5, "speed", "+3% attack speed"), new Talent("Dissection", 0, 1, "sk_cleave", "Critical hits deal +75% more damage"),
        new Talent("Scar Tissue", 1, 10, "heart", "+5% life"), new Talent("Bone Plates", 1, 6, "shield", "+8% armor"), new Talent("Instinct", 1, 5, "sk_brace", "+15% chance to parry a heavy blow by yourself"),
        new Talent("Second Wind", 1, 5, "rest", "+2% life restored after each chamber"), new Talent("Refusal", 1, 1, "ichor", "Once per descent, a killing blow leaves you at 35% life"),
        new Talent("Sticky Fingers", 2, 10, "luck", "+5% luck"), new Talent("Eye for Gold", 2, 6, "gold", "+5% treasure value"), new Talent("Hush", 2, 5, "wake", "-3% Wake gained"),
        new Talent("Scavenger", 2, 5, "cache", "+7% chance of an extra drop"), new Talent("Grave Key", 2, 1, "lock", "One more door to choose from")};

    // ---- stigmata, bought with ichor, kept forever
    public record Stigma(String name, String icon, int max, int cost, double growth, String text) {}
    public static final int S_DMG = 0, S_HP = 1, S_WORTH = 2, S_XP = 3, S_LUCK = 4, S_HEIR = 5, S_PURSE = 6, S_HUSH = 7, S_CREW = 8, S_HASTE = 9, S_TALENT = 10, S_DIVINE = 11;
    public static final Stigma[] STIGMATA = {
        new Stigma("Open Palm", "sword", 50, 2, 1.32, "+25% damage"), new Stigma("Second Skin", "heart", 50, 2, 1.32, "+25% life"), new Stigma("Golden Tongue", "gold", 50, 2, 1.34, "+30% gold from every source"),
        new Stigma("Third Eye", "wake", 20, 3, 1.4, "+25% experience"), new Stigma("Weeping Mark", "luck", 20, 3, 1.45, "+15% luck"), new Stigma("Heirloom", "bag", 6, 5, 1.7, "Keep one more piece of worn gear through the Heartbeat"),
        new Stigma("Coin Under Tongue", "cache", 10, 2, 1.6, "Begin each life with much more gold"), new Stigma("Quiet Blood", "lantern", 8, 4, 1.6, "-4% Wake gained"), new Stigma("Old Friends", "crew", 10, 3, 1.5, "+40% crew earnings"),
        new Stigma("Quickening", "speed", 5, 4, 1.8, "+6% skill haste, +3% attack speed"), new Stigma("Remembered Lives", "codex", 6, 5, 1.7, "+2 talent points at the start of each life"), new Stigma("Halo Splinter", "boss", 10, 6, 1.6, "+25% chance of Mythic and Divine finds")};

    // ---- the crew
    public record Crew(String key, String name, String role, double pay, double haul, double cost, String text) {}
    public static final Crew[] CREW = {
        new Crew("osk", "Osk", "Gravedigger", 1.0, 1.0, 500, "Forty years digging holes. Says this is just a big one."),
        new Crew("pell", "Sister Pell", "Lapsed Nun", 1.15, 1.0, 4e3, "Lost her faith, found the body."),
        new Crew("nettle", "Nettle", "Rat", .8, 1.8, 3e4, "Fits where you can't. Finds more, fences less."),
        new Crew("quill", "Dr. Quill", "Plague Doctor", 1.35, 1.1, 2.5e5, "Insists the mask is for your protection."),
        new Crew("bram", "Bram", "Deserter", 1.6, 1.0, 2.5e6, "Was sent to guard the wound. Got bored."),
        new Crew("undertaker", "The Undertaker", "Professional", 1.7, 1.6, 4e7, "Has a contract with the body. Won't show you the date.")};

    // ---- boons, for one descent
    public enum Boon {
        FURY("Fury", "sword", "+25% damage"), HASTE("Quick Blood", "speed", "+15% attack speed"), LEECH("Red Thirst", "sk_bloodlet", "+4% life steal"), LUCK("Lit Path", "luck", "+40% luck"),
        QUIET("Lullaby", "wake", "-30% Wake gained"), WORTH("Gilded Touch", "gold", "+25% treasure value"), CRIT("Weak Points", "crit", "+12% critical chance"), PLATE("Calcify", "shield", "+35% armor, +10% life"),
        MEND("Slow Mending", "heart", "Restore 1.5% life each second"), FOCUS("Focus", "gear", "Skills recharge 25% faster");
        public final String name, icon, text;
        Boon(String n, String i, String t) { name = n; icon = i; text = t; }
    }

    public enum Room {
        FIGHT("Fight", "fight", 6), ELITE("Elite", "elite", 9), CACHE("Cache", "cache", 13), SHRINE("Shrine", "shrine", 5), REST("Pool", "rest", 6), MERCHANT("Fence", "merchant", 4), BOSS("Boss", "boss", 8);
        public final String name, icon;
        public final int wake;
        Room(String n, String i, int w) { name = n; icon = i; wake = w; }
    }

    public static final String[] ROOM_TEXT = {"Something lives here. It has pockets.", "Bigger, meaner, richer. Rare loot or better.", "No guard. Lifting the lid makes a lot of noise.",
        "Kneel, and choose one of three boons.", "Clean ichor. Restores 45% of your life.", "Buys loot and gear at 75%, right here, risk over.", "The thing that runs this place."};

    static double lvl(double base, double g, double L) { return base * Math.pow(g, L); }
    public static double monsterHp(double L) { return lvl(32, 1.18, L); }
    public static double monsterDmg(double L) { return lvl(5.0, 1.148, L); }
    public static double lootWorth(double L) { return lvl(5.5, 1.135, L); }
    public static double gearPower(double L) { return lvl(4.0, 1.112, L); }
    public static double gearLife(double L) { return lvl(17, 1.106, L); }
    public static double gearArmor(double L) { return lvl(3.4, 1.122, L); }
    public static double xpFor(int level) { return 30 * Math.pow(level, 1.35) * Math.pow(1.05, level); }

    private static final String[] SUF = {"", "K", "M", "B", "T", "Qa", "Qi", "Sx", "Sp", "Oc", "No", "Dc"};

    public static String num(double v) {
        if (v < 0) return "-" + num(-v);
        if (v < 1000) return Integer.toString((int) Math.floor(v + 1e-9));
        int i = 0;
        while (v >= 999.5 && i < SUF.length - 1) { v /= 1000; i++; }
        if (v >= 100) return Math.round(v) + SUF[i];
        int d = v >= 10 ? 10 : 100;
        long q = (long) Math.floor(v * d + 1e-9);
        String f = Long.toString(q % d);
        if (d == 100 && f.length() < 2) f = "0" + f;
        return q / d + "." + f + SUF[i];
    }

    /** One decimal, without String.format, which is slow and follows the phone's locale. */
    public static String one(double v) {
        long q = Math.round(v * 10);
        return (q < 0 ? "-" : "") + Math.abs(q) / 10 + (q % 10 == 0 ? "" : "." + Math.abs(q) % 10);
    }
}
