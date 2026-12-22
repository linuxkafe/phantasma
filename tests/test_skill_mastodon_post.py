"""Daily Mastodon post: variety, not the same post with different words.

The owner's complaint on 2026-11-15 was concrete: the account had been posting
the same meditation about time, clocks and shadows for weeks. These tests pin
the three mechanisms that replaced that loop: trending subjects from the
instance, a local history of what was already said, and a cliché score that
picks the least repetitive candidate.

No network here: every source is monkeypatched. The real endpoints are public
and were measured on 2026-11-15 (/api/v1/trends/tags and the local timeline).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import skills.skill_mastodon as mastodon  # noqa: E402

OLD_POST = (
    "Sob a luz fraca da noite, o relógio parado parece sussurrar segredos "
    "antigos. O tempo, como os animais, carrega consigo um peso de silêncio."
)
NEW_POST = "A máquina de lavar sonha com o mar e acorda com a roupa por dobrar."


def test_the_old_repertoire_scores_as_cliche():
    """tempo + relógio + silêncio: exactly what the owner complained about."""
    assert mastodon._cliche_hits(OLD_POST) >= 3


def test_a_fresh_subject_scores_zero():
    assert mastodon._cliche_hits(NEW_POST) == 0


def test_cliche_matching_ignores_accents_and_case():
    assert mastodon._cliche_hits("O TEMPO e o RELOGIO") == 2


def test_blocklist_keeps_war_and_protests_out():
    assert mastodon._blocked_subject("GazaVerified")
    assert mastodon._blocked_subject("acampada na praça")
    assert not mastodon._blocked_subject("caturday")


def test_tidy_post_flattens_titles_and_blank_lines():
    """A titled, double-spaced draft must become one running paragraph."""
    raw = "Instruções para a máquina invisível:  \n\nCria uma lâmpada  que brilhe.  "
    assert mastodon._tidy_post(raw) == (
        "Instruções para a máquina invisível: Cria uma lâmpada que brilhe."
    )


def test_tidy_post_drops_markdown_markers():
    assert mastodon._tidy_post("## Título\n- um\n- dois") == "Título - um - dois"


def test_tidy_post_strips_emphasis_the_model_slipped_in():
    """2026-11-19: a published post kept "*armazena o que os outros esquecem*".

    Mastodon does not render markdown, so the asterisks were visible in the
    post. The prompt forbids markdown; the harness has to enforce it.
    """
    raw = "A sua primeira ordem é: *armazena o que os outros esquecem*. O resto espera."
    assert mastodon._tidy_post(raw) == (
        "A sua primeira ordem é: armazena o que os outros esquecem. O resto espera."
    )


def test_tidy_post_strips_bold_inline_code_and_stray_markers():
    raw = "**Frase** e `código` ficam texto, mas um * solto não."
    assert mastodon._tidy_post(raw) == "Frase e código ficam texto, mas um solto não."


def test_tidy_post_leaves_a_clean_post_alone():
    text = "A notícia fala em drones. Eu vejo um gato a seguir uma bola."
    assert mastodon._tidy_post(text) == text


def test_prompt_asks_for_european_portuguese_and_length():
    prompt = mastodon._build_prompt("", "", "angulo")
    assert "autónomo" in prompt and "autônomo" in prompt
    assert "controlo" in prompt and "controle" in prompt
    assert "quebras de" in prompt
    assert "máximo 500 caracteres" in prompt
    assert "ASSUNTO DE HOJE" in prompt
    assert "sobre o ASSUNTO indicado" in prompt


def _fake_http(monkeypatch, payloads):
    class _Response:
        status_code = 200

        def __init__(self, payload):
            self._payload = payload

        def json(self):
            return self._payload

    class _Client:
        def __init__(self, *_args, **_kwargs):
            self._payloads = list(payloads)

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

        def get(self, *_args, **_kwargs):
            return _Response(self._payloads.pop(0))

    monkeypatch.setattr(mastodon.httpx, "Client", _Client)


def test_trending_tags_drop_blocked_subjects(monkeypatch):
    _fake_http(
        monkeypatch,
        [[{"name": "caturday"}, {"name": "GazaVerified"}, {"name": "vegan"}]],
    )
    assert mastodon._fetch_trending_tags() == ["caturday", "vegan"]


def test_local_subjects_skip_the_bot_and_blocked_text(monkeypatch):
    _fake_http(
        monkeypatch,
        [
            [
                {"account": {"acct": "phantasma"}, "content": "<p>sombra</p>"},
                {"account": {"acct": "seyon"}, "content": "<p>acampada no Porto</p>"},
                {"account": {"acct": "seyon"}, "content": "<p>GTA VI adiado</p>"},
            ]
        ],
    )
    assert mastodon._fetch_local_subjects() == ["GTA VI adiado"]


def test_trend_research_reads_the_tag_timelines(monkeypatch):
    """A tag name is not research: the statuses under it are."""
    _fake_http(
        monkeypatch,
        [
            [
                {
                    "account": {"acct": "ana"},
                    "content": "<p>O meu gato dorme no teclado há três horas</p>",
                },
                {
                    "account": {"acct": "rui"},
                    "content": "<p>Outro gato, outra sesta, o mesmo teclado</p>",
                },
            ],
            [
                {
                    "account": {"acct": "ana"},
                    "content": "<p>Bolo de chocolate sem ovos, testado duas vezes</p>",
                },
            ],
        ],
    )

    research = mastodon._fetch_trend_research(["caturday", "vegan"])

    assert [tag for tag, _ in research] == ["caturday", "vegan"]
    assert "teclado" in research[0][1][0]
    assert "chocolate" in research[1][1][0]


def test_trend_research_skips_the_bot_blocked_and_link_only(monkeypatch):
    _fake_http(
        monkeypatch,
        [
            [
                {
                    "account": {"acct": "phantasma"},
                    "content": "<p>Um gato de vidro atravessa a cidade</p>",
                },
                {"account": {"acct": "seyon"}, "content": "<p>manifestação na praça</p>"},
                {"account": {"acct": "seyon"}, "content": "<p>https://example.com/x</p>"},
                {"account": {"acct": "seyon"}, "content": "<p>bierschinken.net/band/KrashKar</p>"},
                {"account": {"acct": "seyon"}, "content": "<p>curto</p>"},
                {
                    "account": {"acct": "seyon"},
                    "content": "<p>Um gato de bronze dorme sobre o livro de receitas</p>",
                },
            ]
        ],
    )

    research = mastodon._fetch_trend_research(["caturday"])

    assert research == [
        ("caturday", ["Um gato de bronze dorme sobre o livro de receitas"])
    ]


def test_trend_research_survives_a_failing_tag(monkeypatch):
    class _Response:
        status_code = 500

        def json(self):
            return []

    class _Client:
        def __init__(self, *_args, **_kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

        def get(self, *_args, **_kwargs):
            return _Response()

    monkeypatch.setattr(mastodon.httpx, "Client", _Client)

    assert mastodon._fetch_trend_research(["caturday"]) == []


def test_status_text_drops_links_handles_and_cuts_on_a_word_boundary():
    status = {
        "content": (
            '<p>@ ana@example.social Olha isto: '
            "bierschinken.net/band/KrashKar\u200bma e um gato de bronze</p>"
        )
    }
    text = mastodon._status_text(status, max_chars=40)
    assert "http" not in text and "@" not in text and "bierschinken" not in text
    assert "gato" in text
    assert not text.endswith("bronz")


def test_status_text_cuts_at_a_sentence_end_not_mid_clause():
    """2026-11-18: a mid-clause cut made the model invent the word "filtos"."""
    status = {
        "content": (
            "<p>Pro-tip filters for using Mastodon nowadays in order to avoid an "
            "infinite eternal monolithic thread. :p (Can't remember why I had goose</p>"
        )
    }
    text = mastodon._status_text(status, max_chars=120)
    assert text.endswith("thread.")


def test_tidy_post_strips_a_lone_hash():
    assert mastodon._tidy_post("Uma frase. #") == "Uma frase."


def test_persona_comes_from_the_admin_setting(monkeypatch):
    import src.settings_store as store

    monkeypatch.setattr(store, "get_persona", lambda: "  VOZ CONFIGURADA  ")
    assert mastodon._persona() == "VOZ CONFIGURADA"


def test_persona_failure_does_not_block_a_post(monkeypatch):
    import src.settings_store as store

    def boom():
        raise RuntimeError("db indisponível")

    monkeypatch.setattr(store, "get_persona", boom)
    assert mastodon._persona() == ""


def test_prompt_carries_the_subject_and_the_persona():
    prompt = mastodon._build_prompt(
        rag="memoria",
        subject="[#caturday] Um gato de bronze dorme sobre o livro de receitas",
        framing="angulo",
        persona="VOZ FRIA E AUSTERA",
    )

    assert "VOZ FRIA E AUSTERA" in prompt
    assert "Um gato de bronze" in prompt
    assert "matéria-prima" in prompt
    assert "A VOZ vem da persona" in prompt


def test_prompt_does_not_show_the_recent_posts():
    """2026-11-18: showing them as "NÃO repetir" taught the model to copy them."""
    prompt = mastodon._build_prompt(
        rag="", subject="GTA VI adiado", framing="angulo", persona="P"
    )
    assert OLD_POST not in prompt
    assert "Posts recentes" not in prompt
    assert "NÃO repitas" not in prompt


def test_prompt_says_the_persona_binds_the_content():
    prompt = mastodon._build_prompt("", "GTA VI adiado", "angulo", persona="P")
    assert "vinculativa também no conteúdo" in prompt


def test_hashtag_only_entries_are_not_subjects():
    """2026-11-18: a tag-only entry made the model invent veal from bread."""
    assert not mastodon._has_prose("https:// #ParkerHouseRolls #Vegan")
    assert not mastodon._has_prose("#Nintendo #WiiU #Switch #SatoruIwata")
    assert not mastodon._has_prose("ical-copies-of-gta-vi-can-allegedly-be-redeemed")
    assert mastodon._has_prose("GTA VI adiado outra vez")


def test_persona_without_an_ethics_clause_gets_no_stance():
    assert mastodon._persona_stance("VOZ FRIA E AUSTERA") == ""


def test_persona_with_vegan_ethics_gets_an_abolitionist_stance():
    stance = mastodon._persona_stance(
        "Express vegan and abolitionist ethics as self-evident realities"
    )
    assert "abolicionista" in stance
    assert "sermão" in stance
    assert "nunca afirmes que algo vegan" in stance.lower()


def test_prompt_carries_the_position_and_asks_for_it():
    prompt = mastodon._build_prompt(
        "memoria",
        "GTA VI adiado",
        "angulo",
        persona="P",
        stance="A exploração animal não se debate.",
    )
    assert "POSIÇÃO" in prompt
    assert "A exploração animal não se debate." in prompt
    assert "afirma a POSIÇÃO como facto consumado" in prompt
    assert "duas partes" in prompt


def test_stance_check_catches_a_post_that_ignores_the_position():
    assert not mastodon._asserts_stance(
        "A linha do tempo desenrola-se em fios finos. O filtro corta o eco."
    )
    assert mastodon._asserts_stance(
        "O filtro corta o eco — a exploração animal não é uma opinião."
    )


def test_generation_rejects_a_post_that_ignores_the_position(monkeypatch):
    """2026-11-18: a subject that can carry the position, and a post without it."""
    _stub_sources(
        monkeypatch, recent=[], subjects=["Carne de laboratório", "Um gato"]
    )
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 2)
    monkeypatch.setattr(
        mastodon,
        "_persona",
        lambda: "Express vegan and abolitionist ethics as self-evident realities",
    )

    monkeypatch.setattr(
        mastodon, "_generate_once", lambda _prompt: "A máquina lava a roupa em silêncio."
    )

    assert mastodon._generate_reflective_post() == ""


def test_generation_does_not_demand_the_position_from_an_unrelated_subject(monkeypatch):
    """Owner, 2026-11-18: the position when the subject allows it, not always."""
    _stub_sources(monkeypatch, recent=[], subjects=["GTA VI adiado"])
    monkeypatch.setattr(
        mastodon,
        "_persona",
        lambda: "Express vegan and abolitionist ethics as self-evident realities",
    )
    text = "O jogo foi adiado outra vez. Ninguém explica a data nova."
    prompts = []

    def fake_generate(prompt):
        prompts.append(prompt)
        return text

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    assert mastodon._generate_reflective_post() == text
    assert "POSIÇÃO" not in prompts[0]


def test_generation_rejects_inverted_vegan_claim(monkeypatch):
    _stub_sources(monkeypatch, recent=[], subjects=["Carne de laboratório", "Um gato"])
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 2)
    monkeypatch.setattr(
        mastodon,
        "_persona",
        lambda: "Express vegan and abolitionist ethics as self-evident realities",
    )
    monkeypatch.setattr(
        mastodon,
        "_generate_once",
        lambda _p: "O mercado vegan é uma continuidade da exploração animal.",
    )
    assert mastodon._generate_reflective_post() == ""


def test_trends_scope_global_uses_federated_instance(monkeypatch):
    monkeypatch.setattr(mastodon, "TRENDS_ENABLED", True)
    monkeypatch.setattr(mastodon, "TRENDS_SCOPE", "global")
    monkeypatch.setattr(mastodon, "TRENDS_GLOBAL_URL", "https://fed.example")
    monkeypatch.setattr(mastodon, "INSTANCE_URL", "https://local.example")

    calls = []

    def fake(base, limit=8):
        calls.append((base, limit))
        return ["vegan"] if "fed.example" in base else ["localtag"]

    monkeypatch.setattr(mastodon, "_fetch_trending_tags_from", fake)
    assert mastodon._fetch_trending_tags(limit=5) == ["vegan"]
    assert calls == [("https://fed.example", 5)]


def test_trends_scope_both_merges_global_then_local(monkeypatch):
    monkeypatch.setattr(mastodon, "TRENDS_ENABLED", True)
    monkeypatch.setattr(mastodon, "TRENDS_SCOPE", "both")
    monkeypatch.setattr(mastodon, "TRENDS_GLOBAL_URL", "https://fed.example")
    monkeypatch.setattr(mastodon, "INSTANCE_URL", "https://local.example")

    def fake(base, limit=8):
        return ["News", "Vegan"] if "fed.example" in base else ["vegan", "porto"]

    monkeypatch.setattr(mastodon, "_fetch_trending_tags_from", fake)
    assert mastodon._fetch_trending_tags(limit=8) == ["News", "Vegan", "porto"]


def test_generation_asks_for_the_position_when_the_subject_carries_it(monkeypatch):
    _stub_sources(monkeypatch, recent=[], subjects=["Carne de laboratório"])
    monkeypatch.setattr(
        mastodon,
        "_persona",
        lambda: "Express vegan and abolitionist ethics as self-evident realities",
    )
    prompts = []
    text = "A carne cresce em cubas de aço. A exploração animal não é uma opinião."

    def fake_generate(prompt):
        prompts.append(prompt)
        return text

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    assert mastodon._generate_reflective_post() == text
    assert "POSIÇÃO" in prompts[0]


def test_generation_keeps_a_post_that_asserts_the_position(monkeypatch):
    _stub_sources(monkeypatch, recent=[], subjects=["GTA VI adiado"])
    monkeypatch.setattr(
        mastodon,
        "_persona",
        lambda: "Express vegan and abolitionist ethics as self-evident realities",
    )
    text = "O filtro corta o eco. A exploração animal não é uma opinião."
    monkeypatch.setattr(mastodon, "_generate_once", lambda _prompt: text)

    assert mastodon._generate_reflective_post() == text


def test_prompt_without_a_position_says_nothing_about_it():
    prompt = mastodon._build_prompt("", "GTA VI adiado", "angulo", persona="P")
    assert "POSIÇÃO (da persona" not in prompt


def test_generation_passes_the_persona_position(monkeypatch):
    _stub_sources(monkeypatch, recent=[], subjects=["Carne de laboratório"])
    monkeypatch.setattr(
        mastodon,
        "_persona",
        lambda: "Express vegan and abolitionist ethics as self-evident realities",
    )

    prompts = []

    def fake_generate(prompt):
        prompts.append(prompt)
        return NEW_POST

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    mastodon._generate_reflective_post()

    assert "POSIÇÃO" in prompts[0]
    assert "abolicionista" in prompts[0]


def test_subject_menu_drops_entries_with_no_text():
    """2026-11-18: a tag-only entry made the model invent veal from bread."""
    menu = mastodon._subject_menu(
        [("vegan", ["https:// #ParkerHouseRolls #Vegan", "Pão de forma"])],
        ["#Nintendo #WiiU #Switch #SatoruIwata", "GTA VI adiado"],
    )
    assert menu == ["[#vegan] Pão de forma", "[timeline local] GTA VI adiado"]


def test_subjects_are_ranked_by_how_little_they_repeat_recent_posts():
    recent = ["A serra corta madeira e a superfície fica quente."]
    menu = [
        "[timeline local] A serra corta madeira e a superfície fica quente",
        "[timeline local] GTA VI adiado outra vez",
    ]
    ranked = mastodon._rank_subjects(menu, recent)
    assert ranked[0].endswith("GTA VI adiado outra vez")


def test_subjects_that_can_carry_the_position_are_ranked_first():
    """Owner, 2026-11-18: the position when the subject allows it."""
    menu = [
        "[timeline local] GTA VI adiado outra vez",
        "[timeline local] Carne de laboratório chega ao mercado",
    ]
    ranked = mastodon._rank_subjects(menu, [])
    assert "Carne de laboratório" in ranked[0]


def test_only_animal_and_food_subjects_carry_the_position():
    assert mastodon._carries_stance("[timeline local] Carne de laboratório")
    assert mastodon._carries_stance("[#vegan] Francesinha no Porto")
    assert mastodon._carries_stance("[timeline local] O preço do leite")
    assert not mastodon._carries_stance("[timeline local] GTA VI adiado")
    assert not mastodon._carries_stance("[timeline local] Filtros para o Mastodon")
    # "vaca" is the start of "vacation": boundaries matter.
    assert not mastodon._carries_stance("[timeline local] Summer vacation plans")


def test_prompt_without_research_says_so():
    prompt = mastodon._build_prompt("", "", "angulo")
    assert "(sem assunto pesquisado — parte de uma memória)" in prompt
    assert "(sem persona configurada)" in prompt


def test_overlap_is_high_for_a_reworded_recent_post():
    recent = ["A sombra do gato alonga-se pela parede enquanto o mundo espera."]
    assert mastodon._overlap_with_recent(
        "A sombra do gato alonga-se pela parede enquanto tudo espera.", recent
    ) > 0.5


def test_overlap_is_low_for_an_unrelated_post():
    recent = ["A sombra do gato alonga-se pela parede enquanto o mundo espera."]
    assert mastodon._overlap_with_recent(NEW_POST, recent) < 0.2


def test_prompt_keeps_the_cliche_ban_and_the_subject():
    prompt = mastodon._build_prompt(
        rag="memoria",
        subject="[timeline local] GTA VI adiado outra vez",
        framing="Parte de um objecto comum.",
    )
    assert "GTA VI adiado outra vez" in prompt
    assert "Evita as imagens gastas" in prompt and "relógio" in prompt
    assert "ferrugem" in prompt


def test_prompt_without_a_subject_does_not_emit_empty_headers():
    prompt = mastodon._build_prompt("", "", "angulo")
    assert "(sem tendências)" not in prompt
    assert "(nenhum)" not in prompt
    assert "(sem assunto pesquisado" in prompt


def test_recent_posts_roundtrip_uses_the_configured_path(tmp_path, monkeypatch):
    path = tmp_path / "recent.json"
    monkeypatch.setattr(mastodon, "RECENT_POSTS_PATH", str(path))

    mastodon._remember_post(NEW_POST)
    assert mastodon._read_recent_posts() == [NEW_POST]

    mastodon._remember_post(OLD_POST)
    assert mastodon._read_recent_posts()[0] == OLD_POST
    assert len(mastodon._read_recent_posts()) == 2


def test_recent_posts_are_capped(tmp_path, monkeypatch):
    path = tmp_path / "recent.json"
    monkeypatch.setattr(mastodon, "RECENT_POSTS_PATH", str(path))
    for i in range(mastodon.RECENT_POSTS_KEEP + 5):
        mastodon._remember_post(f"post {i}")
    assert len(mastodon._read_recent_posts()) == mastodon.RECENT_POSTS_KEEP


def test_memory_snippet_drops_the_accounts_own_cliches(monkeypatch):
    """The RAG index contains the bot's old posts; they must not prime it."""
    import data_utils

    monkeypatch.setattr(
        data_utils,
        "retrieve_from_rag",
        lambda *_args, **_kwargs: "O tempo e a sombra do relógio\nUm gato dorme na cadeira",
    )

    snippet = mastodon._memory_snippet()
    assert "gato" in snippet
    assert "sombra" not in snippet and "relógio" not in snippet


