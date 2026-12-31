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
        cls.rows = json.loads(read(DATA / "selected.json"))
        cls.tasks = {row["id"]: row for row in cls.rows}

    def test_browser_and_csv_publish_the_complete_catalog(self):
        self.assertEqual([row["id"] for row in self.rows], [f"t{i:02}" for i in range(1, 39)])
        results = SITE / "assets/results.js"
        published = js_data(results, "L2B_RESULTS")
        inputs = js_data(SITE / "assets/inputs.js", "L2B_INPUTS")
        examples = js_data(SITE / "assets/inputs.js", "L2B_EXAMPLES")
        self.assertEqual(list(examples), list(self.tasks))
        layers = json.loads(read(DATA / "evidence/t14.json"))
        self.assertEqual(js_data(results, "L2B_LAYERS"), layers)
        with (SITE / "results-38.csv").open(encoding="utf-8", newline="") as stream:
            exported = list(csv.DictReader(stream))
        for row, entry, packet, record in zip(self.rows, published, inputs, exported, strict=True):
            with self.subTest(task=row["id"]):
                code = row["id"]
                recipe = ROOT / "benchmarks" / code / "README.md"
                fields = ("id", "title", "sample", "metric", "direction", "model",
                          "comparison", "comparison_name", "model_input")
                self.assertEqual(entry, {**{k: row[k] for k in fields}, "recipe": recipe.is_file()})
                self.assertEqual(record["task"], code.upper())
                for key in fields[1:] + ("control", "limit", "source", "comparison_type"):
                    self.assertEqual(record[key], str(row[key]))
                for key in ("model", "comparison"):
                    self.assertEqual(packet[key + "_display"], format(row[key], ".4f"))
                for key in ("id", "evidence_id", "question", "packet", "control", "source"):
                    self.assertEqual(packet[key], row[key])
                for kind in ("prompt", "response"):
                    self.assertEqual(examples[code][kind], read(SITE / "inputs" / code / (kind + ".txt")))
                for side, key in (("evidence", "evidence_file"), ("comparison_evidence", "comparison_file")):
                    filename = row.get(key, row["evidence_file"])
                    self.assertTrue(record[side].endswith("/src/llm2bio/data/evidence/" + filename))
                    self.assertTrue((DATA / "evidence" / filename).is_file())

    def test_task_guides_link_each_input_and_teaching_recipe(self):
        for relative, directory in (("reports/RESULTS.md", SITE / "inputs"),
                                    ("docs/inputs/README.md", SITE / "inputs"),
                                    ("benchmarks/README.md", ROOT / "benchmarks")):
            guide = ROOT / relative
            table = read(guide)
            if relative == "docs/inputs/README.md":
                # The introduction links to examples that also appear in the full index.
                table = table.split("| ID |", 1)[1]
            links = re.findall(r"^\|\s*\[(T\d{2})\]\(([^)]+)\)", table, re.MULTILINE)
            expected = {p.parent.name for p in directory.glob("t[0-9][0-9]/README.md")}
            if directory == SITE / "inputs":
                self.assertEqual(expected, set(self.tasks))
            self.assertTrue(expected)
            self.assertCountEqual([task.lower() for task, _ in links], expected, relative)
            for task, href in links:
                with self.subTest(guide=relative, task=task):
                    self.assertEqual((guide.parent / href).resolve(), directory / task.lower())

    def test_reports_cover_the_same_tasks_and_scores(self):
        results = read(ROOT / "reports/RESULTS.md")
        self.assertIn("](METHODS.md)", results)
        self.assertIn("](../SOURCES.md)", results)
        for task, row in self.tasks.items():
            with self.subTest(task=task):
                line = next(s for s in results.splitlines() if f"[{task.upper()}](" in s)
                direction = {"higher": "↑", "lower": "↓"}[row["direction"]]
                for field in ("title", "sample", "model_input", "comparison_name"):
                    self.assertIn(row[field], line)
                self.assertIn(f"{row['metric']} {direction}", line)
                scores = re.findall(r"\[(-?[\d.]+)\]\(([^)]+)\)", line)
                for (score, href), key in zip(scores, ("model", "comparison"), strict=True):
                    filename = row["evidence_file"]
                    if key == "comparison":
                        filename = row.get("comparison_file", filename)
                    evidence = DATA / "evidence" / filename
                    self.assertEqual(score, format(row[key], ".4f"))
                    self.assertEqual((ROOT / "reports" / href).resolve(), evidence)

    def test_local_assets_are_available_offline(self):
        page = PageAssets()
        page.feed(read(SITE / "index.html"))
        page.close()
        self.assertIn(Path("results-38.csv"), page.paths)
        self.assertIn(Path("assets/results.js"), page.paths)
        self.assertIn(Path("assets/inputs.js"), page.paths)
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

    def test_current_research_documents_and_persistent_preprint_link(self):
        page = PageAssets()
        source = read(SITE / "index.html")
        page.feed(source)
        page.close()
        doi = re.search(r'doi\s*=\s*\{([^}]+)\}', read(SITE / "LLM2Bio.bib"))[1]
        digest = sha256()
        with (SITE / "manuscript.pdf").open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        paper = "manuscript.pdf?v=" + digest.hexdigest()[:12]
        url = "https://code2bioinformatics.github.io/LLM2Bio/" + paper
        self.assertIn(f'<link rel="cite-as" href="https://doi.org/{doi}">', source)
        self.assertIn(f'<meta name="citation_pdf_url" content="{url}">', source)
        self.assertIn(f'href="{url}"', read(ROOT / "README.md"))
        for ident in ("manuscript-link", "view-paper"):
            self.assertIn(f'id="{ident}" href="{paper}"', source)
        links = re.findall(r'href="(manuscript\.pdf[^"#]*)', source)
        self.assertEqual(set(links), {paper})
        self.assertNotIn("#page=", read(SITE / "gallery.js"))
        documents = {"LLM2Bio-Single-Cell-Velocity.pdf", "LLM2Bio-Task-Tokenization.pdf",
                     "LLM2Bio-38-Research-Report.pdf", "manuscript.pdf"}
        self.assertEqual({p.name for p in page.paths if p.suffix == ".pdf"}, documents)
        for name in documents:
            with self.subTest(document=name):
                self.assertIn(Path(name), page.paths)
                self.assertIn("https://code2bioinformatics.github.io/LLM2Bio/" + name,
                              read(ROOT / "README.md"))
                with (SITE / name).open("rb") as stream:
                    self.assertEqual(stream.read(5), b"%PDF-")
                    stream.seek(-1024, 2)
                    self.assertIn(b"%%EOF", stream.read())

    def test_paper_panels_link_to_their_figure_and_task(self):
        source = read(SITE / "index.html")
        controls = re.findall(r'data-plate="(\d+[a-z])"', source)
        panels = re.findall(r'<figure id="panel-(\d+[a-z])"(.*?)</figure>', source, re.S)
        self.assertEqual(controls, [code for code, _ in panels])
        self.assertEqual(len(set(controls)), 15)
        self.assertEqual({code[0] for code in controls}, set("123456"))
        paper = re.search(r'id="manuscript-link" href="([^"]+)"', source)[1]
        for code, body in panels:
            with self.subTest(panel=code):
                page = int(code[0]) + 6
                self.assertIn(f'href="{paper}#page={page}"', body)
                self.assertIn(f'aria-controls="panel-{code}"', source)
                self.assertIn(f'assets/figures/{code}-detail.webp', source)
                self.assertIn(f'assets/figures/{code}.webp', body)
                task = re.search(r'href="#input-(t\d+)"', body)[1]
                self.assertIn(task, self.tasks)
                self.assertIn(f'href="#{task}"', body)

    def test_illustrations_and_captions_follow_catalog_order(self):
        script = SITE / "gallery.js"
        plates = js_data(script, "plates")
        self.assertEqual(list(plates), list(self.tasks))
        self.assertCountEqual([p.stem for p in GALLERY.glob("t[0-9][0-9].webp")], self.tasks)
        images = set()
        for row in self.rows:
            with self.subTest(task=row["id"]):
                title, source, caption, note = plates[row["id"]]
                self.assertTrue(title.strip() and source.strip())
                self.assertTrue(caption.strip() and note.strip())
                # Gallery titles may be shorter than the benchmark titles.
                dataset = row["sample"].split(",")[0]
                self.assertTrue(terms(dataset) & terms(source), source)
                self.assertTrue(terms(title) & terms(row["title"]), title)
                self.assertTrue(row["source"].startswith("https://"))
                image = (GALLERY / f"{row['id']}.webp").read_bytes()
                self.assertEqual(image[:4] + image[8:12], b"RIFFWEBP")
                self.assertEqual(int.from_bytes(image[4:8], "little") + 8, len(image))
                images.add(sha256(image).digest())
        self.assertEqual(len(images), len(self.rows), "Two tasks share the same illustration")

    def test_public_index_and_filters_agree_with_the_task_board(self):
        with (SITE / "task-index.csv").open(encoding="utf-8", newline="") as stream:
            tasks = list(csv.DictReader(stream))
        self.assertEqual([item["task"] for item in tasks], [f"T{i:02}" for i in range(1, 39)])
        self.assertEqual({r["availability"] for r in tasks}, {"Example and benchmark"})
        self.assertEqual(tasks[30]["title"], "Cell division forecasting")
        self.assertNotIn("internal-validation", read(SITE / "index.html"))
        script = SITE / "gallery.js"
        colors = js_data(script, "colors")
        selected = js_data(SITE / "assets/inputs.js", "L2B_INPUTS")
        self.assertEqual(list(colors), ["Space and time", "Cell states and fates", "Tissue structure",
                                        "Gene expression", "Linked assays"])
        highlights = js_data(script, "highlight")
        self.assertEqual(len(set(highlights)), len(highlights))
        self.assertLess(set(highlights), set(self.tasks))
        self.assertEqual([sum(r["topic"] == k for r in selected) for k in colors], [6, 11, 8, 6, 7])
        for item, entry in zip(tasks, selected, strict=True):
            code = item["task"].lower()
            self.assertEqual(entry["id"], code)
            self.assertEqual(item["topic"], entry["topic"])
            self.assertIn(item["topic"], colors)
            self.assertTrue(item["link"].endswith("#" + code))
            self.assertTrue(item["example"].endswith("#input-" + code))
            self.assertTrue(item["question"].endswith("?"))
        for name in ("LLM2Bio-38-tasks.png", "LLM2Bio-method.png"):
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
        self.assertIn(f"{len(bins) * 4} cells", self.tasks["t22"]["sample"])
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
