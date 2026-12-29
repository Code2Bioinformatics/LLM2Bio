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

    def test_paper_and_brief_survive_page_rebuilds(self):
        page = PageAssets()
        page.feed(read(SITE / "index.html"))
        page.close()
        for name in ("manuscript.pdf", "LLM2Bio-brief.pdf"):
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
        families = {r["family"] for r in self.rows}
        self.assertEqual(set(js_data(script, "families")), families)
        self.assertTrue(families.issubset(js_data(script, "filters")))
        self.assertCountEqual([p.stem for p in GALLERY.glob("t[0-9][0-9].webp")], self.tasks)
        images = set()
        for row, plate in zip(self.rows, plates, strict=True):
            with self.subTest(task=row["id"]):
                title, source, caption, note = plate
                self.assertTrue(caption.strip() and note.strip())
                # Short gallery titles may differ from the full titles. The dataset
                # is a second check because the gallery joins these lists by index.
                dataset = row["sample"].split(",")[0]
                self.assertTrue(terms(dataset) & terms(source), source)
                self.assertTrue(terms(title) & terms(row["title"]), title)
                image = (GALLERY / f"{row['id']}.webp").read_bytes()
                self.assertEqual(image[:4] + image[8:12], b"RIFFWEBP")
                self.assertEqual(int.from_bytes(image[4:8], "little") + 8, len(image))
                images.add(sha256(image).digest())
        self.assertEqual(len(images), len(self.rows), "Two tasks share the same illustration")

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
