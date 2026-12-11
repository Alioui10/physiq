// ── Translations (fr / en) ────────────────────────────────────────────────────
// Language is detected from the browser: French if any of the user's
// preferred languages (navigator.languages, else navigator.language) starts
// with "fr", English otherwise.

const TRANSLATIONS = {
  en: {
    'page.title': 'Physiq — AI Fitness Coach',
    'header.badge': 'GPT-4o Vision',

    'tab.analyze': 'Analyze',
    'tab.program': 'Program',
    'tab.coach': 'Coach',

    'analyze.uploadTitle': 'Upload your physique photo',
    'analyze.uploadClick': 'Click to upload',
    'analyze.uploadDrag': 'or drag & drop',
    'analyze.uploadFormats': 'JPEG · PNG · WebP — max 10 MB',
    'analyze.context': 'Context (optional)',
    'analyze.contextPh': 'e.g. male, 25 years old, 180 cm, 80 kg',
    'analyze.btn': 'Analyze with AI',
    'analyze.scanning': 'Scanning with GPT-4o Vision…',
    'analyze.done': 'Analysis complete!',
    'analyze.noPhoto': 'Please select a photo first.',
    'analyze.bodyFat': 'Body fat',
    'analyze.leanMass': 'Lean mass',
    'analyze.category': 'Category',
    'analyze.bodyType': 'Body type',
    'analyze.confidence': 'Confidence',
    'analyze.observations': 'Key observations',
    'analyze.recommendations': 'Recommendations',
    'analyze.muscles': 'Visible muscle groups',
    'analyze.disclaimer': 'AI estimates are not a substitute for professional body composition measurements.',

    'program.stats': 'Your stats',
    'program.age': 'Age',
    'program.sex': 'Sex',
    'program.male': 'Male',
    'program.female': 'Female',
    'program.level': 'Fitness level',
    'program.beginner': 'Beginner',
    'program.intermediate': 'Intermediate',
    'program.advanced': 'Advanced',
    'program.weight': 'Weight (kg)',
    'program.height': 'Height (cm)',
    'program.bodyFat': 'Body fat % (optional)',
    'program.bodyFatPh': 'e.g. 18',
    'program.settings': 'Program settings',
    'program.goal': 'Goal',
    'goal.lose_fat': 'Lose fat',
    'goal.build_muscle': 'Build muscle',
    'goal.recomposition': 'Recomposition',
    'goal.maintain': 'Maintain',
    'goal.athletic_performance': 'Athletic performance',
    'program.days': 'Days per week',
    'program.daysOption': '{n} days',
    'program.equipment': 'Available equipment',
    'program.equipmentDefault': 'barbell, dumbbells, pull-up bar, cable machine, bench',
    'program.injuries': 'Injuries / limitations',
    'program.injuriesPh': 'e.g. lower back pain, avoid overhead pressing',
    'program.btn': 'Generate my program',
    'program.building': 'Building your program…',
    'program.ready': 'Program ready!',
    'program.meta': '{goal} · {weeks} weeks · {days} training days/week',
    'program.calories': 'Calories',
    'program.protein': 'Protein',
    'program.carbs': 'Carbs',
    'program.fat': 'Fat',
    'program.macroSplit': 'Macro split',
    'program.schedule': 'Weekly schedule',
    'program.rest': 'Rest',
    'program.restIdeas': 'Active recovery ideas',
    'program.focus': 'Focus:',
    'program.exercise': 'Exercise',
    'program.sets': 'Sets',
    'program.reps': 'Reps',
    'program.restCol': 'Rest',
    'program.foodsGood': 'Foods to prioritise',
    'program.foodsBad': 'Foods to limit',
    'program.progression': 'Progression & notes',

    'chat.empty': 'Your AI fitness coach is ready. Ask anything about training, nutrition, or recovery.',
    'chat.starter1': 'How do I lose fat while keeping muscle?',
    'chat.starter2': 'What should I eat to build muscle fast?',
    'chat.starter3': 'How do I get a bigger chest?',
    'chat.placeholder': 'Ask your coach…',
    'chat.userAvatar': 'Me',
    'chat.error': 'Chat error: ',

    'error.prefix': 'Error: ',

    'category.Essential Fat': 'Essential fat',
    'category.Athletic': 'Athletic',
    'category.Fitness': 'Fitness',
    'category.Acceptable': 'Acceptable',
    'category.Obese': 'Obese',
    'bodyType.Ectomorph': 'Ectomorph',
    'bodyType.Mesomorph': 'Mesomorph',
    'bodyType.Endomorph': 'Endomorph',
    'bodyType.Ecto-Meso': 'Ecto-Meso',
    'bodyType.Endo-Meso': 'Endo-Meso',
    'confidence.low': 'Low',
    'confidence.medium': 'Medium',
    'confidence.high': 'High',
  },

  fr: {
    'page.title': 'Physiq — Coach fitness IA',
    'header.badge': 'GPT-4o Vision',

    'tab.analyze': 'Analyse',
    'tab.program': 'Programme',
    'tab.coach': 'Coach',

    'analyze.uploadTitle': 'Ajoute une photo de ton physique',
    'analyze.uploadClick': 'Clique pour importer',
    'analyze.uploadDrag': 'ou glisse-dépose',
    'analyze.uploadFormats': 'JPEG · PNG · WebP — 10 Mo max',
    'analyze.context': 'Contexte (facultatif)',
    'analyze.contextPh': 'ex. homme, 25 ans, 180 cm, 80 kg',
    'analyze.btn': "Analyser avec l'IA",
    'analyze.scanning': 'Analyse en cours avec GPT-4o Vision…',
    'analyze.done': 'Analyse terminée !',
    'analyze.noPhoto': "Choisis d'abord une photo.",
    'analyze.bodyFat': 'Masse grasse',
    'analyze.leanMass': 'Masse maigre',
    'analyze.category': 'Catégorie',
    'analyze.bodyType': 'Morphotype',
    'analyze.confidence': 'Fiabilité',
    'analyze.observations': 'Observations clés',
    'analyze.recommendations': 'Recommandations',
    'analyze.muscles': 'Groupes musculaires visibles',
    'analyze.disclaimer': "Les estimations de l'IA ne remplacent pas une mesure professionnelle de la composition corporelle.",

    'program.stats': 'Tes mensurations',
    'program.age': 'Âge',
    'program.sex': 'Sexe',
    'program.male': 'Homme',
    'program.female': 'Femme',
    'program.level': 'Niveau',
    'program.beginner': 'Débutant',
    'program.intermediate': 'Intermédiaire',
    'program.advanced': 'Avancé',
    'program.weight': 'Poids (kg)',
    'program.height': 'Taille (cm)',
    'program.bodyFat': 'Masse grasse % (facultatif)',
    'program.bodyFatPh': 'ex. 18',
    'program.settings': 'Réglages du programme',
    'program.goal': 'Objectif',
    'goal.lose_fat': 'Perdre du gras',
    'goal.build_muscle': 'Prendre du muscle',
    'goal.recomposition': 'Recomposition',
    'goal.maintain': 'Maintien',
    'goal.athletic_performance': 'Performance athlétique',
    'program.days': 'Jours par semaine',
    'program.daysOption': '{n} jours',
    'program.equipment': 'Matériel disponible',
    'program.equipmentDefault': 'barre, haltères, barre de traction, poulie, banc',
    'program.injuries': 'Blessures / limitations',
    'program.injuriesPh': 'ex. douleurs lombaires, éviter le développé au-dessus de la tête',
    'program.btn': 'Générer mon programme',
    'program.building': 'Création de ton programme…',
    'program.ready': 'Programme prêt !',
    'program.meta': "{goal} · {weeks} semaines · {days} jours d'entraînement/semaine",
    'program.calories': 'Calories',
    'program.protein': 'Protéines',
    'program.carbs': 'Glucides',
    'program.fat': 'Lipides',
    'program.macroSplit': 'Répartition des macros',
    'program.schedule': 'Planning de la semaine',
    'program.rest': 'Repos',
    'program.restIdeas': 'Idées de récupération active',
    'program.focus': 'Ciblage :',
    'program.exercise': 'Exercice',
    'program.sets': 'Séries',
    'program.reps': 'Répétitions',
    'program.restCol': 'Repos',
    'program.foodsGood': 'Aliments à privilégier',
    'program.foodsBad': 'Aliments à limiter',
    'program.progression': 'Progression et conseils',

    'chat.empty': "Ton coach fitness IA est prêt. Pose-lui tes questions sur l'entraînement, la nutrition ou la récupération.",
    'chat.starter1': 'Comment perdre du gras sans perdre de muscle ?',
    'chat.starter2': 'Que manger pour prendre du muscle rapidement ?',
    'chat.starter3': 'Comment développer mes pectoraux ?',
    'chat.placeholder': 'Pose ta question au coach…',
    'chat.userAvatar': 'Moi',
    'chat.error': 'Erreur du chat : ',

    'error.prefix': 'Erreur : ',

    'category.Essential Fat': 'Graisse essentielle',
    'category.Athletic': 'Athlétique',
    'category.Fitness': 'Fitness',
    'category.Acceptable': 'Acceptable',
    'category.Obese': 'Obésité',
    'bodyType.Ectomorph': 'Ectomorphe',
    'bodyType.Mesomorph': 'Mésomorphe',
    'bodyType.Endomorph': 'Endomorphe',
    'bodyType.Ecto-Meso': 'Ecto-méso',
    'bodyType.Endo-Meso': 'Endo-méso',
    'confidence.low': 'Faible',
    'confidence.medium': 'Moyenne',
    'confidence.high': 'Élevée',
  },
};

