"""Match the interactive studies on the homepage to the published responses."""

import base64
import json
import re
from hashlib import sha256
from pathlib import Path
from statistics import correlation, mean

import numpy as np
import pytest
from sklearn.metrics import adjusted_rand_score


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
STUDIES = DOCS / "studies"
EVIDENCE = ROOT / "src/llm2bio/data/evidence"


def read(path):
    return path.read_text(encoding="utf-8")


def records(task, field):
    """The viewers include their data locally so they also work without a server."""
    js = read(STUDIES / f"{task}.js")
    return json.JSONDecoder().raw_decode(js.split(f"const {field} = ", 1)[1])[0]


def evidence(task):
    return json.loads(read(EVIDENCE / f"{task}.json"))


def test_studies_are_in_the_document_with_links_to_inputs_results_and_papers():
    page = read(DOCS / "index.html")
    sections = ["gallery", "studies", "method", "explore"]
    nav = page.split('id="nav"', 1)[1].split("</nav>", 1)[0]
    assert re.findall(r'href="#([^"]+)"', nav)[:4] == sections
    assert re.findall(r'<section [^>]*id="([^"]+)"', page)[:5] == ["top", *sections]
    assert "02 &nbsp; / &nbsp; Interactive studies" in page
    assert "03 &nbsp; / &nbsp; How LLM2Bio differs" in page
    section = page.split('id="studies"', 1)[1].split("</section>", 1)[0]
    articles = section.split('<article class="s3-case"')[1:]
    order = ["t03", "t06", "t04", "t17", "t21", "t38", "t19"]
    for i, (task, article) in enumerate(zip(order, articles, strict=True), 1):
        assert f'data-task="{task}"' in article.split(">", 1)[0]
        assert f"<span>2.{i}</span>" in article
        assert f'href="#input-{task}"' in article and f'href="#{task}"' in article
        header = article.split("</h3>", 1)[1].split("<p>", 1)[0]
        assert 'class="s3-refs"' in header and 'href="https://doi.org/' in header
        assert ('id="flow"' if task == "t19" else f'id="demo-{task}"') in article
    assert '<div id="old-grid" hidden' not in section
    assert len(set(re.findall(r' id="([^"]+)"', page))) == page.count(' id="')
    for path in [*STUDIES.glob("*.css"), *STUDIES.glob("*.js")]:
        version = sha256(path.read_bytes()).hexdigest()[:10]
        assert page.count(f'studies/{path.name}?v={version}"') == 1, path.name


def test_registration_separates_the_control_from_the_six_scored_pairs():
    js = read(STUDIES / "t03.js")
    control = records("t03", "control")
    assert control["a"] == control["b"] == 151669
    assert control["forward"] == [-31, 0.89, 39, -24]
    assert [control[k] for k in ("angle", "scale", "dx", "dy")] == [30.9, 1.126, -52, 0]
    # Check the replay against the positions encoded to 1/64 of a grid unit.
    raw = base64.b64decode(re.search(r"151669: '([^']+)'", js)[1])
    xy = np.frombuffer(raw, dtype="<u2").reshape(-1, 4)[:, :2] / 64 - 500
    assert len(xy) == 3661

    def transform(points, angle, scale, dx, dy):
        a = np.deg2rad(angle)
        c, s = np.cos(a), np.sin(a)
        return scale * points @ np.array([[c, s], [-s, c]]) + [dx, dy]

    before = transform(xy, *control["forward"])
    after = transform(before, *(control[k] for k in ("angle", "scale", "dx", "dy")))
    for coords, key in ((before, "before"), (after, "after")):
        rmse = np.sqrt(np.mean(np.sum((xy - coords) ** 2, axis=1)))
        assert rmse == pytest.approx(control[key], abs=0.001)
    pairs = re.findall(r"n: (\d+), before: \d+, after: (\d+)", js)
    menu = records("t03", "menuOrder")
    assert sorted(menu) == list(range(6))
    sections = re.findall(r"{a: (\d+), b: (\d+), angle:", js)
    assert sections[menu[0]] == ("151509", "151510")
    assert sections[menu[-1]] == ("151670", "151671")
    assert len(pairs) == 6
    assert [int(hit) / int(n) for n, hit in pairs] == pytest.approx(evidence("t03")["model"])


def test_cortical_maps_score_the_labeled_spots():
    js = read(STUDIES / "t04.js")
    sections = json.JSONDecoder().raw_decode(js.rsplit("\n)(", 1)[1])[0]
    assert len(sections) == 8
    n = 0
    for block, ari in zip(sections.values(), evidence("t04")["model"], strict=True):
        labels = np.frombuffer(base64.b64decode(block["data"]), dtype=np.uint8)[13::14]
        labels = labels[(labels & 15) != 0]
        n += len(labels)
        assert adjusted_rand_score(labels & 15, labels >> 4) == pytest.approx(ari)
        assert block["ari"] == pytest.approx(ari)
    assert n == 33086


def test_islet_profiles_match_the_input_table_and_published_labels():
    genes = records("t06", "genes")
    assert len(set(genes)) == 32
    assert not set(genes) & {"INS", "GCG", "PPY", "SST"}
    profiles = np.array(records("t06", "profiles"))
    assert profiles.shape == (96, 36)
    # The exhibit follows the four query pages. The archive permutes cell order.
    order = np.random.default_rng(128048).permutation(96)
    for col, name in [(2, "model"), (3, "target")]:
        assert profiles[order, col].tolist() == evidence("t06")[name]
    table = read(DOCS / "inputs/t06/prompt.txt").split("row\t")[1].strip().splitlines()
    assert table[0].split("\t") == genes
    z = [[float(value) for value in row.split("\t")[1:]] for row in table[1:]]
    np.testing.assert_allclose(profiles[:24, 4:] / 100, z)


def test_histology_predictions_reproduce_each_patient_score():
    js = read(STUDIES / "t17.js")
    sections = js.split("windows: ")[1:]
    assert len(sections) == 6
    for raw, score in zip(sections, evidence("t17")["model"], strict=True):
        windows = json.JSONDecoder().raw_decode(raw)[0]
        assert len(windows) == 16
        predictions = [row[3] for row in windows]
        measurements = [row[4] for row in windows]
        assert mean(correlation(a, b) for a, b in zip(zip(*predictions), zip(*measurements), strict=True)) == pytest.approx(score)


def test_super_resolution_weights_reproduce_all_per_field_errors():
    fields = records("t21", "fields")
    assert len(fields) == 217
    for gene, group in enumerate(evidence("t21-model")["groups"]):
        for field, error in zip(fields, group["model"], strict=True):
            _, guides, targets, weights = field
            assert len(guides) == 29
            observed = np.array(targets[gene])
            w = np.array(weights[gene])
            assert w.shape == observed.shape == (4,)
            assert (w.sum() == 0) == (observed.sum() == 0)
            estimate = w * observed.sum() / (w.sum() or 1)
            assert ((estimate - observed) ** 2).sum() == pytest.approx(error)


def test_ion_maps_show_both_readings_and_the_matched_measurements():
    pairs = records("t38", "pairs")
    assert len(pairs) == 61
    assert all(len(rna) == 10 for _, rna, _ in pairs)
    for i, group in enumerate(evidence("t38-model")["groups"]):
        reading, peak = divmod(i, 3)
        for column, name in [(reading, "model"), (2, "target")]:
            signs = [row[2][peak][column] for row in pairs]
            assert set(signs) == {"U", "D"}
            assert [int(sign == "U") for sign in signs] == group[name]