def test_memory_snippet_drops_json_chunks(monkeypatch):
    """2026-11-18: the model copied a chunk's "tags" as post hashtags."""
    import data_utils

    monkeypatch.setattr(
        data_utils,
        "retrieve_from_rag",
        lambda *_args, **_kwargs: (
            '{"tags": ["ética animal", "indústria musical"], "facts": ["..."]}\n'
            "Um gato dorme na cadeira"
        ),
    )

    snippet = mastodon._memory_snippet()
    assert "gato" in snippet
    assert "ética animal" not in snippet
    assert '"tags"' not in snippet


def test_tidy_post_strips_hashtags_the_model_copied():
    raw = "O filtro corta o eco. #eticaanimal #vegan"
    assert mastodon._tidy_post(raw) == "O filtro corta o eco."


def _stub_sources(monkeypatch, recent=None, with_tags=False, subjects=None):
    monkeypatch.setattr(mastodon, "_memory_snippet", lambda: "memoria")
    monkeypatch.setattr(mastodon, "_fetch_trending_tags", lambda: ["caturday"])
    monkeypatch.setattr(
        mastodon, "_fetch_local_subjects", lambda: subjects or ["GTA VI"]
    )
    monkeypatch.setattr(mastodon, "_fetch_trend_research", lambda _tags: [])
    monkeypatch.setattr(mastodon, "_persona", lambda: "PERSONA FIXA")
    monkeypatch.setattr(mastodon, "_recent_posts", lambda: recent or [])
    if not with_tags:
        monkeypatch.setattr(mastodon, "_append_theme_tags", lambda text, *a, **k: text)


