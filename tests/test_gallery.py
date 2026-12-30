"""Offline checks for the public task guide, gallery and interactive data."""

import csv
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src/llm2bio/data"
SITE = ROOT / "docs"
GALLERY = SITE / "assets/gallery"


def read(path):
    return path.read_text(encoding="utf-8")


def terms(text):
    return {word.removesuffix("s") for word in re.findall(r"\w+", text.casefold())}


def js_data(path, name):
    """Read a named JSON literal without running any JavaScript."""
    source = read(path)
    match = re.search(rf"\b{re.escape(name)}\s*=\s*", source)
    if not match:
        raise AssertionError(f"Missing {name} in {path.name}")
    return json.JSONDecoder().raw_decode(source, match.end())[0]


class PageAssets(HTMLParser):
    """Collect locally hosted media, styles, fonts, scripts and data downloads."""

    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key not in {"src", "poster", "href"} or not value:
                continue
            url = urlsplit(value)
            if url.scheme or url.netloc or not url.path:
                continue
            path = Path(unquote(url.path))
            if tag != "a" or path.suffix in {".csv", ".gif", ".mp4", ".png", ".pdf"}:
                self.paths.add(path)


class GalleryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(read(DATA / "results.json"))
        cls.tasks = {row["id"]: row for row in cls.rows}

    def test_browser_and_csv_publish_the_complete_catalog(self):
        self.assertEqual([row["id"] for row in self.rows], [f"t{i:02}" for i in range(1, 24)])
        results = SITE / "assets/results.js"
        self.assertEqual(js_data(results, "L2B_RESULTS"), self.rows)
        layers = json.loads(read(DATA / "evidence/t14.json"))
        self.assertEqual(js_data(results, "L2B_LAYERS"), layers)
        with (SITE / "results.csv").open(encoding="utf-8", newline="") as stream:
            exported = list(csv.DictReader(stream))
        for row, record in zip(self.rows, exported, strict=True):
            with self.subTest(task=row["id"]):
                self.assertEqual(record, {key: str(value) for key, value in row.items()})

    def test_task_guides_link_each_recipe_once(self):
        for relative in ("SOURCES.md", "benchmarks/README.md", "reports/RESULTS.md"):
            guide = ROOT / relative
            links = re.findall(r"\[(T\d{2})\]\(([^)]+)\)", read(guide))
            self.assertCountEqual([task.lower() for task, _ in links], self.tasks, relative)
            for task, href in links:
                with self.subTest(guide=relative, task=task):
                    recipe = ROOT / "benchmarks" / task.lower()
                    self.assertEqual((guide.parent / href).resolve(), recipe)
                    self.assertTrue((recipe / "README.md").is_file())

    def test_reports_cover_the_same_tasks_and_scores(self):
        expected = [(r["id"].upper(), r["title"]) for r in self.rows]
        for report in ("METHODS.md", "RESULTS.md"):
            text = read(ROOT / "reports" / report)
            headings = re.findall(r"^#+ +(T\d{2}) +(?:· +)?(.+)$", text, re.MULTILINE)
            self.assertCountEqual(headings, expected, report)
        results = read(ROOT / "reports/RESULTS.md")
        for task, row in self.tasks.items():
            with self.subTest(task=task):
                line = next(s for s in results.splitlines() if f"[{task.upper()}](" in s)
                direction = {"higher": "↑", "lower": "↓"}[row["direction"]]
                self.assertIn(f"{row['metric']} {direction}", line)
                scores = re.findall(r"\[(-?[\d.]+)\]\(([^)]+)\)", line)
                evidence = DATA / f"evidence/{task}.json"
                for (score, href), key in zip(scores, ("model", "comparison"), strict=True):
                    self.assertAlmostEqual(float(score), row[key], delta=0.00005)
                    self.assertEqual((ROOT / "reports" / href).resolve(), evidence)

    def test_local_assets_are_available_offline(self):
        page = PageAssets()
        page.feed(read(SITE / "index.html"))
        page.close()
        self.assertIn(Path("results.csv"), page.paths)
        self.assertIn(Path("assets/results.js"), page.paths)
        for path in page.paths:
            with self.subTest(asset=str(path)):
                self.assertTrue((SITE / path).is_file())
                self.assertGreater((SITE / path).stat().st_size, 0)

    def test_author_order_affiliations_and_readme_icons(self):
        page = read(SITE / "index.html")
        readme = read(ROOT / "README.md").split("# LLM2Bio", 1)[0]
        block = page.split('<details id="authors"', 1)[1].split("</details>", 1)[0]
        pattern = r"([A-Za-z -]+)<sup>(\d+(?:,\d+)*)(?:,[*])?</sup>"
        names = re.findall(pattern, block)
        self.assertEqual(len(names), 10)
        self.assertEqual(names[0], ("Yinbo Liu", "1"))
        self.assertEqual(names[-1], ("Wen Zhang", "10,11"))
        for source in (block, readme):
            self.assertIn("* Corresponding authors", source)
            self.assertEqual(source.count(",*</sup>"), 2)
            for name, refs, address in (("Yinbo Liu", "1", "yinboliu@whu.edu.cn"),
                                        ("Wen Zhang", "10,11", "zhangw@fau.edu")):
                self.assertIn(f"{name}<sup>{refs},*</sup>", source)
                self.assertIn(f'<a href="mailto:{address}">{name} · {address}</a>', source)
        self.assertEqual(names, [(n.strip(), i) for n, i in re.findall(pattern, readme)])
        self.assertIn('<meta name="author" content="' + ", ".join(n for n, _ in names) + '">', page)
        assigned = {ref for _, refs in names for ref in refs.split(",")}
        units = re.findall(r'<li value="(\d+)"><span>([^<]+)</span> ([^<]+)</li>', block)
        self.assertEqual(assigned, {i for i, _, _ in units})
        self.assertEqual(len(assigned), len(units))
        for i, school, university in units:
            self.assertIn(f"| {i} | {school} | {university} |", readme)
        icons = re.findall(r'src="(docs/assets/icons/[^"]+\.svg)"', readme)
        self.assertEqual(len(set(icons)), 8)
        for icon in icons:
            self.assertTrue(read(ROOT / icon).startswith("<svg "))

    def test_preprint_citation_matches_download_and_project_authors(self):
        page = read(SITE / "index.html")
        paper = read(SITE / "LLM2Bio.bib").strip()
        doi = re.search(r'doi\s*=\s*\{([^}]+)\}', paper)[1]
        self.assertEqual(page.split('<code id="bibtex">')[1].split('</code>')[0], paper)
        self.assertIn(f'<meta name="citation_doi" content="{doi}">', page)
        self.assertIn(f'href="https://doi.org/{doi}"', page.split('<section id="cite"')[1])
        self.assertIn(f'https://doi.org/{doi}', read(ROOT / "README.md"))
        preferred = read(ROOT / "CITATION.cff").split("preferred-citation:")[1]
        self.assertIn(f'doi: "{doi}"', preferred)
        authors = re.findall(r'<meta name="citation_author" content="([^"]+)">', page)
        self.assertEqual(authors, re.search(r'<meta name="author" content="([^"]+)">', page)[1].split(", "))
        self.assertEqual(" ".join(re.search(r'author\s*=\s*\{([^}]+)\}', paper)[1].split()),
                         " and ".join(", ".join(reversed(name.rsplit(" ", 1))) for name in authors))
        for name in ("LLM2Bio.bib", "LLM2Bio-software.bib"):
            self.assertIn(f'href="{name}" download', page)
            self.assertTrue((SITE / name).is_file())
        self.assertNotIn(doi, read(SITE / "LLM2Bio-software.bib"))

    def test_paper_and_brief_survive_page_rebuilds(self):
        page = PageAssets()
        page.feed(read(SITE / "index.html"))
        page.close()
        for name in ("manuscript.pdf", "LLM2Bio-38-Main.pdf", "LLM2Bio-38-Highlights.pdf",
                     "LLM2Bio-23-Manuscript.pdf", "LLM2Bio-brief.pdf", "LLM2Bio-33-Task-Handbook.pdf",
                     "LLM2Bio-Single-Cell-Velocity.pdf", "LLM2Bio-Task-Tokenization.pdf",
                     "LLM2Bio-38-Research-Report.pdf"):
            with self.subTest(document=name):
                self.assertIn(Path(name), page.paths)
                self.assertIn("https://code2bioinformatics.github.io/LLM2Bio/" + name,
                              read(ROOT / "README.md"))
                with (SITE / name).open("rb") as stream:
                    self.assertEqual(stream.read(5), b"%PDF-")
                    stream.seek(-1024, 2)
                    self.assertIn(b"%%EOF", stream.read())

    def test_illustrations_and_captions_follow_catalog_order(self):
        script = SITE / "gallery.js"
        plates = js_data(script, "plates")
        additional = js_data(SITE / "followups.js", "L2B_FOLLOWUPS")
        self.assertEqual([row["id"] for row in additional],
                         [f"t{i}" for i in (*range(24, 38), 39)])
        ids = [*self.tasks, *(row["id"] for row in additional)]
        self.assertCountEqual([p.stem for p in GALLERY.glob("t[0-9][0-9].webp")], ids)
        images = set()
        rows = [*self.rows, *additional]
        for row, plate in zip(rows, plates + [a["plate"] for a in additional], strict=True):
            with self.subTest(task=row["id"]):
                title, source, caption, note = plate
                self.assertTrue(title.strip() and source.strip())
                self.assertTrue(caption.strip() and note.strip())
                if row["id"] in self.tasks:
                    # Gallery titles may be shorter than the benchmark titles.
                    dataset = row["sample"].split(",")[0]
                    self.assertTrue(terms(dataset) & terms(source), source)
                    self.assertTrue(terms(title) & terms(row["title"]), title)
                else:
                    self.assertTrue(row["source"].startswith("https://"))
                    self.assertNotIn("model", row)
                    self.assertTrue(note.endswith("?"))
                image = (GALLERY / f"{row['id']}.webp").read_bytes()
                self.assertEqual(image[:4] + image[8:12], b"RIFFWEBP")
                self.assertEqual(int.from_bytes(image[4:8], "little") + 8, len(image))
                images.add(sha256(image).digest())
        self.assertEqual(len(images), len(ids), "Two tasks share the same illustration")

    def test_public_index_and_filters_agree_with_the_task_board(self):
        with (SITE / "task-index.csv").open(encoding="utf-8", newline="") as stream:
            tasks = list(csv.DictReader(stream))
        self.assertEqual([item["task"] for item in tasks], [f"T{i:02}" for i in (*range(1, 38), 39)])
        self.assertEqual({r["availability"] for r in tasks}, {"Example and benchmark"})
        self.assertEqual(tasks[30]["title"], "Cell division forecasting")
        self.assertNotIn("internal-validation", read(SITE / "index.html"))
        script = SITE / "gallery.js"
        colors = js_data(script, "colors")
        selected = js_data(SITE / "assets/inputs.js", "L2B_INPUTS")
        filters = js_data(script, "filters")
        self.assertEqual(filters[:3], ["All 38", "Highlights", "Follow-ups"])
        self.assertEqual(filters[3:], list(colors))
        self.assertEqual([sum(r["topic"] == k for r in selected) for k in colors], [6, 11, 8, 6, 7])
        for item, entry in zip(tasks, selected, strict=True):
            code = item["task"].lower()
            self.assertEqual(entry["id"], code)
            self.assertEqual(item["topic"], entry["topic"])
            self.assertIn(item["topic"], colors)
            self.assertTrue(item["link"].endswith("#" + code))
            self.assertTrue(item["example"].endswith("#input-" + code))
            self.assertTrue(item["question"].endswith("?"))
        for name in ("LLM2Bio-38-tasks.png", "LLM2Bio-33-tasks.png", "LLM2Bio-method.png"):
            with (SITE / "assets" / name).open("rb") as stream:
                header = stream.read(24)
            self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual([int.from_bytes(header[start:start+4], "big") for start in (16, 20)], [3840, 2160])

    def test_method_diagram_uses_the_recorded_t14_examples(self):
        spots = js_data(SITE / "method.js", "spots")
        self.assertEqual(len(spots), 14)
        self.assertEqual(sum(answer != key for x, y, answer, key in spots), 1)
        self.assertEqual(spots[8], [310, 955, "L6", "WM"])
        for x, y, answer, key in spots:
            self.assertTrue(0 <= x <= 1000 and 0 <= y <= 1000)
            self.assertTrue({answer, key} <= {"L1", "L2", "L3", "L4", "L5", "L6", "WM"})
        workflow = read(SITE / "workflow.js").split("/*wf-data*/",1)[1].split("/*wf-end*/",1)[0]
        t14 = json.loads(workflow)["t14"]
        self.assertEqual([spot[:2] for spot in spots[:5]], [r[:2] for r in t14["table"]])
        self.assertEqual([spot[2] for spot in spots[:5]], t14["output"][0])
        self.assertEqual([spot[3] for spot in spots[:5]], t14["output"][2])

    def check_map(self, actual, original, tolerance=5.01e-9):
        """Allow rounding to eight decimal places when exporting the gallery."""
        total = sum(map(sum, original))
        for row, raw in zip(actual, original, strict=True):
            for value, weight in zip(row, raw, strict=True):
                self.assertGreaterEqual(value, 0)
                self.assertAlmostEqual(value, weight / total, delta=tolerance)

    def test_timeline_reproduces_the_archived_maps(self):
        archive = ROOT / "pipelines/dynamics/data"
        visible = json.loads(read(archive / "visible.json"))
        hidden = json.loads(read(archive / "hidden.json"))
        reader = json.loads(read(archive / "reader.json"))
        timeline = js_data(GALLERY / "grids.js", "TIMELINE")
        days = js_data(SITE / "gallery.js", "days")
        counts = js_data(SITE / "gallery.js", "annotation")
        channels = ("density", "signal_1", "signal_2", "signal_3")
        self.assertEqual(days, sorted(map(int, visible.keys() | hidden.keys())))
        self.assertEqual(reader.keys(), hidden.keys())
        self.assertEqual(len(hidden) * len(channels), self.tasks["t19"]["units"])
        # The estimate panel shows the given inputs on the two endpoint days.
        inputs = visible | reader
        frames = zip(days, counts, timeline["reference"], timeline["estimate"], strict=True)
        for day, count, reference, estimate in frames:
            self.assertTrue((GALLERY / f"day-{day}.webp").is_file())
            for name, measured, shown in zip(channels, reference, estimate, strict=True):
                with self.subTest(day=day, channel=name):
                    self.check_map(shown, inputs[str(day)][name])
                    if str(day) in hidden:
                        self.check_map(measured, hidden[str(day)][name])
                    else:
                        # The given weights were quantized to one part in 10,000.
                        self.check_map(measured, visible[str(day)][name], tolerance=1e-4)
                    self.assertAlmostEqual(sum(map(sum, measured)), 1, delta=1e-6)
                    if name == "density":
                        cells = [[round(p * count) for p in row] for row in measured]
                        self.assertEqual(sum(map(sum, cells)), count)
                        self.check_map(measured, cells)
        # Each channel has one common scale across days and panels.
        self.assertEqual(len(timeline["peak"]), len(channels))
        all_maps = timeline["reference"] + timeline["estimate"]
        for index, peak in enumerate(timeline["peak"]):
            maxima = [max(map(max, frame[index])) for frame in all_maps]
            self.assertAlmostEqual(peak, max(maxima), delta=5.01e-9)

    def test_osmfish_allocations_conserve_each_gene_total(self):
        bins = js_data(SITE / "assets/shares.js", "L2B_SHARES")
        genes = js_data(SITE / "gallery.js", "genes")
        self.assertEqual(genes[1:], ["Gad2", "Aldoc", "Plp1", "Tbr1"])
        for name in ["targets", *genes[1:]]:
            self.assertTrue((GALLERY / f"osm-{name}.webp").is_file())
        self.assertIn(f"{len(bins)} bins", self.tasks["t21"]["sample"])
        self.assertIn(f"{len(bins) * 4} locations", self.tasks["t22"]["sample"])
        for index, item in enumerate(bins):
            self.assertEqual(len(item["measured"]), self.tasks["t21"]["units"])
            groups = zip(item["measured"], item["model"], item["ridge"], strict=True)
            for gene, vectors in enumerate(groups):
                with self.subTest(bin=index, gene=genes[gene + 1]):
                    expected = 1 if any(vectors[0]) else 0
                    for values in vectors:
                        self.assertEqual(len(values), 4)
                        self.assertTrue(all(0 <= value <= 1 for value in values))
                        # Four fractions are rounded to six decimal places.
                        self.assertAlmostEqual(sum(values), expected, delta=2.1e-6)