const SUPPORTED_LANGS = ['fr', 'en'];
const LANG_STORAGE_KEY = 'physiq.lang';
// Time zones of French-speaking places: phones and in-app browsers (Instagram, TikTok)
// often report English only, even for French users.
const FRENCH_TIME_ZONES = [
  'Europe/Paris', 'Europe/Brussels', 'Europe/Luxembourg', 'Europe/Monaco',
  'Africa/Casablanca', 'Africa/Algiers', 'Africa/Tunis', 'Africa/Dakar', 'Africa/Abidjan',
  'America/Montreal', 'America/Guadeloupe', 'America/Martinique', 'America/Cayenne',
  'Indian/Reunion', 'Indian/Mayotte', 'Pacific/Noumea', 'Pacific/Tahiti',
];

function readStoredLang() {
  try { return localStorage.getItem(LANG_STORAGE_KEY); } catch { return null; }
}

/** Language order: ?lang= in the URL, the visitor's own choice, browser languages, time zone. */
function detectLang() {
  const fromUrl = new URLSearchParams(location.search).get('lang');
  if (SUPPORTED_LANGS.includes(fromUrl)) {
    try { localStorage.setItem(LANG_STORAGE_KEY, fromUrl); } catch {}
    return fromUrl;
  }
  const stored = readStoredLang();
  if (SUPPORTED_LANGS.includes(stored)) return stored;
  const browserLangs = navigator.languages?.length ? navigator.languages : [navigator.language || 'en'];
  if (browserLangs.some(l => l.toLowerCase().startsWith('fr'))) return 'fr';
  let timeZone = '';
  try { timeZone = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch {}
  return FRENCH_TIME_ZONES.includes(timeZone) ? 'fr' : 'en';
}

const LANG = detectLang();

/** Save the visitor's choice and reload the page in that language. */
function setLang(lang) {
  if (!SUPPORTED_LANGS.includes(lang) || lang === LANG) return;
  try { localStorage.setItem(LANG_STORAGE_KEY, lang); } catch {}
  const url = new URL(location.href);
  url.searchParams.delete('lang');
  location.replace(url.toString());
}

/** Translate a key, replacing {placeholders}. Falls back to English, then to `fallback` or the key. */
function t(key, vars = {}, fallback) {
  const str = TRANSLATIONS[LANG][key] ?? TRANSLATIONS.en[key] ?? fallback ?? key;
  return str.replace(/\{(\w+)\}/g, (_, k) => (k in vars ? vars[k] : `{${k}}`));
}

/** Apply translations to every element carrying data-i18n* attributes. */
function applyTranslations(root = document) {
  document.documentElement.lang = LANG;
  document.title = t('page.title');
  root.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = t(el.dataset.i18n); });
  root.querySelectorAll('[data-i18n-placeholder]').forEach(el => { el.placeholder = t(el.dataset.i18nPlaceholder); });
  root.querySelectorAll('[data-i18n-value]').forEach(el => { el.value = t(el.dataset.i18nValue); });
}
