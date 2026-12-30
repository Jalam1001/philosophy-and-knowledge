# -*- coding: utf-8 -*-
"""Visitor-facing content for the eight Zen node cards on zen.html (v1.3).
References are drawn from the reference indexes already published in each section (zen/z0N/references.html)
and from the Z.06 source link. "access" says whether a link is free to read; none of the linked pages is
presented as licensed for unrestricted reuse."""

SEP = "https://plato.stanford.edu/entries/"
ATI = "https://www.accesstoinsight.org/tipitaka/"

NODES_CONTENT = {
 "z-01": {
  "img": "zen/z01/img/z01-04-thumb.webp",
  "href": "zen/z01/index.html",
  "exp": "Origins and Evolution: illustrated timeline in 12 milestones",
  "exp_desc": "From Indian Buddhist origins and Bodhidharma to Chinese Chan, Korea, Vietnam, Japan and the modern world. Each milestone has its own page with sources.",
  "abstract": "How Zen grew from Indian Buddhist meditation traditions, travelled through Central Asia into China as Chan, developed there in the Tang and Song dynasties, spread to Korea, Vietnam and Japan, and reached the modern world.",
  "theory": [
   "The name Zen comes, through Chinese Chan, from the Sanskrit dhyāna, meditation. The timeline begins with the Buddha’s teaching and the early meditation traditions of India, then follows the rise of Mahāyāna Buddhism.",
   "Traditional accounts and documented history are kept apart. The story of Bodhidharma bringing Chan from India is presented as tradition; the later development of Chan under teachers such as Huineng, and the growth of the major Chan schools, is presented with its historical evidence.",
   "Later milestones follow Zen to Japan, where Eisai and Dōgen established the Rinzai and Sōtō traditions, and then its spread beyond Asia in the modern era."],
  "refs_page": "zen/z01/references.html",
  "refs": [
   ("Stanford Encyclopedia of Philosophy: Chan Buddhism", SEP + "buddhism-chan/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Japanese Zen Buddhist Philosophy", SEP + "japanese-zen/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Buddha", SEP + "buddha/", "Scholarly reference, free to read"),
   ("Access to Insight: The Noble Search (MN 26), translated by Thanissaro Bhikkhu", ATI + "mn/mn.026.than.html", "Primary text in translation, free to read"),
   ("Wikisource (Chinese): the Platform Sutra of the Sixth Patriarch, 六祖壇經", "https://zh.wikisource.org/wiki/六祖壇經", "Classical Chinese text, free to read"),
   ("Wikipedia: Zen", "https://en.wikipedia.org/wiki/Zen", "General secondary reference, free to read")],
  "assess": ["Which parts of the story of Zen’s origins belong to tradition, and which are supported by historical evidence?",
             "How did the journey from India to China, and later to Japan, shape what Zen became?"]},
 "z-02": {
  "img": "zen/z02/img/z02-seeing.webp",
  "href": "zen/z02/index.html",
  "exp": "Foundational Teachings: 14 teachings in five illustrated themes",
  "exp_desc": "Seeing directly; change and conditions; Buddha-nature and letting go; everyday mind; awakening, practice and compassion. Each teaching begins with a short exercise.",
  "abstract": "The central ideas of Zen, from the foundational Buddhist teachings of impermanence, non-self and dependent origination to Mahāyāna teachings such as emptiness, Buddha-nature and nonduality, and ideas especially associated with Chan and Zen, such as ordinary mind and sudden awakening.",
  "theory": [
   "Each teaching is labelled either as a foundational Buddhist teaching or as a concept or interpretation especially associated with Chan and Zen, so that shared Buddhist ground and later Zen emphasis are not confused.",
   "The five themes group the teachings: seeing directly (direct experience, suchness, nonduality); change and conditions (impermanence, non-self, dependent origination, emptiness); Buddha-nature and letting go; everyday mind (beginner’s mind, ordinary mind); and awakening, practice and compassion.",
   "Several teachings link to koans and stories elsewhere in the Zen section, for example Zhaozhou’s dog on Buddha-nature and “ordinary mind is the Way”."],
  "refs_page": "zen/z02/references.html",
  "refs": [
   ("Stanford Encyclopedia of Philosophy: Chan Buddhism", SEP + "buddhism-chan/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Madhyamaka", SEP + "madhyamaka/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Japanese Zen Buddhist Philosophy", SEP + "japanese-zen/", "Scholarly reference, free to read"),
   ("Access to Insight: The Discourse on the Not-self Characteristic (SN 22.59)", ATI + "sn/sn22/sn22.059.nymo.html", "Primary text in translation, free to read"),
   ("Access to Insight: Bāhiya Sutta (Ud 1.10)", ATI + "kn/ud/ud.1.10.irel.html", "Primary text in translation, free to read"),
   ("SuttaCentral: the discourse on loving-kindness (Kp 9)", "https://suttacentral.net/kp9/en/sujato", "Primary text in translation, free to read")],
  "assess": ["Which of these teachings belong to early Buddhism, and which are especially associated with Chan and Zen?",
             "Can you find an example from your own day of holding on to something that changes?"]},
 "z-03": {
  "img": "zen/z03/img/z03-attention.webp",
  "href": "zen/z03/index.html",
  "exp": "Mind and Consciousness: interactive laboratory in six experiences",
  "exp_desc": "Selective attention, optical illusions, attention switching, labeling, observing thoughts, and awareness and the sense of self.",
  "abstract": "An interactive laboratory for examining awareness, attention, perception, conceptual thinking and the sense of self. Each experience comes first; a short explanation afterwards separates scientific findings from Zen interpretation.",
  "theory": [
   "Attention selects some things and leaves others out; perception is not a simple copy of the world, as optical illusions show; and names and concepts guide what we notice.",
   "Watching thoughts arise and pass, and asking who is aware, connects these observations with the Zen examination of mind and with the Buddhist teaching of non-self.",
   "The demonstrations in the browser are illustrations for reflection, not psychological experiments or diagnoses."],
  "refs_page": "zen/z03/references.html",
  "refs": [
   ("Stanford Encyclopedia of Philosophy: Attention", SEP + "attention/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Consciousness", SEP + "consciousness/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Self-Consciousness", SEP + "self-consciousness/", "Scholarly reference, free to read"),
   ("Michael Bach: Optical Illusions and Visual Phenomena, Kanizsa’s triangle", "https://michaelbach.de/ot/cog-Kanizsa/index.html", "Demonstrations, free to view"),
   ("Access to Insight: Frames of Reference (MN 10), translated by Thanissaro Bhikkhu", ATI + "mn/mn.010.than.html", "Primary text in translation, free to read"),
   ("Stanford Encyclopedia of Philosophy: Japanese Zen Buddhist Philosophy", SEP + "japanese-zen/", "Scholarly reference, free to read")],
  "assess": ["What did you notice about your own attention during the experiences?",
             "Where does a scientific explanation of attention stop, and where does Zen interpretation begin?"]},
 "z-04": {
  "img": "zen/z04/img/z04-listen.webp",
  "href": "zen/z04/index.html",
  "exp": "Direct Experience: experiential laboratory in six exercises",
  "exp_desc": "Attentive listening, looking without labeling, sensory awareness, observation and interpretation, silence, and change.",
  "abstract": "Exercises in experiential understanding: hearing sounds before naming them, looking without labels, noticing the senses, separating observation from interpretation, meeting silence, and noticing change directly.",
  "theory": [
   "Zen gives special weight to knowing by direct experience rather than by description. The exercises invite that kind of knowing before any explanation is offered.",
   "Each exercise comes first. Its philosophical significance is revealed only after it has been done, so that the explanation does not predetermine the experience.",
   "Language and concepts are useful, but they can also stand in for the experience they describe. The exercises explore where that happens."],
  "refs_page": "zen/z04/references.html",
  "refs": [
   ("Stanford Encyclopedia of Philosophy: The Problem of Perception", SEP + "perception-problem/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Concepts", SEP + "concepts/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Temporal Consciousness", SEP + "consciousness-temporal/", "Scholarly reference, free to read"),
   ("Access to Insight: Bāhiya Sutta (Ud 1.10)", ATI + "kn/ud/ud.1.10.irel.html", "Primary text in translation, free to read"),
   ("Access to Insight: The Kālāma Sutta (AN 3.65)", ATI + "an/an03/an03.065.than.html", "Primary text in translation, free to read"),
   ("Stanford Encyclopedia of Philosophy: Chan Buddhism", SEP + "buddhism-chan/", "Scholarly reference, free to read")],
  "assess": ["Was there a moment in the exercises when you noticed something before naming it?",
             "What can direct experience show that a description cannot?"]},
 "z-05": {
  "img": "zen/z05/img/z05-lotus.webp",
  "href": "zen/z05/index.html",
  "exp": "Meditation and Zazen: daily practice environment",
  "exp_desc": "Sitting postures including a chair, guided zazen, natural breathing awareness, shikantaza, walking meditation, and a timer with optional bells and a silent mode.",
  "abstract": "A practice environment for zazen, the seated meditation at the centre of Zen: how to sit, on a cushion or a chair; guided sitting; awareness of natural breathing; shikantaza, “just sitting”; walking meditation; and a timer for daily practice.",
  "theory": [
   "Zazen is presented through traditional instructions, including Dōgen’s Fukanzazengi, alongside awareness of breathing as taught in early Buddhist texts.",
   "Each page separates traditional practice from scientifically established findings about meditation.",
   "The instructions are not medical advice. Sit in a way that is comfortable and safe, on a chair if sitting on the floor is difficult."],
  "refs_page": "zen/z05/references.html",
  "refs": [
   ("Sōtō Zen: Fukanzazengi, Universal Recommendation for Zazen, by Dōgen (PDF)", "https://www.sotozen.com/eng/practice/sutra/pdf/01/02.pdf", "Traditional text in translation, free to read"),
   ("Stanford Encyclopedia of Philosophy: Japanese Zen Buddhist Philosophy", SEP + "japanese-zen/", "Scholarly reference, free to read"),
   ("Access to Insight: Mindfulness of Breathing (MN 118)", ATI + "mn/mn.118.than.html", "Primary text in translation, free to read"),
   ("Stanford Encyclopedia of Philosophy: Attention", SEP + "attention/", "Scholarly reference, free to read"),
   ("NCCIH: Meditation and Mindfulness — Effectiveness and Safety", "https://www.nccih.nih.gov/health/meditation-and-mindfulness-effectiveness-and-safety", "Health information, free to read")],
  "assess": ["Which posture lets you sit steadily and comfortably?",
             "What changes in your attention between the beginning and the end of a short sitting?"]},
 "z-06": {
  "img": "zen/z07/img/z07-05-thumb.webp",
  "href": "zen/z06/index.html",
  "exp": "Koans and Inquiry: the 48 cases of The Gateless Gate",
  "exp_desc": "An animated ink scene with a temple gate. Touch the scene to move through each koan; Chinese titles and selected phrases appear with a concise English retelling. Optional bell sound.",
  "abstract": "A koan is an encounter, question or dialogue that invites inquiry beyond habitual conceptual thinking, not a riddle with a single correct answer. This node presents all 48 cases of The Gateless Gate (無門關), compiled by Wumen Huikai in 1228, as an interactive experience.",
  "theory": [
   "Each case unfolds in four steps: the title, the encounter, the key phrase or turning point, and a moment to remain with it. Koan 1, Zhaozhou’s dog, begins with a monk asking whether a dog has Buddha-nature; Zhaozhou answers “Mu” (無, no).",
   "The scenes are symbolic interpretations, and the retellings are concise English adaptations with Chinese titles and selected phrases; they omit Wumen’s commentary and verses.",
   "Koans are closely tied to the stories of the masters in Z.07 and to the question of direct experience and the limits of language in Z.04."],
  "refs_page": None,
  "refs": [
   ("Wikisource (Chinese): The Gateless Gate, 無門關, all 48 cases", "https://zh.wikisource.org/wiki/無門關", "Classical Chinese text, free to read"),
   ("Stanford Encyclopedia of Philosophy: Chan Buddhism", SEP + "buddhism-chan/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Japanese Zen Buddhist Philosophy", SEP + "japanese-zen/", "Scholarly reference, free to read"),
   ("Wikisource (Chinese): the Jingde Record of the Transmission of the Lamp, 景德傳燈錄", "https://zh.wikisource.org/wiki/景德傳燈錄", "Classical Chinese text, free to read")],
  "assess": ["What happened in your thinking when you stayed with “Mu” instead of trying to explain it?",
             "Why might a koan be offered as an encounter rather than as a question to be answered?"]},
 "z-07": {
  "img": "zen/z07/img/z07-01-thumb.webp",
  "href": "zen/z07/index.html",
  "exp": "Zen Masters and Their Stories: 30 illustrated stories",
  "exp_desc": "Thirty stories of Zen masters, from Nan-in and Ryōkan to Huineng, Bodhidharma and Hakuin, each in English and Chinese, with historical context and references.",
  "abstract": "Thirty illustrated stories of Zen masters and practitioners, told in English and Chinese. The stories show teachers at work in ordinary situations: serving tea, meeting a professor, crossing a muddy road, painting, working and dying.",
  "theory": [
   "Each story gives its source and says whether it is a traditional anecdote, a teaching story from a modern collection, or a story tied to a known historical figure. Many come from the modern collection 101 Zen Stories (1939).",
   "Two stories are also cases of The Gateless Gate, the wind and the flag and the Buddha holding up a flower; those pages link to the koan experience in Z.06.",
   "The stories range across the history traced in Z.01, from the Buddha and Bodhidharma to teachers in Japan, and many turn on everyday life, the subject of Z.08."],
  "refs_page": None,
  "refs": [
   ("101 Zen Stories, compiled by Nyogen Senzaki and Paul Reps (1939), no. 1: A Cup of Tea", "https://www.101zenstories.info/p/1-cup-of-tea.html", "Modern story collection, free to read"),
   ("Wikisource (Chinese): the Platform Sutra, 六祖壇經", "https://zh.wikisource.org/wiki/六祖壇經", "Classical Chinese text, free to read"),
   ("Wikisource (Chinese): The Gateless Gate, 無門關", "https://zh.wikisource.org/wiki/無門關", "Classical Chinese text, free to read"),
   ("Stanford Encyclopedia of Philosophy: Japanese Zen Buddhist Philosophy", SEP + "japanese-zen/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Chan Buddhism", SEP + "buddhism-chan/", "Scholarly reference, free to read")],
  "assess": ["Which story stayed with you, and what did it show without explaining it?",
             "How can you tell a teaching story from a record of a historical event?"]},
 "z-08": {
  "img": "zen/z08/img/z08-tea.webp",
  "href": "zen/z08/index.html",
  "exp": "Zen in Everyday Life: twelve everyday practices",
  "exp_desc": "Mindful eating, tea, walking, gardening, cooking, work, listening, simplicity, art, acceptance, silence and living in the present, each with a practical activity.",
  "abstract": "How ordinary activities become places of practice: eating, tea, walking, gardening, cooking, work, listening and relationships, simplicity, art, acceptance of change, silence, and living in the present.",
  "theory": [
   "Zen practice is not limited to sitting. Monastic life traditionally joined meditation with work, cooking and daily chores, and the arts of tea, calligraphy and poetry became ways of practising attention.",
   "Each topic offers a practical activity for daily life and draws on the teachings of Z.02, such as ordinary mind, nonattachment and impermanence.",
   "Where a modern idea such as “mindfulness” is used, the text says so rather than attributing it to classical Zen."],
  "refs_page": "zen/z08/references.html",
  "refs": [
   ("Stanford Encyclopedia of Philosophy: Japanese Zen Buddhist Philosophy", SEP + "japanese-zen/", "Scholarly reference, free to read"),
   ("Stanford Encyclopedia of Philosophy: Japanese Aesthetics", SEP + "japanese-aesthetics/", "Scholarly reference, free to read"),
   ("Access to Insight: Frames of Reference (MN 10)", ATI + "mn/mn.010.than.html", "Primary text in translation, free to read"),
   ("Sōtō Zen: Fukanzazengi, by Dōgen (PDF)", "https://www.sotozen.com/eng/practice/sutra/pdf/01/02.pdf", "Traditional text in translation, free to read"),
   ("Wikipedia: Japanese tea ceremony", "https://en.wikipedia.org/wiki/Japanese_tea_ceremony", "General secondary reference, free to read"),
   ("Wikipedia: Samu (Zen)", "https://en.wikipedia.org/wiki/Samu_(Zen)", "General secondary reference, free to read")],
  "assess": ["Which ordinary activity could you do today with full attention?",
             "What changes when an everyday task is treated as practice?"]},
}

