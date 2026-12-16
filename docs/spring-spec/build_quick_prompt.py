# spring_spec_guide.md 를 고친 뒤 실행하면 quick_prompt.md 를 다시 만든다.
import pathlib, re
here = pathlib.Path(__file__).parent
guide = (here / "spring_spec_guide.md").read_text(encoding="utf-8")
ver = re.search(r"버전 (v[\d.]+)", guide).group(1)
head = f"""아래 [지침서]를 끝까지 읽고, 그 절차와 출력 형식대로 [입력]의 스프링을 설계해 주세요.
- 계산은 가능하면 코드 실행으로 하고, 확실하지 않은 내용은 확실하지 않다고 밝혀 주세요.
- 답변은 한국어로 해 주세요.
- [입력]의 값만 바꾸면 다른 스프링도 설계할 수 있습니다.

(스프링 설계 지침서 {ver} · https://github.com/grandir2/hesse-log/tree/main/docs/spring-spec · CC BY 4.0)

==================== [입력] ====================
[설계 구분]
신규 설계

[형상 조건]
외경: < 9 mm

[가이드 · 좌면 구조]
바깥 가이드(보어) 직경 / 길이: 9 / 스프링 전 길이 (양 끝 코일까지 감쌈)
안쪽 가이드: 없음
양 끝 좌면 형상: 평면

[작동 조건]
기구작동상 최대 압축된 길이: 12 mm
가장 확장된 길이: 16 mm (자유장 아님)
목표 스프링 상수: 0.45 N/mm
초기하중: 16 mm 지점에서 160 gf
하중 변화 민감도: 둔감

[재질/형식]
재질: SUS304-WPB
끝단 형식: Closed·Non-ground

[사용조건]
하루 작동 횟수: 30
연간 작동일수: 200 일
목표 사용연수: 5 년
파손 위험도: 안전문제

[공차 수준]
표준(DIN EN 15800 품질등급 2)
코일경 공차값: ±0.30 mm

[결과 형식]
일반 마크다운

==================== [지침서] ====================
"""
(here / "quick_prompt.md").write_text(head + guide, encoding="utf-8")
print(ver, len(head + guide))