def test_generation_researches_the_trends_once(monkeypatch):
    """Research is paid for once per post, not once per candidate."""
    _stub_sources(monkeypatch, recent=[OLD_POST])
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 2)
    monkeypatch.setattr(mastodon, "TRENDS_SCOPE", "local")
    monkeypatch.setattr(mastodon, "INSTANCE_URL", "https://local.example")

    researched = []

    def fake_research(tags):
        researched.append(list(tags))
        return [("caturday", ["Um gato de bronze dorme sobre o livro de receitas"])]

    monkeypatch.setattr(mastodon, "_fetch_trend_research", fake_research)

    prompts = []

    def fake_generate(prompt):
        prompts.append(prompt)
        return NEW_POST

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    assert mastodon._generate_reflective_post() == NEW_POST
    assert researched == [["caturday"]]
    assert "gato de bronze" in prompts[0]
    assert "PERSONA FIXA" in prompts[0]


def test_generation_retries_past_a_cliche_candidate(monkeypatch):
    """One cliché candidate must not become the post when material is left."""
    _stub_sources(
        monkeypatch, recent=[], subjects=["GTA VI adiado", "Um gato de bronze"]
    )
    monkeypatch.setattr(mastodon, "TRENDS_SCOPE", "local")
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 2)

    worse = "O tempo e a sombra do relógio. O rio e o silêncio."
    texts = iter([worse, NEW_POST])
    calls = []

    def fake_generate(prompt):
        calls.append(prompt)
        return next(texts)

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    assert mastodon._generate_reflective_post() == NEW_POST
    assert len(calls) == 2


