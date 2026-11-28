import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_site import build, release_context, ASSETS, REPO


def release(tag, draft=False, prerelease=True, complete=True):
    names = [f"{prefix}-{tag}.zip" for prefix in ASSETS.values()] + ["SHA256SUMS.txt"]
    if not complete:
        names.pop()
    return {"tag_name":tag,"draft":draft,"prerelease":prerelease,
            "assets":[{"name":n,"state":"uploaded","size":10,
                       "browser_download_url":"https://untrusted.example"} for n in names]}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[]
        self.links=[]
        self.resources=[]
        self.copies=[]
        self.external_scripts=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a: self.ids.append(a["id"])
        if tag=="a": self.links.append(a["href"])
        if tag in ("script","img","link"):
            key="href" if tag=="link" else "src"
            self.resources.append(a[key])
        if tag=="button" and "data-copy" in a: self.copies.append(a["data-copy"])


class WebsiteTests(unittest.TestCase):
    def test_latest_complete_release(self):
        ctx=release_context([release("v0.8.9"),release("v0.8.10"),release("v0.8.11",complete=False),
                             release("v1.0.0",draft=True),release("not-a-version")])
        self.assertEqual(ctx["VERSION"],"v0.8.10")
        self.assertIn("Pre-release",ctx["CHANNEL"])
        self.assertEqual(ctx["SKILL_URL"],REPO+"/releases/download/v0.8.10/dynamics-demo-skill-v0.8.10.zip")
        self.assertNotIn("untrusted",str(ctx))
    def test_fallback(self):
        self.assertEqual(release_context([])["SKILL_URL"],REPO+"/releases")
        self.assertEqual(release_context([release("v1.0.0",prerelease=False)])["CHANNEL"],"Stable release")
    def test_static_output_and_links(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"site"
            build(p,[release("v0.8.10")])
            content=(p/"index.html").read_text(encoding="utf-8")
            self.assertNotIn("@@",content)
            skill_url=REPO+"/releases/download/v0.8.10/dynamics-demo-skill-v0.8.10.zip"
            # Both platform cards use the same actual skill archive.
            self.assertEqual(content.count('href="'+skill_url+'"'),2)
            self.assertIn('id="github-copilot-download"',content)
            self.assertIn('href="#github-copilot-setup"',content)
            self.assertIn(".github/skills/dynamics-demo/SKILL.md",content)
            self.assertIn("~/.copilot/skills/dynamics-demo/",content)
            self.assertIn("AI-generated concept illustration",content)
            self.assertIn("GitHub hosting logs IP addresses for security",content)
            self.assertNotIn("No analytics, cookies or third-party scripts on this page.",content)
            self.assertIn('href="'+REPO+'/blob/main/LICENSE"',content)
            parser=Page(); parser.feed(content)
            self.assertEqual(len(parser.ids),len(set(parser.ids)))
            for link in parser.links:
                if link.startswith("#"):
                    self.assertIn(link[1:],parser.ids)
                else:
                    self.assertTrue(link.startswith(REPO))
            for resource in parser.resources:
                self.assertNotIn("://",resource)
                self.assertTrue((p/resource).is_file())
            for target in parser.copies:
                self.assertIn(target,parser.ids)
            self.assertEqual(set(x.relative_to(p).as_posix() for x in p.rglob("*") if x.is_file()),
                             {"index.html","styles.css","app.js","assets/copilot-preview-dark.webp",".nojekyll"})
            with self.assertRaises(FileExistsError): build(p,[])
