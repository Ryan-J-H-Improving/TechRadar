import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import interest
import local_ai
import radar


class InterestTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        state=patch.object(interest,"STATE",self.root)
        state.start()
        self.addCleanup(state.stop)
        self.row={"title":"A | B","url":"https://arxiv.org/abs/1234.00000","source":"arXiv","desc":"private"}
        self.data={"rows":[self.row]}
        self.assertEqual(interest.links(self.data),{})
        (self.root/"codex.txt").touch()
        self.key=interest.links(self.data)[self.row["url"]]
        self.uri="techradar-explain://explain/"+self.key

    def test_only_selected_public_item(self):
        key,prompt,lang=interest.resolve(self.uri)
        self.assertEqual(lang,"zh")
        self.assertEqual(key,self.key)
        self.assertIn(self.row["url"],prompt)
        self.assertIn("联网",prompt)
        self.assertNotIn("private",prompt)
        self.assertEqual(interest.links(self.data)[self.row["url"]],key)
        for value in [self.uri+"?extra=xyz",self.uri+"/../cmd",self.uri+" --help",self.uri[:-2],"techradar-explain://explain/"+"0"*48]:
            with self.assertRaises(ValueError):
                interest.resolve(value)
        for url in ("file:///C:/", "https://github.com@bad.com/", "https://127.0.0.1/", "javascript:alert(1)"):
            self.assertFalse(interest.allowed(url))

    def test_single_request_and_reuse(self):
        thread="0199a213-81c0-7800-8aa1-bbab2a035a53"
        events=[dict(type="thread.started",thread_id=thread),dict(type="turn.started"),dict(type="turn.completed")]
        def fake_cli(args, **kwargs):
            self.assertEqual(self.status()["phase"],"running")
            interest.run(*interest.resolve(self.uri))
            launch.assert_not_called()
            return subprocess.CompletedProcess(args,0,stdout="\n".join(map(json.dumps,events)).encode())

        with patch("interest.subprocess.run",side_effect=fake_cli) as start, patch("interest.codex_path",return_value="codex.exe"), patch("interest.open_thread") as launch:
            interest.run(*interest.resolve(self.uri))
            self.assertEqual(self.status()["phase"],"ready")
            self.assertNotIn(thread,str(self.status()))
            interest.run(*interest.resolve(self.uri))
            self.assertEqual(launch.call_count,2)
            launch.assert_called_with(thread)
            start.assert_called_once()
            args=start.call_args.args[0]
            self.assertIn("read-only",args)
            self.assertIn("live",args)
            self.assertNotIn("A | B"," ".join(args))
            self.assertIn(self.row["url"].encode(),start.call_args.kwargs["input"])

    def status(self):
        script=(self.root/(self.key+".status.js")).read_text()
        return json.loads(script.split("=",1)[1].strip().rstrip(";"))

    def test_completion_required_and_retry(self):
        with patch("interest.subprocess.run") as cli, patch("interest.codex_path",return_value="codex.exe"), patch("interest.open_thread") as launch:
            start=b'{"type":"thread.started","thread_id":"00000000-0000-0000-0000-000000000001"}\n'
            for data in (start,start+b'{"type":"turn.failed"}',b'{"type":"turn.completed"}'):
                cli.return_value.stdout=data
                interest.run(*interest.resolve(self.uri))
                self.assertEqual(self.status()["phase"],"error")
                self.assertFalse(interest.read_sessions(self.key))
                launch.assert_not_called()
            cli.side_effect=subprocess.TimeoutExpired("codex",900)
            interest.run(*interest.resolve(self.uri))
            self.assertEqual(self.status()["phase"],"error")
            launch.assert_not_called()
            cli.side_effect=None
            cli.return_value.stdout=start+b'{"type":"turn.completed"}'
            launch.side_effect=OSError()
            interest.run(*interest.resolve(self.uri))
            self.assertEqual(self.status()["phase"],"openError")
            launch.side_effect=None
            interest.run(*interest.resolve(self.uri))
            self.assertEqual(cli.call_count,5)
            self.assertEqual(self.status()["phase"],"ready")

    def test_languages_and_legacy(self):
        path=self.root/(self.key+".json")
        interest.save(path,{"done":False,"id":"unfinished"})
        self.assertEqual(interest.read_sessions(self.key),{})
        interest.save(path,{"done":True,"id":"old"})
        with patch("interest.analyze",return_value="new") as analyze, patch("interest.open_thread") as launch:
            interest.run(*interest.resolve(self.uri+"/zh"))
            analyze.assert_not_called()
            launch.assert_called_once_with("old")
            interest.run(*interest.resolve(self.uri+"/ja"))
            interest.run(*interest.resolve(self.uri+"/ja"))
            analyze.assert_called_once()
            self.assertIn("日本語",analyze.call_args.args[0])
            self.assertEqual(interest.read_sessions(self.key),{"zh":"old","ja":"new"})
        self.assertIn("BCP 47 tag it",interest.resolve(self.uri+"/it")[1])
        for language,pack in interest.LOCALES.items():
            self.assertEqual(pack.keys(),interest.LOCALES["zh"].keys())
            self.assertIn(pack["prompt"],interest.resolve(self.uri+"/"+language)[1])

    def test_no_auto_analysis(self):
        row=dict(self.row,review={"claim":"old"},detail="old")
        (self.root/"local.json").write_text('{"home":"."}')
        with patch.object(radar,"ROOT",self.root),patch.object(radar,"OUT",self.root), \
                patch("local_ai.enrich") as short, patch("evidence.analyze") as deep,patch("interest.run") as agent:
            radar.annotate([row],[],None,[])
            deep.assert_not_called()
            agent.assert_not_called()
            short.assert_called_once()
            self.assertNotIn("review",row)
            self.assertNotIn("detail",row)
        def request(_,args):
            schema=args["response_format"]["json_schema"]["schema"]
            self.assertEqual(schema["required"],["zh"])
            return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"zh":"只生成简短中文概述。"})}}]}
        self.assertNotIn("detail",local_ai.explain(row,request))