def test_generation_stops_at_the_first_clean_candidate(monkeypatch):
    """A clean first try must not pay for more LLM calls."""
    _stub_sources(monkeypatch, recent=[OLD_POST])
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 2)

    calls = []

    def fake_generate(prompt):
        calls.append(prompt)
        return NEW_POST

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    assert mastodon._generate_reflective_post() == NEW_POST
    assert len(calls) == 1


def test_generation_keeps_the_least_cliche_when_all_fail(monkeypatch):
    """Silence is worse than an imperfect post: pick the least bad one."""
    _stub_sources(monkeypatch, recent=[])
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 1)

    worse = "O tempo e a sombra do relógio. O rio e o silêncio."
    monkeypatch.setattr(mastodon, "_generate_once", lambda _prompt: worse)

    assert mastodon._generate_reflective_post() == worse


def test_generation_refuses_to_repeat_a_recent_post(monkeypatch):
    """An exact repeat (overlap=1.0) must never be published again."""
    duplicate = "A regra da serra é simples: corta-se apenas o que não pode ser regenerado."
    _stub_sources(
        monkeypatch, recent=[duplicate], subjects=["GTA VI adiado", "Um gato de bronze"]
    )
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 1)

    calls = []

    def fake_generate(_prompt):
        calls.append(1)
        return duplicate

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    assert mastodon._generate_reflective_post() == ""
    # One attempt per available subject, and no second attempt on the same one.
    assert len(calls) == 2


