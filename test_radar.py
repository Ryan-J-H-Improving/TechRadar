import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import radar


def item(title="Agent tool", source="GitHub", day="2026-01-01"):
    return dict(title=title, source=source, date=day, desc="test",
                url="https://example.org/" + title, metric="发布")


class Tests(unittest.TestCase):
    def test_empty_rss_and_source_error_are_distinct(self):
        today=date(2026,1,1)
        previous=[item("Paper","arXiv"),item("Old","arXiv","2025-12-22")]
        feeds={"arXiv":"papers","OpenAI":"broken","Google AI":"updates"}
        raw={"papers":b"<rss><channel/></rss>", "broken":b"oops",
             "updates":b"<rss><channel><item><title>News</title><link>https://example.org/n</link></item></channel></rss>"}
        with patch.object(radar,"FEEDS",feeds), patch("radar.read",side_effect=raw.get):
            rows,total,status=radar.gather(previous,today)
            self.assertEqual([r["title"] for r in rows],["News","Paper"])
            self.assertEqual(total,1)
            self.assertIn("本期无更新",status[0])
            self.assertIn("获取失败",status[1])
            raw["updates"]=raw["papers"]
            self.assertEqual(radar.gather(previous,today)[0],[])

    def test_skip_bad_link_without_losing_other_items(self):
        links=["https://[bad","https://user@example.org/","https://example.org/a b","http://arxiv.org/abs/1234.56789"]
        rss="<rss><channel>"+"".join(f"<item><title>A</title><link>{url}</link></item>" for url in links)+"</channel></rss>"
        with patch("radar.read",return_value=rss):
            self.assertEqual([r["url"] for r in radar.fetch_once("arXiv")],["https://arxiv.org/abs/1234.56789"])

    def test_repeated_interest_scores_once(self):
        ranked=radar.rank([item()], date(2026,1,1), ["智能体","智能体"])
        self.assertEqual(ranked[0]["score"],40)
        self.assertEqual(ranked[0]["reason"],"匹配 智能体")

    def test_feeds(self):
        rss = b"<rss><channel><item><title>A</title><link>https://example.org/a</link></item><item><link>javascript:alert()</link><title>B</title></item></channel></rss>"
        with patch("radar.read", return_value=rss):
            self.assertEqual([r["title"] for r in radar.fetch("arXiv")], ["A"])

    def test_json(self):
        model = [{"id": "a/b", "pipeline_tag": "text-generation"}]
        self.assertEqual(next(radar.parse("HF Models", json.dumps(model)))[2], "文本生成")
        git = dict(full_name="a/b", html_url="https://github.com/a/b",
                   pushed_at="2026-01-01T00:00:00Z", stargazers_count=70)
        self.assertEqual(next(radar.parse("GitHub", json.dumps({"items":[git]})))[0], "a/b")

    def test_ranking(self):
        rows = [item("a"), item(), item(), item("old",day="2025-01-01"), item("b","arXiv")]
        result = radar.rank(rows,date(2026,1,1),radar.DEFAULT)
        self.assertEqual([r["title"] for r in result], ["Agent tool","b","a"])

    def test_translation(self):
        rows = [item()]
        answer = json.dumps({"response":json.dumps({"items":[{"zh":"中文"}]})})
        with patch("radar.read",return_value=answer):
            radar.translate(rows,"mock")
        self.assertEqual(rows[0]["zh"],"中文")

    def test_archive_and_html(self):
        with tempfile.TemporaryDirectory() as t:
            dest = Path(t)
            rows = radar.rank([item("</script><script>bad")],date(2026,1,1),[])
            data = dict(rows=rows,day="2026-01-01",status=[])
            radar.publish(data,dest)
            self.assertNotIn("</script><script>bad",(dest/"index.html").read_text(encoding="utf8"))
            note=dest/"archive/2025-12-01.md"
            note.write_text("private")
            radar.publish(dict(data,day="2026-01-31"),dest)
            self.assertFalse((dest/"archive/2026-01-01.md").exists())
            self.assertTrue(note.exists())

    def test_no_partial_overwrite(self):
        with patch("sys.argv",["radar.py"]), patch("radar.fetch", return_value=[]), patch("radar.publish") as publish:
            with self.assertRaises(SystemExit):
                radar.main()
            publish.assert_not_called()


