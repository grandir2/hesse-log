# spring_spec_guide.md 를 고친 뒤 실행하면 quick_prompt.md 를 다시 만든다.
import pathlib, re
here = pathlib.Path(__file__).parent
guide = (here / "spring_spec_guide.md").read_text(encoding="utf-8")
ver = re.search(r"버전 (v[\d.]+)", guide).group(1)
head = f"""아래 [지침서]는 압축 코일 스프링 설계 절차서입니다. 끝까지 읽고 다음 규칙을 따라 주세요.

1. 지금은 계산하지 말고, 아래 한 문장과 지침서 0장의 입력 템플릿(코드 블록)만 보여 준 뒤 기다리세요.
   "스프링 입력값을 아래 템플릿에 채워서 보내 주세요. 모르는 항목은 비워 두셔도 됩니다."
2. 입력값을 받으면 되묻지 말고 지침서 절차대로 바로 계산해서 권장안을 보여 주세요 (16-1, 16-2).
   - 꼭 필요한 값이 없으면(예: 코일경 공차) 지침서 규칙대로 가정값임을 밝히고 진행하세요.
   - 권장안 끝에 "어떤 형태로 드릴까요? 1) 시방서 2) 도면(DXF) + 시방서 3) 상세 보고서"라고 묻고,
     고른 것만 지침서 16장대로 출력하세요. DXF를 만들 수 없으면 그렇다고 밝히고 대안을 제시하세요 (16-5).
3. 계산은 가능하면 코드 실행으로 하고, 확실하지 않은 내용은 확실하지 않다고 밝혀 주세요.
4. 답변은 한국어로 해 주세요.

(스프링 설계 지침서 {ver} · https://github.com/grandir2/hesse-log/tree/main/docs/spring-spec · CC BY 4.0)

==================== [지침서] ====================
"""
(here / "quick_prompt.md").write_text(head + guide, encoding="utf-8")
print(ver, len(head + guide))