def test_generation_switches_subject_after_a_copy(monkeypatch):
    """A copy changes the subject, not just the framing of the same prompt."""
    duplicate = "A regra da serra é simples: corta-se apenas o que não pode ser regenerado."
    _stub_sources(
        monkeypatch, recent=[duplicate], subjects=["GTA VI adiado", "Um gato de bronze"]
    )
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 1)

    prompts = []
    texts = iter([duplicate, NEW_POST])

    def fake_generate(prompt):
        prompts.append(prompt)
        return next(texts)

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    assert mastodon._generate_reflective_post() == NEW_POST
    assert "GTA VI adiado" in prompts[0]
    assert "GTA VI adiado" not in prompts[1]
    assert "gato de bronze" in prompts[1]


def test_generation_accepts_a_fresh_post_after_duplicates(monkeypatch):
    """A duplicate candidate is discarded when a different one appears."""
    duplicate = "A regra da serra é simples: corta-se apenas o que não pode ser regenerado."
    _stub_sources(
        monkeypatch, recent=[duplicate], subjects=["GTA VI adiado", "Um gato de bronze"]
    )
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 1)

    texts = iter([duplicate, NEW_POST])
    monkeypatch.setattr(mastodon, "_generate_once", lambda _prompt: next(texts))

    assert mastodon._generate_reflective_post() == NEW_POST