class StartupTests(unittest.TestCase):
    def test_no_overnight_or_afternoon_work(self):
        import startup
        with tempfile.TemporaryDirectory() as tmp, patch.object(startup,"OUT",Path(tmp)/"daily"), \
                patch("startup.subprocess.Popen") as launch, patch("startup.subprocess.run") as refresh:
            for hh,mm in [(0,0),(0,1),(7,59),(12,0),(23,59)]:
                startup.launch(startup.datetime(2026,12,28,hh,mm))
            refresh.assert_not_called()
            launch.assert_not_called()
            self.assertFalse(startup.OUT.exists())

    def test_once_daily(self):
        import startup
        import os
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            edge = root/"Microsoft/Edge/Application/msedge.exe"
            edge.parent.mkdir(parents=True)
            edge.touch()
            (root/"index.html").touch()
            (root/"latest.json").touch()
            with patch.object(startup,"OUT",root), patch.object(startup,"ROOT",root), patch.dict(os.environ,{"ProgramFiles(x86)":tmp}), patch("startup.subprocess.Popen") as launch, patch("startup.subprocess.run") as refresh:
                startup.launch(startup.datetime.now().replace(hour=8,minute=0))
                startup.launch(startup.datetime.now().replace(hour=11,minute=59))
                launch.assert_called_once()
                refresh.assert_not_called()

    def test_cache(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(radar,"OUT",Path(tmp)):
            (Path(tmp)/"latest.json").write_text(json.dumps({"rows":[dict(item(),zh="短",detail="长")]}))
            rows=[item(),dict(item(),desc="changed")]
            radar.reuse_notes(rows)
            self.assertEqual(rows[0]["zh"],"短")
            self.assertNotIn("detail",rows[0])
            self.assertNotIn("detail",rows[1])

class LocalChineseTests(unittest.TestCase):
    def test_missing_chinese(self):
        import local_ai
        self.assertFalse(local_ai.complete({"zh":"English","detail":"English "*30}))
        self.assertTrue(local_ai.complete({"zh":"这是一句中文摘要"}))
        self.assertTrue(local_ai.complete({"zh":"完整的中文摘要","detail":"这是一个长句子。"*10}))

    def test_failed_model_does_not_publish(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            (root/"local.json").write_text('{"home":"."}')
            (root/"index.html").write_text("previous")
            current=item(day=radar.datetime.now(radar.timezone.utc).date().isoformat())
            with patch.object(radar,"ROOT",root), patch.object(radar,"OUT",root), patch("sys.argv",["radar.py"]), patch("radar.fetch",return_value=[current]), patch("local_ai.enrich",side_effect=RuntimeError):
                with self.assertRaises(RuntimeError):
                    radar.main()
                self.assertEqual((root/"index.html").read_text(),"previous")


class EvidenceTests(unittest.TestCase):
    def test_invented_quote_is_rejected(self):
        import evidence
        def call(*args):
            body=dict(quote="This sentence is invented.",claim="原文声称",view="理解",guess="推测")
            return {"choices":[{"message":{"content":json.dumps(body)}}]}
        result=evidence.generate(call,dict(item(),detail="已有中文"),"This is an unrelated source.")
        self.assertTrue(result["limited"])
        self.assertEqual(result["quote"],"")

    def test_unavailable_page(self):
        import evidence
        rows=[dict(item(),detail="示例")]
        with patch("evidence.fetch",side_effect=OSError):
            evidence.analyze(rows,[],None)
        self.assertTrue(rows[0]["review"]["limited"])
        self.assertEqual(rows[0]["review"]["quote"],"")
