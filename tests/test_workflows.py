import json, pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
WF = ROOT / "workflows" / "santa-generator.json"
API = ROOT / "workflows" / "santa-generator.api.json"
MANIFEST = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
TOKENS = re.compile(r"hf_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|BEGIN (RSA|OPENSSH) PRIVATE")  # real secret shapes, anywhere
IN_WORKFLOWS = re.compile(r"api[_-]?key|secret|bearer ", re.I)  # words that must not appear in a shared workflow


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.wf = json.loads(WF.read_text(encoding="utf-8"))

    def test_has_three_prompt_nodes_and_four_groups(self):
        prompts = [n for n in self.wf["nodes"] if n["type"] == "PrimitiveStringMultiline"]
        self.assertEqual(len(prompts), 3)
        self.assertEqual(len(self.wf["groups"]), 4)

    def test_links_are_consistent(self):
        links = {l[0]: l for l in self.wf["links"]}
        for n in self.wf["nodes"]:
            for i in n["inputs"]:
                if i.get("link") is not None:
                    self.assertEqual(links[i["link"]][3], n["id"])

    def test_output_is_a_video(self):
        self.assertIn("SaveVideo", {n["type"] for n in self.wf["nodes"]})


class ManifestTests(unittest.TestCase):
    """The workflow, the manifest and the setup script must name the same model files."""

    def test_every_model_in_the_workflow_is_in_the_manifest(self):
        known = {m["dest"].split("/", 1)[1] for m in MANIFEST["models"].values()}
        used = set()
        for n in json.loads(WF.read_text(encoding="utf-8"))["nodes"]:
            used |= {v for v in n.get("widgets_values", []) if isinstance(v, str) and v.endswith((".safetensors", ".gguf", ".pth"))}
        self.assertTrue(used, "no model widgets found")
        self.assertEqual(used - known, set(), "workflow uses models that manifest.json does not list")
        self.assertEqual(known - used, set(), "manifest lists models the workflow does not use")

    def test_manifest_entries_are_complete(self):
        for key, m in MANIFEST["models"].items():
            self.assertTrue({"dest", "repo", "file", "gb"} <= set(m), key)
        for name, n in MANIFEST["nodes"].items():
            self.assertRegex(n["commit"], r"^[0-9a-f]{40}$", name)


class ApiGraphTests(unittest.TestCase):
    """scripts/generate.py addresses nodes by id; keep them in step with the API graph."""

    def setUp(self):
        self.g = json.loads(API.read_text(encoding="utf-8"))

    def test_generate_script_node_ids(self):
        for node in ("1", "2", "3"):
            self.assertEqual(self.g[node]["class_type"], "PrimitiveStringMultiline")
            self.assertIn("value", self.g[node]["inputs"])
        for node in ("17", "30", "46"):
            self.assertIn("seed", self.g[node]["inputs"])
        self.assertEqual(self.g["47"]["class_type"], "SaveVideo")

    def test_links_point_at_existing_nodes(self):
        for node in self.g.values():
            self.assertTrue("class_type" in node and "inputs" in node)
            for v in node["inputs"].values():
                if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str):
                    self.assertIn(v[0], self.g)


class RepoHygieneTests(unittest.TestCase):
    def test_no_secrets_or_tracking_in_tracked_text(self):
        for p in ROOT.rglob("*"):
            if not p.is_file() or ".git" in p.parts or "__pycache__" in p.parts or p.suffix in {".mp4", ".gif", ".jpg", ".png"} or p.name == "test_workflows.py":
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
            self.assertIsNone(TOKENS.search(text), f"secret-like string in {p.relative_to(ROOT)}")
            if p.parent.name == "workflows":
                self.assertIsNone(IN_WORKFLOWS.search(text), f"credential word in {p.relative_to(ROOT)}")
            self.assertNotIn("utm_", text, f"tracking parameter in {p.relative_to(ROOT)}")


if __name__ == "__main__":
    unittest.main()