def test_entry_hashtags_name_only_the_chosen_research_entry():
    assert mastodon._entry_hashtags("[#SilentSunday] neve na serra") == "#silentsunday"


def test_entry_hashtags_sanitize_and_skip_blocked_tags():
    assert mastodon._entry_hashtags("[#café-au-lait] neve na serra") == "#cafeaulait"
    assert mastodon._entry_hashtags("[#GazaVerified] manifestação na praça") == ""


def test_entry_hashtags_read_the_chosen_local_subject():
    assert mastodon._entry_hashtags("Pão #ParkerHouseRolls #Vegan") == "#parkerhouserolls #vegan"


def test_entry_hashtags_are_empty_when_the_subject_has_no_tag():
    assert mastodon._entry_hashtags("Nesta ida a Sintra ficamos alojados") == ""


def test_append_theme_tags_respects_length():
    text = "x" * 495
    tagged = mastodon._append_theme_tags(text, "[#linux] kernel", max_len=500)
    assert tagged.endswith(" #linux")
    assert len(tagged) <= 500


def test_hashtags_follow_the_chosen_subject_not_the_researched_trend(monkeypatch):
    """2026-11-25: #cat was in the research, #bonsai was the actual subject."""
    _stub_sources(monkeypatch, recent=[OLD_POST], with_tags=True)
    monkeypatch.setattr(mastodon, "_fetch_trending_tags", lambda: ["cat"])
    monkeypatch.setattr(
        mastodon,
        "_fetch_trend_research",
        lambda _tags: [("cat", ["Um gato preto dorme no sofá da casa"])],
    )
    monkeypatch.setattr(
        mastodon,
        "_fetch_local_subjects",
        lambda: ["Nesta ida a Sintra ficamos no Museu do Bonsai #Bonsai"],
    )
    monkeypatch.setattr(
        mastodon,
        "_rank_subjects",
        lambda menu, _recent: [
            "[#cat] Um gato preto dorme no sofá da casa",
            "[timeline local] Nesta ida a Sintra ficamos no Museu do Bonsai #Bonsai",
        ],
    )
    texts = iter([OLD_POST, NEW_POST])
    monkeypatch.setattr(mastodon, "_generate_once", lambda _prompt: next(texts))

    result = mastodon._generate_reflective_post()

    assert result == f"{NEW_POST} #bonsai"
    assert "#cat" not in result


