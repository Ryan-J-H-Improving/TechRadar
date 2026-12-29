import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import demos
import radar
from test_radar import item


class MediaTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(item(), url="https://github.com/org/repo")
        self.base = demos.base_for(self.row)

    def test_markdown_html_links(self):
        text = """
        ![demo](./demo.gif)
        <img src="demo.gif"><video><source src="movies/show.mp4"></video>
        [Try it](https://example.org/try)
        https://youtu.be/example
        <img alt="screen" src="https://github.com/org/repo/blob/main/ui.png">
        """
        result = demos.extract(text, self.base)
        self.assertEqual([m["kind"] for m in result], ["video", "gif", "live", "watch", "image"])
        self.assertEqual(result[1]["url"], self.base+"demo.gif")
        self.assertEqual(result[-1]["url"], "https://raw.githubusercontent.com/org/repo/main/ui.png")
        self.assertFalse(result[2]["inline"])

    def test_skip_unsafe_and_noise(self):
        text = """
        ![Logo](assets/logo.png)
        ![status](https://img.shields.io/badge/x.png)
        <img src="http://example.org/a.jpg">
        <img src="javascript:alert(1)">
        ![gif](https://127.0.0.1/demo.gif)
        <img src="https://intranetproxy.example.org/a.jpg">
        ![test](https://a:b@example.org/a.png)
        <!-- ![x](x.png) -->
        ~~~
        ![example](fake.gif)
        ~~~
        """
        self.assertFalse(demos.extract(text, self.base))
        with self.assertRaises(ValueError):
            demos.base_for(dict(self.row, url="https://github.com.evil.example/foo/repo"))

    def test_hf_and_mixed_formats(self):
        base = demos.base_for(dict(self.row, source="HF Models", url="https://huggingface.co/org/model"))
        media = demos.extract("![chart](test.png)\nhttps://huggingface.co/spaces/org/demo",base)
        self.assertEqual(media[0]["url"], "https://huggingface.co/org/model/resolve/main/test.png")
        self.assertEqual(media[1]["kind"], "live")
        text = "\n".join(f"![x]({n}.gif)" for n in range(12))
        media = demos.extract(text+"\nhttps://github.com/user-attachments/assets/abc",self.base)
        self.assertEqual(len(media),5)
        self.assertEqual(media[1]["kind"],"attachment")

    def test_cache_and_recovery(self):
        rows = [self.row,item(source="arXiv")]
        with patch("demos.read_document",return_value="![demo](demo.gif)") as read:
            demos.collect(rows,[],None)
            self.assertEqual(demos.collect(rows,rows,None)["reused"],1)
            self.assertEqual(read.call_count,1)
            changed = [dict(self.row,date="2026-03-02")]
            read.side_effect=TimeoutError
            self.assertEqual(demos.collect(changed,rows,None)["cached"],1)
            self.assertTrue(changed[0]["demos_cached"])
            self.assertEqual(changed[0]["demos"],self.row["demos"])
            read.side_effect=None
            read.return_value=""
            demos.collect(changed,changed,None)
            self.assertNotIn("demos",changed[0])

    def test_normal_daily_pipeline(self):
        from datetime import datetime, timezone
        today=datetime.now(timezone.utc).date().isoformat()
        rows=[dict(self.row,date=today),item("Agent benchmark","arXiv",today)]
        with TemporaryDirectory() as tmp, patch("radar.OUT",Path(tmp)), \
                patch("radar.FEEDS",{"GitHub":"test"}),patch("radar.fetch",return_value=rows), \
                patch("radar.annotate"),patch("sys.argv",["radar.py"]), \
                patch("demos.read_document",return_value="![example](demo.gif)") as read:
            radar.main()
            result=json.loads((Path(tmp)/"latest.json").read_bytes())
            self.assertEqual([r["title"] for r in result["rows"]],["Agent benchmark","Agent tool"])
            self.assertEqual(result["demo_stats"]["matched"],1)
            self.assertIn("demo.gif",(Path(tmp)/"index.html").read_text(encoding="utf8"))
            self.assertIn("demo.gif",(Path(tmp)/"archive"/(today+".md")).read_text(encoding="utf8"))
            radar.main()
            self.assertEqual(read.call_count,1)

    def test_five_daily_items_and_independent_shelf(self):
        from datetime import datetime, timezone
        today=datetime.now(timezone.utc).date().isoformat()
        rows=[item("Agent "+str(i),"source"+str(i),today) for i in range(6)]
        rows.extend(dict(self.row,title=f"org{i}/app",url=f"https://github.com/org{i}/app",
                         date=today,zh="旧的模型笔记",metric=f"★ {100+i} · 最近推送") for i in range(10))
        with TemporaryDirectory() as tmp, patch("radar.OUT",Path(tmp)), patch("radar.gather",return_value=(rows,len(rows),[])), \
                patch("radar.annotate") as annotate,patch("sys.argv",["radar.py"]), \
                patch("demos.read_document",return_value="![example](demo.gif)"):
            radar.main()
            data=json.loads((Path(tmp)/"latest.json").read_bytes())
            self.assertEqual(len(annotate.call_args.args[0]),5)
            self.assertEqual(len(data["rows"]),5)
            self.assertEqual(len(data["projects"]),6)
            self.assertEqual(data["projects"][0]["stars"],109)
            self.assertFalse(any("zh" in p for p in data["projects"]))
            self.assertEqual((Path(tmp)/"archive"/(today+".md")).read_text(encoding="utf8").count("## "),5)

    def test_shelf_dedup_and_outage(self):
        daily=[self.row]
        second=dict(self.row,url="https://github.com/another/demo")
        third=dict(self.row,url="https://github.com/another/other")
        pool=demos.candidates_for_shelf(daily+[second,third],daily)
        self.assertEqual([r["url"] for r in pool],[second["url"]])
        pool[0]["demos"]=demos.extract("![img](demo.gif)",self.base)
        data={"rows":daily}
        with patch("demos.read_document",side_effect=TimeoutError):
            radar.discover(data,[],pool)
        self.assertTrue(data["demo_stats"]["shelf_cached"])
        self.assertEqual(data["projects"][0]["url"],second["url"])

    def test_successful_rescan_does_not_restore_removed_demo(self):
        project=dict(self.row, demos=demos.extract("![demo](old.gif)",self.base))
        data={"rows":[]}
        with patch("demos.read_document",return_value="No media here"):
            radar.discover(data,[project],[project],force=True)
        self.assertEqual(data["projects"],[])
        self.assertNotIn("shelf_cached",data["demo_stats"])

    def test_media_only_preserves_content_and_does_not_use_ai(self):
        with TemporaryDirectory() as tmp, patch("radar.OUT",Path(tmp)), patch("sys.argv",["radar.py","--demos-only"]), \
                patch("radar.annotate") as ai, patch("radar.gather") as gather:
            data = dict(day="2026-01-01",rows=[dict(self.row,review={"editor":"Codex"})])
            path=Path(tmp)/"latest.json"
            path.write_text(json.dumps(data))
            stamp=path.stat().st_mtime_ns
            with patch("demos.read_document",return_value="![x](demo.gif)"):
                radar.main()
            result=json.loads(path.read_bytes())["rows"][0]
            self.assertEqual(result.pop("demos")[0]["kind"],"gif")
            result.pop("demo_checked")
            self.assertEqual(result,data["rows"][0])
            self.assertEqual(path.stat().st_mtime_ns,stamp)
            self.assertFalse((Path(tmp)/"archive").exists())
            original=path.read_bytes()
            with patch("demos.read_document",side_effect=OSError), self.assertRaises(SystemExit):
                radar.main()
            self.assertEqual(path.read_bytes(),original)
            ai.assert_not_called()
            gather.assert_not_called()
