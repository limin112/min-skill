# wechat-publish-template

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · **한국어** · [Português](README.pt-BR.md)

[![Skill 하나로 조판 30분 줄이기 — 진짜 쓸 수 있는 Skill 만들기 완전 가이드](assets/post-cover.jpg)](https://x.com/MinLiBuilds/status/2055980925452968351?s=20)

**함께 보는 튜토리얼**: [진짜 쓸 수 있는 Skill 만들기 완전 가이드 — 위챗 공식계정 조판 뜯어보기](https://x.com/MinLiBuilds/status/2055980925452968351?s=20) · [@MinLiBuilds](https://x.com/MinLiBuilds)

Markdown 초안을 위챗 공식계정 편집기에 바로 붙여 넣을 수 있는 HTML로 한 번에 바꿉니다. "개인 테크 스타일" 비주얼 시스템(주황·검정 사이버펑크: 메인 주황 `#FF5722` + 짙은 검정 `#0A0A0A` + 연회색 `#F5F5F5`)으로 통일됩니다.

[Claude Code Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)이며, Claude가 맞는 의도를 알아채면 자동으로 실행합니다.

> 이 Skill의 지침과 참고 문서(`SKILL.md`, `references/`)는 중국어로 작성되어 있습니다. Claude에게는 어떤 언어로 말해도 그 내용대로 동작합니다.

> **참고**: 이 Skill에는 스타일이 하나(주황·검정 사이버펑크)만 들어 있으며, 주로 "위챗 공식계정용 비주얼 규칙 한 벌을 Claude Code Skill로 묶는 방법"을 보여 주는 **교육용 예제**입니다. fork해서 색상 팔레트, block 템플릿, 트리거 문구를 바꿔 자신만의 스타일을 만들어 보세요. 고칠 곳은 `SKILL.md` + `assets/template.html` + `references/wechat-html-constraints.md`입니다.

## 설치

이 Skill은 [**minli-skill**](../../README.ko.md) 모음의 일부이며 모음과 함께 설치됩니다:

```bash
cd ~
git clone https://github.com/limin112/minli-skill.git .claude/skills/minli-skill
```

이 Skill 하나만 필요하면 이 폴더만 `~/.claude/skills/wechat-publish-template/`에 복사하세요.

설치 세부 사항(Windows 주의점 포함)은 [모음 README](../../README.ko.md#설치)를 보세요. 다음에 Claude Code를 시작하면 적용됩니다.

## 사용법

Claude Code에서 이렇게 말합니다:

- "`/path/to/draft.md`를 위챗 공식계정용으로 바꿔 줘"
- "위챗 공식계정 템플릿 입혀 줘 / 위챗 공식계정 조판 해 줘"
- Markdown을 그대로 붙여 넣고 "위챗 공식계정 글로 만들어 줘"

결과물: 독립된 HTML 파일 하나(기본 `<원래 이름>.wechat.html`). 전부 inline style이며 `<style>` / `<script>` / `class`가 없습니다.

발행 절차:

1. 생성된 HTML을 브라우저에서 열기
2. `Cmd+A`로 전체 선택 → `Cmd+C`로 복사
3. 위챗 공식계정 편집기에 붙여 넣기
4. 이미지는 편집기에서 다시 업로드해야 합니다(HTML에는 자리 표시만 있습니다)

## 비주얼 스타일

- **메인 색상**: `#FF5722`(주황)
- **배경**: `#0A0A0A`(짙은 검정) / `#F5F5F5`(연회색)
- **본문 글자**: `#1A1A1A`
- **본문 너비**: `max-width: 677px`(위챗 공식계정에 가장 알맞은 값)

이 Skill은 이 한 가지 스타일만 출력합니다. Claude가 "스타일 자유 연출"에 토큰을 낭비하지 않게 하려는 의도적인 제약입니다. 다른 스타일을 원하면 **fork해서 색상 팔레트와 block 템플릿을 바꾸면** 됩니다(위의 "참고" 참조).

## Markdown → block 대응

| Markdown 패턴 | 대응하는 block |
| --- | --- |
| 문서의 첫 `#` 제목 | `cover`(표지) |
| 제목 뒤 1-3문장의 도입부 | `intro`(리드) |
| `##` 2단계 제목 | `numbered-heading`(01/02/03 자동 번호) |
| 일반 문단 | `paragraph` |
| `>` 인용 | `quote` |
| "结论 / 重点"(결론 / 핵심) 키워드가 든 문단 | `callout-key`(핵심 카드) |
| ` ``` ` 코드 블록 | `code`(줄 번호 + 어두운 배경) |
| 1-3단계짜리 번호 목록 | `steps`(3열 카드) |
| `![alt](url)` | `figure`(자리 표시, 직접 다시 업로드) |
| `- [x]` 할 일 목록 | `checklist`(2열 체크) |
| 글 끝의 "## 总结"(요약) | `summary` |
| 글 끝의 팔로우 안내 | `cta-follow`(검정 배경 CTA) |

block별 표준 작성법은 `assets/template.html`에 있습니다.

## 파일 구조

```
.
├── SKILL.md                              # skill 메타데이터 + 워크플로(Claude가 읽는 파일)
├── assets/
│   └── template.html                     # 모든 block의 참조 구현
├── references/
│   └── wechat-html-constraints.md        # 위챗 공식계정 편집기의 HTML 제한 요약
└── evals/
    └── evals.json                        # skill-creator 평가 케이스
```

## 위챗 공식계정 HTML 제한

위챗 공식계정 편집기는 HTML을 엄격하게 제한하며, 이 Skill은 이미 이를 피해 가도록 되어 있습니다:

- `<style>` 블록 없음, 외부 CSS 없음, `class` 없음(전부 inline)
- JS 없음, 의사 요소(`::before` / `::after`) 없음, `transform` 없음
- 이미지는 반드시 편집기로 업로드해야 하며 외부 링크 이미지는 제거됩니다
- 링크는 일반 텍스트로 바뀝니다(위챗 화이트리스트 제외)

자세한 내용은 `references/wechat-html-constraints.md`를 보세요.

## License

MIT