def test_generation_appends_theme_hashtags(monkeypatch):
    _stub_sources(monkeypatch, with_tags=True)
    monkeypatch.setattr(
        mastodon,
        "_fetch_trend_research",
        lambda _tags: [("silentsunday", ["neve na serra"])],
    )
    monkeypatch.setattr(mastodon, "_generate_once", lambda _prompt: NEW_POST)

    result = mastodon._generate_reflective_post()

    assert result.startswith(NEW_POST)
    assert result.rstrip().endswith("#silentsunday")


def test_local_subjects_skip_replies(monkeypatch):
    """A reply is context for someone else's thread, not a subject."""
    _fake_http(
        monkeypatch,
        [
            [
                {
                    "account": {"acct": "seyon"},
                    "in_reply_to_id": "117631182292338357",
                    "content": "<p>Para quem quiser seguir um puré mais soturno</p>",
                },
                {"account": {"acct": "seyon"}, "content": "<p>GTA VI adiado</p>"},
            ]
        ],
    )
    assert mastodon._fetch_local_subjects() == ["GTA VI adiado"]


def test_local_subjects_skip_manual_reactions(monkeypatch):
    """A "RE:" post is a reaction, even when it is not a real reply."""
    _fake_http(
        monkeypatch,
        [
            [
                {
                    "account": {"acct": "seyon"},
                    "content": "<p>RE: https://exemplo/1 Para quem quiser seguir</p>",
                },
                {"account": {"acct": "seyon"}, "content": "<p>GTA VI adiado</p>"},
            ]
        ],
    )
    assert mastodon._fetch_local_subjects() == ["GTA VI adiado"]


def test_english_war_subjects_are_blocked():
    subject = "Second world war started after the meeting of the two biggest"
    assert mastodon._blocked_subject(subject)
    assert not mastodon._blocked_subject("software livre para todos")


VEAL_YESTERDAY = (
    "A cor do puro é um sinal sem eco. A camada da vitela desaparece com o toque "
    "suave dos dedos — não há rastro, apenas uma transição invisível para a "
    "superfície que nunca foi. Nenhum som se eleva da carne. #parkerhouserolls #vegan"
)
VEAL_TODAY = (
    "A vitela está quase acabada. A superfície do pão é suave como o toque dos "
    "dedos — não há rastro, apenas uma transição invisível para a carne que nunca "
    "foi. Nenhum som se eleva da massa. #vegan"
)


def test_a_reworded_previous_post_is_caught_as_a_copied_phrase():
    """2026-11-18: 0.75 word overlap, but a whole clause reused verbatim."""
    assert mastodon._overlap_with_recent(VEAL_TODAY, [VEAL_YESTERDAY]) < 0.80
    assert mastodon._copied_phrase(VEAL_TODAY, [VEAL_YESTERDAY])


def test_distinct_posts_share_no_phrase():
    assert mastodon._copied_phrase(NEW_POST, [OLD_POST, VEAL_YESTERDAY]) == ""


def test_generation_refuses_a_paraphrase_of_a_recent_post(monkeypatch):
    _stub_sources(monkeypatch, recent=[VEAL_YESTERDAY])
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 1)
    monkeypatch.setattr(mastodon, "_generate_once", lambda _prompt: VEAL_TODAY)

    assert mastodon._generate_reflective_post() == ""