# Connections between nodes, taken from the curated knowledge-graph relations.
CONNECTIONS = [
 ("z-01", "z-05", "The timeline begins with the Indian meditation tradition of dhyāna, the practice explored in Z.05."),
 ("z-01", "z-02", "The history of Chan is the setting of the teachings in Z.02."),
 ("z-01", "z-06", "The Song-dynasty flourishing of Chan produced the koan collections, including The Gateless Gate (1228)."),
 ("z-01", "z-07", "The timeline links to the stories of Bodhidharma, Huineng, Dōgen and Hakuin."),
 ("z-02", "z-05", "Practice and realization, and beginner’s mind, are approached through zazen."),
 ("z-02", "z-06", "Several teachings are illustrated by koans: Zhaozhou’s dog, ordinary mind, and the wind and the flag."),
 ("z-02", "z-08", "Ordinary mind and everyday awareness connect the teachings with daily life."),
 ("z-03", "z-04", "Labeling shows how names guide what is noticed, a question taken up in direct experience."),
 ("z-03", "z-05", "Observing thoughts is practised in zazen, where thoughts are noticed and allowed to pass."),
 ("z-04", "z-05", "Listening, silence and observing the breath lead into sitting practice."),
 ("z-04", "z-06", "Koans are one way Zen works with the limits of language and conceptual understanding."),
 ("z-06", "z-07", "The 48 cases are encounters with masters such as Zhaozhou, Nanquan, Yunmen and Bodhidharma; two Z.07 stories are also koans."),
 ("z-07", "z-08", "Many stories turn on ordinary life: serving tea, chores, painting and the tea ceremony."),
 ("z-08", "z-04", "Everyday topics link to exercises on sensory awareness, listening, silence and change."),
 ("z-08", "z-05", "Everyday walking links to formal walking meditation, and silence to just sitting."),
]
