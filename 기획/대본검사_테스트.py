"""python3 -B 기획/대본검사_테스트.py"""
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from 대본검사 import inspect_script, main, numbers
import narrate

# 분량·숫자 감지용 고정 예문. 최종 원고는 편별 검수에서 확인한다.
CLEAN = """미국 래퍼 카디비가, 한인마트 고추참치를 라이브로 먹었습니다.
밥에 비비고 마요네즈 얹어 김에 싸 먹고, 한국인들은 미쳤다고 했죠.
영상은 유튜브에서 사백만 뷰를 넘겼고,
고추참치 담긴 참치캔의 미국 수출은 일 년 새 백사십일 퍼센트 늘었습니다.
틱톡에선 따라 하는 영상이 퍼졌고, 미국 젊은 층이 특히 반응했죠.
데우지 않고 비비면 한 끼, 매운맛에 단백질까지 있으니까요.
익숙해서 그냥 반찬이던 게, 미국에선 새 한 끼가 됐네요. 여러분은 고추참치 뭐랑 비벼 드세요?"""


def report(text, **options):
    return "\n".join(inspect_script(text, **options))


class ScriptChecks(unittest.TestCase):
    def test_clean_script_has_no_warning(self):
        result = report(CLEAN)
        self.assertIn("공백 제외 199자", result)
        self.assertIn("읽는 대비 숫자 2개: 사백만 뷰, 백사십일 퍼센트", result)
        self.assertIn("목소리 질문형", result)
        self.assertNotIn("[주의]", result)

    def test_length_depends_on_material(self):
        self.assertIn("유행 20~30", report("짧아요."))
        self.assertNotIn("[주의]", report(CLEAN + "하나 더.", topic="서사", duration=47))
        self.assertIn("길이 근거 확인", report(CLEAN, topic="유행", duration=47))
        self.assertIn("별도 판단", report("짧아요.", fmt="long", topic="전략",
                                      duration=450, reason="원문 비교 한 장면 추가"))
        self.assertRaises(ValueError, report, "짧아요.", fmt="long", topic="서사")
        self.assertRaises(ValueError, report, CLEAN, topic="유행", duration=float("nan"))

    def test_long_form_checks(self):
        fiction = "지금부터 볼 건 계산을 위해 만든 작은 가게예요.\n한번 상상해 본 장면인데요."
        result = report(fiction, fmt="long")
        self.assertEqual(result.count("가상 설정입니다"), 2)
        self.assertNotIn("가상 설정", report(fiction))
        self.assertIn("조사 과정을 설명합니다", report("자료를 보면 외국인이 늘었어요.", fmt="long"))
        many = " ".join(f"{n}개" for n in range(1, 15)) + "가 팔렸어요."
        self.assertIn("롱폼에서 소리로 읽는 대비 숫자가 14개", report(many, fmt="long"))
        real = "서울역 롯데마트는 매출 열에 넷을 외국인 손님이 채운대요.\n독일에서 온 관광객은 마지막 기회라고 했어요."
        self.assertNotIn("[주의]", report(real, fmt="long"))

    def test_number_cap_and_units(self):
        amount, time = numbers("1,500원짜리가 4,800원이 되고 매출은 3배, 2026년 12월 GS25에서요.")
        self.assertEqual(amount, ["1,500원", "4,800원", "3배"])
        self.assertEqual(time, ["2026년", "12월"])
        self.assertIn("[주의] 소리로 읽는 대비 숫자가 4개", report(CLEAN + " 오천 원짜리가 세 배."))

    def test_korean_numbers_take_particles_but_not_words(self):
        amount, _ = numbers("도시락을 한 사람이 아흔 개나 샀대요. 천천히 세 배우가 백화점에 갔죠.")
        self.assertEqual(amount, ["아흔 개"])
        self.assertEqual(numbers("이천삼백사십여 명한테")[0], ["이천삼백사십여 명"])
        amount, _ = numbers("구십팔만 장이 팔렸고, 구십팔만이라는 숫자는요.")
        self.assertEqual(amount, ["구십팔만 장"])
        self.assertIn("[청취] ‘아흔’", report("도시락을 한 사람이 아흔 개나 샀다고요?"))

    def test_spoken_money_and_percent(self):
        self.assertEqual(numbers("이만 원대에 사서 삼십만 원 안팎에 올렸어요.")[0],
                         ["이만 원", "삼십만 원"])
        self.assertEqual(numbers("서른다섯 퍼센트로 육백오십이 점 육 퍼센트, 일곱 배 반입니다.")[0],
                         ["서른다섯 퍼센트", "육백오십이 점 육 퍼센트", "일곱 배 반"])
        self.assertEqual(numbers("2만 원, 30만 원, 30%, 30초, 30원, 30%")[0],
                         ["2만 원", "30만 원", "30%", "30원"])
        self.assertIn("삼십만 원", report("서른만 원입니다.", fmt="long"))
        self.assertNotIn("[주의]", report("삼십만 원입니다.", fmt="long"))
        self.assertIn("증가율과 배수", report("육백오십이 점 육 퍼센트 늘었어요. 일 년 만에 일곱 배 반입니다."))
        self.assertIn("인과 표현", report("이 영상 하나로 수출이 늘었어요."))
        self.assertIn("제목의 인과", report(CLEAN, title="카디비 덕분에 수출 증가?"))

    def test_list_format(self):
        self.assertIn("제목이 목록형", report(CLEAN, title="한국 화장품을 사는 이유 3가지"))
        self.assertIn("첫 문장이 목록형", report("다이소 퍼 가방 품번 정리해 볼게요. " + CLEAN))
        self.assertIn("목록형 표현", report(CLEAN + " 이유는 딱 세 가지예요."))
        self.assertNotIn("목록형", report(CLEAN + " 메뉴는 두 가지만 있어요."))

    def test_press_release_tone(self):
        result = report(CLEAN + " 업계에 따르면 수요가 늘어난 것으로 나타났다.")
        self.assertIn("“~에 따르면”", result)
        self.assertIn("“~로 나타났다”", result)
        self.assertIn("보고서식 “~다.”", result)
        self.assertIn("교훈형 결말", report(CLEAN + " 관광객의 캐리어가 수출의 씨앗이 되고 있습니다."))
        self.assertNotIn("[주의]", report(CLEAN.replace("늘었습니다", "늘었대요")))

    def test_survey_and_empty_question(self):
        self.assertIn("설문형 A/B", report(CLEAN + " 🅰️ 산다 vs 🅱️ 안 산다, 댓글로 알려 주세요!"))
        self.assertIn("설문형 A/B", report(CLEAN + " 여러분은 A/B 중 어디?"))
        self.assertIn("빈 질문", report(CLEAN + " 여러분 생각은요?"))
        binary = report(CLEAN.replace("뭐랑 비벼 드세요?", "이 가격이면 사는 쪽이에요?"))
        self.assertNotIn("설문형", binary)
        self.assertNotIn("빈 질문", binary)

    def test_ending_type(self):
        self.assertIn("여운형", report(CLEAN.replace(" 여러분은 고추참치 뭐랑 비벼 드세요?", "")))

    def test_shorts_density_budget_by_material(self):
        text = ("설명이 두 줄을 넘겨도 이 문장 하나는 길지 않아요.\n" * 11).strip()
        self.assertIn("상한은 230자", report(text, topic="유행"))
        self.assertIn("상한은 9문장", report(text, topic="유행"))
        self.assertNotIn("[주의]", report(text, topic="반전", duration=40))
        self.assertNotIn("[주의]", report(text, fmt="long"))

    def test_hook_sentence_and_connector_limits(self):
        self.assertIn("첫 훅은", report("가" * 33))
        self.assertIn("한글 38자", report("뭐예요? " + "가" * 39 + "."))
        self.assertIn("설명 접속어가 4회", report("사실 익숙해요. 그런데 달라요. 그래서 봐요. 결국 사요."))
        self.assertNotIn("설명 접속어", report("실제로 만든 사실상 즉석 제품이에요."))
        self.assertNotIn("첫 훅은", report("가" * 32))

    def test_golden_passes_strict(self):
        path = Path(__file__).resolve().parents[1] / "templates" / "golden_shorts.json"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main([str(path), "--strict"]), 0)

    def test_pronunciation_changes_only_explicit_spoken_forms(self):
        display = "9센트, 19센트, 1.9센트, 9센트럴. 중화권과 나란히. 한국갤럽이 조사했어요."
        spoken = "구 센트, 19센트, 1.9센트, 9센트럴. 중화권과, 나란히. 한국 갤럽이 조사했어요."
        self.assertEqual(narrate.spoken_script(display), spoken)
        self.assertEqual(narrate.spoken_script(spoken), spoken)

    def test_narrate_json_reports_warning_and_dispatches(self):
        import json
        import subprocess

        path = Path(__file__).resolve().parents[1] / "templates" / "golden_shorts.json"
        with tempfile.TemporaryDirectory() as folder:
            draft = json.loads(path.read_text(encoding="utf-8"))
            draft["cues"][0]["say"] = "가" * 39 + "?"
            bad = Path(folder) / "bad.json"
            bad.write_text(json.dumps(draft, ensure_ascii=False), encoding="utf-8")
            real_run = subprocess.run

            def check_script(command):
                self.assertNotIn("--strict", command)
                result = real_run(command, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("[주의] 첫 훅은", result.stdout)
                return result

            with patch("sys.argv", ["narrate.py", str(bad), "--preview"]), \
                    patch.object(narrate.subprocess, "run", side_effect=check_script) as checker, \
                    patch.object(narrate, "run") as dispatch:
                narrate.main()
                checker.assert_called_once()
                dispatch.assert_called_once()
                self.assertIn("가" * 39, dispatch.call_args.args[0])

    def test_only_tts_payload_is_normalized(self):
        from types import SimpleNamespace
        with patch.object(narrate.subprocess, "run") as call:
            call.side_effect = [SimpleNamespace(stdout=b'{"html_url":"test","workflow_run_id":"1"}'),
                                RuntimeError("test stops before watch")]
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(RuntimeError):
                narrate.run("9센트입니다.", "화면에는 9센트", True, None)
        import json
        inputs = json.loads(call.call_args_list[0].kwargs["input"])["inputs"]
        self.assertEqual(inputs["script"], "구 센트입니다.")
        self.assertEqual(inputs["direction"], "화면에는 9센트")

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "낭독문.txt"
            path.write_text(CLEAN, encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(path)]), 0)
                self.assertEqual(main([str(path), "--strict"]), 0)
                self.assertEqual(main([str(path), "--strict", "--title", "총정리"]), 1)
            with self.assertRaises(SystemExit) as raised, contextlib.redirect_stderr(io.StringIO()):
                main([str(Path(folder) / "없음.txt")])
            self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