def test_a_theme_already_in_the_history_is_not_researched_again(monkeypatch):
    """The hashtags on a post record what fed it; those themes are spent."""
    _stub_sources(monkeypatch, recent=[VEAL_YESTERDAY])
    monkeypatch.setattr(mastodon, "_fetch_trending_tags", lambda: ["vegan", "linux"])
    monkeypatch.setattr(mastodon, "_generate_once", lambda _prompt: NEW_POST)

    researched = []

    def fake_research(tags):
        researched.append(list(tags))
        return []

    monkeypatch.setattr(mastodon, "_fetch_trend_research", fake_research)

    mastodon._generate_reflective_post()

    assert researched == [["linux"]]


def test_a_subject_that_echoes_a_recent_post_is_dropped(monkeypatch):
    _stub_sources(monkeypatch, recent=[VEAL_YESTERDAY])
    monkeypatch.setattr(
        mastodon,
        "_fetch_local_subjects",
        lambda: ["A vitela do pão vegan com toque de dedos", "GTA VI adiado"],
    )

    prompts = []

    def fake_generate(prompt):
        prompts.append(prompt)
        return NEW_POST

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    mastodon._generate_reflective_post()

    assert "GTA VI adiado" in prompts[0]
    assert "toque de dedos" not in prompts[0]


def test_generation_drops_hashtag_only_subjects(monkeypatch):
    _stub_sources(monkeypatch, recent=[])
    monkeypatch.setattr(
        mastodon,
        "_fetch_local_subjects",
        lambda: ["https:// #ParkerHouseRolls #Vegan", "GTA VI adiado"],
    )

    prompts = []

    def fake_generate(prompt):
        prompts.append(prompt)
        return NEW_POST

    monkeypatch.setattr(mastodon, "_generate_once", fake_generate)

    mastodon._generate_reflective_post()

    assert "ParkerHouseRolls" not in prompts[0]
    assert "GTA VI adiado" in prompts[0]


def test_generation_returns_empty_when_the_model_gives_nothing(monkeypatch):
    _stub_sources(monkeypatch)
    monkeypatch.setattr(mastodon, "POST_CANDIDATES", 1)
    monkeypatch.setattr(mastodon, "_generate_once", lambda _prompt: "")

    assert mastodon._generate_reflective_post() == ""


def test_publishing_records_the_post(monkeypatch):
    """A post that is not remembered is a post tomorrow will repeat."""
    remembered = []

    class _Response:
        status_code = 200

    class _Client:
        def __init__(self, **_kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_exc):
            return False

        async def post(self, *_args, **_kwargs):
            return _Response()

    monkeypatch.setattr(mastodon, "ACCESS_TOKEN", "token")
    monkeypatch.setattr(mastodon.httpx, "AsyncClient", _Client)
    monkeypatch.setattr(mastodon, "_remember_post", remembered.append)

    import asyncio

    assert asyncio.run(mastodon._post_status(NEW_POST)) is True
    assert remembered == [NEW_POST]


def test_tidy_post_strips_quotes_leftover_from_source():
    raw = 'A frase repete-se: "Hey, você, na capa de pelo, cala a boca." E fica.'
    assert '"' not in mastodon._tidy_post(raw)
    assert mastodon._tidy_post(raw) == (
        "A frase repete-se: Hey, você, na capa de pelo, cala a boca. E fica."
    )


def test_foreign_language_leak_catches_mixed_english():
    leak = mastodon._foreign_language_leak("Hey, você, na capa de pelo, cala a boca.")
    assert "hey" in leak


def test_foreign_language_leak_ignores_portuguese():
    assert mastodon._foreign_language_leak(
        "A voz do gato ecoa no silêncio da sala e repete o gesto."
    ) == ""


def test_subject_leak_catches_copied_source_phrase():
    subject = "[#caturday] When my BFf's cat does something annoying she says knock it off"
    text = "When my BFf cat does something annoying she says knock it off na sala."
    assert mastodon._subject_leak(text, subject) != ""


def test_generation_rejects_foreign_language_leak(monkeypatch):
    _stub_sources(monkeypatch, with_tags=True)
    monkeypatch.setattr(
        mastodon, "_fetch_trending_tags", lambda: ["caturday"]
    )
    monkeypatch.setattr(
        mastodon,
        "_fetch_trend_research",
        lambda _tags: [
            ("caturday", [
                "When my BFf’s cat does something annoying she says",
                "A sleepy cat on a warm chair in the afternoon",
            ])
        ],
    )
    monkeypatch.setattr(mastodon, "_recent_posts", lambda: [])

    texts = iter(
        [
            'A voz do gato ecoa. "Hey, you, in the fur coat, knock it off." Eco vazio.',
            "O pelo do gato guarda o cheiro da madeira da cadeira. "
            "A garra marca o pano e solta um fio solto.",
        ]
    )
    monkeypatch.setattr(mastodon, "_generate_once", lambda _prompt: next(texts))

    result = mastodon._generate_reflective_post()

    assert "Hey" not in result
    assert "madeira da cadeira" in result
